# aiops-motoru/scripts/bootstrap.py
#
# Adım: 1.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Geliştirme makinesinin hazır olup olmadığını kontrol eder; Linux, Windows ve macOS'ta aynı şekilde çalışır.
#
# Nasıl çalışır:
#   - Bash yerine Python ile yazılır ki her işletim sisteminde çalışsın (python scripts/bootstrap.py).
#   - Kontroller: Python 3.12, docker ve docker compose komutları, Docker'ın çalışıyor olması, boş disk (en az 20 GB) ve RAM (dil modeli API ile 8 GB, yerel modelle 16 GB).
#   - İşletim sistemi yalnızca bilgi olarak yazdırılır; hiçbir kontrol belirli bir dağıtıma bağlı değildir.
#   - .env yoksa .env.example'dan kopyalanır.
#
# İlişkili dosyalar:
#   - .env.example
#   - Makefile
