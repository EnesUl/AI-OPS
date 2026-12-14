# aiops-motoru/tests/unit/test_drain_manager.py
#
# Adım: 2.5  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Drain3 şablon çıkarma testleri.
#
# Nasıl çalışır:
#   - Benzer satırlar aynı şablona düşmeli; farklı servisler ayrı şablon kümesi tutmalı; durum yeniden yüklenince korunmalı.
#
# İlişkili dosyalar:
#   - services/detector/app/parsing/drain_manager.py
