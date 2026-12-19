# Multi-stage build:
#   - builder: installs the app + its dependencies into a venv
#   - final:   slim runtime image, non-root user, no build toolchain
#
# The version is injected at build time (setuptools_scm cannot see .git
# inside the build context):
#   docker build --build-arg SETUPTOOLS_SCM_PRETEND_VERSION=1.13 .

ARG PYTHON_IMAGE=python:3.13-slim-trixie

FROM ${PYTHON_IMAGE} AS builder

ARG SETUPTOOLS_SCM_PRETEND_VERSION=dev
ENV SETUPTOOLS_SCM_PRETEND_VERSION=${SETUPTOOLS_SCM_PRETEND_VERSION}

WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY pyproject.toml MANIFEST.in README.md LICENSE ./
COPY rssgenerator ./rssgenerator

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir . \
    && pip install --no-cache-dir gunicorn==27.0.1 dj-database-url==3.1.2


FROM ${PYTHON_IMAGE} AS final

# libmagic1 is required at runtime by python-magic.
# apt-get upgrade keeps the base OS packages patched: without it, the image
# accumulates known CVEs (flagged by the Trivy scan in the Docker workflow)
# as the base image ages between rebuilds.
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get upgrade -y \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends libmagic1 \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system rssgenerator \
    && useradd --system --gid rssgenerator --home /app rssgenerator

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY --from=builder /opt/venv /opt/venv

WORKDIR /app
COPY --chown=rssgenerator:rssgenerator deploy/project/ ./
COPY --chown=rssgenerator:rssgenerator deploy/gunicorn.conf.py ./gunicorn.conf.py
COPY --chown=rssgenerator:rssgenerator deploy/entrypoint.sh ./entrypoint.sh

RUN chmod +x /app/entrypoint.sh \
    && mkdir -p /opt/rssgenerator-data /opt/rssgenerator-static \
    && chown -R rssgenerator:rssgenerator /app /opt/rssgenerator-data /opt/rssgenerator-static

USER rssgenerator

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import sys, urllib.request; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/admin/login/').status == 200 else 1)"

ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["gunicorn", "-c", "/app/gunicorn.conf.py", "rssgenerator_project.wsgi:application"]
