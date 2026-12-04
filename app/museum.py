"""All the museum rules. The website AND the MCP server call these functions."""
import json, os, re, secrets, sqlite3, time, unicodedata
from contextlib import contextmanager
from pathlib import Path

EXHIBITS = json.loads((Path(__file__).parent / "data" / "exhibits.json").read_text(encoding="utf-8"))
BY_ID = {e["id"]: e for e in EXHIBITS}
CAPACITY = 30
PENDING_SECONDS = 15 * 60
MAX_WRITES_PER_HOUR = 100
DEFAULT_CHRONOS_URL = "https://chronos-2046-n2i.haithem24433517.workers.dev"
SEED = [("R01", 6), ("R02", 5), ("R03", 4), ("R07", 1), ("R08", 1), ("R07", 1)]  # R07 twice, on purpose
STOP = set("a au aux avec ce ces dans de des du elle en et il je la le les mon ou par pour que qui sur un une".split())


class MuseumError(Exception):
    """An error with a message that is safe to show to a user or an AI."""


@contextmanager
def db():
    con = sqlite3.connect(os.getenv("DB_PATH", "musee.db"), timeout=10, isolation_level=None)
    con.row_factory = sqlite3.Row
    try:
        con.execute("BEGIN IMMEDIATE")
        yield con
        con.execute("COMMIT")
    except BaseException:
        if con.in_transaction:
            con.execute("ROLLBACK")
        raise
    finally:
        con.close()


def init_db():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS reservations (line INTEGER PRIMARY KEY, ref TEXT, places INTEGER)")
        c.execute("CREATE TABLE IF NOT EXISTS pending (token TEXT PRIMARY KEY, places INTEGER, created REAL)")
        c.execute("CREATE TABLE IF NOT EXISTS tours (id TEXT PRIMARY KEY, title TEXT, items TEXT, created REAL)")
        c.execute("CREATE TABLE IF NOT EXISTS writes (created REAL)")
        if c.execute("SELECT COUNT(*) FROM reservations").fetchone()[0] == 0:
            c.executemany("INSERT INTO reservations (ref, places) VALUES (?, ?)", SEED)


def count_write(c):
    """Stop an AI (or a person) that loops on write actions."""
    now = time.time()
    c.execute("DELETE FROM writes WHERE created < ?", (now - 3600,))
    if c.execute("SELECT COUNT(*) FROM writes").fetchone()[0] >= MAX_WRITES_PER_HOUR:
        raise MuseumError("Trop d'actions pour le moment. Réessayez plus tard.")
    c.execute("INSERT INTO writes VALUES (?)", (now,))


def url(path):
    return os.getenv("PUBLIC_URL", "http://127.0.0.1:8000").rstrip("/") + path


def chronos_url():
    return os.getenv("CHRONOS_URL", DEFAULT_CHRONOS_URL).rstrip("/")


def words(text):
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    tokens = [t for t in re.findall(r"[a-z0-9]+", text) if t not in STOP and len(t) > 1]
    return {t[:-1] if len(t) > 3 and t[-1] in "sx" else t for t in tokens}


def search(query, status="", k=5):
    q = words(query)
    found = []
    for e in EXHIBITS:
        if status and e["status"] != status:
            continue
        score = 2 * len(q & words(e["title"] + " " + e["room"])) + len(q & words(e["text"] + f" {e['year']}"))
        if score:
            found.append((score, e))
    found.sort(key=lambda x: -x[0])
    return [e for _, e in found[:k]]


def get_exhibit(exhibit_id):
    if exhibit_id not in BY_ID:
        raise MuseumError("Œuvre inconnue. Utilisez chercher_oeuvres pour obtenir un identifiant.")
    item = dict(BY_ID[exhibit_id])
    base = chronos_url()
    if base:
        cid = item.get("chronos_id", item["id"])
        item["chronos_3d_link"] = f"{base}/fr?exhibit={cid}"
    return item


