# aiops-motoru/services/ingestor/app/collectors/docker_logs.py
#
# Adım: 1.5  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   aiops.monitor=true etiketli konteynerlerin loglarını canlı okur.
#
# Nasıl çalışır:
#   - Docker SDK ile docker-socket-proxy'ye bağlanır (doğrudan /var/run/docker.sock değil).
#   - Her konteyner için logs(stream=True, follow=True) akışı açılır; konteyner yeniden başlarsa yeniden bağlanır.
#
# İlişkili dosyalar:
#   - app/normalizer.py
#   - docker-compose.yml (socket proxy ayarı)
#   - docker-compose.demo.yml (etiketler)
#
# Yapılacaklar:
#   [ ] async def watch_containers()
#   [ ] Yeni başlayan konteynerleri yakalamak için Docker events dinle.
