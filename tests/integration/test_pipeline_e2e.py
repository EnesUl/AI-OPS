# aiops-motoru/tests/integration/test_pipeline_e2e.py
#
# Adım: 5.5  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Uçtan uca akış testi.
#
# Nasıl çalışır:
#   - Compose ortamında error_burst arızası açılır; belirli süre içinde olay, RCA sonucu ve bildirim kaydı oluştuğu doğrulanır.
#   - LLM çağrısı sahte (mock) yanıtla değiştirilir ki test ücretsiz ve tekrarlanabilir olsun.
#
# İlişkili dosyalar:
#   - docker-compose.yml
#   - demo/shop-api/app/faults.py
#   - tüm servisler
