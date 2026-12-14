# aiops-motoru/services/detector/app/detection/rules.py
#
# Adım: 2.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Modelden bağımsız, açık eşik kuralları.
#
# Nasıl çalışır:
#   - Örnek: ERROR oranı > %20, 'OutOfMemory' veya 'connection refused' içeren şablon.
#   - Model yeni ve kararsızken bile kesin durumları yakalar; değerlendirmede modelle karşılaştırılır.
#
# İlişkili dosyalar:
#   - app/detection/features.py
#   - app/correlator.py
#
# Yapılacaklar:
#   [ ] def evaluate(features, parsed_window) -> list[RuleHit]
