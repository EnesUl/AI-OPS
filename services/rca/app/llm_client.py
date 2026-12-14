# aiops-motoru/services/rca/app/llm_client.py
#
# Adım: 4.3  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   LiteLLM üzerinden LLM çağrısı ve yapılandırılmış çıktı.
#
# Nasıl çalışır:
#   - Prompt'lar prompts/ klasöründen yüklenir; model yanıtı JSON olarak istenir ve RCAResult şemasıyla doğrulanır.
#   - Şemaya uymayan yanıtta hata mesajıyla bir kez yeniden denenir; yine olmazsa olay 'manuel inceleme' olarak işaretlenir.
#   - Aynı parmak izi için sonuç Redis'te önbelleklenir; rate_limiter dakikalık çağrı sınırını uygular.
#
# İlişkili dosyalar:
#   - app/prompts/rca_system.md
#   - app/prompts/rca_user.jinja
#   - app/rate_limiter.py
#   - shared/aiops_common/schemas.py (RCAResult)
#   - .env.example (LLM_MODEL)
#
# Yapılacaklar:
#   [ ] def analyze(ctx: RCAContext, similar: list) -> RCAResult
