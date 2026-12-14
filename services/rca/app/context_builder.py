# aiops-motoru/services/rca/app/context_builder.py
#
# Adım: 4.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   LLM'e gidecek olay bağlamını hazırlar.
#
# Nasıl çalışır:
#   - Olay penceresinin 5 dk öncesi ve sonrası loglarından en anlamlı satırlar seçilir (yeni şablonlar, ERROR'lar, ilk hata).
#   - Toplam boyut token bütçesine göre kırpılır.
#   - ZORUNLU: metin masking.mask() fonksiyonundan geçirilir; maskelenmemiş metin LLM'e gönderilmez.
#
# İlişkili dosyalar:
#   - shared/aiops_common/masking.py
#   - app/prompts/rca_user.jinja
#   - app/llm_client.py
#
# Yapılacaklar:
#   [ ] def build_context(incident: Incident) -> RCAContext
