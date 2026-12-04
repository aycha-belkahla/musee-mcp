const $ = id => document.getElementById(id);
const LABEL = { reel: "Réel", imagine: "Imaginé" };
const IS_EMBEDDED = window.parent !== window;

function detectChronosOrigin() {
  const param = new URLSearchParams(location.search).get("chronosOrigin");
  if (param && /^https?:\/\//i.test(param)) return param.replace(/\/+$/, "");
  if (document.referrer && /^https?:\/\//i.test(document.referrer)) {
    try {
      const refOrigin = new URL(document.referrer).origin;
      if (refOrigin !== location.origin) return refOrigin;
    } catch {}
  }
  return "";
}

let CHRONOS_ORIGIN = detectChronosOrigin();
const CONFIG_READY = CHRONOS_ORIGIN
  ? Promise.resolve(CHRONOS_ORIGIN)
  : fetch("/api/config").then(r => r.ok ? r.json() : {}).then(d => {
      if (d && typeof d.chronos_url === "string" && d.chronos_url) {
        CHRONOS_ORIGIN = d.chronos_url.replace(/\/+$/, "");
      }
      return CHRONOS_ORIGIN;
    }).catch(() => "");

function openInChronosExhibit(e) {
  const cid = e.chronos_id || e.id;
  if (IS_EMBEDDED) {
    window.parent.postMessage({ type: "chronos:open_exhibit", exhibitId: cid }, "*");
    return;
  }
  if (CHRONOS_ORIGIN) {
    window.open(CHRONOS_ORIGIN + "/fr?exhibit=" + encodeURIComponent(cid), "_blank", "noopener");
  }
}

function openInChronosTour(exhibits) {
  const ids = exhibits.map(e => e.chronos_id || e.id);
  if (!ids.length) return;
  if (IS_EMBEDDED) {
    window.parent.postMessage({ type: "chronos:open_tour", exhibitIds: ids }, "*");
    return;
  }
  if (CHRONOS_ORIGIN) {
    window.open(CHRONOS_ORIGIN + "/fr?tour=" + encodeURIComponent(ids.join(",")), "_blank", "noopener");
  }
}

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
  const actions = el("div", "", "card-actions");
  if (e.source) {
    const p = el("p", "", "src"); const s = el("a", "Source vérifiée ↗");
    s.href = e.source; s.rel = "noopener noreferrer"; s.target = "_blank";
    s.setAttribute("aria-label", "Source : " + e.title + " (nouvel onglet)");
    p.append(s); actions.append(p);
  } else {
    actions.append(el("p", "Œuvre imaginée : de la fiction, sans source.", "fiction"));
  }
  const btn3d = el("button", "Voir en 3D (CHRONOS) ↗", "btn-3d");
  btn3d.type = "button";
  btn3d.hidden = !(IS_EMBEDDED || CHRONOS_ORIGIN);
  btn3d.addEventListener("click", () => openInChronosExhibit(e));
  CONFIG_READY.then(() => { btn3d.hidden = !(IS_EMBEDDED || CHRONOS_ORIGIN); });
  actions.append(btn3d);
  a.append(actions);
  return a;
}
