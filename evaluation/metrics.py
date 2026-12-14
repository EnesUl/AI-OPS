# aiops-motoru/evaluation/metrics.py
#
# Adım: 6.3  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Başarı ölçütlerinin hesaplanması.
#
# Nasıl çalışır:
#   - Tespit precision/recall, MTTD (arıza başlangıcı → olay), RCA doğruluğu (kök neden ve öncelik eşleşmesi), yanlış alarm sayısı, LLM çağrı sayısı.
#
# İlişkili dosyalar:
#   - evaluation/run_eval.py
#   - services/dashboard/pages/3_Metrikler.py
