# aiops-motoru/shared/aiops_common/db.py
#
# Adım: 1.3  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   PostgreSQL bağlantısı ve basit veri erişim yardımcıları.
#
# Nasıl çalışır:
#   - psycopg 3 bağlantı havuzu kurar; pgvector tipi register_vector ile tanıtılır.
#   - incidents, anomalies, rca_results, actions, approvals tablolarına yazma/okuma fonksiyonları içerir.
#
# İlişkili dosyalar:
#   - db/migrations/001_init.sql (tablo yapıları)
#   - config.py (DATABASE_URL)
#   - services/detector/app/correlator.py
#   - services/rca/app/similar_incidents.py
#   - services/api/app/main.py
#
# Yapılacaklar:
#   [x] def get_pool()
#   [x] def insert_incident(...)
#   [x] def update_incident_status(...)
#
# Satırlar sözlük (dict) olarak döner. Diğer tabloların fonksiyonları (anomalies, rca_results,
# approvals, actions) ilgili servislerin adımlarında, ihtiyaç doğdukça buraya eklenir.

from __future__ import annotations

import logging
from datetime import datetime
from functools import lru_cache
from typing import Any

import psycopg
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from aiops_common.config import get_settings
from aiops_common.schemas import Priority

logger = logging.getLogger(__name__)

# 001_init.sql içindeki incidents.status CHECK kısıtıyla aynı olmalı.
INCIDENT_STATUSES = ("open", "analyzing", "analyzed", "mitigating", "resolved")

# Havuz açılırken en fazla bu kadar saniye beklenir; veritabanı yoksa servis hemen hata verir.
_POOL_OPEN_TIMEOUT_SEC = 15


def _configure(conn: psycopg.Connection) -> None:
    """Havuzdaki her yeni bağlantıya pgvector tipini tanıtır."""
    try:
        register_vector(conn)
    except psycopg.ProgrammingError:
        # vector uzantısı henüz kurulmamış (şema çalışmadan önce). Vektörsüz işler yine yapılabilir.
        conn.rollback()
        logger.warning("pgvector tipi bulunamadı; 001_init.sql çalıştırıldı mı?")
    else:
        # Havuz, configure sonrası bağlantının işlem dışı (idle) olmasını bekler.
        conn.commit()


@lru_cache
def get_pool() -> ConnectionPool:
    """Süreç boyunca tek bir bağlantı havuzu döndürür (ilk çağrıda açılır).

    Veritabanına ulaşılamazsa psycopg_pool.PoolTimeout fırlatır ve havuz önbelleğe alınmaz,
    böylece servis açılışta net bir hatayla durur.
    """
    pool = ConnectionPool(
        conninfo=get_settings().database_url,
        min_size=1,
        max_size=5,
        kwargs={"row_factory": dict_row},
        configure=_configure,
        open=False,
    )
    try:
        pool.open(wait=True, timeout=_POOL_OPEN_TIMEOUT_SEC)
    except Exception:
        pool.close()
        raise
    return pool


def close_pool() -> None:
    """Havuzu kapatır (servis kapanırken ve testlerde)."""
    if get_pool.cache_info().currsize:
        get_pool().close()
        get_pool.cache_clear()


def insert_incident(
    service: str,
    fingerprint: str,
    started_at: datetime,
    *,
    title: str | None = None,
    priority: Priority | str | None = None,
) -> tuple[dict[str, Any], bool]:
    """Olay ekler; aynı parmak izli çözülmemiş bir olay varsa onu günceller.

    Dönüş: (olay satırı, yeni_oluşturuldu_mu). Çözülmemiş olay zaten varsa yeni satır açılmaz:
    anomali sayısı bir artar ve last_seen_at ilerler. Böylece 5 dakikalık bir arıza onlarca
    değil tek olay olur. Zamanlar saat dilimli (timezone-aware) olmalıdır.
    """
    if started_at.tzinfo is None:
        raise ValueError("started_at saat dilimli olmalı (ör. datetime.now(UTC))")
    priority_value = None if priority is None else Priority(priority).value

    query = """
        INSERT INTO incidents (service, fingerprint, title, priority, started_at, last_seen_at)
        VALUES (%(service)s, %(fingerprint)s, %(title)s, %(priority)s, %(started_at)s, %(started_at)s)
        ON CONFLICT (fingerprint) WHERE status <> 'resolved'
        DO UPDATE SET
            anomaly_count = incidents.anomaly_count + 1,
            last_seen_at  = GREATEST(incidents.last_seen_at, EXCLUDED.last_seen_at),
            updated_at    = now()
        RETURNING *, (xmax = 0) AS created
    """
    params = {
        "service": service,
        "fingerprint": fingerprint,
        "title": title,
        "priority": priority_value,
        "started_at": started_at,
    }
    with get_pool().connection() as conn:
        row = conn.execute(query, params).fetchone()
    assert row is not None  # RETURNING her zaman bir satır verir
    created = row.pop("created")
    return row, created


def update_incident_status(
    incident_id: int,
    status: str,
    *,
    resolved_at: datetime | None = None,
) -> dict[str, Any] | None:
    """Olayın durumunu günceller ve yeni satırı döndürür; olay yoksa None.

    status 'resolved' ise ve resolved_at verilmemişse şu an yazılır. Diğer durumlarda
    resolved_at temizlenir (olay yeniden açılmış olabilir). Geçersiz durum ValueError verir.
    """
    if status not in INCIDENT_STATUSES:
        raise ValueError(
            f"Geçersiz durum {status!r}; geçerli olanlar: {', '.join(INCIDENT_STATUSES)}"
        )
    if resolved_at is not None and resolved_at.tzinfo is None:
        raise ValueError("resolved_at saat dilimli olmalı")

    query = """
        UPDATE incidents
        SET status      = %(status)s::text,
            resolved_at = CASE WHEN %(status)s::text = 'resolved'
                               THEN COALESCE(%(resolved_at)s::timestamptz, now())
                               ELSE NULL END,
            updated_at  = now()
        WHERE id = %(id)s
        RETURNING *
    """
    with get_pool().connection() as conn:
        return conn.execute(
            query, {"id": incident_id, "status": status, "resolved_at": resolved_at}
        ).fetchone()


def get_incident(incident_id: int) -> dict[str, Any] | None:
    """Tek bir olayı döndürür; yoksa None."""
    with get_pool().connection() as conn:
        return conn.execute("SELECT * FROM incidents WHERE id = %s", (incident_id,)).fetchone()
