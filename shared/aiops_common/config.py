# aiops-motoru/shared/aiops_common/config.py
#
# Adım: 1.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Ortam değişkenlerini tek yerden, tip kontrollü okur.
#
# Nasıl çalışır:
#   - pydantic-settings ile Settings sınıfı tanımlanır; eksik veya hatalı değişkende servis açılışta hata verir.
#   - get_settings() önbellekli (lru_cache) döndürülür.
#   - Dosya yolları pathlib ile kurulur, elle eğik çizgi veya ters eğik çizgiyle birleştirilmez; böylece kod her işletim sisteminde aynı çalışır.
#
# İlişkili dosyalar:
#   - .env.example (değişken listesi)
#   - streams.py, db.py ve tüm servislerin main.py dosyaları
#
# Yapılacaklar:
#   [x] class Settings(BaseSettings)
#   [x] def get_settings() -> Settings

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# Konteynerde değişkenleri docker compose verir (env_file). Konteyner dışında çalışırken
# (yerel testler) repo kökündeki .env okunur; dosya yoksa sessizce atlanır.
_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    """Tüm servislerin okuduğu ayarlar. Değişken adları .env.example ile aynıdır (büyük/küçük harf fark etmez)."""

    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        # .env içinde Settings'e ait olmayan değişkenler de var (ör. POSTGRES_USER); bunlar hata sayılmaz.
        extra="ignore",
    )

    # --- Altyapı (zorunlu: varsayılanı yok, eksikse servis açılmaz) ---
    redis_url: str
    database_url: str

    # --- Dil modeli ---
    llm_model: str = "gpt-4o-mini"
    llm_api_key: SecretStr = SecretStr("")
    llm_max_calls_per_min: int = Field(default=10, gt=0)

    # --- Slack / Discord ---
    slack_bot_token: SecretStr = SecretStr("")
    slack_signing_secret: SecretStr = SecretStr("")
    slack_channel: str = "#aiops-test"
    discord_webhook_url: SecretStr = SecretStr("")

    # --- GitHub Issues ---
    github_token: SecretStr = SecretStr("")
    github_repo: str = ""

    # --- Akış ve tespit ---
    stream_maxlen: int = Field(default=20000, gt=0)
    hst_threshold: float = Field(default=0.8, gt=0, lt=1)
    auto_action_min_confidence: float = Field(default=0.85, ge=0, le=1)


@lru_cache
def get_settings() -> Settings:
    """Ayarları bir kez okur ve önbellekte tutar. Testlerde get_settings.cache_clear() ile sıfırlanır."""
    return Settings()
