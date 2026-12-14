# aiops-motoru/demo/chaos/inject.py
#
# Adım: 2.5  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Senaryoları sırayla çalıştıran arıza enjektörü.
#
# Nasıl çalışır:
#   - scenarios.yaml'ı okur, zamanında shop-api'nin /faults uç noktasını çağırır, gerçek başlangıç/bitiş zamanlarını kaydeder.
#
# İlişkili dosyalar:
#   - demo/chaos/scenarios.yaml
#   - demo/shop-api/app/faults.py
#   - evaluation/run_eval.py
