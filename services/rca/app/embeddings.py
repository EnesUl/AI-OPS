# aiops-motoru/services/rca/app/embeddings.py
#
# Adım: 4.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Olay özetlerini vektöre çevirir.
#
# Nasıl çalışır:
#   - LiteLLM'in embedding çağrısı veya yerel bir sentence-transformers modeli kullanılabilir; boyut 001_init.sql'deki vector boyutuyla aynı olmalı.
#
# İlişkili dosyalar:
#   - app/similar_incidents.py
#   - db/migrations/001_init.sql (vector(N))
#
# Yapılacaklar:
#   [ ] def embed(text: str) -> list[float]
