import hashlib
import hmac
import secrets
from datetime import date
from pathlib import Path
from typing import Literal
from uuid import UUID

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import agent, config, guard, limits, mcp_clients
from app.search import search_stays

if len(config.SECRET_KEY) < 32:
    raise RuntimeError("Set SECRET_KEY to at least 32 random characters")

app = FastAPI(title="Travel Agent", docs_url=None, redoc_url=None, openapi_url=None)

# shortcut: chats live in memory; move to PostgreSQL in build stage 3.
chats: dict[tuple[str, UUID], list] = {}
busy: set = set()


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


def _sign(value: str) -> str:
    return hmac.new(config.SECRET_KEY.encode(), value.encode(), hashlib.sha256).hexdigest()


def visitor_id(request: Request, response: Response) -> str:
    value, _, signature = request.cookies.get("visitor", "").partition(".")
    if value and hmac.compare_digest(signature.encode(), _sign(value).encode()):
        return value
    value = secrets.token_hex(16)
    response.set_cookie("visitor", f"{value}.{_sign(value)}", max_age=86400,
                        httponly=True, secure=config.COOKIE_SECURE, samesite="strict")
    return value


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
async def ready():
    # Ready only when inventory-mcp answers (and so PostgreSQL behind it); otherwise stop the rollout (rule 34).
    try:
        await mcp_clients.inventory("find_city", {"query": "", "city_id": "ready-check"})
    except Exception:
        raise HTTPException(503, "not ready") from None
    return {"status": "ready"}


@app.get("/api/stays/search")
async def stays(check_in: date, check_out: date, guests: int, bedrooms: int,
                lockoff: bool | None = None, city: str | None = None,
                city_id: str | None = None, max_price: int | None = None):
    if not (city_id or (city and 2 <= len(city) <= 80)):
        raise HTTPException(422, "city")
    try:
        return await search_stays(
            mcp_clients.inventory, mcp_clients.places, check_in=check_in, check_out=check_out,
            guests=guests, bedrooms=bedrooms, lockoff=lockoff, city=city, city_id=city_id, max_price_minor=max_price,
            today=date.today())
    except ValueError as error:
        raise HTTPException(422, str(error)) from None
    except Exception:
        raise HTTPException(503, "search unavailable") from None


@app.get("/api/stays/{hotel_id}")
async def hotel(hotel_id: str):
    try:
        found = (await mcp_clients.inventory("get_hotel", {"hotel_id": hotel_id}))["hotel"]
    except Exception:
        raise HTTPException(503, "unavailable") from None
    if not found:
        raise HTTPException(404)
    return found


class Message(BaseModel):
    text: str
    unit: Literal["mi", "km"] = "mi"


@app.post("/api/chats/{chat_id}/messages")
async def send(chat_id: UUID, message: Message, request: Request, response: Response):
    visitor = visitor_id(request, response)
    # The load balancer appends the real client address last.
    address = request.headers.get("x-forwarded-for", request.client.host).split(",")[-1].strip()
    try:
        text = guard.check(message.text)
    except guard.Blocked:
        raise HTTPException(422, "message_blocked") from None
    except ValueError:
        raise HTTPException(422, "text") from None
    key = (visitor, chat_id)
    if key in busy:
        raise HTTPException(409, "chat_busy")
    if not limits.allow(visitor, address):
        raise HTTPException(429, "daily_limit")
    if key not in chats and len(chats) >= 1000:
        chats.pop(next(iter(chats)))
    busy.add(key)
    try:
        return await agent.reply(chats.setdefault(key, []), text, message.unit)
    except Exception:
        raise HTTPException(503, "chat unavailable") from None
    finally:
        busy.discard(key)


if Path(config.STATIC_DIR).is_dir():
    app.mount("/app", StaticFiles(directory=config.STATIC_DIR, html=True), name="web")

    @app.get("/")
    def root():
        return RedirectResponse("/app/")
