# aiops-motoru/services/actions/app/runbooks/restart_container.py
#
# Adım: 6.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Hedef konteyneri yeniden başlatan runbook.
#
# Nasıl çalışır:
#   - docker-socket-proxy üzerinden yalnızca restart çağrısı yapar; konteyner etiketini kontrol eder.
#
# İlişkili dosyalar:
#   - app/runbooks/registry.py
#   - docker-compose.yml (socket proxy izinleri)
