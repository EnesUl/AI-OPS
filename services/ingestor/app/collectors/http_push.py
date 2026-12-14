# aiops-motoru/services/ingestor/app/collectors/http_push.py
#
# Adım: 1.5  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Uygulamaların logu HTTP ile itebilmesi için istek modeli ve doğrulama.
#
# Nasıl çalışır:
#   - POST /ingest gövdesindeki tekli veya toplu logları LogEvent'e çevirir.
#   - Basit API anahtarı kontrolü yapar.
#
# İlişkili dosyalar:
#   - app/main.py
#   - shared/aiops_common/schemas.py
