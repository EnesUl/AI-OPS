# aiops-motoru/shared/aiops_common/masking.py
#
# Adım: 4.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Loglar LLM'e gitmeden önce kişisel veri ve gizli bilgileri maskeler.
#
# Nasıl çalışır:
#   - Düzenli ifadelerle e-posta, telefon, TC kimlik no, IBAN, kart numarası, IP adresi, JWT, API anahtarı, parola alanları yakalanır.
#   - Her eşleşme tür etiketiyle değiştirilir (ör. <EMAIL_1>); aynı değer aynı etiketi alır ki LLM ilişkiyi yine görebilsin.
#   - Maskeleme raporu (kaç tane, hangi tür) döndürülür ve olay kaydına yazılır.
#
# İlişkili dosyalar:
#   - services/rca/app/context_builder.py (LLM'e gitmeden önce bunu çağırmak zorunlu)
#   - tests/unit/test_masking.py
#
# Yapılacaklar:
#   [ ] def mask(text: str) -> tuple[str, MaskReport]
#   [ ] Kural listesini sırala: önce gizli anahtarlar, sonra kişisel veriler.
