# aiops-motoru/services/detector/Dockerfile
#
# Adım: 2.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Ayrıştırma ve anomali tespiti servisinin konteyner tanımı.
#
# Nasıl çalışır:
#   - python:3.12-slim tabanı kullanılır.
#   - Önce shared/ paketi, sonra requirements.txt kurulur, en son app/ kopyalanır (katman önbelleği için).
#   - Root olmayan kullanıcıyla çalışır.
#
# İlişkili dosyalar:
#   - requirements.txt
#   - shared/aiops_common/
#   - docker-compose.yml
