# aiops-motoru/evaluation/run_eval.py
#
# Adım: 6.3  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Uçtan uca değerlendirmeyi çalıştırır.
#
# Nasıl çalışır:
#   - Temiz ortamda senaryoları enjekte eder, sistemin ürettiği olayları veritabanından toplar ve etiketlerle eşleştirir.
#   - Sonuçları evaluation/results/ altına JSON ve Markdown rapor olarak yazar.
#
# İlişkili dosyalar:
#   - demo/chaos/inject.py
#   - evaluation/metrics.py
#   - evaluation/report_template.md
#   - shared/aiops_common/db.py
