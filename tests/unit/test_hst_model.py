# aiops-motoru/tests/unit/test_hst_model.py
#
# Adım: 3.5  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Anomali modeli testleri.
#
# Nasıl çalışır:
#   - Normal pencerelerde düşük skor, ani ERROR patlamasında yüksek skor; ısınma döneminde alarm yok.
#
# İlişkili dosyalar:
#   - services/detector/app/detection/hst_model.py
