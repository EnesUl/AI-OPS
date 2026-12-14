# aiops-motoru/demo/load-generator/generator.py
#
# Adım: 1.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   shop-api'ye sürekli ve gerçekçi trafik gönderir.
#
# Nasıl çalışır:
#   - httpx ile saniyede ayarlanabilir sayıda istek; gün içi dalgalanmayı taklit eden basit bir desen.
#
# İlişkili dosyalar:
#   - demo/shop-api/app/main.py
#   - docker-compose.demo.yml
