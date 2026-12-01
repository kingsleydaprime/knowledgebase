#!/bin/sh
# Every check the pipeline runs, in one script, so it runs the same on a laptop and in CI.
# Expects the PG* variables to point at an empty PostgreSQL.
set -eu
echo "== install"
npm ci --silent
echo "== lint"
# A test left as .only would silently skip every other test.
if grep -n '\.only(' *.test.ts; then echo "remove .only before merging"; exit 1; fi
echo "== tests"
node --test
echo "== all checks passed"
