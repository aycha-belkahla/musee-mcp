api("/api/tours/" + encodeURIComponent(location.hash.slice(1)))
  .then(d => { $("title").textContent = d.title; $("list").append(...d.exhibits.map(card)); })
  .catch(e => $("msg").textContent = e.message);
