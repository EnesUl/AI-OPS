# aiops-motoru/demo/load-generator/Dockerfile
#
# Adım: 1.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Trafik üretecinin konteyner tanımı.
#
# Nasıl çalışır:
#   - python:3.12-slim tabanı; build context demo/load-generator klasörüdür.
#   - Root olmayan kullanıcıyla çalışır. Ayarlar ortam değişkenleriyle verilir (generator.py başlığına bakın).
#
# İlişkili dosyalar:
#   - docker-compose.demo.yml
#   - generator.py

FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /srv

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY generator.py .

RUN useradd --system --no-create-home appuser
USER appuser

CMD ["python", "generator.py"]
