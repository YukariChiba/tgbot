# syntax=docker/dockerfile:1
FROM debian:trixie AS builder

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 \
        python3-pip \
        python3-venv \
        ca-certificates \
        wget \
        libcairo2-dev \
        libjpeg-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/requirements.txt
RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt

RUN mkdir -p /data/Dress /data/Airports \
    && wget -q -O /data/Dress/dress.json https://raw.githubusercontent.com/YukariChiba/DressMeta/data/dress.json \
    && wget -q -O /data/Dress/dress.lite.json https://raw.githubusercontent.com/YukariChiba/DressMeta/data/dress.lite.json \
    && wget -q -O /data/Airports/airports.csv https://raw.githubusercontent.com/ip2location/ip2location-iata-icao/master/iata-icao.csv

FROM debian:trixie AS runtime

ENV LANG=en_US.UTF-8 \
    LANGUAGE=en_US:en \
    LC_ALL=en_US.UTF-8 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:${PATH}"

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 \
        ca-certificates \
        libzbar0 \
        libcairo2 \
        libidn2-0 \
        locales \
        traceroute \
    && sed -i '/en_US.UTF-8/s/^# //g' /etc/locale.gen \
    && locale-gen \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --uid 10001 --shell /usr/sbin/nologin bot

COPY --from=builder /opt/venv /opt/venv
COPY --chown=bot:bot . /app
COPY --from=builder --chown=bot:bot /data /app/data

WORKDIR /app
USER bot

CMD ["python3", "main.py"]
