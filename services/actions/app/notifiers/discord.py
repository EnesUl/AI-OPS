# aiops-motoru/services/actions/app/notifiers/discord.py
#
# Adım: 5.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Discord webhook ile olay bildirimi.
#
# Nasıl çalışır:
#   - Embed formatında özet gönderir. Onay butonu ilk sürümde yalnızca Slack'te; Discord bilgi amaçlı.
#
# İlişkili dosyalar:
#   - app/main.py
#   - .env.example (DISCORD_WEBHOOK_URL)
