#!/bin/sh
set -e

# Shared entrypoint script for all Node.js services.
# Validates required environment variables and optionally waits
# for TCP dependencies before starting the application.
#
# Environment variables:
#   REQUIRED_VARS  - comma-separated list of env vars that must be set
#   WAIT_HOSTS     - comma-separated host:port pairs to wait for (optional)
#   WAIT_TIMEOUT   - seconds to wait per dependency (default: 30)

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

validate_env() {
    if [ -z "$REQUIRED_VARS" ]; then
        return 0
    fi

    missing=""
    IFS=',' read -r vars <<EOF
$REQUIRED_VARS
EOF

    for var in $(echo "$REQUIRED_VARS" | tr ',' ' '); do
        val=$(eval echo "\$$var")
        if [ -z "$val" ]; then
            missing="$missing $var"
        fi
    done

    if [ -n "$missing" ]; then
        echo "ERROR: Missing required environment variables:$missing" >&2
        exit 1
    fi

    echo "All required environment variables are set."
}

wait_for_deps() {
    if [ -z "$WAIT_HOSTS" ]; then
        return 0
    fi

    timeout="${WAIT_TIMEOUT:-30}"

    for entry in $(echo "$WAIT_HOSTS" | tr ',' ' '); do
        host=$(echo "$entry" | cut -d: -f1)
        port=$(echo "$entry" | cut -d: -f2)
        "$SCRIPT_DIR/wait-for-it.sh" "$host" "$port" "$timeout"
    done
}

echo "==> Running shared entrypoint..."
validate_env
wait_for_deps
echo "==> Starting application..."

exec "$@"
