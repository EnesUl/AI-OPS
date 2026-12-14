# aiops-motoru/services/actions/app/approvals.py
#
# Adım: 5.1  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   İnsan onayı durum makinesi.
#
# Nasıl çalışır:
#   - Durumlar: pending → approved / rejected / expired → executed → verified / failed.
#   - Onay isteği 15 dk içinde yanıtlanmazsa expired olur ve eylem çalışmaz.
#   - Kimin, ne zaman onayladığı approvals tablosuna yazılır (denetim izi).
#
# İlişkili dosyalar:
#   - shared/aiops_common/db.py
#   - app/notifiers/slack.py (butonlar)
#   - app/runbooks/registry.py
#   - app/verifier.py
#
# Yapılacaklar:
#   [ ] def request_approval(...)
#   [ ] def decide(approval_id, user, decision)
