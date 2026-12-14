# docs/architecture.md

> Bu dosya şimdilik boş. Aşağıdaki not, içine ne yazılacağını anlatır.

```text
Adım: 6.4  (IMPLEMENTATION_PLAN.md)

Amaç:
  Mimarinin teknik özeti; staj raporu ve sunum için kaynak.

Nasıl çalışır:
  - 4 aşamalı akış: veri toplama → ayrıştırma ve anomali → kök neden → aksiyon.
  - Redis Streams akış adları ve aralarındaki mesaj şemaları burada belgelenir.

İlişkili dosyalar:
  - shared/aiops_common/streams.py (akış adları)
  - shared/aiops_common/schemas.py (mesaj şemaları)
  - IMPLEMENTATION_PLAN.md

Yapılacaklar:
  [ ] Akış tablosu: logs.raw → logs.parsed → anomalies → incidents → rca.results → actions.requests
```
