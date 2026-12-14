# aiops-motoru/demo/shop-api/app/main.py
#
# Adım: 1.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Sahte bir e-ticaret API'si; sistemin izleyeceği hedef.
#
# Nasıl çalışır:
#   - Uç noktalar: /products, /orders, /health, /admin/cache/clear.
#   - Normalde INFO logları üretir; faults.py etkinse hata, gecikme veya bellek artışı üretir.
#
# İlişkili dosyalar:
#   - app/faults.py
#   - demo/load-generator/generator.py
#   - services/actions/app/runbooks/clear_cache.py
