# AIOps Motoru: Kronolojik Uygulama Planı

Bu plan 6 haftada (30 iş günü) sistemi sıfırdan çalışan bir demoya getirir. Adımlar sırayla yapılacak şekilde dizildi: her adım bir öncekinin çıktısına dayanır. Her dosyanın başındaki "Adım" satırı, o dosyaya hangi adımda başlanacağını gösterir.

**Platform:** Proje işletim sisteminden bağımsızdır; Docker'ın çalıştığı her yerde (Linux, Windows, macOS) aynı şekilde çalışır.

**Altın kural:** Her haftanın sonunda sistem uçtan uca çalışır durumda olmalı, eksik parçalar sahte (mock) olsa bile. Böylece 6. haftada her şeyi birden bağlamaya çalışmazsın.

## Kullanım

- [ ] işaretlerini ilerledikçe [x] yap.
- Bir adım bitmeden sonrakine geçme; "Bitti sayılır" satırı o adımın kabul ölçütüdür.
- Takıldığın adımda 1 günden fazla kalırsan kapsamı küçült ve not al (staj raporunda "karşılaşılan zorluklar" bölümüne girer).

---

## Hafta 1: Temel, demo ortamı ve veri toplama

**Haftanın hedefi:** Demo servisinin logları Redis'te akıyor.

### Adım 1.1: Makine ve repo hazırlığı (Gün 1)
- [ ] Docker ve Compose'u kur: Linux'ta Docker Engine + Compose eklentisi, Windows ve macOS'ta Docker Desktop. Proje hangi işletim sisteminde geliştirildiğinden bağımsızdır.
- [ ] Python 3.12 kur (yerel testler için; servisler zaten konteynerde 3.12 ile çalışır).
- [ ] `scripts/bootstrap.py` ile kontrolleri yaz ve çalıştır.
- [ ] Git repo, `.gitignore`, `.gitattributes`, `.env.example`, `pyproject.toml`, `Makefile`.
- **Dosyalar:** `scripts/bootstrap.py`, `.gitignore`, `.gitattributes`, `.env.example`, `pyproject.toml`, `Makefile`
- **Bitti sayılır:** `docker run hello-world` ve `python scripts/bootstrap.py` hatasız çalışıyor.

### Adım 1.2: Ortak paket (Gün 1–2)
- [ ] `config.py`, `logging.py`, `schemas.py` (önce LogEvent ve ParsedLog yeter).
- [ ] `streams.py`: publish/consume, MAXLEN sınırı, tüketici grubu.
- [ ] `test_schemas.py`
- **Dosyalar:** `shared/aiops_common/*`, `tests/unit/test_schemas.py`
- **Bitti sayılır:** Bir Python betiğiyle akışa yazıp okuyabiliyorsun.

### Adım 1.3: Altyapı servisleri (Gün 2)
- [ ] `docker-compose.yml` içinde redis ve postgres (pgvector imajı).
- [ ] `db/migrations/001_init.sql` ilk tablolar, `db.py` bağlantı havuzu.
- **Bitti sayılır:** `make up` sonrası iki servis healthy; `\dx` çıktısında vector görünüyor.

### Adım 1.4: Demo ortamı (Gün 3)
- [ ] `demo/shop-api` uç noktaları ve `faults.py` (önce error_burst ve slow_response).
- [ ] `demo/load-generator/generator.py`
- [ ] `docker-compose.demo.yml`
- **Bitti sayılır:** `curl -X POST .../faults/error_burst` sonrası `docker logs` içinde ERROR satırları akıyor.

### Adım 1.5: Ingestor (Gün 4–5)
- [ ] docker-socket-proxy ayarı (yalnızca okuma ve restart izinleri).
- [ ] `docker_logs.py`, `normalizer.py`, `http_push.py`, `main.py`.
- [ ] `test_normalizer.py`
- [ ] `scripts/measure_resources.py` ile ilk ölçüm; `mem_limit` değerlerini güncelle.
- **Bitti sayılır:** `XLEN logs.raw` sürekli artıyor; ölçüm CSV'si kaydedildi.

---

## Hafta 2: Log ayrıştırma ve özellik çıkarma

**Haftanın hedefi:** Ham loglar şablonlara ve pencere özelliklerine dönüşüyor.

