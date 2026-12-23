# aiops-motoru/demo/shop-api/app/main.py
#
# Adım: 1.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Sahte bir e-ticaret API'si; sistemin izleyeceği hedef.
#
# Nasıl çalışır:
#   - Uç noktalar: /products, /orders, /health, /admin/cache/clear.
#   - Normalde INFO logları üretir; faults.py etkinse hata, gecikme veya bellek artışı üretir.
#
# İlişkili dosyalar:
#   - app/faults.py
#   - demo/load-generator/generator.py
#   - services/actions/app/runbooks/clear_cache.py
#
# Ek uç noktalar (yalnızca demo için, izlenen sistemin parçası değil):
#   GET    /faults                      açık arızaları listeler
#   POST   /faults/{ad}?duration_s=60   arızayı açar (duration_s verilirse süre dolunca kapanır)
#   DELETE /faults/{ad}                 arızayı kapatır;  DELETE /faults  hepsini kapatır
#
# Log biçimi (stdout, her satır): 2026-12-23T18:30:01.123Z INFO request completed method=GET ...
# Normal akışta çoğu satır INFO; istek başına bir "request completed" satırı yazılır.
# /health ve /faults istekleri loglanmaz: healthcheck her 5 saniyede çağırır (gürültü), arıza
# açma/kapama ise logda iz bırakmamalı; arızanın adı logdan öğrenilememeli (bkz. faults.py).

from __future__ import annotations

import asyncio
import itertools
import logging
import os
import random
import sys
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from typing import Any, Literal

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from . import faults

SERVICE_NAME = os.environ.get("SERVICE_NAME", "shop-api")
SLOW_REQUEST_MS = 1000
CACHE_TTL_SEC = 30.0


