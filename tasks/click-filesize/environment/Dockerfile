FROM python:3.12-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git less \
 && rm -rf /var/lib/apt/lists/*

# Start from a shallow clone of the release tag, so no later upstream history is visible.
ARG BASE_TAG=8.5.1
ARG BASE_COMMIT=cf19179e8e2fd54c601378cec9e0d21bb12b6fb1
RUN git clone --depth 1 --branch "${BASE_TAG}" https://github.com/pallets/click /app \
 && cd /app \
 && test "$(git rev-parse HEAD)" = "${BASE_COMMIT}"

WORKDIR /app
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && pip install --no-cache-dir --no-deps -e .
