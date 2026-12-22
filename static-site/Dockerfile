# syntax=docker/dockerfile:1
# Static site — nginx unprivileged (runs as UID 101, listens on 8080).
# Pin by digest in production: nginxinc/nginx-unprivileged:1.27-alpine@sha256:<digest>
FROM nginxinc/nginx-unprivileged:1.27-alpine AS runtime
COPY --chown=101:101 nginx.conf /etc/nginx/conf.d/default.conf
COPY --chown=101:101 site/ /usr/share/nginx/html/
USER 101
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:8080/healthz || exit 1
