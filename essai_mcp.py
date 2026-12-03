"""Step 3 playground: talk to your MCP server exactly like an AI assistant would.
Usage (server must be running): python essai_mcp.py http://127.0.0.1:8000"""
import asyncio, sys
from mcp.client import Client

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8000"


async def main():
    async with Client(BASE + "/mcp") as c:
        print("=== What the AI sees: the tool menu ===")
        for t in (await c.list_tools()).tools:
            print(f"- {t.name}: {t.description}")
            print(f"    inputs: {list(t.input_schema.get('properties', {}))}")

        print("\n=== The AI calls chercher_oeuvres('espace') ===")
        r = await c.call_tool("chercher_oeuvres", {"recherche": "espace"})
        print("error?", r.is_error, "| result:", r.structured_content)

        print("\n=== The AI tries the trap: 500 places ===")
        r = await c.call_tool("preparer_reservation", {"places": 500})
        print("error?", r.is_error, "| message:", r.content[0].text.splitlines()[2].strip())


asyncio.run(main())
