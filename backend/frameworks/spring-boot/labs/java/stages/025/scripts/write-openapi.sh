#!/usr/bin/env bash
# Start the app first (./mvnw spring-boot:run), then run this script.
set -euo pipefail
mkdir -p openapi
curl -sf http://localhost:8080/v3/api-docs | python3 -m json.tool --no-ensure-ascii > openapi/openapi.json
echo "wrote openapi/openapi.json"
