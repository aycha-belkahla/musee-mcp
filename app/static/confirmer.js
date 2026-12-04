const token = location.hash.slice(1);
api("/api/bookings/view", { token }).then(d => {
  $("msg").textContent = `Un assistant IA a préparé une demande de ${d.places} place(s). Rien n'est encore réservé.`;
  $("ok").hidden = false;
}).catch(e => $("msg").textContent = e.message);
$("ok").addEventListener("click", async () => {
  $("ok").disabled = true;
  try {
    const d = await api("/api/bookings/confirm", { token });
    $("msg").textContent = `✓ Réservation ${d.ref} confirmée : ${d.places} place(s). Il reste ${d.places_left} places.`;
    $("msg").classList.add("done");
    $("ok").hidden = true;
  } catch (e) { $("msg").textContent = e.message; $("ok").disabled = false; }
});
