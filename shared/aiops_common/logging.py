# aiops-motoru/shared/aiops_common/logging.py
#
# Adım: 1.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Servislerin kendi loglarını yapılandırılmış (JSON) yazması.
#
# Nasıl çalışır:
#   - Her log satırına servis adı ve olay kimliği (varsa) eklenir.
#   - Sistemin kendi logları da izlenebilir olsun diye standart formatta tutulur.
#   - Olay kimliği iki yoldan verilebilir: logger.info("...", extra={"incident_id": "..."})
#     veya set_incident_id() ile bağlam olarak (o noktadan sonraki tüm loglara eklenir).
#
# İlişkili dosyalar:
#   - tüm servislerin main.py dosyaları
#
# Yapılacaklar:
#   [x] def setup_logging(service_name: str)

from __future__ import annotations

import json
import logging
import os
import sys
from contextvars import ContextVar, Token
from datetime import UTC, datetime

_incident_id: ContextVar[str | None] = ContextVar("incident_id", default=None)


def set_incident_id(incident_id: str | None) -> Token[str | None]:
    """Bu noktadan sonraki logları bir olaya bağlar. None verilirse bağ kalkar."""
    return _incident_id.set(incident_id)


class JsonFormatter(logging.Formatter):
    """Her kaydı tek satırlık bir JSON nesnesine çevirir."""

    def __init__(self, service_name: str) -> None:
        super().__init__()
        self._service_name = service_name

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "service": self._service_name,
            "logger": record.name,
            "message": record.getMessage(),
        }
        incident_id = getattr(record, "incident_id", None) or _incident_id.get()
        if incident_id:
            payload["incident_id"] = incident_id
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False, default=str)


def setup_logging(service_name: str, level: int | str | None = None) -> None:
    """Kök logger'ı stdout'a JSON yazacak şekilde kurar (docker logs bunu okur).

    level verilmezse LOG_LEVEL ortam değişkeni, o da yoksa INFO kullanılır.
    Birden çok kez çağrılırsa eski işleyiciler değiştirilir, satırlar çoklanmaz.
    """
    resolved = level if level is not None else os.environ.get("LOG_LEVEL", "INFO")
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter(service_name))

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(resolved)
