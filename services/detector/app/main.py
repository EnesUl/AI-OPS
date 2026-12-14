# aiops-motoru/services/detector/app/main.py
#
# Adım: 2.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Detector'ın tüketici döngüsü.
#
# Nasıl çalışır:
#   - logs.raw akışından okur → drain_manager ile şablona çevirir → logs.parsed'a yazar.
#   - Zaman penceresi kapandıkça features.py özellik çıkarır, hst_model.py ve rules.py skorlar.
#   - Anormal pencereler anomalies akışına, correlator'ın ürettiği olaylar incidents akışına gider.
#
# İlişkili dosyalar:
#   - app/parsing/drain_manager.py
#   - app/detection/features.py
#   - app/detection/hst_model.py
#   - app/detection/rules.py
#   - app/correlator.py
#   - shared/aiops_common/streams.py
