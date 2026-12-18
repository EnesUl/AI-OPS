# aiops-motoru/shared/aiops_common/streams.py
#
# Adım: 1.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Redis Streams için ince bir yayınla/tüket katmanı.
#
# Nasıl çalışır:
#   - publish(stream, model): Pydantic modeli JSON'a çevirip XADD ile MAXLEN ~ sınırıyla ekler (bellek sınırsız büyümesin).
#   - consume(stream, group, consumer): XREADGROUP ile okur, başarılı işlenince XACK yapar; hata olursa mesaj bekleyen listede kalır.
#   - Akış adları sabit olarak burada durur: logs.raw, logs.parsed, anomalies, incidents, rca.results, actions.requests.
#   - Arayüz bilinçli olarak sade tutulur; ileride Kafka/Redpanda'ya geçişte yalnızca bu dosya değişir.
#
# İlişkili dosyalar:
#   - config.py (REDIS_URL, STREAM_MAXLEN)
#   - schemas.py
#   - docs/decisions/ADR-0001-redis-streams.md
#   - tüm servislerin main.py dosyaları
#
# Yapılacaklar:
#   [x] class StreamBus
#   [x] def publish(...)
#   [x] def consume(...) -> Iterator
#   [x] Tüketici grubu yoksa XGROUP CREATE MKSTREAM ile oluştur.
#
# Kullanım:
#   bus = StreamBus()
#   bus.publish(LOGS_RAW, log_event)
#   for msg in bus.consume(LOGS_RAW, group="detector", consumer="detector-1"):
#       event = msg.parse(LogEvent)
#       ...   # döngü gövdesi hatasız biterse mesaj onaylanır (XACK)
#
# Onay kuralı: bir mesaj, tüketici döngüsü SONRAKİ mesajı istediğinde onaylanır. Gövde hata
# fırlatırsa veya döngüden break ile çıkılırsa o mesaj onaylanmaz, bekleyen listede kalır ve
# consume() bir sonraki çağrıda ilk olarak onu yeniden verir. (Sürekli hata veren bir mesaj
# her seferinde yeniden gelir; böyle bir "zehirli" mesajı elle XACK ile atmak gerekir.)

from __future__ import annotations

import json
import logging
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from typing import Any

import redis
from pydantic import BaseModel

from aiops_common.config import get_settings

logger = logging.getLogger(__name__)

# Akış adları: sistemin kuyruk sözleşmesi.
LOGS_RAW = "logs.raw"
LOGS_PARSED = "logs.parsed"
ANOMALIES = "anomalies"
INCIDENTS = "incidents"
RCA_RESULTS = "rca.results"
ACTIONS_REQUESTS = "actions.requests"

ALL_STREAMS = (LOGS_RAW, LOGS_PARSED, ANOMALIES, INCIDENTS, RCA_RESULTS, ACTIONS_REQUESTS)

# Her akış girdisi tek alan taşır: JSON metni.
PAYLOAD_FIELD = "data"


def _text(value: object) -> str:
    return value.decode() if isinstance(value, bytes) else str(value)


@dataclass(frozen=True)
class StreamMessage:
    """Akıştan okunan bir girdi: Redis girdi kimliği ve çözülmüş JSON gövdesi."""

    id: str
    stream: str
    data: dict[str, Any]

    def parse[M: BaseModel](self, model: type[M]) -> M:
        """Gövdeyi verilen Pydantic şemasına göre doğrular ve döndürür."""
        return model.model_validate(self.data)


class StreamBus:
    """Redis Streams üzerinde publish/consume. Mesaj taşıma ayrıntıları yalnızca burada bilinir."""

    def __init__(self, client: redis.Redis | None = None, *, maxlen: int | None = None) -> None:
        if client is None:
            client = redis.Redis.from_url(get_settings().redis_url, decode_responses=True)
        if maxlen is None:
            maxlen = get_settings().stream_maxlen
        self._client = client
        self._maxlen = maxlen

    def publish(self, stream: str, model: BaseModel) -> str:
        """Modeli akışa ekler ve Redis girdi kimliğini döndürür.

        MAXLEN ~ ile akış yaklaşık maxlen girdide tutulur; eski girdiler kendiliğinden silinir.
        """
        entry_id = self._client.xadd(
            stream,
            {PAYLOAD_FIELD: model.model_dump_json()},
            maxlen=self._maxlen,
            approximate=True,
        )
        return _text(entry_id)

    def consume(
        self,
        stream: str,
        group: str,
        consumer: str,
        *,
        count: int = 10,
        block_ms: int = 5000,
        stop_when_empty: bool = False,
        start_id: str = "0",
    ) -> Iterator[StreamMessage]:
        """Tüketici grubu üzerinden mesajları sırayla verir (onay kuralı için dosya başına bakın).

        - Grup yoksa XGROUP CREATE MKSTREAM ile oluşturulur; start_id="0" akıştaki
          mevcut girdilerden de başlar, "$" yalnızca yeni gelenlerden.
        - Önce bu tüketiciye daha önce verilmiş ama onaylanmamış mesajlar, sonra yenileri gelir.
        - Yeni mesaj yokken block_ms kadar bekler. stop_when_empty=True ise bekleme sonunda
          döngü biter (betikler ve testler için); False ise sonsuza dek çalışır.
        """
        self._ensure_group(stream, group, start_id)

        read_id = "0"  # "0": bu tüketicinin bekleyenleri, ">": hiç teslim edilmemiş yeni mesajlar
        while True:
            if read_id == "0":
                response = self._client.xreadgroup(group, consumer, {stream: "0"}, count=count)
            else:
                response = self._client.xreadgroup(
                    group, consumer, {stream: ">"}, count=count, block=block_ms
                )

            entries = [entry for _name, chunk in (response or []) for entry in chunk]
            if not entries:
                if read_id == "0":
                    read_id = ">"  # bekleyen kalmadı, yenilere geç
                    continue
                if stop_when_empty:
                    return
                continue

            for entry_id, fields in entries:
                entry_id = _text(entry_id)
                data = self._decode(fields)
                if data is None:
                    # Okunamayan girdi hiçbir zaman işlenemez; takılmasın diye onaylanıp atlanır.
                    logger.warning("Bozuk akış girdisi atlandı: %s/%s", stream, entry_id)
                    self._client.xack(stream, group, entry_id)
                    continue
                yield StreamMessage(id=entry_id, stream=stream, data=data)
                # Buraya yalnızca tüketici bu mesajı hatasız bitirip sonrakini isterse gelinir.
                self._client.xack(stream, group, entry_id)

    def length(self, stream: str) -> int:
        """Akıştaki girdi sayısı (XLEN)."""
        return int(self._client.xlen(stream))

    def close(self) -> None:
        self._client.close()

    def _ensure_group(self, stream: str, group: str, start_id: str) -> None:
        try:
            self._client.xgroup_create(stream, group, id=start_id, mkstream=True)
        except redis.exceptions.ResponseError as exc:
            if "BUSYGROUP" not in str(exc):  # grup zaten varsa sorun yok
                raise

    @staticmethod
    def _decode(fields: Mapping[Any, Any] | None) -> dict[str, Any] | None:
        """Girdinin JSON gövdesini çözer; çözülemiyorsa None döner."""
        if not fields:  # MAXLEN ile silinmiş girdiler alansız gelir
            return None
        for key, value in fields.items():
            if _text(key) == PAYLOAD_FIELD:
                try:
                    data = json.loads(_text(value))
                except ValueError:
                    return None
                return data if isinstance(data, dict) else None
        return None
