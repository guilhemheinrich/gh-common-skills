FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN useradd --create-home --uid 10001 probe

WORKDIR /app
COPY probe.py /app/probe.py

USER probe
ENTRYPOINT ["python", "/app/probe.py"]
