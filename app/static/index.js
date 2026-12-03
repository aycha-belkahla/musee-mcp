$("mcp").textContent = location.origin + "/mcp";
api("/api/exhibits").then(list => $("list").append(...list.map(card))).catch(e => $("list").append(el("p", e.message)));
api("/api/places").then(d => $("places").textContent = `Places restantes : ${d.places_shown}`).catch(e => $("places").textContent = e.message);
