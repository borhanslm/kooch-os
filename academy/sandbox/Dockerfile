# Practice environment. Any Debian-based image works as BASE; only the default has been tested.
ARG BASE=node:24-bookworm-slim
FROM ${BASE}
COPY setup.sh sudo-shim /opt/kooch/
RUN bash /opt/kooch/setup.sh
CMD ["sleep", "infinity"]
