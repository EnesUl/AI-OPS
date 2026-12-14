# AIOps Motoru: Otonom Olay Müdahale ve Kök Neden Analizi

Konteyner loglarını izleyip anomalileri yakalayan, LLM ile kök neden analizi yapan ve insan onayıyla otomatik düzeltme uygulayan bir sistem.

## Bu iskelet hakkında

Tüm dosyalar şimdilik boş; her birinin başında şu bilgiler var:
- **Adım:** Bu dosyaya `IMPLEMENTATION_PLAN.md` içindeki hangi adımda başlanacağı.
- **Amaç:** Dosyanın sistemdeki görevi.
- **Nasıl çalışır:** İçine yazılacak mantık.
- **İlişkili dosyalar:** Bu dosyayı çağıran veya bu dosyanın kullandığı dosyalar.
- **Yapılacaklar:** Yazılacak fonksiyonlar, sınıflar veya ayarlar.

Başlamak için `IMPLEMENTATION_PLAN.md` dosyasını aç ve Adım 1.1'den ilerle.

## Klasörler

| Klasör | İçerik |
|---|---|
| `shared/aiops_common/` | Tüm servislerin ortak kodu: ayarlar, mesaj şemaları, Redis Streams, veritabanı, maskeleme |
| `services/ingestor/` | 1. aşama: konteyner loglarını toplar, `logs.raw` akışına yazar |
| `services/detector/` | 2. aşama: Drain3 ile şablon, River ile anomali, olay birleştirme |
| `services/rca/` | 3. aşama: maskeli bağlam, LLM kök neden analizi, benzer olaylar |
| `services/actions/` | 4. aşama: Slack/Discord, GitHub Issues, onaylı runbook'lar |
| `services/api/` + `services/dashboard/` | Pano: REST/WebSocket API ve Streamlit arayüzü |
| `db/` | Veritabanı şeması ve örnek veriler |
| `demo/` | Arıza üretilebilen demo servisi, trafik üreteci, arıza senaryoları |
| `evaluation/` | Başarı ölçütlerinin hesaplanması |
| `tests/` | Birim ve uçtan uca testler |
| `scripts/` | Kurulum kontrolü, kaynak ölçümü, demo sıfırlama |

## Hızlı başlangıç (iskelet dolduruldukça çalışır)

Proje işletim sisteminden bağımsızdır: Docker'ın çalıştığı her yerde (Linux, Windows, macOS) aynı komutlarla çalışır.

```bash
python scripts/bootstrap.py
cp .env.example .env          # Windows PowerShell: copy .env.example .env
docker compose up -d --build
docker compose -f docker-compose.yml -f docker-compose.demo.yml up -d
```

`make` kurulu ortamlarda bu komutların kısaltmaları vardır (`make up`, `make demo`, `make test`, `make stats`).

## Sistem gereksinimleri

- Docker ve Docker Compose: Linux'ta Docker Engine + Compose eklentisi, Windows ve macOS'ta Docker Desktop
- Yerel testler için Python 3.12 (servisler konteynerde zaten 3.12 ile çalışır)
- Dil modeli API ile kullanılıyorsa 8 GB RAM, model yerelde çalışacaksa 16 GB RAM
- En az 20 GB boş disk

Örnek geliştirme ortamı: Ubuntu 22.04 (Docker Engine resmi olarak destekliyor).
