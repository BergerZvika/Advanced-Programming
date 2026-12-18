#!/usr/bin/env bash
# The same tools without Docker, as plain Linux/WSL processes (needs Java 17+ for Kafka).
#   bash infra/native.sh download   once, about 5 GB in .stack/
#   bash infra/native.sh start      start everything     bash infra/native.sh stop
set -euo pipefail
cd "$(dirname "$0")/.."
LAB=$PWD
STACK=${STACK:-$LAB/.stack}
mkdir -p "$STACK/run"

get() {  # get <folder> <url> [folders to strip, default 1]
    [ -d "$STACK/$1" ] && return
    echo "downloading $1"
    mkdir -p "$STACK/tmp-$1"
    curl -fsSL --retry 3 "$2" | tar xz -C "$STACK/tmp-$1" --strip-components="${3:-1}"
    mv "$STACK/tmp-$1" "$STACK/$1"
}
bg() {   # bg <name> <command...>   start in the background, remember the pid
    local name=$1; shift
    if kill -0 "$(cat "$STACK/run/$name.pid" 2>/dev/null)" 2>/dev/null; then echo "$name is already running"; return; fi
    "$@" > "$STACK/run/$name.log" 2>&1 &
    echo $! > "$STACK/run/$name.pid"
    echo "started $name (log: $STACK/run/$name.log)"
}

case "${1:-}" in
download)
    get prometheus https://github.com/prometheus/prometheus/releases/download/v3.17.0/prometheus-3.17.0.linux-amd64.tar.gz
    get jaeger https://github.com/jaegertracing/jaeger/releases/download/v2.20.0/jaeger-2.20.0-linux-amd64.tar.gz
    get grafana https://dl.grafana.com/oss/release/grafana-13.4.0.linux-amd64.tar.gz
    get kafka https://archive.apache.org/dist/kafka/4.4.0/kafka_2.13-4.4.0.tgz
    get es https://artifacts.elastic.co/downloads/elasticsearch/elasticsearch-9.6.0-linux-x86_64.tar.gz
    get kibana https://artifacts.elastic.co/downloads/kibana/kibana-9.6.0-linux-x86_64.tar.gz
    get otelcol https://github.com/open-telemetry/opentelemetry-collector-releases/releases/download/v0.167.0/otelcol-contrib_0.167.0_linux_amd64.tar.gz 0
    echo "Ready. Next: bash infra/native.sh start" ;;
start)
    # Kafka: format the data folder once, then start
    sed "s|^log.dirs=.*|log.dirs=$STACK/kafka-data|" "$STACK/kafka/config/server.properties" > "$STACK/run/kafka.properties"
    if [ ! -d "$STACK/kafka-data" ]; then
        "$STACK/kafka/bin/kafka-storage.sh" format --standalone -t "$("$STACK/kafka/bin/kafka-storage.sh" random-uuid)" \
            -c "$STACK/run/kafka.properties" > /dev/null
    fi
    KAFKA_HEAP_OPTS="-Xmx512m" bg kafka "$STACK/kafka/bin/kafka-server-start.sh" "$STACK/run/kafka.properties"
    # Prometheus: same config, but the collector is on localhost
    sed 's/otel-collector:/localhost:/' infra/prometheus.yml > "$STACK/run/prometheus.yml"
    cp infra/alerts.yml "$STACK/run/alerts.yml"
    bg prometheus "$STACK/prometheus/prometheus" --config.file="$STACK/run/prometheus.yml" \
        --storage.tsdb.path="$STACK/prometheus-data" --web.listen-address=127.0.0.1:9090 --web.enable-otlp-receiver
    # Jaeger moves its OTLP doors to 4327/4328: 4317/4318 belong to the collector
    bg jaeger "$STACK/jaeger/jaeger" --set=receivers.otlp.protocols.grpc.endpoint=127.0.0.1:4327 \
        --set=receivers.otlp.protocols.http.endpoint=127.0.0.1:4328
    SHOP_HOST=localhost KAFKA=localhost:9092 JAEGER_OTLP=http://localhost:4328 PROM_URL=http://localhost:9090 \
    ES_URL=http://localhost:9200 bg otel-collector "$STACK/otelcol/otelcol-contrib" --config="$LAB/infra/otel-collector.yml"
    ES_JAVA_OPTS="-Xms512m -Xmx512m" bg elasticsearch "$STACK/es/bin/elasticsearch" \
        -E discovery.type=single-node -E xpack.security.enabled=false
    bg kibana "$STACK/kibana/bin/kibana" --elasticsearch.hosts=http://localhost:9200 \
        --telemetry.optIn=false --xpack.security.showInsecureClusterWarning=false
    GF_AUTH_ANONYMOUS_ENABLED=true GF_AUTH_ANONYMOUS_ORG_ROLE=Admin GF_PATHS_PROVISIONING="$LAB/infra/grafana/provisioning" \
    GF_PATHS_DATA="$STACK/grafana-data" GF_SERVER_HTTP_ADDR=127.0.0.1 DASHBOARDS="$LAB/infra/grafana/dashboards" \
    PROM_URL=http://localhost:9090 JAEGER_URL=http://localhost:16686 ES_URL=http://localhost:9200 \
        bg grafana "$STACK/grafana/bin/grafana" server --homepath "$STACK/grafana"
    echo "Give it a minute, then: .venv/bin/python infra/setup_stack.py" ;;
stop)
    for p in "$STACK"/run/*.pid; do
        [ -e "$p" ] || continue
        kill "$(cat "$p")" 2>/dev/null && echo "stopped $(basename "$p" .pid)"
        rm -f "$p"
    done ;;
*)  sed -n '2,5p' "$0"; exit 1 ;;
esac
