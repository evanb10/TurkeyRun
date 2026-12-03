# TurkeyRun: one container with gunicorn + Django. The SQLite database and the
# secret key live in /data, a Docker volume, so they survive rebuilds.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TURKEYRUN_DATA_DIR=/data

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Collect static files at build time (with a throwaway key and data folder),
# then run as an unprivileged user that owns /data.
RUN DJANGO_SECRET_KEY=collectstatic-only TURKEYRUN_DATA_DIR=/tmp/build-data \
        python manage.py collectstatic --noinput \
    && rm -rf /tmp/build-data \
    && useradd --system --uid 1000 --create-home app \
    && mkdir -p /data \
    && chown app:app /data \
    && chmod +x docker-entrypoint.sh

USER app
VOLUME ["/data"]
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=4)"]

ENTRYPOINT ["./docker-entrypoint.sh"]
CMD ["gunicorn", "turkeyrun.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--threads", "4", "--access-logfile", "-"]