### Adım 2.1: Drain3 entegrasyonu (Gün 6–7)
- [ ] `drain3.ini` ayarları, `drain_manager.py` (servis başına ayrı örnek).
- [ ] Detector `main.py`: logs.raw → logs.parsed.
- **Bitti sayılır:** shop-api için 20–60 arası anlamlı şablon oluşuyor (çok fazlaysa maskeleme kurallarını, çok azsa sim_th'yi ayarla).

### Adım 2.2: Durumun kalıcılığı (Gün 7)
- [ ] Drain3 RedisPersistence; detector yeniden başlayınca şablonlar korunuyor.
- [ ] "Yeni şablon" sinyali.
- **Bitti sayılır:** `docker compose restart detector` sonrası şablon kimlikleri aynı.

### Adım 2.3: Pencere özellikleri (Gün 8)
- [ ] `features.py` 30 saniyelik pencereler.
- **Bitti sayılır:** Her pencere için özellik sözlüğü loglanıyor.

### Adım 2.4: Kural tabanlı tespit (Gün 9)
- [ ] `rules.py` ilk 3 kural.
- **Bitti sayılır:** error_burst açılınca kural tetikleniyor.

### Adım 2.5: Testler ve arıza senaryoları (Gün 10)
- [ ] `conftest.py`, `test_drain_manager.py`
- [ ] `demo/chaos/scenarios.yaml` ve `inject.py` (3 senaryo).
- **Bitti sayılır:** `make chaos` senaryoları sırayla çalıştırıyor; testler geçiyor.

---

## Hafta 3: Anomali modeli, olaylar ve pano

**Haftanın hedefi:** Arıza açınca panoda olay görünüyor.

### Adım 3.1: River Half-Space Trees (Gün 11–12)
- [ ] `hst_model.py`: servis başına model, ısınma dönemi, durum kaydı.
- **Bitti sayılır:** Normal trafikte skor düşük, error_burst'te eşiğin üstünde.

### Adım 3.2: Olay birleştirici (Gün 12–13)
- [ ] `correlator.py`: zaman penceresi, parmak izi, tekrar önleme, veritabanına yazma.
- **Bitti sayılır:** 5 dakikalık bir arıza tek olay olarak kaydediliyor, onlarca değil.

### Adım 3.3: API servisi (Gün 13–14)
- [ ] REST uç noktaları ve WebSocket canlı akış.
- **Bitti sayılır:** `GET /incidents` olayları döndürüyor; WebSocket istemcisi canlı mesaj alıyor.

### Adım 3.4: Streamlit panosu (Gün 14–15)
- [ ] `app.py`, `1_Olaylar.py`; detay sayfasının iskeleti.
- **Bitti sayılır:** Tarayıcıda olay listesi görünüyor.

### Adım 3.5: Eşik ayarı ve test (Gün 15)
- [ ] `test_hst_model.py`; HST_THRESHOLD'u 3 senaryoya göre ayarla.
- **Bitti sayılır:** 3 senaryonun 3'ü de yakalanıyor, 1 saatlik normal trafikte en fazla 1 yanlış alarm var.

**Ara değerlendirme:** Bu hafta sonunda staj sorumluna kısa bir demo göster. LLM kısmı olmasa da sistem kendi başına anlamlı.

---

## Hafta 4: LLM ile kök neden analizi

**Haftanın hedefi:** Her olay için yapılandırılmış bir kök neden raporu oluşuyor.

### Adım 4.1: Maskeleme (Gün 16): LLM'den önce zorunlu
- [ ] `masking.py` ve `test_masking.py`.
- **Bitti sayılır:** Tüm testler geçiyor. Bu adım bitmeden LLM'e hiçbir log gönderilmez.

### Adım 4.2: Bağlam hazırlama (Gün 17)
- [ ] `context_builder.py`: satır seçimi, token bütçesi, maskeleme.
- **Bitti sayılır:** Bir olay için üretilen bağlam metnini elle okuyup anlamlı buluyorsun.

### Adım 4.3: LLM istemcisi (Gün 17–18)
- [ ] `schemas.py` içine RCAResult; `prompts/`; `llm_client.py`; `rate_limiter.py`.
- [ ] Önce ucuz bir modelle dene; yanıtların şemaya uyma oranını not al.
- **Bitti sayılır:** 10 denemenin en az 9'u şemaya uyuyor; aynı olay ikinci kez LLM'e gitmiyor (önbellek).

### Adım 4.4: Benzer olay hafızası (Gün 19)
- [ ] `embeddings.py`, `similar_incidents.py`, `incident_embeddings` tablosu ve HNSW indeksi.
- **Bitti sayılır:** Örnek olaylardan anlamca en yakını geri dönüyor.

### Adım 4.5: RCA servisini bağla (Gün 20)
- [ ] RCA `main.py`, `db/seed/sample_incidents.sql`, panoda `2_Olay_Detay.py`.
- **Bitti sayılır:** Arıza aç → panoda kök neden, öncelik ve öneri görünüyor.

---

## Hafta 5: Bildirim, onay ve kayıt

**Haftanın hedefi:** Olay Slack'e düşüyor, GitHub Issue açılıyor, onay butonu çalışıyor.

### Adım 5.1: Onay durum makinesi (Gün 21)
- [ ] `approvals.py` ve approvals tablosu.
- **Bitti sayılır:** Durum geçişleri birim testlerle doğrulanıyor; süresi dolan istek çalışmıyor.

### Adım 5.2: Slack ve Discord (Gün 22–23)
- [ ] Test için ayrı bir Slack çalışma alanı ve uygulaması aç (şirket kanalına değil).
- [ ] `slack.py` Block Kit mesajı, imza doğrulama; `discord.py` webhook.
- [ ] Slack'in sunucuna ulaşabilmesi için geliştirmede bir tünel (ör. ngrok veya cloudflared) gerekir.
- **Bitti sayılır:** Butona basınca approvals tablosunda karar kaydı oluşuyor.

### Adım 5.3: GitHub Issues (Gün 23–24)
- [ ] Test reposu üzerinde `github_issues.py`, parmak izi ile tekrar önleme.
- **Bitti sayılır:** Aynı arıza iki kez gelince ikinci issue açılmıyor, yorum ekleniyor.

### Adım 5.4: Actions servisi (Gün 24)
- [ ] Actions `main.py`: rca.results tüketimi ve etkileşim uç noktaları.
- **Bitti sayılır:** Akış RCA'dan bildirime kadar kendiliğinden ilerliyor.

### Adım 5.5: Uçtan uca test (Gün 25)
- [ ] `test_pipeline_e2e.py` (LLM sahte yanıtla).
- **Bitti sayılır:** Test tek komutla, LLM masrafı olmadan geçiyor.

---

## Hafta 6: Otomatik düzeltme, değerlendirme ve demo

**Haftanın hedefi:** Ölçülmüş sonuçlarla canlı demo.

### Adım 6.1: Runbook'lar (Gün 26–27)
- [ ] `runbooks.yaml`, `registry.py`, `restart_container.py`, `clear_cache.py`, `verifier.py`, `docs/runbook-policy.md`.
- **Bitti sayılır:** Onaylanan restart çalışıyor ve sonrasında servisin düzeldiği doğrulanıyor.

### Adım 6.2: Güvenlik kontrolleri (Gün 27)
- [ ] `test_runbook_registry.py`; socket proxy izinlerini en aza indir.
- **Bitti sayılır:** Listede olmayan veya onaysız eylem denemeleri reddediliyor.

### Adım 6.3: Değerlendirme (Gün 28)
- [ ] `labels.yaml`, `run_eval.py`, `metrics.py`, `report_template.md`, `3_Metrikler.py`.
- **Bitti sayılır:** Tüm senaryolar için precision/recall, MTTD ve RCA doğruluğu tablosu üretiliyor.

### Adım 6.4: CI ve dokümantasyon (Gün 29)
- [ ] `.github/workflows/ci.yml` (birim testler Linux, Windows ve macOS'ta), `docs/architecture.md`, ADR.
- **Bitti sayılır:** CI üç işletim sisteminde yeşil; README'deki kurulum adımlarıyla temiz bir makinede sistem ayağa kalkıyor.

### Adım 6.5: Demo provası (Gün 30)
- [ ] `scripts/reset_demo.py`; 10 dakikalık demo senaryosu: arıza aç → tespit → kök neden → Slack onayı → düzeltme → doğrulama.
- [ ] Son kaynak ölçümü ve değerlendirme raporu.
- **Bitti sayılır:** Demo iki kez arka arkaya sorunsuz çalıştı.

---

## Zaman yetmezse çıkarılacaklar (sırayla)

1. Discord (Slack yeterli)
2. clear_cache runbook'u (restart yeterli)
3. API'deki WebSocket (Streamlit sayfası yenileme ile idare eder)
4. Benzer olay hafızası (pgvector)

Çekirdek asla çıkarılmaz: tespit → olay → maskeli LLM analizi → insan onaylı bildirim.

## Akış özeti

```
shop-api ──log──> ingestor ──logs.raw──> detector ──anomalies/incidents──> rca ──rca.results──> actions
                                             │                               │                     │
                                          Drain3                         LiteLLM               Slack / GitHub
                                          River HST                      pgvector              runbook + onay
                                                                                                    │
                                   api ◄── PostgreSQL ◄─────────────────────────────────────────────┘
                                    │
                                dashboard (Streamlit)
```
