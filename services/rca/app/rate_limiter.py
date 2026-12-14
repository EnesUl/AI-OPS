# aiops-motoru/services/rca/app/rate_limiter.py
#
# Adım: 4.3  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   LLM çağrılarını sınırlayan token bucket.
#
# Nasıl çalışır:
#   - Redis üzerinde tutulur, böylece birden çok RCA kopyası çalışsa da sınır ortaktır.
#   - Olay fırtınasında maliyetin patlamasını önler.
#
# İlişkili dosyalar:
#   - app/llm_client.py
#   - .env.example (LLM_MAX_CALLS_PER_MIN)
#
# Yapılacaklar:
#   [ ] def acquire(key: str) -> bool
