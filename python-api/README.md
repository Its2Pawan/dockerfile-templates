# python-api

Multi-stage Python 3.12 API image: venv built in a builder stage, slim
runtime, non-root `app` user, stdlib healthcheck (no curl needed).

## Build & run

```bash
docker build -t python-api .
docker run --rm -p 8000:8000 python-api
curl http://127.0.0.1:8000/health
```

## Without Docker

```bash
python3 -m app.main          # PORT=8000 by default
```

## Going real

- Pin deps in `requirements.txt` (exact versions), then swap the `CMD`
  for gunicorn (WSGI) or uvicorn (ASGI) — both examples are commented
  in the Dockerfile.
- Pin the base image by digest for reproducible builds:
  `python:3.12-slim@sha256:<digest>` (get it via
  `docker buildx imagetools inspect python:3.12-slim`).
- Config via env vars only; never bake secrets into the image.
