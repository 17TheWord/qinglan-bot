FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DRIVER=~fastapi+~httpx+~websockets \
    SQLALCHEMY_DATABASE_URL=sqlite+aiosqlite:////data/qinglan.db

WORKDIR /app

COPY pyproject.toml uv.lock README.md LICENSE ./
COPY qinglan_bot ./qinglan_bot
COPY qinglan_cli ./qinglan_cli

RUN pip install --no-cache-dir ".[postgres]" \
    && useradd --system --uid 10001 --create-home qinglan \
    && mkdir -p /data \
    && chown -R qinglan:qinglan /data /app

USER qinglan

VOLUME ["/data"]
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD ["qinglan-bot", "db", "check"]

ENTRYPOINT ["sh", "-c"]
CMD ["qinglan-bot db upgrade && exec qinglan-bot run"]
