# aiops-motoru/shared/aiops_common/logging.py
#
# Adım: 1.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Servislerin kendi loglarını yapılandırılmış (JSON) yazması.
#
# Nasıl çalışır:
#   - Her log satırına servis adı ve olay kimliği (varsa) eklenir.
#   - Sistemin kendi logları da izlenebilir olsun diye standart formatta tutulur.
#
# İlişkili dosyalar:
#   - tüm servislerin main.py dosyaları
#
# Yapılacaklar:
#   [ ] def setup_logging(service_name: str)
