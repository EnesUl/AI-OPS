# aiops-motoru/services/actions/app/main.py
#
# Adım: 5.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Actions servisinin giriş noktası.
#
# Nasıl çalışır:
#   - rca.results akışını tüketir: bildirim gönderir, ticket açar, runbook önerisi varsa onay ister.
#   - FastAPI: POST /slack/interactions (buton tıklamaları), POST /discord/interactions, GET /health.
#
# İlişkili dosyalar:
#   - app/notifiers/slack.py
#   - app/notifiers/discord.py
#   - app/ticketing/github_issues.py
#   - app/approvals.py
#   - app/runbooks/registry.py
