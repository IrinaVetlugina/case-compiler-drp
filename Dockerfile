FROM python:3.11-slim

LABEL maintainer="Irina Vetlugina <polutshe@mail.ru>"
LABEL description="CaseCompiler v12.0-Bilingual — Deterministic L7 Semantic Firewall & A2A Gate"
LABEL org.opencontainers.image.source="https://doi.org/10.5281/zenodo.24516089"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    CASE_FILTER_HOST=0.0.0.0 \
    CASE_FILTER_PORT=8080 \
    CASE_FILTER_STATE_PATH=/data/merkle_state.json \
    CASE_FILTER_AUDIT_LOG=/data/audit_log.jsonl

WORKDIR /app

COPY case_compiler_v12.py adapters_v12.py server_v12.py LICENSE.md README.md ./

RUN mkdir -p /data && useradd -m -u 10001 caseuser && chown -R caseuser:caseuser /app /data
USER caseuser

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health')" || exit 1

CMD ["python3", "server_v12.py", "--host", "0.0.0.0", "--port", "8080"]
