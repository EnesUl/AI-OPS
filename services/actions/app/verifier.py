# aiops-motoru/services/actions/app/verifier.py
#
# Adım: 6.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Runbook sonrası sistemin düzelip düzelmediğini kontrol eder.
#
# Nasıl çalışır:
#   - Eylemden 2 dk sonra ilgili servisin anomali skoru ve health uç noktası kontrol edilir.
#   - Düzelmediyse olay yeniden açılır ve insana bildirilir.
#
# İlişkili dosyalar:
#   - app/approvals.py
#   - shared/aiops_common/db.py
#   - app/notifiers/slack.py
