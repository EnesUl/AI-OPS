# aiops-motoru/shared/aiops_common/schemas.py
#
# Adım: 1.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Servisler arası tüm mesajların Pydantic şemaları. Sistemin sözleşmesi bu dosyadır.
#
# Nasıl çalışır:
#   - LogEvent: ham log satırı (servis, zaman, seviye, mesaj, kaynak).
#   - ParsedLog: LogEvent + Drain3 şablon kimliği ve parametreleri.
#   - Anomaly: servis, skor, pencere, tetikleyen özellikler.
#   - Incident: ilişkili anomaliler, parmak izi (fingerprint), durum.
#   - RCAResult: kök neden, öncelik (P1–P4), güven skoru, önerilen runbook, kanıtlar. LLM çıktısı bu şemaya zorlanır.
#   - ActionRequest / ApprovalDecision: onay akışı mesajları.
#
# İlişkili dosyalar:
#   - streams.py (serileştirme)
#   - services/ingestor/app/normalizer.py (LogEvent üretir)
#   - services/detector/app/correlator.py (Incident üretir)
#   - services/rca/app/llm_client.py (RCAResult doğrular)
#   - services/actions/app/approvals.py
#   - tests/unit/test_schemas.py
#
# Yapılacaklar:
#   [x] Priority enum: P1, P2, P3, P4
#   [x] Her modele schema_version alanı ekle.
#   [ ] Anomaly, Incident (Adım 3), RCAResult (Adım 4.3), ActionRequest / ApprovalDecision (Adım 5)
#
# Bu adımda yalnızca LogEvent ve ParsedLog var (plan: "önce LogEvent ve ParsedLog yeter").

from __future__ import annotations

from datetime import UTC
from enum import StrEnum

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator

# Şema biçimi değiştiğinde artırılır; tüketici eski sürümdeki mesajı fark edebilsin.
SCHEMA_VERSION = 1


class Priority(StrEnum):
    """Olay önceliği: P1 en acil, P4 en düşük."""

    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"


class LogLevel(StrEnum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


# Uygulamaların sık kullandığı eş anlamlı seviye adları.
_LEVEL_ALIASES = {"WARN": "WARNING", "FATAL": "CRITICAL"}


class AIOpsModel(BaseModel):
    """Tüm mesajların tabanı: fazladan alan reddedilir, her mesaj şema sürümü taşır."""

    model_config = ConfigDict(extra="forbid")

    schema_version: int = Field(default=SCHEMA_VERSION, ge=1)


class LogEvent(AIOpsModel):
    """Bir konteynerden gelen ham log satırı (logs.raw akışı)."""

    service: str = Field(min_length=1)
    # Saat dilimi zorunludur; hep UTC'ye çevrilir ki farklı kaynaklar karşılaştırılabilsin.
    timestamp: AwareDatetime
    level: LogLevel
    message: str
    # Satırın geldiği kanal, ör. "docker_logs" veya "http_push".
    source: str = Field(min_length=1)

    @field_validator("level", mode="before")
    @classmethod
    def _normalize_level(cls, value: object) -> object:
        if isinstance(value, str):
            upper = value.strip().upper()
            return _LEVEL_ALIASES.get(upper, upper)
        return value

    @field_validator("timestamp")
    @classmethod
    def _to_utc(cls, value: AwareDatetime) -> AwareDatetime:
        return value.astimezone(UTC)


class ParsedLog(LogEvent):
    """LogEvent + Drain3'ün çıkardığı şablon (logs.parsed akışı)."""

    template_id: int = Field(ge=0)
    # Değişken kısımları <*> ile gösterilen şablon metni.
    template: str
    # Şablondaki <*> yerlerine denk gelen değerler, sırayla.
    parameters: list[str] = Field(default_factory=list)
