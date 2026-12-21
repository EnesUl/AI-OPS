-- aiops-motoru/db/migrations/001_init.sql
--
-- Adım: 1.3  (IMPLEMENTATION_PLAN.md)
--
-- Amaç:
--   Veritabanı şeması.
--
-- Nasıl çalışır:
--   - CREATE EXTENSION vector; ile pgvector açılır.
--   - Tablolar: incidents, anomalies, rca_results, approvals, actions, incident_embeddings (embedding vector(N), HNSW indeksi).
--
-- İlişkili dosyalar:
--   - shared/aiops_common/db.py
--   - services/rca/app/embeddings.py (N boyutu)
--   - docker-compose.yml (postgres init klasörü)
--
-- Yapılacaklar:
--   [x] incidents.fingerprint üzerine indeks
--   [x] Zaman alanlarında timestamptz kullan.
--
-- Postgres bu dosyayı yalnızca veri klasörü boşken, ilk açılışta çalıştırır. Şemayı değiştirmek
-- için ya yeni bir migration dosyası (002_...) ekle ya da geliştirmede `docker compose down -v`
-- ile veriyi silip yeniden başlat.
--
-- Vektör boyutu (N = 1536): OpenAI text-embedding-3-small gibi yaygın API embedding
-- modellerinin boyutudur. Yerel bir model seçilirse (ör. all-MiniLM-L6-v2 = 384) bu sayı ve
-- services/rca/app/embeddings.py birlikte değişmelidir. HNSW indeksi en çok 2000 boyutu destekler.

CREATE EXTENSION IF NOT EXISTS vector;

