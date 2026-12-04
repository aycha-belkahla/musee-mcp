const $ = id => document.getElementById(id);
const LABEL = { reel: "Réel", imagine: "Imaginé" };
// textContent only: text is never inserted as HTML
function el(tag, text, cls) { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; }
async function api(path, body) {
  const r = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.error || "Une erreur est survenue.");
  return data;
}
function card(e, level = "h4") {
  const a = el("article", "", e.status);
  const meta = el("p", "", "meta");
  meta.append(el("span", LABEL[e.status], "badge " + e.status), el("span", e.room));
  a.append(meta, el("p", String(e.year), "year"), el(level, e.title), el("p", e.text));
  if (e.source) {
    const p = el("p", "", "src"); const s = el("a", "Source vérifiée ↗");
    s.href = e.source; s.rel = "noopener noreferrer"; s.target = "_blank";
    s.setAttribute("aria-label", "Source : " + e.title + " (nouvel onglet)");
    p.append(s); a.append(p);
  } else {
    a.append(el("p", "Œuvre imaginée : de la fiction, sans source.", "fiction"));
  }
  return a;
}
