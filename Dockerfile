# Образ публичного демо со встроенными статическими файлами Swagger UI.
FROM python:3.13-slim
WORKDIR /app
COPY --chown=10001:10001 server.py method_adapter.py forward_adapter.py session_check.py catalog_locale.py translations-*.json web_access.py profile_adapter.py tl_catalog.py method_docs.py method-docs.json official-method-docs.json tl-schema.json ./
RUN pip install --no-cache-dir telethon==1.46.0
COPY --chown=10001:10001 locales ./locales
COPY --chown=10001:10001 web ./web
COPY --chown=10001:10001 vendor ./vendor
USER 10001:10001
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
CMD ["python", "server.py"]
