#!/bin/sh
# Runs a command against a throwaway RabbitMQ 4 in a container (podman, or docker), reachable on a random port of
# 127.0.0.1 only, and removed afterwards. Needs the image docker.io/library/rabbitmq:4-alpine (about 180 MB).
# Usage: sh with-rabbitmq.sh <command> [args...]
# The command sees AMQP_URL, and RABBIT_CONTAINER and RUNNER, so a lab can restart the broker.
set -eu
run=$(command -v podman || command -v docker)
port=$((20000 + $(od -An -N2 -tu2 /dev/urandom) % 40000))
name=lab-rabbit-$port
stop() { "$run" rm -f "$name" >/dev/null 2>&1 || true; }
trap stop EXIT
# RabbitMQ's built-in guest user may only log in from inside the container, so the lab gets its own user.
"$run" run -d --name "$name" -p "127.0.0.1:$port:5672" -e RABBITMQ_DEFAULT_USER=lab -e RABBITMQ_DEFAULT_PASS=lab \
  docker.io/library/rabbitmq:4-alpine >/dev/null
waited=0
# Watch the log instead of running rabbitmq-diagnostics inside: a command run there as root before the server is up
# creates the .erlang.cookie file as root, and then the server can't read it and stops.
until "$run" logs "$name" 2>&1 | grep -q "Server startup complete"; do
  waited=$((waited + 1))
  if [ "$waited" -gt 90 ]; then echo "RabbitMQ didn't start in 90 seconds:" >&2; "$run" logs "$name" | tail -20 >&2; exit 1; fi
  sleep 1
done
AMQP_URL="amqp://lab:lab@127.0.0.1:$port" RABBIT_CONTAINER=$name RUNNER=$run "$@"
