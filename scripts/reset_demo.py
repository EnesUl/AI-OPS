# aiops-motoru/scripts/reset_demo.py
#
# Adım: 6.5  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Demo öncesi ortamı temiz başlangıç durumuna getirir.
#
# Nasıl çalışır:
#   - Python ile yazılır, her işletim sisteminde çalışır.
#   - Arızaları kapatır, Redis akışlarını ve olay tablolarını temizler, örnek geçmiş olayları yeniden yükler.
#
# İlişkili dosyalar:
#   - db/seed/sample_incidents.sql
#   - demo/shop-api/app/faults.py
