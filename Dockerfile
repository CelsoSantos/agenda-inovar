# ======================================================
# Stage 1: Build Python dependencies in an isolated layer
# ======================================================
FROM python:3.12-slim AS builder

WORKDIR /build

# Install build deps temporarily (for pip wheels)
RUN apt-get update && apt-get install -y build-essential curl && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
  pip wheel --no-cache-dir --wheel-dir /build/wheels -r requirements.txt


# =======================================
# Stage 2: Final runtime (minimal, secure)
# =======================================
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Minimal dependencies for Chrome + Selenium
RUN apt-get update && \
  apt-get install -y --no-install-recommends \
  chromium \
  chromium-driver \
  wget unzip gnupg \
  fonts-liberation && \
  apt-get clean && rm -rf /var/lib/apt/lists/*

# Copy Python deps built in the first stage
COPY --from=builder /build/wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels

# Copy your app code
COPY . .

# Environment variable so Selenium finds Chromium properly
ENV CHROME_BIN=/usr/bin/chromium
ENV CHROMEDRIVER_PATH=/usr/bin/chromedriver

# Default command
CMD ["python", "main.py"]
