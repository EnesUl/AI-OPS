# aiops-motoru/Makefile
#
# Adım: 1.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Sık kullanılan komutların kısayolları.
#
# Nasıl çalışır:
#   - make up / down / logs / test / demo / chaos / eval / stats hedefleri docker compose ve Python script'lerini çağırır.
#   - Linux ve macOS'ta make hazır gelir; Windows'ta WSL veya Git Bash ile çalışır. make olmayan ortamlar için her hedefin karşılığı olan komut README'de yazılıdır.
#
# İlişkili dosyalar:
#   - docker-compose.yml
#   - docker-compose.demo.yml
#   - scripts/measure_resources.py
#   - demo/chaos/inject.py
#   - evaluation/run_eval.py
#
# Yapılacaklar:
#   [ ] up: docker compose up -d --build
#   [ ] test: pytest tests/unit
#   [ ] stats: scripts/measure_resources.py
