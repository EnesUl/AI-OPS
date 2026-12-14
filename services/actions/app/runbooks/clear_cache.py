# aiops-motoru/services/actions/app/runbooks/clear_cache.py
#
# Adım: 6.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   shop-api'nin önbelleğini temizleyen runbook.
#
# Nasıl çalışır:
#   - shop-api'nin /admin/cache/clear uç noktasını çağırır.
#
# İlişkili dosyalar:
#   - app/runbooks/registry.py
#   - demo/shop-api/app/main.py
