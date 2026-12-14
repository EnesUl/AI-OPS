# aiops-motoru/services/detector/app/detection/features.py
#
# Adım: 2.3  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Logları sabit zaman pencerelerinde sayısal özelliklere çevirir.
#
# Nasıl çalışır:
#   - Varsayılan pencere 30 sn. Özellikler: toplam satır, ERROR oranı, yeni şablon sayısı, en sık 10 şablonun sayıları, satır hızı değişimi.
#   - Çıktı River'ın beklediği dict formatındadır.
#
# İlişkili dosyalar:
#   - app/parsing/drain_manager.py
#   - app/detection/hst_model.py
#   - app/detection/rules.py
#
# Yapılacaklar:
#   [ ] class WindowAggregator
#   [ ] def add(parsed: ParsedLog)
#   [ ] def close_window() -> dict[str, float]
