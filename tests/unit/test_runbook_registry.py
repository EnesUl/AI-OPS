# aiops-motoru/tests/unit/test_runbook_registry.py
#
# Adım: 6.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Runbook beyaz liste testleri.
#
# Nasıl çalışır:
#   - Listede olmayan runbook, izinsiz hedef ve onaysız çalıştırma denemeleri reddedilmeli.
#
# İlişkili dosyalar:
#   - services/actions/app/runbooks/registry.py
#   - services/actions/runbooks.yaml
