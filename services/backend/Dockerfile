# Backend API service.
# Stage 1: shared base - installs common packages, scripts, non-root user.
# Stage 2: deps     - installs npm dependencies.
# Stage 3: prod     - copies deps + source for the final image.

FROM node:20-alpine AS base
RUN apk add --no-cache wget netcat-openbsd
RUN addgroup -S appgroup && adduser -S appuser -G appgroup
COPY shared/scripts /usr/local/bin/shared/
RUN chmod +x /usr/local/bin/shared/*.sh

FROM base AS deps
WORKDIR /app
COPY services/backend/package*.json ./
RUN npm ci --omit=dev

FROM base AS production
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY services/backend/src ./src
COPY services/backend/package.json ./

ENV HEALTHCHECK_PORT=3001
EXPOSE 3001

HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=3 \
    CMD /usr/local/bin/shared/healthcheck.sh

ENTRYPOINT ["/usr/local/bin/shared/entrypoint.sh"]
USER appuser
CMD ["node", "src/index.js"]
