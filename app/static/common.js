const $ = id => document.getElementById(id);
const LABEL = { reel: "Réel", imagine: "Imaginé" };
// textContent only: text is never inserted as HTML
function el(tag, text) { const e = document.createElement(tag); if (text) e.textContent = text; return e; }
async function api(path, body) {
  const r = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.error || "Une erreur est survenue.");
  return data;
}
function card(e) {
  const a = el("article");
  a.append(el("h3", `${e.title} (${e.year})`), el("p", `${LABEL[e.status]} · ${e.room}`), el("p", e.text));
  if (e.source) { const s = el("a", "Source : " + e.title); s.href = e.source; a.append(s); }
  return a;
}
