#!/bin/sh
# Runs a command against a throwaway PostgreSQL and one or more throwaway Redis-compatible servers (redis-server
# or valkey-server), all in a temporary folder, reachable on random ports of 127.0.0.1 only, and deleted afterwards.
# Needs initdb, pg_ctl and redis-server (or valkey-server) on PATH. Usage: [NODES=3] sh with-stores.sh <command> [args...]
# The command sees PGHOST, PGPORT, PGUSER and PGDATABASE for PostgreSQL, REDIS_URL for the first cache server,
# and REDIS_URLS, space-separated, for all of them.
set -eu
dir=$(mktemp -d)
nodes=${NODES:-1}
server=$(command -v redis-server || command -v valkey-server)
stop() {
    for pid in "$dir"/*.pid; do [ -f "$pid" ] && kill "$(cat "$pid")" 2>/dev/null || true; done
    pg_ctl -D "$dir/data" -m immediate stop >/dev/null 2>&1 || true
    rm -rf "$dir"
}
trap stop EXIT
port=$((20000 + $(od -An -N2 -tu2 /dev/urandom) % 40000))
initdb -D "$dir/data" -U postgres -A trust -E UTF8 --no-sync >/dev/null
# Settings for repeatable labs, not for production: see section 05's with-postgres.sh.
pg_ctl -D "$dir/data" -w -l "$dir/pg.log" -o "-k $dir -p $port -c listen_addresses=127.0.0.1 -c autovacuum=off \
  -c max_parallel_workers_per_gather=0 -c fsync=off -c synchronous_commit=off -c full_page_writes=off" start >/dev/null
urls=""
i=0
while [ "$i" -lt "$nodes" ]; do
    rport=$((port + 1 + i))
    # In memory only: no snapshots, no append-only file, nothing left on disk.
    "$server" --port "$rport" --bind 127.0.0.1 --save '' --appendonly no --daemonize yes \
        --dir "$dir" --pidfile "$dir/cache$i.pid" --logfile "$dir/cache$i.log" >/dev/null
    until redis-cli -p "$rport" ping >/dev/null 2>&1 || valkey-cli -p "$rport" ping >/dev/null 2>&1; do sleep 0.05; done
    urls="$urls redis://127.0.0.1:$rport"
    i=$((i + 1))
done
urls=${urls# }
PGHOST=$dir PGPORT=$port PGUSER=postgres PGDATABASE=postgres REDIS_URL=${urls%% *} REDIS_URLS=$urls "$@"
