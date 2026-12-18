# aiops-motoru/shared/aiops_common/__init__.py
#
# Adım: 1.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Tüm servislerin ortak kullandığı paket.
#
# Nasıl çalışır:
#   - Servis Dockerfile'ları bu klasörü kopyalayıp pip install ile kurar.
#   - Burada alt modüller içe aktarılmaz: bir servis yalnızca ihtiyacı olanı yükler
#     (ör. ingestor veritabanı kodunu yüklemez). Kullanım: from aiops_common.schemas import LogEvent
#
# İlişkili dosyalar:
#   - services/*/Dockerfile
#   - pyproject.toml

__version__ = "0.1.0"
