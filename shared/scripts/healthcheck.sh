#!/bin/sh

# Generic HTTP healthcheck script used by all services.
# Exits 0 when the health endpoint returns HTTP 200, 1 otherwise.
#
# Environment variables:
#   HEALTHCHECK_PORT - port to check (default: 3000)
#   HEALTHCHECK_PATH - URL path to check (default: /health)

PORT="${HEALTHCHECK_PORT:-3000}"
PATH_CHECK="${HEALTHCHECK_PATH:-/health}"

wget -qO /dev/null "http://localhost:${PORT}${PATH_CHECK}" 2>/dev/null || exit 1
