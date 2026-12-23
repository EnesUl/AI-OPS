# aiops-motoru/demo/load-generator/generator.py
#
# Adım: 1.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   shop-api'ye sürekli ve gerçekçi trafik gönderir.
#
# Nasıl çalışır:
#   - httpx ile saniyede ayarlanabilir sayıda istek; gün içi dalgalanmayı taklit eden basit bir desen.
#
# İlişkili dosyalar:
#   - demo/shop-api/app/main.py
#   - docker-compose.demo.yml
#
# Ayarlar (ortam değişkeni):
#   TARGET_URL       hedef adres                          (varsayılan http://localhost:8000)
#   BASE_RATE        ortalama istek/sn                    (varsayılan 3)
#   WAVE_PERIOD_SEC  "bir gün"ün saniye cinsinden süresi  (varsayılan 600; hız bu sürede bir tur sinüs çizer)
#   WAVE_AMPLITUDE   dalgalanma genliği, 0-1              (varsayılan 0.5 -> hız ortalamanın %50 altı ve üstü)
#
# Yerelde denemek için: python demo/load-generator/generator.py --duration 30
#
# Trafik karışımı: %60 ürün listesi, %25 ürün detayı, %12 sipariş, %3 olmayan ürün (404).
# Son kalem bilerek var: gerçek sistemlerde de her zaman düşük bir 4xx tabanı olur ve anomali
# modeli bunu "normal" saymayı öğrenmelidir.

from __future__ import annotations

import argparse
import asyncio
import contextlib
import math
import os
import random
import signal
import time
from dataclasses import dataclass

import httpx

TARGET_URL = os.environ.get("TARGET_URL", "http://localhost:8000").rstrip("/")
BASE_RATE = float(os.environ.get("BASE_RATE", "3"))
WAVE_PERIOD_SEC = float(os.environ.get("WAVE_PERIOD_SEC", "600"))
WAVE_AMPLITUDE = min(max(float(os.environ.get("WAVE_AMPLITUDE", "0.5")), 0.0), 1.0)

MIN_RATE = 0.2  # hız hiçbir zaman bunun altına düşmez
MAX_IN_FLIGHT = 50  # aynı anda bekleyen en fazla istek (yavaş yanıtlarda birikmesin)
REPORT_EVERY_SEC = 30
REQUEST_TIMEOUT_SEC = 10.0


def current_rate(elapsed_sec: float) -> float:
    """Saniyedeki istek hızı: ortalama BASE_RATE, etrafında sinüs dalgası. Başlangıçta sakin, ortada yoğun."""
    wave = math.sin(2 * math.pi * elapsed_sec / WAVE_PERIOD_SEC - math.pi / 2)
    return max(MIN_RATE, BASE_RATE * (1 + WAVE_AMPLITUDE * wave))


@dataclass
class Stats:
    sent: int = 0
    ok: int = 0
    client_error: int = 0  # 4xx
    server_error: int = 0  # 5xx
    connection_error: int = 0
    total_ms: float = 0.0

    def record(self, status: int | None, duration_ms: float) -> None:
        self.sent += 1
        self.total_ms += duration_ms
        if status is None:
            self.connection_error += 1
        elif status >= 500:
            self.server_error += 1
        elif status >= 400:
            self.client_error += 1
        else:
            self.ok += 1

    def line(self, rate: float) -> str:
        avg = self.total_ms / self.sent if self.sent else 0.0
        return (
            f"load generator: rate={rate:.1f} req/s sent={self.sent} ok={self.ok} "
            f"client_err={self.client_error} server_err={self.server_error} "
            f"conn_err={self.connection_error} avg_ms={avg:.0f}"
        )


