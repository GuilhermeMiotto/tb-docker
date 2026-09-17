# =============================================================================
# Dockerfile - Error Handling Best Practices
#
# Key patterns demonstrated:
#   1. Multi-stage build to reduce final image size
#   2. Non-root user for security
#   3. HEALTHCHECK instruction for container self-monitoring
#   4. tini as PID 1 for proper signal forwarding and zombie reaping
#   5. Explicit error handling in RUN commands
#   6. .dockerignore to avoid leaking secrets or unnecessary files
# =============================================================================

# ---------------------------------------------------------------------------
# Stage 1: Install dependencies
# ---------------------------------------------------------------------------
FROM node:20-alpine AS deps

WORKDIR /app

# Copy only package files first (layer caching optimisation)
COPY app/package.json app/package-lock.json* ./

# Install production dependencies only.
# The || block ensures a clear error message if installation fails,
# rather than continuing silently with missing dependencies.
RUN npm install --omit=dev 2>&1 || { echo "ERROR: npm install failed"; exit 1; }

# ---------------------------------------------------------------------------
# Stage 2: Production image
# ---------------------------------------------------------------------------
FROM node:20-alpine

# Install tini for proper PID 1 behaviour (signal forwarding + zombie reaping)
# and netcat for the entrypoint health-wait script.
# Fail fast if apk add fails.
RUN apk add --no-cache tini netcat-openbsd \
    || { echo "ERROR: failed to install runtime dependencies"; exit 1; }

WORKDIR /app

# Create a non-root user. Running as root inside a container is a security
# risk - if the process is compromised the attacker has full host access
# when user namespaces are not configured.
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Copy built dependencies and application code
COPY --from=deps /app/node_modules ./node_modules
COPY app/ ./

# Copy and validate entrypoint script
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh \
    && sh -n /usr/local/bin/entrypoint.sh \
    || { echo "ERROR: entrypoint.sh has syntax errors"; exit 1; }

# Switch to non-root user
USER appuser

# Expose the application port (documentation + tooling hint)
EXPOSE 3000

# HEALTHCHECK tells Docker how to test whether the container is still working.
# If the check fails, Docker marks the container as "unhealthy" and
# orchestrators (Compose, Swarm, Kubernetes) can act on it.
HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=3 \
    CMD ["node", "healthcheck.js"]

# Use tini as PID 1. Without it, Node.js runs as PID 1 and does NOT
# forward signals (SIGTERM, SIGINT) by default, causing containers to
# hang for the full stop timeout (usually 10s) before being killed.
ENTRYPOINT ["tini", "--", "entrypoint.sh"]
CMD ["node", "server.js"]
