# node-api

Multi-stage Node 20 (Alpine) API image: `npm ci --omit=dev` in a deps
stage, `NODE_ENV=production`, built-in non-root `node` user, healthcheck
via Node's global `fetch` (no curl/wget needed in Alpine).

## Build & run

```bash
docker build -t node-api .
docker run --rm -p 3000:3000 node-api
curl http://127.0.0.1:3000/health
```

## Without Docker

```bash
node server.js               # PORT=3000 by default
```

## Going real

- Commit `package-lock.json`; `npm ci` fails without it (by design —
  reproducible installs only).
- Add deps normally (`npm install express`), rebuild; devDependencies
  stay out of the final image.
- Pin the base by digest: `node:20-alpine@sha256:<digest>`.
- Alpine + native modules (bcrypt, sharp…) may need build tools in the
  deps stage (`apk add --no-cache python3 make g++`) — or switch the
  base to `node:20-slim` (Debian) if musl causes trouble.
