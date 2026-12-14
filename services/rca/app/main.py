# aiops-motoru/services/rca/app/main.py
#
# Adım: 4.5  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   RCA servisinin tüketici döngüsü.
#
# Nasıl çalışır:
#   - incidents akışından olayı alır → context_builder ile bağlam hazırlar → similar_incidents ile geçmiş benzerleri bulur → llm_client ile RCAResult alır.
#   - Sonucu veritabanına ve rca.results akışına yazar; actions servisi buradan devralır.
#
# İlişkili dosyalar:
#   - app/context_builder.py
#   - app/similar_incidents.py
#   - app/llm_client.py
#   - shared/aiops_common/streams.py
#   - services/actions/app/main.py
