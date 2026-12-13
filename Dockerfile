FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AGENTSHIELD_ENV=container

WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY agentshield ./agentshield
COPY data/fixtures ./data/fixtures
COPY data/knowledge ./data/knowledge

RUN mkdir -p /app/data/runtime \
    && groupadd --system --gid 10001 agentshield \
    && useradd --system --uid 10001 --gid 10001 --home-dir /app agentshield \
    && chown -R 10001:10001 /app

USER 10001:10001
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)" || exit 1

CMD ["uvicorn", "agentshield.api:app", "--host", "0.0.0.0", "--port", "8000"]