def configure_logging() -> None:
    """Kök logger'ı stdout'a tek satırlık, UTC zaman damgalı metin yazacak şekilde kurar."""
    formatter = logging.Formatter(
        fmt="%(asctime)s.%(msecs)03dZ %(levelname)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )
    formatter.converter = time.gmtime  # Z soneki UTC demek
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(os.environ.get("LOG_LEVEL", "INFO").upper())


configure_logging()
logger = logging.getLogger(SERVICE_NAME)


# --------------------------------------------------------------------------- #
# Sahte veri ve önbellek
# --------------------------------------------------------------------------- #

PRODUCTS: dict[int, dict[str, Any]] = {
    pid: {"id": pid, "name": name, "category": category, "price": price, "stock": 10_000}
    for pid, (name, category, price) in enumerate(
        [
            ("Wireless Mouse", "electronics", 24.90),
            ("Mechanical Keyboard", "electronics", 89.00),
            ("USB-C Hub", "electronics", 39.50),
            ("Laptop Stand", "accessories", 29.90),
            ("Desk Lamp", "home", 34.00),
            ("Notebook A5", "stationery", 4.50),
            ("Gel Pen Set", "stationery", 7.20),
            ("Water Bottle", "home", 12.00),
            ("Backpack 25L", "accessories", 59.90),
            ("Noise Cancelling Headphones", "electronics", 129.00),
            ("Webcam 1080p", "electronics", 49.90),
            ("Phone Case", "accessories", 14.90),
        ],
        start=1,
    )
}
RESTOCK_BELOW = 100
RESTOCK_AMOUNT = 10_000

_order_ids = itertools.count(1000)


class Cache:
    """Süreli (TTL) basit bellek içi önbellek."""

    def __init__(self, ttl_sec: float) -> None:
        self._ttl = ttl_sec
        self._data: dict[str, tuple[float, Any]] = {}

    def get(self, key: str) -> Any | None:
        entry = self._data.get(key)
        if entry is None:
            return None
        stored_at, value = entry
        if time.monotonic() - stored_at > self._ttl:
            del self._data[key]
            return None
        return value

    def set(self, key: str, value: Any) -> None:
        self._data[key] = (time.monotonic(), value)

    def clear(self) -> int:
        count = len(self._data)
        self._data.clear()
        return count


cache = Cache(CACHE_TTL_SEC)


async def _db_latency() -> None:
    """Sahte veritabanı sorgusunun süresi."""
    await asyncio.sleep(random.uniform(0.005, 0.03))


async def _cached(key: str, loader: Callable[[], Awaitable[Any]]) -> Any:
    value = cache.get(key)
    if value is not None:
        faults.check_cache_entry(key)  # cache_corruption açıkken bozuk girdi hatası verebilir
        logger.debug("cache hit key=%s", key)
        return value
    logger.info("cache miss key=%s, loading from database", key)
    value = await loader()
    cache.set(key, value)
    return value


# --------------------------------------------------------------------------- #
# error_burst için yığın izi üreten iş kodu (bkz. faults.py'deki açıklama)
# --------------------------------------------------------------------------- #


def _read_customer_id(payload: dict[str, Any]) -> int:
    return int(payload["customer_id"])


def _fail_on_malformed_payload() -> None:
    try:
        _read_customer_id({})
    except KeyError:
        logger.exception("unhandled error while processing request")
        raise faults.FaultError(500, "internal server error") from None


faults.set_error_burst_handler(_fail_on_malformed_payload)


# --------------------------------------------------------------------------- #
# Uygulama
# --------------------------------------------------------------------------- #


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    logger.info(
        "%s started: products=%d cache_ttl_sec=%d", SERVICE_NAME, len(PRODUCTS), CACHE_TTL_SEC
    )
    yield
    logger.info("%s shutting down", SERVICE_NAME)


app = FastAPI(title="shop-api (AIOps demo)", lifespan=lifespan)


@app.exception_handler(faults.FaultError)
async def fault_error_handler(_: Request, exc: faults.FaultError) -> JSONResponse:
    return JSONResponse({"error": exc.message}, status_code=exc.status_code)


@app.exception_handler(Exception)
async def unhandled_error_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.error("unhandled exception: %s", exc, exc_info=exc)
    return JSONResponse({"error": "internal server error"}, status_code=500)


@app.middleware("http")
async def log_requests(request: Request, call_next: Callable[[Request], Awaitable[Any]]) -> Any:
    # /health: gürültü olmasın. /faults: arıza açma/kapama logda iz bırakmasın (bkz. faults.py).
    if request.url.path == "/health" or request.url.path.startswith("/faults"):
        return await call_next(request)
    started = time.perf_counter()
    response = await call_next(request)
    duration_ms = int((time.perf_counter() - started) * 1000)
    route = request.scope.get("route")
    # Yol şablonu (/products/{product_id}) loglanır: şablon sayısı kimliklerle şişmesin.
    route_path = getattr(route, "path", "unmatched")
    message = "request completed method=%s route=%s status=%d duration_ms=%d"
    args = (request.method, route_path, response.status_code, duration_ms)
    if response.status_code >= 500:
        logger.error(message, *args)
    elif response.status_code >= 400 or duration_ms >= SLOW_REQUEST_MS:
        logger.warning(message, *args)
    else:
        logger.info(message, *args)
    return response


# --- Sağlık ve yönetim ---


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": SERVICE_NAME}


@app.post("/admin/cache/clear")
async def clear_cache() -> dict[str, int]:
    removed = cache.clear()
    faults.registry.deactivate("cache_corruption")  # önbellek boşalınca bozuk girdiler de gider
    logger.info("cache cleared entries=%d", removed)
    return {"cleared": removed}


# --- Ürünler ---


async def _load_all_products() -> list[dict[str, Any]]:
    await _db_latency()
    return [dict(p) for p in PRODUCTS.values()]


@app.get("/products", dependencies=[Depends(faults.inject)])
async def list_products(category: str | None = None) -> list[dict[str, Any]]:
    products = await _cached("products:all", _load_all_products)
    if category:
        products = [p for p in products if p["category"] == category]
    return products


@app.get("/products/{product_id}", dependencies=[Depends(faults.inject)])
async def get_product(product_id: int) -> dict[str, Any]:
    async def load() -> dict[str, Any] | None:
        await _db_latency()
        product = PRODUCTS.get(product_id)
        return dict(product) if product else None

    product = await _cached(f"product:{product_id}", load)
    if product is None:
        raise HTTPException(status_code=404, detail="product not found")
    return product


# --- Siparişler ---


class OrderItem(BaseModel):
    product_id: int
    quantity: int = Field(ge=1, le=20)


class OrderRequest(BaseModel):
    customer_id: int = Field(ge=1)
    items: list[OrderItem] = Field(min_length=1, max_length=10)
    payment_method: Literal["card", "paypal", "transfer"] = "card"


@app.post("/orders", status_code=201, dependencies=[Depends(faults.inject)])
async def create_order(order: OrderRequest) -> dict[str, Any]:
    total = 0.0
    for item in order.items:
        product = PRODUCTS.get(item.product_id)
        if product is None:
            logger.warning("order rejected: product %d not found", item.product_id)
            raise HTTPException(status_code=404, detail="product not found")
        if product["stock"] < item.quantity:
            logger.warning("order rejected: insufficient stock product=%d", item.product_id)
            raise HTTPException(status_code=409, detail="insufficient stock")
        await _db_latency()
        product["stock"] -= item.quantity
        logger.info("inventory reserved product=%d quantity=%d", item.product_id, item.quantity)
        if product["stock"] < RESTOCK_BELOW:
            product["stock"] += RESTOCK_AMOUNT
            logger.info("restocked product=%d amount=%d", item.product_id, RESTOCK_AMOUNT)
        total += product["price"] * item.quantity

    order_id = next(_order_ids)
    await asyncio.sleep(random.uniform(0.02, 0.08))  # ödeme sağlayıcısı
    if random.random() < 0.02:
        logger.warning("payment declined order=%d method=%s", order_id, order.payment_method)
        raise HTTPException(status_code=402, detail="payment declined")
    logger.info(
        "payment authorized order=%d amount=%.2f method=%s", order_id, total, order.payment_method
    )
    logger.info(
        "order created order=%d customer=%d items=%d total=%.2f",
        order_id,
        order.customer_id,
        len(order.items),
        total,
    )
    return {"order_id": order_id, "total": round(total, 2)}


# --- Arıza yönetimi (yalnızca demo) ---


@app.get("/faults")
async def list_faults() -> dict[str, Any]:
    return {"known": list(faults.KNOWN_FAULTS), "active": faults.registry.active()}


@app.post("/faults/{name}")
async def enable_fault(
    name: str, duration_s: float | None = Query(default=None, gt=0, le=3600)
) -> dict[str, Any]:
    try:
        faults.registry.activate(name, duration_s)
    except KeyError:
        raise HTTPException(
            status_code=404, detail=f"unknown fault; known: {list(faults.KNOWN_FAULTS)}"
        ) from None
    return {"fault": name, "active": True, "duration_s": duration_s}


@app.delete("/faults/{name}")
async def disable_fault(name: str) -> dict[str, Any]:
    if name not in faults.KNOWN_FAULTS:
        raise HTTPException(
            status_code=404, detail=f"unknown fault; known: {list(faults.KNOWN_FAULTS)}"
        )
    return {"fault": name, "was_active": faults.registry.deactivate(name)}


@app.delete("/faults")
async def disable_all_faults() -> dict[str, Any]:
    names = list(faults.registry.active())
    faults.registry.clear()
    return {"cleared": names}
