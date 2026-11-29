#!/bin/sh
# Runs a command against a throwaway PostgreSQL primary and a streaming replica of it, both in a temporary
# folder, reachable through Unix sockets there and on random ports of 127.0.0.1 only, and deleted afterwards.
# Needs initdb, pg_ctl and pg_basebackup on PATH (PostgreSQL 16 or later). Usage: sh with-replica.sh <command> [args...]
# The command sees PGHOST (the socket folder), PGPORT (the primary), REPLICA_PORT, PGUSER and PGDATABASE.
set -eu
dir=$(mktemp -d)
stop() {
    pg_ctl -D "$dir/replica" -m immediate stop >/dev/null 2>&1 || true
    pg_ctl -D "$dir/primary" -m immediate stop >/dev/null 2>&1 || true
    rm -rf "$dir"
}
trap stop EXIT
port=$((20000 + $(od -An -N2 -tu2 /dev/urandom) % 40000))
rport=$((port + 1))
# Settings for repeatable labs, not for production: see ../shared/with-postgres.sh in section 05.
opts="-c listen_addresses=127.0.0.1 -c autovacuum=off -c max_parallel_workers_per_gather=0 -c fsync=off -c full_page_writes=off"
initdb -D "$dir/primary" -U postgres -A trust -E UTF8 --no-sync >/dev/null
pg_ctl -D "$dir/primary" -w -l "$dir/primary.log" -o "-k $dir -p $port $opts" start >/dev/null
# Copy the primary while it runs. -R writes the settings that make the copy a replica that streams from it.
pg_basebackup -h "$dir" -p "$port" -U postgres -D "$dir/replica" -R -X stream --no-sync
pg_ctl -D "$dir/replica" -w -l "$dir/replica.log" -o "-k $dir -p $rport $opts" start >/dev/null
PGHOST=$dir PGPORT=$port REPLICA_PORT=$rport PGUSER=postgres PGDATABASE=postgres "$@"
