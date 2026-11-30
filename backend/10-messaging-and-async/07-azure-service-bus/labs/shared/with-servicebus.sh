#!/bin/sh
# Runs a command against a throwaway Azure Service Bus emulator, removed afterwards. The emulator keeps its state in
# SQL Server, so this starts two containers in one podman pod (they share localhost): SQL Server 2022 and the emulator,
# with the queues and topics in servicebus-config.json beside this script. Needs the images
# mcr.microsoft.com/mssql/server:2022-latest and mcr.microsoft.com/azure-messaging/servicebus-emulator:latest
# (about 2 GB together; SQL Server wants about 2 GB of RAM). By running it you accept both images' licences
# (ACCEPT_EULA=Y below). Usage: sh with-servicebus.sh <command> [args...]
# The command sees SERVICEBUS_CONNECTION, an emulator connection string.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
port=$((20000 + $(od -An -N2 -tu2 /dev/urandom) % 40000))
pod=lab-servicebus-$port
password="Lab-$(od -An -N6 -tx1 /dev/urandom | tr -d ' \n')!"
stop() { podman pod rm -f "$pod" >/dev/null 2>&1 || true; }
trap stop EXIT
podman pod create --name "$pod" -p "127.0.0.1:$port:5672" >/dev/null
podman run -d --pod "$pod" --name "$pod-sql" -e ACCEPT_EULA=Y -e MSSQL_SA_PASSWORD="$password" \
  mcr.microsoft.com/mssql/server:2022-latest >/dev/null
podman run -d --pod "$pod" --name "$pod-sb" -e ACCEPT_EULA=Y -e SQL_SERVER=localhost -e MSSQL_SA_PASSWORD="$password" \
  -e SQL_WAIT_INTERVAL=10 -v "$here/servicebus-config.json:/ServiceBus_Emulator/ConfigFiles/Config.json:ro,Z" \
  mcr.microsoft.com/azure-messaging/servicebus-emulator:latest >/dev/null
waited=0
until podman logs "$pod-sb" 2>&1 | grep -q "Emulator Service is Successfully Up"; do
  waited=$((waited + 2))
  if [ "$waited" -gt 240 ]; then echo "The emulator didn't start in 4 minutes:" >&2; podman logs "$pod-sb" | tail -20 >&2; exit 1; fi
  sleep 2
done
# The emulator's fixed development key: it only works against the emulator, never a real namespace.
SERVICEBUS_CONNECTION="Endpoint=sb://localhost:$port;SharedAccessKeyName=RootManageSharedAccessKey;SharedAccessKey=SAS_KEY_VALUE;UseDevelopmentEmulator=true;" "$@"
