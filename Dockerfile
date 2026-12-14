FROM node:24-bookworm-slim AS web
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN --mount=type=secret,id=proxy_ca \
    if [ -s /run/secrets/proxy_ca ]; then export NODE_EXTRA_CA_CERTS=/run/secrets/proxy_ca; fi; \
    npm ci
COPY frontend/ .
RUN npm run build

FROM python:3.12-bookworm AS app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 NEXUS_RUNTIME=/runtime \
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 NEXUS_WEB_ROOT=/app/web
WORKDIR /app
COPY requirements.txt constraints.txt ./
RUN --mount=type=secret,id=proxy_ca \
    if [ -s /run/secrets/proxy_ca ]; then \
      cat /etc/ssl/certs/ca-certificates.crt /run/secrets/proxy_ca > /tmp/nexus-ca.pem; \
      export PIP_CERT=/tmp/nexus-ca.pem SSL_CERT_FILE=/tmp/nexus-ca.pem; \
    fi; \
    pip install --no-cache-dir -r requirements.txt -c constraints.txt \
    && rm -f /tmp/nexus-ca.pem
COPY nexus ./nexus
COPY warehouse ./warehouse
COPY --from=web /web/dist /app/web
EXPOSE 8100
CMD ["python", "-m", "uvicorn", "nexus.api:app", "--host", "0.0.0.0", "--port", "8100"]
