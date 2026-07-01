#!/bin/sh

# Waits for a TCP host:port to become available.
# Usage: wait-for-it.sh <host> <port> [timeout_seconds]

HOST="$1"
PORT="$2"
TIMEOUT="${3:-30}"

if [ -z "$HOST" ] || [ -z "$PORT" ]; then
    echo "Usage: wait-for-it.sh <host> <port> [timeout]" >&2
    exit 1
fi

echo "Waiting for ${HOST}:${PORT} (timeout: ${TIMEOUT}s)..."

elapsed=0
while [ "$elapsed" -lt "$TIMEOUT" ]; do
    if nc -z "$HOST" "$PORT" > /dev/null 2>&1; then
        echo "${HOST}:${PORT} is available."
        exit 0
    fi
    sleep 1
    elapsed=$((elapsed + 1))
done

echo "ERROR: Timed out waiting for ${HOST}:${PORT} after ${TIMEOUT}s" >&2
exit 1
