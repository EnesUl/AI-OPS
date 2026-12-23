# aiops-motoru/demo/shop-api/app/faults.py
#
# Adım: 1.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Açılıp kapatılabilen yapay arızalar.
#
# Nasıl çalışır:
#   - Arızalar: db_timeout, memory_leak, slow_response, error_burst, cache_corruption.
#   - POST /faults/{ad} ile açılır, DELETE ile kapanır; her arıza ayırt edici log kalıbı üretir.
#
# İlişkili dosyalar:
#   - app/main.py
#   - demo/chaos/inject.py
#   - demo/chaos/scenarios.yaml
#
# Tasarım notları:
#   - Arıza durumu yalnızca bellekte tutulur. Konteyner yeniden başlatılınca (restart_container
#     runbook'u) tüm arızalar kendiliğinden kalkar; önbellek temizleme (clear_cache runbook'u)
#     yalnızca cache_corruption'ı kaldırır. Bu, düzeltme sonrası doğrulamayı (verifier.py) anlamlı kılar.
#   - Arızanın ADI hiçbir zaman loglara yazılmaz. Loglarda yalnızca gerçek bir sistemde görülecek
#     belirtiler olur (zaman aşımı, bozuk önbellek, bellek artışı...). Aksi halde izleme sistemi
#     cevabı logdan okurdu ve değerlendirme anlamsız kalırdı.
#   - Her arıza kendine özgü bir log kalıbı üretir:
#       error_burst      -> yığın izli (stack trace) "unhandled error" ERROR satırları, HTTP 500
#       slow_response    -> 1-3 sn gecikme; ana kodda "slow request" uyarıları (WARNING)
#       db_timeout       -> "database connection timeout ... pool exhausted" ERROR, HTTP 503
#       memory_leak      -> "memory usage growing: heap_mb=..." uyarıları, sonunda "memory pressure critical"
#       cache_corruption -> "cache entry corrupted ... checksum mismatch" uyarıları, HTTP 500
#   - Tek bir olay döngüsünde (asyncio) çalışır; bu yüzden kilit gerekmez.

from __future__ import annotations

import asyncio
import ctypes
import logging
import os
import random
import time
from collections.abc import Callable

logger = logging.getLogger("shop-api")

KNOWN_FAULTS = ("db_timeout", "memory_leak", "slow_response", "error_burst", "cache_corruption")

# Arıza şiddeti: etkilenen isteklerin oranı ve gecikme aralığı.
ERROR_BURST_PROB = 0.7
DB_TIMEOUT_PROB = 0.8
CACHE_CORRUPTION_PROB = 0.6
SLOW_RESPONSE_RANGE_SEC = (1.2, 3.0)
DB_TIMEOUT_DELAY_SEC = 0.8

# memory_leak: her istek bu kadar bellek tutar; toplam sınırı aşılmaz (konteyner OOM ile ölmesin).
LEAK_CHUNK_BYTES = 1024 * 1024
LEAK_CAP_MB = int(os.environ.get("LEAK_CAP_MB", "100"))
_LEAK_LOG_EVERY = 10  # kaç parçada bir uyarı yazılsın


class FaultError(Exception):
    """Arıza nedeniyle isteğin başarısız olması; main.py bunu HTTP yanıtına çevirir."""

    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message


