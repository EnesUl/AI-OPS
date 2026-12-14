# aiops-motoru/services/detector/app/correlator.py
#
# Adım: 3.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Ayrı anomalileri tek bir olaya (incident) toplar ve tekrarları önler.
#
# Nasıl çalışır:
#   - Aynı servisten 2 dakika içinde gelen anomaliler aynı olaya bağlanır.
#   - Parmak izi = servis + en baskın şablonlar; açık bir olayla aynı parmak izi gelirse yeni olay açılmaz, sayaç artar.
#   - Yeni olay PostgreSQL'e yazılır ve incidents akışına yayınlanır.
#
# İlişkili dosyalar:
#   - shared/aiops_common/schemas.py (Incident)
#   - shared/aiops_common/db.py
#   - services/rca/app/main.py (incidents akışını tüketir)
#
# Yapılacaklar:
#   [ ] def handle_anomaly(a: Anomaly) -> Incident | None
