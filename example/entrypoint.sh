#!/bin/sh
set -eu

# entrypoint.sh - Docker entrypoint with proper error handling
#
# Best practices demonstrated:
#   - set -eu: exit on any error (-e), treat unset variables as errors (-u)
#   - Validate required environment variables before starting
#   - Wait for dependent services with retries and backoff
#   - Propagate errors with meaningful exit codes
#   - Use exec to replace shell with app process (proper signal forwarding)

log() {
  echo "[entrypoint] $(date '+%Y-%m-%d %H:%M:%S') $1"
}

log_error() {
  echo "[entrypoint] $(date '+%Y-%m-%d %H:%M:%S') ERROR: $1" >&2
}

# ---------------------------------------------------------------------------
# 1. Validate required environment variables
# ---------------------------------------------------------------------------
validate_env() {
  missing=""
  for var in DB_HOST DB_USER DB_PASSWORD DB_NAME; do
    eval val=\${$var:-}
    if [ -z "$val" ]; then
      missing="$missing $var"
    fi
  done

  if [ -n "$missing" ]; then
    log_error "Missing required environment variables:$missing"
    exit 1
  fi
  log "Environment variables validated."
}

# ---------------------------------------------------------------------------
# 2. Wait for a TCP service to become available
# ---------------------------------------------------------------------------
wait_for_service() {
  host="$1"
  port="$2"
  max_retries="${3:-30}"
  retry_interval="${4:-2}"
  attempt=1

  log "Waiting for $host:$port (max ${max_retries} attempts)..."

  while [ "$attempt" -le "$max_retries" ]; do
    if nc -z "$host" "$port" 2>/dev/null; then
      log "$host:$port is available (attempt $attempt)."
      return 0
    fi
    log "Attempt $attempt/$max_retries: $host:$port not ready. Retrying in ${retry_interval}s..."
    sleep "$retry_interval"
    attempt=$((attempt + 1))
  done

  log_error "$host:$port did not become available after $max_retries attempts."
  exit 1
}

# ---------------------------------------------------------------------------
# 3. Main
# ---------------------------------------------------------------------------
validate_env
wait_for_service "$DB_HOST" "${DB_PORT:-3306}" 30 2

log "Starting application..."

# exec replaces the shell process with the application process.
# This ensures that signals (SIGTERM, SIGINT) are delivered directly
# to the application instead of being caught by the shell.
exec "$@"
