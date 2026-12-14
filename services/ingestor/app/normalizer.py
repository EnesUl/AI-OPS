# aiops-motoru/services/ingestor/app/normalizer.py
#
# Adım: 1.5  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Farklı formatlardaki ham satırları tek LogEvent şemasına çevirir.
#
# Nasıl çalışır:
#   - JSON loglarsa alanları eşler; düz metinse zaman damgası ve seviyeyi (ERROR, WARN...) regex ile ayıklar.
#   - Çok satırlı Python/Java stack trace'leri tek olayda birleştirir.
#
# İlişkili dosyalar:
#   - shared/aiops_common/schemas.py (LogEvent)
#   - app/collectors/*.py
#   - tests/unit/test_normalizer.py
#
# Yapılacaklar:
#   [ ] def normalize(raw: str, source: str) -> LogEvent | None
