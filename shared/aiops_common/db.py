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
#   [ ] def get_pool()
#   [ ] def insert_incident(...)
#   [ ] def update_incident_status(...)
