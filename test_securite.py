"""Security tests: try to break the museum like an attacker or a confused AI would.
Usage (server running): python test_securite.py http://127.0.0.1:8000"""
import asyncio, json, sys, urllib.error, urllib.request
from mcp.client import Client

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8000"
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(("OK   " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def raw_post(path, body: bytes, headers):
    req = urllib.request.Request(BASE + path, body, {"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


async def main():
    async with Client(BASE + "/mcp") as c:
        async def call(name, **args):
            r = await c.call_tool(name, args)
            return r.is_error, (r.structured_content or {})

        # 1. SQL injection in the search box: must not crash, must find nothing
        err, data = await call("chercher_oeuvres", recherche="'; DROP TABLE tours; --")
        check("SQL injection in search is harmless", not err and data["count"] == 0)

        # 2. A script hidden in a tour title: saved as plain text, shown as text
        err, tour = await call("creer_visite", titre="<img src=x onerror=alert(1)>", identifiants=["webb", "crispr"])
        check("Script in tour title is stored as plain text", not err, "open this link, you must SEE the text, no popup: " + tour.get("link", ""))

        # 3. Unknown or invented exhibits are refused
        err, _ = await call("creer_visite", titre="Piège", identifiants=["webb", "licorne-volante"])
        check("Invented exhibit refused", err)
        err, _ = await call("voir_oeuvre", identifiant="../../etc/passwd")
        check("Path-like identifier refused", err)

        # 4. Too many / too few / weird places refused
        for bad in (0, 7, 500, -1, 2.5, "deux"):
            err, _ = await call("preparer_reservation", places=bad)
            check(f"preparer_reservation({bad!r}) refused", err)

        # 5. A prepared booking books NOTHING by itself
        _, before = await call("verifier_places")
        err, booking = await call("preparer_reservation", places=1)
        _, after = await call("verifier_places")
        check("AI request books nothing", not err and booking["booked"] is False and after["places_shown"] == before["places_shown"])

    # 6. Fake and reused confirmation tokens
    check("Fake token refused", raw_post("/api/bookings/confirm", json.dumps({"token": "x" * 32}).encode(), {}) == 400)
    token = booking["confirmation_link"].split("#")[1]
    first = raw_post("/api/bookings/confirm", json.dumps({"token": token}).encode(), {})
    second = raw_post("/api/bookings/confirm", json.dumps({"token": token}).encode(), {})
    check("Token works once, then refused", first == 200 and second == 400, f"{first} then {second}")

    # 7. Transport protections on /mcp
    ping = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping"}).encode()
    accept = {"Accept": "application/json, text/event-stream"}
    check("Huge request (100 KB) refused", raw_post("/mcp", b" " * 100_000 + ping, accept) == 413)
    check("Wrong Host refused (421)", raw_post("/mcp", ping, {**accept, "Host": "evil.example.com"}) == 421)
    check("Other website (Origin) refused (403)", raw_post("/mcp", ping, {**accept, "Origin": "https://evil.example.com"}) == 403)

    print(f"\n{sum(results)}/{len(results)} security checks passed")


asyncio.run(main())
