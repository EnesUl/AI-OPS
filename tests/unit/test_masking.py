# aiops-motoru/tests/unit/test_masking.py
#
# Adım: 4.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Maskeleme testleri. Güvenlik açısından en önemli test dosyası.
#
# Nasıl çalışır:
#   - Her veri türü için en az 3 örnek; maskelenmiş çıktıda orijinal değer hiç geçmemeli; aynı değer aynı etiketi almalı.
#
# İlişkili dosyalar:
#   - shared/aiops_common/masking.py
