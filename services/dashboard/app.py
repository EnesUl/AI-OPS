# aiops-motoru/services/dashboard/app.py
#
# Adım: 3.4  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Streamlit panosunun ana sayfası.
#
# Nasıl çalışır:
#   - Özet kartlar: açık olay sayısı, son 24 saatte olay, ortalama tespit süresi (MTTD).
#   - Veriyi services/api üzerinden çeker; veritabanına doğrudan bağlanmaz.
#
# İlişkili dosyalar:
#   - services/api/app/main.py
#   - pages/*.py
