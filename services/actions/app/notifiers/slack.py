# aiops-motoru/services/actions/app/notifiers/slack.py
#
# Adım: 5.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Slack'e olay mesajı ve Onayla/Reddet butonları gönderir.
#
# Nasıl çalışır:
#   - Block Kit ile: başlık (öncelik + servis), kök neden özeti, güven skoru, önerilen runbook, butonlar.
#   - Gelen buton tıklamalarında Slack imzası (signing secret) doğrulanır.
#
# İlişkili dosyalar:
#   - app/approvals.py
#   - app/main.py (/slack/interactions)
#   - .env.example (SLACK_*)
#
# Yapılacaklar:
#   [ ] def send_incident(...)
#   [ ] def verify_signature(request) -> bool