def create_tour(title, exhibit_ids):
    title = " ".join(title.split())
    ids = list(dict.fromkeys(exhibit_ids))
    if not 3 <= len(title) <= 80:
        raise MuseumError("Le titre doit avoir entre 3 et 80 caractères.")
    if not 2 <= len(ids) <= 8:
        raise MuseumError("Une visite contient de 2 à 8 œuvres différentes.")
    for i in ids:
        get_exhibit(i)
    tour_id = secrets.token_urlsafe(8)
    with db() as c:
        count_write(c)
        c.execute("INSERT INTO tours VALUES (?, ?, ?, ?)", (tour_id, title, json.dumps(ids), time.time()))
    chronos_ids = [BY_ID[i].get("chronos_id", i) for i in ids]
    res = {
        "id": tour_id,
        "title": title,
        "exhibits": ids,
        "chronos_ids": chronos_ids,
        "link": url(f"/visite.html#{tour_id}"),
    }
    base = chronos_url()
    if base:
        res["chronos_3d_link"] = f"{base}/fr?tour=" + ",".join(chronos_ids)
    return res


def get_tour(tour_id):
    with db() as c:
        row = c.execute("SELECT * FROM tours WHERE id = ?", (tour_id,)).fetchone()
    if not row:
        raise MuseumError("Visite introuvable.")
    items = [BY_ID[i] for i in json.loads(row["items"]) if i in BY_ID]
    return {
        "title": row["title"],
        "exhibits": items,
        "chronos_ids": [e.get("chronos_id", e["id"]) for e in items],
    }


def _check(c):
    rows = [dict(r) for r in c.execute("SELECT line, ref, places FROM reservations ORDER BY line")]
    seen, duplicates = set(), []
    for r in rows:
        key = (r["ref"], r["places"])
        if key in seen:
            duplicates.append(r)
        seen.add(key)
    shown = CAPACITY - sum(r["places"] for r in rows)
    return {"capacity": CAPACITY, "rows": rows, "rule": "places = capacité - total des lignes",
            "places_shown": shown, "duplicate_lines": duplicates,
            "places_if_corrected": shown + sum(d["places"] for d in duplicates)}


def check_places():
    with db() as c:
        return _check(c)


def prepare_booking(places):
    """Create a request only. Nothing is booked until a person confirms on the website."""
    if type(places) is not int or not 1 <= places <= 6:
        raise MuseumError("Choisissez entre 1 et 6 places.")
    token = secrets.token_urlsafe(24)
    with db() as c:
        count_write(c)
        c.execute("DELETE FROM pending WHERE created < ?", (time.time() - PENDING_SECONDS,))
        if places > _check(c)["places_shown"]:
            raise MuseumError("Pas assez de places disponibles.")
        c.execute("INSERT INTO pending VALUES (?, ?, ?)", (token, places, time.time()))
    return {"booked": False, "places": places, "expires_in_minutes": PENDING_SECONDS // 60,
            "confirmation_link": url(f"/confirmer.html#{token}")}


def _pending(c, token):
    row = c.execute("SELECT * FROM pending WHERE token = ? AND created >= ?",
                    (token, time.time() - PENDING_SECONDS)).fetchone()
    if not row:
        raise MuseumError("Demande inconnue, expirée ou déjà utilisée.")
    return row


def view_booking(token):
    with db() as c:
        return {"places": _pending(c, token)["places"]}


def confirm_booking(token):
    with db() as c:
        places = _pending(c, token)["places"]
        if places > _check(c)["places_shown"]:
            raise MuseumError("Pas assez de places disponibles.")
        ref = "W" + secrets.token_hex(4).upper()
        c.execute("INSERT INTO reservations (ref, places) VALUES (?, ?)", (ref, places))
        c.execute("DELETE FROM pending WHERE token = ?", (token,))
        return {"booked": True, "ref": ref, "places": places, "places_left": _check(c)["places_shown"]}
