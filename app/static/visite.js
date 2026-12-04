api("/api/tours/" + encodeURIComponent(location.hash.slice(1)))
  .then(d => {
    $("title").textContent = d.title;
    document.title = d.title + " · Musée 2006–2046";
    $("msg").textContent = `${d.exhibits.length} œuvres, dans l'ordre de la visite.`;
    $("list").append(...d.exhibits.map(e => card(e, "h2")));
    const btn = $("launch-3d");
    const syncBtn = () => { btn.hidden = !(IS_EMBEDDED || CHRONOS_ORIGIN); };
    syncBtn();
    CONFIG_READY.then(syncBtn);
    btn.addEventListener("click", () => openInChronosTour(d.exhibits));
  })
  .catch(e => $("msg").textContent = e.message);
