import os
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import BaseModel, Field

load_dotenv()
from app import museum
from app.mcp_server import mcp

PUBLIC = os.getenv("PUBLIC_URL", "http://127.0.0.1:8000").rstrip("/")
LOCAL = ["127.0.0.1:*", "localhost:*"]
mcp_app = mcp.streamable_http_app(
    streamable_http_path="/mcp", stateless_http=True, json_response=True,
    max_request_body_size=64 * 1024,
    transport_security=TransportSecuritySettings(
        allowed_hosts=[urlsplit(PUBLIC).netloc, *LOCAL],
        allowed_origins=[PUBLIC, *("http://" + h for h in LOCAL)]))


@asynccontextmanager
async def lifespan(app):
    museum.init_db()
    async with mcp_app.router.lifespan_context(mcp_app):
        yield


app = FastAPI(lifespan=lifespan)


@app.exception_handler(museum.MuseumError)
async def museum_error(request: Request, err: museum.MuseumError):
    return JSONResponse({"error": str(err)}, status_code=400)


class Token(BaseModel):
    token: str = Field(min_length=10, max_length=100)


@app.get("/api/exhibits")
def exhibits():
    return museum.EXHIBITS


@app.get("/api/places")
def places():
    return museum.check_places()


@app.get("/api/tours/{tour_id}")
def tour(tour_id: str):
    return museum.get_tour(tour_id)


@app.post("/api/bookings/view")
def view(body: Token):
    return museum.view_booking(body.token)


@app.post("/api/bookings/confirm")
def confirm(body: Token):
    return museum.confirm_booking(body.token)


app.router.routes.extend(mcp_app.routes)
app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True))
