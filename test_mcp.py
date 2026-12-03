"""Real MCP calls over HTTP. Usage: python test_mcp.py http://127.0.0.1:8000"""
import asyncio, json, sys, urllib.error, urllib.request
from mcp.client import Client

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8000"


def post(path, body):
    req = urllib.request.Request(BASE + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


async def main():
    async with Client(BASE + "/mcp") as c:
        async def call(name, **args):
            r = await c.call_tool(name, args)
            return r.is_error, (r.structured_content or {}), str(r.content)

        tools = [t.name for t in (await c.list_tools()).tools]
        assert len(tools) == 5, tools
        err, data, _ = await call("chercher_oeuvres", recherche="plastique océan")
        assert not err and data["exhibits"][0]["id"] == "filet-bleu"
        err, data, _ = await call("voir_oeuvre", identifiant="webb")
        assert not err and data["status"] == "reel"
        assert (await call("voir_oeuvre", identifiant="inconnu"))[0]
        err, tour, _ = await call("creer_visite", titre="Océans et espace", identifiants=["filet-bleu", "webb"])
        assert not err and "/visite.html#" in tour["link"]
        assert (await call("creer_visite", titre="Piège", identifiants=["webb", "inconnu"]))[0]
        for bad in (0, 7, -1, "beaucoup"):
            assert (await call("preparer_reservation", places=bad))[0], bad
        err, before, _ = await call("verifier_places")
        assert before["places_if_corrected"] == before["places_shown"] + 1
        err, booking, text = await call("preparer_reservation", places=1)
        assert not err and booking["booked"] is False, text
        assert (await call("verifier_places"))[1]["places_shown"] == before["places_shown"]  # AI booked nothing
        token = booking["confirmation_link"].split("#")[1]
        status, done = post("/api/bookings/confirm", {"token": token})                       # the person's click
        assert status == 200 and done["places_left"] == before["places_shown"] - 1
        assert post("/api/bookings/confirm", {"token": token})[0] == 400                     # only once
    print("All MCP tests passed:", tools)

asyncio.run(main())
