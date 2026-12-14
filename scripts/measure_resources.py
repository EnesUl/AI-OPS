# aiops-motoru/scripts/measure_resources.py
#
# Adım: 1.5  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Konteynerlerin gerçek kaynak kullanımını ölçer.
#
# Nasıl çalışır:
#   - Python ile yazılır, her işletim sisteminde çalışır.
#   - docker stats --no-stream --format json çıktısını belirli aralıklarla CSV'ye yazar; dokümandaki tahminler bu ölçümle güncellenir.
#
# İlişkili dosyalar:
#   - docker-compose.yml (mem_limit değerleri)
#   - evaluation/report_template.md
