# docs/runbook-policy.md

> Bu dosya şimdilik boş. Aşağıdaki not, içine ne yazılacağını anlatır.

```text
Adım: 6.1  (IMPLEMENTATION_PLAN.md)

Amaç:
  Otomatik düzeltme (runbook) güvenlik kuralları.

Nasıl çalışır:
  - Sadece runbooks.yaml'daki izinli eylemler çalışır.
  - Her eylem insan onayı ister; güven skoru eşiği yalnızca öneriyi öne çıkarır.
  - Her eylemden sonra verifier.py sistemin düzeldiğini kontrol eder, düzelmezse geri alınmaz ama insan uyarılır.

İlişkili dosyalar:
  - services/actions/runbooks.yaml
  - services/actions/app/runbooks/registry.py
  - services/actions/app/approvals.py
  - services/actions/app/verifier.py
```
