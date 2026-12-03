"""Step 2 playground: call the museum rules directly, without the website or the AI."""
import os
os.environ["DB_PATH"] = "essai.db"  # a separate test database, so musee.db stays clean

from app import museum

museum.init_db()

print("1) Search 'océans':")
for e in museum.search("océans"):
    print("   ", e["id"], "|", e["title"], "|", e["status"])

print("2) One exhibit:", museum.get_exhibit("filet-bleu")["status"])

print("3) Places shown:", museum.check_places()["places_shown"])

tour = museum.create_tour("Océans et espace", ["filet-bleu", "webb"])
print("4) Tour link:", tour["link"])

booking = museum.prepare_booking(2)
print("5) Booked?", booking["booked"], "| link:", booking["confirmation_link"][:45], "...")
print("   Places still shown:", museum.check_places()["places_shown"])

for bad in [lambda: museum.prepare_booking(500), lambda: museum.get_exhibit("licorne")]:
    try:
        bad()
    except museum.MuseumError as err:
        print("6) Refused:", err)
