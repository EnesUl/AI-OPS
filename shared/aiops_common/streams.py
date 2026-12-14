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
#   [ ] class StreamBus
#   [ ] def publish(...)
#   [ ] def consume(...) -> Iterator
#   [ ] Tüketici grubu yoksa XGROUP CREATE MKSTREAM ile oluştur.
