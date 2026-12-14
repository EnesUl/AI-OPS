# aiops-motoru/services/ingestor/app/main.py
#
# Adım: 1.5  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Ingestor'un giriş noktası: log toplayıcıları başlatır ve HTTP uç noktası sunar.
#
# Nasıl çalışır:
#   - FastAPI uygulaması: POST /ingest (dışarıdan log gönderimi), GET /health.
#   - Açılışta docker_logs toplayıcısını arka plan görevi olarak başlatır.
#   - Gelen her satırı normalizer'dan geçirip logs.raw akışına yayınlar.
#
# İlişkili dosyalar:
#   - app/collectors/docker_logs.py
#   - app/collectors/http_push.py
#   - app/normalizer.py
#   - shared/aiops_common/streams.py
#
# Yapılacaklar:
#   [ ] @app.on_event('startup') yerine lifespan kullan.
#   [ ] Saniyede kaç satır geldiğini sayan basit sayaç ekle.
