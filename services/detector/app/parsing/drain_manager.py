# aiops-motoru/services/detector/app/parsing/drain_manager.py
#
# Adım: 2.1–2.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Servis başına ayrı bir Drain3 örneği yönetir.
#
# Nasıl çalışır:
#   - Her servis için ayrı TemplateMiner tutulur; şablonlar servisler arasında karışmaz.
#   - Durum, Drain3'ün RedisPersistence'ı ile Redis'e yazılır; servis yeniden başlasa da şablonlar kaybolmaz.
#   - Yeni bir şablon ilk kez görüldüğünde 'yeni şablon' işareti döner; bu, anomali için güçlü bir sinyaldir.
#
# İlişkili dosyalar:
#   - app/parsing/drain3.ini
#   - app/main.py
#   - app/detection/features.py (yeni şablon sinyali)
#   - tests/unit/test_drain_manager.py
#
# Yapılacaklar:
#   [ ] class DrainManager
#   [ ] def parse(event: LogEvent) -> ParsedLog
