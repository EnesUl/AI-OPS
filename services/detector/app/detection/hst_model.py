# aiops-motoru/services/detector/app/detection/hst_model.py
#
# Adım: 3.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   River Half-Space Trees ile çevrimiçi (online) anomali skoru.
#
# Nasıl çalışır:
#   - Her servis için ayrı model: MinMaxScaler | HalfSpaceTrees boru hattı.
#   - Her pencerede önce score_one ile skorlanır, sonra learn_one ile öğrenilir.
#   - İlk N pencere ısınma dönemidir, bu sırada alarm üretilmez.
#   - Model durumu belirli aralıklarla pickle ile diske/Redis'e kaydedilir.
#
# İlişkili dosyalar:
#   - app/detection/features.py
#   - app/main.py
#   - .env.example (HST_THRESHOLD)
#   - tests/unit/test_hst_model.py
#
# Yapılacaklar:
#   [ ] class ServiceModel
#   [ ] def score_and_learn(features) -> float
