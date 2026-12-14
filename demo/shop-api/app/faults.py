# aiops-motoru/demo/shop-api/app/faults.py
#
# Adım: 1.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Açılıp kapatılabilen yapay arızalar.
#
# Nasıl çalışır:
#   - Arızalar: db_timeout, memory_leak, slow_response, error_burst, cache_corruption.
#   - POST /faults/{ad} ile açılır, DELETE ile kapanır; her arıza ayırt edici log kalıbı üretir.
#
# İlişkili dosyalar:
#   - app/main.py
#   - demo/chaos/inject.py
#   - demo/chaos/scenarios.yaml