-- ---------------------------------------------------------------------------
-- incidents: ilişkili anomalilerin birleştiği olaylar
-- ---------------------------------------------------------------------------
CREATE TABLE incidents (
    id            BIGSERIAL PRIMARY KEY,
    -- Aynı arızanın tekrarını tanımak için parmak izi (servis + şablon kümesi özeti).
    fingerprint   TEXT        NOT NULL,
    service       TEXT        NOT NULL,
    title         TEXT,
    status        TEXT        NOT NULL DEFAULT 'open'
                  CHECK (status IN ('open', 'analyzing', 'analyzed', 'mitigating', 'resolved')),
    priority      TEXT
                  CHECK (priority IN ('P1', 'P2', 'P3', 'P4')),
    anomaly_count INTEGER     NOT NULL DEFAULT 1 CHECK (anomaly_count >= 1),
    started_at    TIMESTAMPTZ NOT NULL,
    last_seen_at  TIMESTAMPTZ NOT NULL,
    resolved_at   TIMESTAMPTZ,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_incidents_fingerprint ON incidents (fingerprint);
CREATE INDEX idx_incidents_status_started ON incidents (status, started_at DESC);

-- Tekrar önleme: aynı parmak izine sahip, çözülmemiş yalnızca bir olay olabilir.
-- Böylece 5 dakikalık bir arıza onlarca değil tek olay olarak kaydedilir.
CREATE UNIQUE INDEX uq_incidents_open_fingerprint
    ON incidents (fingerprint)
    WHERE status <> 'resolved';

-- ---------------------------------------------------------------------------
-- anomalies: dedektörün ürettiği tek tek anomali kayıtları
-- ---------------------------------------------------------------------------
CREATE TABLE anomalies (
    id           BIGSERIAL PRIMARY KEY,
    incident_id  BIGINT REFERENCES incidents (id) ON DELETE SET NULL,
    service      TEXT             NOT NULL,
    -- Kaynağı: 'hst' (River Half-Space Trees skoru) veya 'rule' (kural tabanlı).
    detector     TEXT             NOT NULL CHECK (detector IN ('hst', 'rule')),
    score        DOUBLE PRECISION NOT NULL,
    window_start TIMESTAMPTZ      NOT NULL,
    window_end   TIMESTAMPTZ      NOT NULL,
    -- Tetikleyen pencere özellikleri (hata sayısı, yeni şablon sayısı vb.).
    features     JSONB            NOT NULL DEFAULT '{}'::jsonb,
    created_at   TIMESTAMPTZ      NOT NULL DEFAULT now(),
    CHECK (window_end >= window_start)
);

CREATE INDEX idx_anomalies_incident ON anomalies (incident_id);
CREATE INDEX idx_anomalies_service_window ON anomalies (service, window_start DESC);

-- ---------------------------------------------------------------------------
-- rca_results: LLM kök neden analizi sonuçları
-- ---------------------------------------------------------------------------
CREATE TABLE rca_results (
    id                  BIGSERIAL PRIMARY KEY,
    incident_id         BIGINT           NOT NULL REFERENCES incidents (id) ON DELETE CASCADE,
    root_cause          TEXT             NOT NULL,
    priority            TEXT             NOT NULL CHECK (priority IN ('P1', 'P2', 'P3', 'P4')),
    confidence          DOUBLE PRECISION NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    recommendation      TEXT,
    -- Önerilen runbook adı (runbooks.yaml'daki); boşsa otomatik eylem önerilmez.
    recommended_runbook TEXT,
    -- Kanıt olarak gösterilen (maskelenmiş) log satırları ve şablonlar.
    evidence            JSONB            NOT NULL DEFAULT '[]'::jsonb,
    model               TEXT,
    -- LLM'e giden bağlamın özeti: aynı bağlam ikinci kez LLM'e gitmesin (önbellek anahtarı).
    context_hash        TEXT,
    created_at          TIMESTAMPTZ      NOT NULL DEFAULT now(),
    UNIQUE (incident_id, context_hash)
);

CREATE INDEX idx_rca_results_incident ON rca_results (incident_id);

-- ---------------------------------------------------------------------------
-- approvals: insan onayı istekleri ve kararları
-- ---------------------------------------------------------------------------
CREATE TABLE approvals (
    id           BIGSERIAL PRIMARY KEY,
    incident_id  BIGINT      NOT NULL REFERENCES incidents (id) ON DELETE CASCADE,
    runbook      TEXT        NOT NULL,
    params       JSONB       NOT NULL DEFAULT '{}'::jsonb,
    status       TEXT        NOT NULL DEFAULT 'pending'
                 CHECK (status IN ('pending', 'approved', 'rejected', 'expired')),
    -- Süresi dolan istek çalıştırılmaz (docs/runbook-policy.md).
    requested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at   TIMESTAMPTZ NOT NULL,
    decided_at   TIMESTAMPTZ,
    -- Kararı veren kişi (Slack kullanıcı kimliği) ve kanal ('slack', 'discord').
    decided_by   TEXT,
    channel      TEXT,
    CHECK (expires_at > requested_at),
    -- Karar verilmişse zamanı da kayıtlı olmalı; bekleyen istekte karar zamanı olamaz.
    CHECK ((status = 'pending') = (decided_at IS NULL) OR status = 'expired')
);

CREATE INDEX idx_approvals_incident ON approvals (incident_id);
CREATE INDEX idx_approvals_pending_expiry ON approvals (expires_at) WHERE status = 'pending';

-- ---------------------------------------------------------------------------
-- actions: gerçekten çalıştırılan runbook eylemleri
-- ---------------------------------------------------------------------------
CREATE TABLE actions (
    id                BIGSERIAL PRIMARY KEY,
    incident_id       BIGINT      NOT NULL REFERENCES incidents (id) ON DELETE CASCADE,
    -- Onaysız eylem çalışmaz; onay kaydı varsa buradan izlenir.
    approval_id       BIGINT REFERENCES approvals (id) ON DELETE SET NULL,
    runbook           TEXT        NOT NULL,
    params            JSONB       NOT NULL DEFAULT '{}'::jsonb,
    status            TEXT        NOT NULL DEFAULT 'queued'
                      CHECK (status IN ('queued', 'running', 'succeeded', 'failed')),
    output            TEXT,
    -- Eylemden sonra servisin düzeldiği doğrulandı mı (verifier.py). NULL = henüz bakılmadı.
    verified          BOOLEAN,
    verification_note TEXT,
    started_at        TIMESTAMPTZ,
    finished_at       TIMESTAMPTZ,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_actions_incident ON actions (incident_id);

-- ---------------------------------------------------------------------------
-- incident_embeddings: benzer olay hafızası (pgvector)
-- ---------------------------------------------------------------------------
CREATE TABLE incident_embeddings (
    incident_id BIGINT PRIMARY KEY REFERENCES incidents (id) ON DELETE CASCADE,
    summary     TEXT         NOT NULL,
    embedding   vector(1536) NOT NULL,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now()
);

-- Kosinüs benzerliğine göre yaklaşık en yakın komşu araması (similar_incidents.py).
CREATE INDEX idx_incident_embeddings_hnsw
    ON incident_embeddings
    USING hnsw (embedding vector_cosine_ops);
