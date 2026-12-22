# syntax=docker/dockerfile:1
# Lavalink v4 — Eclipse Temurin 21 JRE, non-root, plugins volume.
# Pin by digest in production: eclipse-temurin:21-jre-jammy@sha256:<digest>
#
# NOTE on getting the jar (pick ONE):
#  A) Download at build time (below) — pin LAVALINK_VERSION and verify the
#     checksum from the GitHub release before trusting it in production.
#  B) COPY a jar you downloaded yourself: replace the RUN curl block with
#       COPY --chown=lavalink:lavalink Lavalink.jar /opt/lavalink/Lavalink.jar
#     Option B is the safer default for production (you control the bytes).

ARG LAVALINK_VERSION=4.0.8

# ---------- fetch ----------
FROM eclipse-temurin:21-jre-jammy AS fetch
ARG LAVALINK_VERSION
WORKDIR /opt/lavalink
# curl is not in the JRE image by default; install only in this stage.
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl ca-certificates \
 && curl -fsSL -o Lavalink.jar \
      "https://github.com/lavalink-devs/Lavalink/releases/download/${LAVALINK_VERSION}/Lavalink.jar" \
 && rm -rf /var/lib/apt/lists/*
# TODO(production): verify sha256 of Lavalink.jar against the release page.

# ---------- runtime ----------
FROM eclipse-temurin:21-jre-jammy AS runtime
ENV JAVA_OPTS="-Xms256m -Xmx512m -XX:+UseG1GC" \
    SERVER_PORT=2333
RUN groupadd --system lavalink \
 && useradd --system --gid lavalink --home /opt/lavalink lavalink \
 && apt-get update \
 && apt-get install -y --no-install-recommends curl \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/lavalink
COPY --from=fetch --chown=lavalink:lavalink /opt/lavalink/Lavalink.jar ./Lavalink.jar
COPY --chown=lavalink:lavalink application.yml ./application.yml
# Plugins (e.g. InstaLink, YouTube source) live here; mount a volume so
# they survive image rebuilds:  -v lavalink-plugins:/opt/lavalink/plugins
RUN mkdir -p /opt/lavalink/plugins /opt/lavalink/logs \
 && chown -R lavalink:lavalink /opt/lavalink
VOLUME ["/opt/lavalink/plugins"]
USER lavalink
EXPOSE 2333
# Lavalink needs auth for /version; a bare TCP/HTTP probe still proves the
# JVM is up. curl is installed above for this; wget is NOT in temurin.
HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
  CMD curl -sf -o /dev/null "http://127.0.0.1:${SERVER_PORT}/" || test $? -eq 22
ENTRYPOINT ["sh", "-c", "exec java $JAVA_OPTS -jar /opt/lavalink/Lavalink.jar"]
