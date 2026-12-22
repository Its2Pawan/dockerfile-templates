# static-site

Static site on `nginxinc/nginx-unprivileged`: runs as UID 101 (never
root), listens on 8080, `/healthz` endpoint for the healthcheck.

## Build & run

```bash
docker build -t static-site .
docker run --rm -p 8080:8080 static-site
curl http://127.0.0.1:8080/healthz
```

## Notes

- Put your built site (Vite/React/Hugo output…) into `site/`, or add a
  builder stage and `COPY --from=builder` the dist folder.
- SPA routing? Change `try_files` in `nginx.conf` to
  `try_files $uri /index.html;`.
- Behind a reverse proxy, terminate TLS there; this image serves plain
  HTTP on 8080 by design.
