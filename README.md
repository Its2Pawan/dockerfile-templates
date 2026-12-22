# dockerfile-templates

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-templates-2496ED?logo=docker&logoColor=white)](#templates)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](python-api/)
[![Node 20](https://img.shields.io/badge/Node-20-339933?logo=node.js&logoColor=white)](node-api/)
[![Java 21](https://img.shields.io/badge/Java-21-ED8B00?logo=openjdk&logoColor=white)](java-lavalink/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](#contributing)

Production-shaped Dockerfile base templates by
[Its2Pawan](https://github.com/Its2Pawan) — multi-stage builds, pinned
base images, non-root users, and healthchecks in every template. Copy a
folder, drop in your app, build.

**Keywords:** docker, dockerfile, docker-templates, multi-stage-build,
python, fastapi, gunicorn, uvicorn, node, express, java, lavalink,
temurin, nginx, static-site, devops, containers, healthcheck, non-root

## Templates

| Template | Base image | Highlights | Port |
|---|---|---|---|
| [python-api](python-api/) | `python:3.12-slim` | venv builder stage, non-root `app`, stdlib healthcheck, gunicorn/uvicorn-ready | 8000 |
| [node-api](node-api/) | `node:20-alpine` | `npm ci --omit=dev`, `NODE_ENV=production`, built-in `node` user | 3000 |
| [java-lavalink](java-lavalink/) | `eclipse-temurin:21-jre-jammy` | Lavalink v4 jar stage, `JAVA_OPTS` env, plugins volume, non-root | 2333 |
| [static-site](static-site/) | `nginxinc/nginx-unprivileged:1.27-alpine` | UID 101, `/healthz`, cache + security headers | 8080 |

Every template folder contains a `Dockerfile`, `.dockerignore`, its own
README, and a tiny example app that runs with **zero dependencies** —
so you can verify the shape before wiring in your real code.

## Quickstart

```bash
git clone https://github.com/Its2Pawan/dockerfile-templates.git
cd dockerfile-templates/python-api     # or node-api / java-lavalink / static-site
docker build -t python-api .
docker run --rm -p 8000:8000 python-api
curl http://127.0.0.1:8000/health
```

No Docker handy? The Python and Node examples run directly:

```bash
cd python-api && python3 -m app.main   # http://127.0.0.1:8000/health
cd node-api   && node server.js        # http://127.0.0.1:3000/health
```

## Prebuilt images (GHCR)

The [build workflow](.github/workflows/build.yml) builds every template
and publishes it to the GitHub Container Registry:

```bash
docker pull ghcr.io/its2pawan/python-api:latest
docker pull ghcr.io/its2pawan/node-api:latest
docker pull ghcr.io/its2pawan/java-lavalink:latest
docker pull ghcr.io/its2pawan/static-site:latest
```

Run one directly (example apps, zero dependencies):

```bash
docker run --rm -p 8000:8000 ghcr.io/its2pawan/python-api:latest
curl http://127.0.0.1:8000/health

docker run --rm -p 3000:3000 ghcr.io/its2pawan/node-api:latest
curl http://127.0.0.1:3000/health

docker run --rm -p 8080:8080 ghcr.io/its2pawan/static-site:latest
curl http://127.0.0.1:8080/healthz

# Lavalink needs your application.yml (set a real password first):
docker run --rm -p 2333:2333 \
  -v "$PWD/java-lavalink/application.yml:/opt/lavalink/application.yml:ro" \
  ghcr.io/its2pawan/java-lavalink:latest
```

Tags: `latest` on every publish, the git tag on `v*` releases
(e.g. `:v1.0.0`), and `sha-<short>` for pinning an exact build.

> **Honesty note:** these `docker pull` commands only work **after** the
> build workflow has run successfully at least once on GitHub and the
> packages are public (next step). Before that first run, build locally
> with the Quickstart above — the images do not exist yet.

### Maintainer: make the GHCR packages public

The first publish can land as **private**, which makes `docker pull`
fail for everyone else with `denied` / `manifest unknown`. After the
first successful workflow run, for **each** of the four packages:

1. Open https://github.com/Its2Pawan?tab=packages and click the package
   (`python-api`, `node-api`, `java-lavalink`, `static-site`).
2. **Package settings** (right side) → **Danger Zone** →
   **Change visibility** → **Public** → confirm by typing the package
   name.
3. Verify from a machine that is not logged in to GHCR:
   `docker pull ghcr.io/its2pawan/python-api:latest`

Visibility is a one-time manual step per package; later workflow runs
keep publishing to the same public package.

## Validate the templates

```bash
python3 validate.py    # checklist: pinned FROM, non-root USER,
                       # HEALTHCHECK, multi-stage, .dockerignore
```

If you have [hadolint](https://github.com/hadolint/hadolint), run it too:
`hadolint */Dockerfile`.

> **Honesty note:** these templates were authored and checklist-validated
> on a machine **without Docker installed**, so `docker build` was not
> executed there. The example apps were run and verified directly with
> Python/Node. Please run one build on your machine before production —
> and open an issue if anything breaks. (Once pushed, the build workflow
> above also builds all four images on GitHub's runners on every push
> and PR, so a broken Dockerfile fails CI instead of your deploy.)

## Security checklist

- [ ] **Pin base images by digest** (`image:tag@sha256:<digest>`) so a
      moved tag can't change your build silently.
- [ ] **Scan images** before deploy: `docker scout cves <image>` or
      [Trivy](https://github.com/aquasecurity/trivy)
      (`trivy image <image>`); rebuild on base-image CVEs.
- [ ] Run as **non-root** (all templates here do) and add
      `--read-only --cap-drop=ALL --security-opt=no-new-privileges`
      where your app allows it.
- [ ] **No secrets in images** — pass config via env vars / secret
      mounts; keep `.env` in `.dockerignore` (already done).
- [ ] Pin dependency versions (`requirements.txt`, `package-lock.json`)
      and verify downloaded artifacts (e.g. the Lavalink jar checksum).
- [ ] Keep base images updated; rebuild regularly even if your code
      didn't change.

## FAQ

**Why multi-stage for tiny apps?**
Build tools, caches and dev dependencies stay in the builder stage; the
runtime image is smaller and has a smaller attack surface.

**Why not `latest` tags?**
`latest` changes under you. These templates pin a version tag; pinning
the digest too (see checklist) makes builds fully reproducible.

**My app needs curl/wget for the healthcheck — is it there?**
Slim/Alpine/Temurin bases don't ship them. The Python/Node templates
healthcheck with the language runtime itself; java-lavalink installs
curl explicitly; nginx-unprivileged includes wget. Prefer runtime
probes over adding packages.

**How do I add my real dependencies?**
Python: pin them in `requirements.txt`, switch `CMD` to
gunicorn/uvicorn (examples commented in the Dockerfile). Node: just
`npm install <pkg>` and commit the lockfile — `npm ci` picks it up.

## Contributing

Issues and PRs welcome — new templates (Go, Rust, PHP…) should follow
the same rules: pinned base, multi-stage where it helps, non-root,
healthcheck, `.dockerignore`, zero-dep example, own README.

## More from Its2Pawan

- GitHub: https://github.com/Its2Pawan
- Portfolio: https://its2pawan.us.ci
- InstaLink (Lavalink plugin): https://github.com/Its2Pawan/InstaLink
- Noor (Discord music bot): https://github.com/Its2Pawan

## Sponsor

If these templates saved you time, consider supporting the work:
GitHub Sponsors via https://github.com/Its2Pawan — or just star the
repo ⭐, it genuinely helps.

## License

[MIT](LICENSE) © Pawan Kumar (Its2Pawan)
