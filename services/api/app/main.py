# aiops-motoru/services/api/app/main.py
#
# Adım: 3.3  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Pano için REST ve WebSocket uç noktaları.
#
# Nasıl çalışır:
#   - GET /incidents, GET /incidents/{id}, GET /metrics/summary.
#   - WS /ws/events: anomalies, incidents ve rca.results akışlarını canlı olarak tarayıcıya iletir.
#
# İlişkili dosyalar:
#   - shared/aiops_common/db.py
#   - shared/aiops_common/streams.py
#   - services/dashboard/app.py
