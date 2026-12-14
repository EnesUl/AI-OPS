# aiops-motoru/services/actions/app/runbooks/registry.py
#
# Adım: 6.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   runbooks.yaml'ı yükler ve yalnızca izinli eylemleri çalıştırır.
#
# Nasıl çalışır:
#   - Runbook adı listede yoksa veya hedef servis izinli değilse hata fırlatır.
#   - Her çalıştırma öncesi onay durumunun 'approved' olduğunu kontrol eder.
#
# İlişkili dosyalar:
#   - services/actions/runbooks.yaml
#   - app/approvals.py
#   - app/runbooks/restart_container.py
#   - app/runbooks/clear_cache.py
#   - tests/unit/test_runbook_registry.py
#
# Yapılacaklar:
#   [ ] def run(name, target, params, approval_id)
