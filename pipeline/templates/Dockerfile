FROM python:3.12-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git less \
 && rm -rf /var/lib/apt/lists/*

# Start from a shallow clone of the release tag, so no later upstream history is visible.
ARG BASE_TAG=__BASE_TAG__
ARG BASE_COMMIT=__BASE_COMMIT__
RUN git clone --depth 1 --branch "${BASE_TAG}" __REPO_URL__ /app \
 && cd /app \
 && test "$(git rev-parse HEAD)" = "${BASE_COMMIT}"

WORKDIR /app
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && pip install --no-cache-dir --no-deps -e .
