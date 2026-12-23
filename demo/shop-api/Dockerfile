# aiops-motoru/demo/shop-api/Dockerfile
#
# Adım: 1.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Demo servisinin konteyner tanımı.
#
# Nasıl çalışır:
#   - python:3.12-slim tabanı.
#   - Build context demo/shop-api klasörüdür (docker-compose.demo.yml'de ayarlı); shared/ paketine ihtiyaç yok.
#   - Root olmayan kullanıcıyla çalışır.
#   - PYTHONUNBUFFERED: loglar satır satır, gecikmesiz docker logs'a düşer.
#   - --no-access-log: erişim loglarını uvicorn değil uygulamanın kendi "request completed" satırı yazar.
#
# İlişkili dosyalar:
#   - docker-compose.demo.yml

FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /srv

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app ./app

RUN useradd --system --no-create-home appuser
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--log-level", "warning"]
