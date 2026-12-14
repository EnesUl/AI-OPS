# aiops-motoru/shared/aiops_common/schemas.py
#
# Adım: 1.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Servisler arası tüm mesajların Pydantic şemaları. Sistemin sözleşmesi bu dosyadır.
#
# Nasıl çalışır:
#   - LogEvent: ham log satırı (servis, zaman, seviye, mesaj, kaynak).
#   - ParsedLog: LogEvent + Drain3 şablon kimliği ve parametreleri.
#   - Anomaly: servis, skor, pencere, tetikleyen özellikler.
#   - Incident: ilişkili anomaliler, parmak izi (fingerprint), durum.
#   - RCAResult: kök neden, öncelik (P1–P4), güven skoru, önerilen runbook, kanıtlar. LLM çıktısı bu şemaya zorlanır.
#   - ActionRequest / ApprovalDecision: onay akışı mesajları.
#
# İlişkili dosyalar:
#   - streams.py (serileştirme)
#   - services/ingestor/app/normalizer.py (LogEvent üretir)
#   - services/detector/app/correlator.py (Incident üretir)
#   - services/rca/app/llm_client.py (RCAResult doğrular)
#   - services/actions/app/approvals.py
#   - tests/unit/test_schemas.py
#
# Yapılacaklar:
#   [ ] Priority enum: P1, P2, P3, P4
#   [ ] Her modele schema_version alanı ekle.
