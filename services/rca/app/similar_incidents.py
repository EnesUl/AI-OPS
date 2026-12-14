# aiops-motoru/services/rca/app/similar_incidents.py
#
# Adım: 4.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   pgvector ile geçmişte benzer olayları bulur.
#
# Nasıl çalışır:
#   - Olay özetinin vektörüyle incident_embeddings tablosunda kosinüs uzaklığına göre en yakın 3 kayıt çekilir.
#   - Geçmiş olayın kök nedeni ve uygulanan çözüm LLM bağlamına eklenir.
#
# İlişkili dosyalar:
#   - app/embeddings.py
#   - shared/aiops_common/db.py
#   - db/seed/sample_incidents.sql
#
# Yapılacaklar:
#   [ ] def find_similar(summary: str, k: int = 3) -> list[PastIncident]