def pick_request(product_ids: list[int]) -> tuple[str, str, dict | None]:
    """Trafik karışımından bir istek seçer: (yöntem, yol, JSON gövde)."""
    roll = random.random()
    if roll < 0.60:
        path = "/products"
        if random.random() < 0.3:
            path += "?category=" + random.choice(
                ["electronics", "accessories", "home", "stationery"]
            )
        return "GET", path, None
    if roll < 0.85:
        return "GET", f"/products/{random.choice(product_ids)}", None
    if roll < 0.97:
        items = [
            {"product_id": random.choice(product_ids), "quantity": random.randint(1, 3)}
            for _ in range(random.randint(1, 3))
        ]
        body = {
            "customer_id": random.randint(1, 500),
            "items": items,
            "payment_method": random.choice(["card", "card", "paypal", "transfer"]),
        }
        return "POST", "/orders", body
    return "GET", "/products/9999", None  # olmayan ürün: beklenen 404


async def wait_until_ready(client: httpx.AsyncClient, stop: asyncio.Event) -> bool:
    """Hedef yanıt verene kadar bekler. Beklerken durdurulursa False döner."""
    delay = 1.0
    while not stop.is_set():
        try:
            response = await client.get("/health")
            if response.status_code == 200:
                return True
        except httpx.HTTPError:
            pass
        print(f"load generator: waiting for {TARGET_URL} ...", flush=True)
        with contextlib.suppress(TimeoutError):
            await asyncio.wait_for(stop.wait(), timeout=delay)
        delay = min(delay * 2, 10.0)
    return False


async def discover_product_ids(client: httpx.AsyncClient) -> list[int]:
    """Gerçek ürün kimliklerini hedeften öğrenir; başarısız olursa 1-12 varsayılır."""
    try:
        response = await client.get("/products")
        response.raise_for_status()
        ids = [int(p["id"]) for p in response.json()]
        if ids:
            return ids
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        pass
    return list(range(1, 13))


async def send_one(client: httpx.AsyncClient, product_ids: list[int], stats: Stats) -> None:
    method, path, body = pick_request(product_ids)
    started = time.perf_counter()
    status: int | None
    try:
        response = await client.request(method, path, json=body)
        status = response.status_code
    except httpx.HTTPError:
        status = None
    stats.record(status, (time.perf_counter() - started) * 1000)


async def run(duration_sec: float | None) -> None:
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        with contextlib.suppress(NotImplementedError):  # Windows'ta desteklenmez
            loop.add_signal_handler(sig, stop.set)

    stats = Stats()
    in_flight = asyncio.Semaphore(MAX_IN_FLIGHT)
    tasks: set[asyncio.Task[None]] = set()

    async def guarded_send() -> None:
        async with in_flight:
            await send_one(client, product_ids, stats)

    async with httpx.AsyncClient(base_url=TARGET_URL, timeout=REQUEST_TIMEOUT_SEC) as client:
        if not await wait_until_ready(client, stop):
            return
        product_ids = await discover_product_ids(client)
        print(
            f"load generator: started target={TARGET_URL} base_rate={BASE_RATE} "
            f"products={len(product_ids)}",
            flush=True,
        )

        started = time.monotonic()
        next_report = started + REPORT_EVERY_SEC
        while not stop.is_set():
            now = time.monotonic()
            elapsed = now - started
            if duration_sec is not None and elapsed >= duration_sec:
                break
            rate = current_rate(elapsed)
            if now >= next_report:
                print(stats.line(rate), flush=True)
                next_report = now + REPORT_EVERY_SEC
            task = asyncio.create_task(guarded_send())
            tasks.add(task)
            task.add_done_callback(tasks.discard)
            # Rastgele (üstel dağılımlı) bekleme: istekler gerçek kullanıcılar gibi düzensiz gelir.
            with contextlib.suppress(TimeoutError):
                await asyncio.wait_for(stop.wait(), timeout=random.expovariate(rate))

        if tasks:
            await asyncio.wait(tasks, timeout=REQUEST_TIMEOUT_SEC)
    print(
        stats.line(current_rate(0)).replace("load generator:", "load generator finished:"),
        flush=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="shop-api için trafik üretici")
    parser.add_argument(
        "--duration",
        type=float,
        default=None,
        help="saniye cinsinden süre (verilmezse sonsuza dek)",
    )
    args = parser.parse_args()
    asyncio.run(run(args.duration))


if __name__ == "__main__":
    main()
