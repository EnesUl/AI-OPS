# aiops-motoru/services/actions/app/ticketing/github_issues.py
#
# Adım: 5.3  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Olay için GitHub Issue açar, tekrarları engeller.
#
# Nasıl çalışır:
#   - Issue gövdesine parmak izi gizli etiket olarak yazılır; aynı parmak izli açık issue varsa yenisi açılmaz, yorum eklenir.
#   - Etiketler: aiops, öncelik (P1–P4), servis adı.
#
# İlişkili dosyalar:
#   - app/main.py
#   - shared/aiops_common/schemas.py (RCAResult)
#   - .env.example (GITHUB_*)
#
# Yapılacaklar:
#   [ ] def open_or_update_issue(incident, rca) -> str
