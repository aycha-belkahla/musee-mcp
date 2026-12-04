const mcpUrl = location.origin + "/mcp";
$("mcp").textContent = mcpUrl;
$("copy").addEventListener("click", async () => {
  try { await navigator.clipboard.writeText(mcpUrl); $("copy").textContent = "Copié ✓"; }
  catch { $("copy").textContent = "Sélectionnez l'adresse"; }
  setTimeout(() => $("copy").textContent = "Copier", 2000);
});

let all = [];
function render(filter) {
  const list = $("list"); list.replaceChildren();
  const shown = all.filter(e => !filter || e.status === filter);
  const rooms = [...new Set(shown.map(e => e.room))];
  for (const room of rooms) {
    const sec = el("section", "", "room"); const h = el("h3", room);
    const grid = el("div", "", "grid");
    grid.append(...shown.filter(e => e.room === room).sort((a, b) => a.year - b.year).map(e => card(e)));
    sec.append(h, grid); list.append(sec);
  }
}
document.querySelectorAll(".filters button").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll(".filters button").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
  render(b.dataset.f);
}));

api("/api/exhibits").then(list => { all = list; render(""); }).catch(e => $("list").append(el("p", e.message)));
api("/api/places").then(d => {
  $("places-n").textContent = d.places_shown;
  $("places").textContent = `Places restantes : ${d.places_shown} sur ${d.capacity}`;
}).catch(e => $("places").textContent = e.message);
