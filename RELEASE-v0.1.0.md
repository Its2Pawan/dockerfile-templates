# dockerfile-templates v0.1.0 — Release Notes

First public release of **dockerfile-templates**: production-shaped Dockerfile base templates — multi-stage builds, pinned base images, non-root users, and healthchecks in every template. Copy a folder, drop in your app, build.

## Features

- Four templates, each with a `Dockerfile`, `.dockerignore`, its own README, and a tiny zero-dependency example app:
  - `python-api` — `python:3.12-slim`, venv builder stage, non-root `app`, stdlib healthcheck, gunicorn/uvicorn-ready; port 8000.
  - `node-api` — `node:20-alpine`, `npm ci --omit=dev`, `NODE_ENV=production`, built-in `node` user; port 3000.
  - `java-lavalink` — `eclipse-temurin:21-jre-jammy`, Lavalink v4 jar stage, `JAVA_OPTS` env, plugins volume, non-root; port 2333.
  - `static-site` — `nginxinc/nginx-unprivileged:1.27-alpine`, UID 101, `/healthz`, cache + security headers; port 8080.
- Healthchecks use the language runtime itself where slim/Alpine bases lack curl/wget (java-lavalink installs curl explicitly; nginx-unprivileged includes wget).
- Checklist validator: `python3 validate.py` verifies pinned `FROM`, non-root `USER`, `HEALTHCHECK`, multi-stage builds, and `.dockerignore`; hadolint can be run additionally.
- Security checklist included: pin by digest, scan images (Docker Scout / Trivy), `--read-only --cap-drop=ALL --security-opt=no-new-privileges` where possible, no secrets in images, pinned dependencies.

## Install

There is no npm/PyPI registry package for this template pack — it is installed by cloning the Git repository (that is the registry-free, intended route):

```bash
git clone https://github.com/Its2Pawan/dockerfile-templates.git
cd dockerfile-templates
git checkout v0.1.0   # pin this release, once the tag exists

cd python-api     # or node-api / java-lavalink / static-site
docker build -t python-api .
docker run --rm -p 8000:8000 python-api
curl http://127.0.0.1:8000/health
```

No Docker handy? The Python and Node examples run directly:

```bash
cd python-api && python3 -m app.main   # http://127.0.0.1:8000/health
cd node-api   && node server.js        # http://127.0.0.1:3000/health
python3 validate.py                    # template checklist
```

## Honest limits

- Templates were authored and checklist-validated on a machine **without Docker installed**, so `docker build` was not executed there. The example apps were run and verified directly with Python/Node. Run one build on your machine before production and open an issue if anything breaks.
- Base images are pinned by version tag, not by digest; pin `image:tag@sha256:<digest>` yourself for fully reproducible builds, and rebuild regularly for base-image CVEs.
- Example apps are zero-dependency placeholders for shape verification — wire in your real dependencies (pinned `requirements.txt` / committed `package-lock.json`) before shipping.
- This is a first `0.1.0` release; templates may still change before `1.0.0`.

## Author

Built by **Pawan Kumar (Its2Pawan)**.

- GitHub: https://github.com/Its2Pawan
- HQ: https://its2pawan.github.io/its2pawan-hq/
- Portfolio: https://its2pawan.us.ci
- Sponsor: https://github.com/sponsors/ALLAY-XD-20

## License

MIT — see `LICENSE` in the repository.
