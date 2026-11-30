#!/bin/sh
# Runs a command against a throwaway single-node Kafka 4.1 (KRaft mode, no ZooKeeper) in a container (podman, or
# docker), reachable on a random port of 127.0.0.1 only, and removed afterwards. Needs the image
# docker.io/apache/kafka-native:4.1.1 (about 145 MB; a native build that starts in about a second and needs little RAM).
# Usage: sh with-kafka.sh <command> [args...]
# The command sees KAFKA_BROKERS (host:port).
set -eu
run=$(command -v podman || command -v docker)
port=$((20000 + $(od -An -N2 -tu2 /dev/urandom) % 40000))
name=lab-kafka-$port
stop() { "$run" rm -f "$name" >/dev/null 2>&1 || true; }
trap stop EXIT
# One node acting as both broker and controller. Settings for repeatable labs, not production: replication factor 1,
# no delay before a new consumer group's first rebalance, and 3 partitions unless a lab asks for others.
"$run" run -d --name "$name" -p "127.0.0.1:$port:9092" \
  -e KAFKA_NODE_ID=1 -e KAFKA_PROCESS_ROLES=broker,controller \
  -e KAFKA_LISTENERS=PLAINTEXT://:9092,CONTROLLER://:9093 \
  -e KAFKA_ADVERTISED_LISTENERS="PLAINTEXT://127.0.0.1:$port" \
  -e KAFKA_CONTROLLER_LISTENER_NAMES=CONTROLLER \
  -e KAFKA_LISTENER_SECURITY_PROTOCOL_MAP=CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT \
  -e KAFKA_CONTROLLER_QUORUM_VOTERS=1@localhost:9093 \
  -e KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=1 -e KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR=1 \
  -e KAFKA_TRANSACTION_STATE_LOG_MIN_ISR=1 -e KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS=0 -e KAFKA_NUM_PARTITIONS=3 \
  docker.io/apache/kafka-native:4.1.1 >/dev/null
waited=0
until "$run" logs "$name" 2>&1 | grep -q "Kafka Server started"; do
  waited=$((waited + 1))
  if [ "$waited" -gt 60 ]; then echo "Kafka didn't start in 60 seconds:" >&2; "$run" logs "$name" | tail -20 >&2; exit 1; fi
  sleep 1
done
KAFKA_BROKERS="127.0.0.1:$port" "$@"