class FaultRegistry:
    """Hangi arızaların açık olduğunu tutar. İsteğe bağlı süre dolunca arıza kendiliğinden kapanır."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        # ad -> (bitiş zamanı veya None, açılış zamanı)
        self._active: dict[str, tuple[float | None, float]] = {}

    def activate(self, name: str, duration_s: float | None = None) -> None:
        if name not in KNOWN_FAULTS:
            raise KeyError(name)
        now = self._clock()
        expires = None if duration_s is None else now + duration_s
        self._active[name] = (expires, now)

    def deactivate(self, name: str) -> bool:
        """Arızayı kapatır; açıksa True döner."""
        if self._active.pop(name, None) is None:
            return False
        if name == "memory_leak":
            release_leaked_memory()
        return True

    def clear(self) -> None:
        for name in list(self._active):
            self.deactivate(name)

    def is_active(self, name: str) -> bool:
        entry = self._active.get(name)
        if entry is None:
            return False
        expires, _ = entry
        if expires is not None and self._clock() >= expires:
            self.deactivate(name)
            return False
        return True

    def active(self) -> dict[str, dict[str, float | None]]:
        """Açık arızalar: ad -> {'seconds_active': ..., 'seconds_left': ... (süresizse None)}."""
        now = self._clock()
        result: dict[str, dict[str, float | None]] = {}
        for name in list(self._active):
            if not self.is_active(name):
                continue
            expires, since = self._active[name]
            result[name] = {
                "seconds_active": round(now - since, 1),
                "seconds_left": None if expires is None else round(expires - now, 1),
            }
        return result


registry = FaultRegistry()

# --------------------------------------------------------------------------- #
# memory_leak
# --------------------------------------------------------------------------- #

_leaked: list[bytearray] = []


def _rss_mb() -> int:
    """Sürecin gerçek bellek kullanımı (MB). /proc yoksa (Windows, macOS) yalnızca sızıntıyı sayar."""
    try:
        with open("/proc/self/statm", encoding="ascii") as handle:
            pages = int(handle.read().split()[1])
        return pages * os.sysconf("SC_PAGE_SIZE") // (1024 * 1024)
    except (OSError, ValueError, AttributeError):
        return 40 + len(_leaked) * LEAK_CHUNK_BYTES // (1024 * 1024)


def release_leaked_memory() -> None:
    _leaked.clear()
    # glibc boşalan belleği işletim sistemine hemen geri vermeyebilir; Linux'ta açıkça istenir.
    # Başka sistemlerde (Windows, macOS, musl) bu çağrı yoktur ve sessizce atlanır.
    try:
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except (OSError, AttributeError):
        pass


def _leak_memory() -> None:
    """Her çağrıda bellek tutar. Sınıra gelince yeni bellek ayırmaz ve ara sıra istek başarısız olur."""
    held_mb = len(_leaked) * LEAK_CHUNK_BYTES // (1024 * 1024)
    if held_mb >= LEAK_CAP_MB:
        logger.error(
            "memory pressure critical: heap_mb=%d, allocation of %d bytes failed",
            _rss_mb(),
            LEAK_CHUNK_BYTES,
        )
        if random.random() < 0.3:
            raise FaultError(500, "out of memory")
        return
    # Sıfırlarla dolu bytearray işletim sistemince tembel ayrılır; gerçek bellek tutması için doldurulur.
    _leaked.append(bytearray(b"\xa5" * LEAK_CHUNK_BYTES))
    if len(_leaked) % _LEAK_LOG_EVERY == 0:
        logger.warning("memory usage growing: heap_mb=%d, gc pressure high", _rss_mb())


# --------------------------------------------------------------------------- #
# error_burst
# --------------------------------------------------------------------------- #


# Yığın izi (stack trace) logda göründüğü için hatayı üreten kod burada DEĞİL, main.py'de durur:
# izde "faults.py" geçseydi izleme sistemi arızanın yapay olduğunu logdan anlardı. main.py bu
# işleyiciyi set_error_burst_handler ile kaydeder; işleyici yığın izli ERROR yazıp FaultError fırlatır.
_error_burst_handler: Callable[[], None] | None = None


def set_error_burst_handler(handler: Callable[[], None]) -> None:
    global _error_burst_handler
    _error_burst_handler = handler


def _error_burst() -> None:
    if _error_burst_handler is not None:
        _error_burst_handler()
    raise FaultError(500, "internal server error")


# --------------------------------------------------------------------------- #
# db_timeout
# --------------------------------------------------------------------------- #


async def _db_timeout() -> None:
    for attempt in (1, 2, 3):
        logger.warning("database connection attempt %d/3 failed: timeout", attempt)
    await asyncio.sleep(DB_TIMEOUT_DELAY_SEC)
    logger.error(
        "database connection timeout after 5000ms: connection pool exhausted (active=20 idle=0 waiting=%d)",
        random.randint(15, 80),
    )
    raise FaultError(503, "database unavailable")


# --------------------------------------------------------------------------- #
# cache_corruption (main.py önbellek okurken çağırır)
# --------------------------------------------------------------------------- #


def check_cache_entry(key: str) -> None:
    """Önbellekten okunan değeri doğrular; cache_corruption açıkken bazı girdiler bozuk çıkar."""
    if registry.is_active("cache_corruption") and random.random() < CACHE_CORRUPTION_PROB:
        logger.warning(
            "cache entry corrupted: key=%s checksum mismatch (expected=%08x got=%08x)",
            key,
            random.getrandbits(32),
            random.getrandbits(32),
        )
        logger.error("failed to deserialize cached value for key=%s", key)
        raise FaultError(500, "cache read failed")


# --------------------------------------------------------------------------- #
# Girişler
# --------------------------------------------------------------------------- #


async def inject() -> None:
    """Her iş uç noktasının başında çalışır (FastAPI Depends). Açık arızaları uygular."""
    if registry.is_active("memory_leak"):
        _leak_memory()
    if registry.is_active("slow_response"):
        await asyncio.sleep(random.uniform(*SLOW_RESPONSE_RANGE_SEC))
    if registry.is_active("db_timeout") and random.random() < DB_TIMEOUT_PROB:
        await _db_timeout()
    if registry.is_active("error_burst") and random.random() < ERROR_BURST_PROB:
        _error_burst()
