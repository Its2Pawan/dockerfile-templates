# java-lavalink

Lavalink v4 on Eclipse Temurin 21 JRE: jar fetched in a throwaway stage,
non-root `lavalink` user, JVM flags via `JAVA_OPTS`, plugins on a volume.

## Build & run

```bash
# 1. Edit application.yml — set a real password first!
docker build -t lavalink .
docker run -d --name lavalink \
  -p 2333:2333 \
  -v lavalink-plugins:/opt/lavalink/plugins \
  -e JAVA_OPTS="-Xms512m -Xmx1g -XX:+UseG1GC" \
  lavalink
docker logs -f lavalink
curl -H "Authorization: change-me-please" http://127.0.0.1:2333/version
```

## Notes

- **Jar source:** the build downloads `Lavalink.jar` for the pinned
  `LAVALINK_VERSION` (override with `--build-arg LAVALINK_VERSION=x.y.z`).
  For production, download + checksum-verify the jar yourself and `COPY`
  it instead — instructions are commented in the Dockerfile.
- **Plugins:** drop plugin jars into the `lavalink-plugins` volume and
  declare them under `lavalink.plugins` in `application.yml`, then
  restart the container.
- **Healthcheck:** Temurin images ship neither curl nor wget; this
  template installs curl in the runtime stage for the probe. Any HTTP
  response (even 401) proves the JVM is accepting connections.
- **Memory:** keep `-Xmx` below your container memory limit, or set both
  together (`--memory=1g` + `-Xmx768m`).
- Never expose port 2333 publicly without a strong password — anyone
  with it can make your server fetch arbitrary audio.
