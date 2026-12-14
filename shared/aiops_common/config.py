# aiops-motoru/shared/aiops_common/config.py
#
# Adım: 1.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Ortam değişkenlerini tek yerden, tip kontrollü okur.
#
# Nasıl çalışır:
#   - pydantic-settings ile Settings sınıfı tanımlanır; eksik veya hatalı değişkende servis açılışta hata verir.
#   - get_settings() önbellekli (lru_cache) döndürülür.
#   - Dosya yolları pathlib ile kurulur, elle eğik çizgi veya ters eğik çizgiyle birleştirilmez; böylece kod her işletim sisteminde aynı çalışır.
#
# İlişkili dosyalar:
#   - .env.example (değişken listesi)
#   - streams.py, db.py ve tüm servislerin main.py dosyaları
#
# Yapılacaklar:
#   [ ] class Settings(BaseSettings)
#   [ ] def get_settings() -> Settings
