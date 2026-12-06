# Roadmap & deferred decisions

This file tracks work items and open decisions that are intentionally
postponed. Nothing here is blocking the current deployment modernization.

## Open decisions

- [ ] **PyPI publication & package name** — workflow
  `.github/workflows/pypi.yml.disabled` is ready (trusted publishing via
  OIDC) but inactive. Blocked on choosing the package name:
  `django-rssgenerator` looks free on PyPI but is generic; alternatives:
  `django-rssgenerator-app`, `rssgenerator-django`, ...
  To publish later: rename the workflow to `pypi.yml`, register the trusted
  publisher on PyPI (project name = chosen name, owner `toony`, repo
  `django-rssgenerator`, workflow `pypi.yml`), then create a GitHub release.
  → discuss in a public GitHub issue to gather opinions.
- [ ] **Docker Hub mirror: keep or drop?** — images are pushed to GHCR
  (primary) and mirrored to `docker.io/toony/rssgenerator` (legacy pulls keep
  working). Dropping the mirror = remove the login step + the second image in
  `docker.yml` + the `DOCKERHUB_*` secrets. Decide after a few releases.
- [ ] **Legacy all-in-one image deprecation** — announce in the README/release
  notes that the old monolithic image (nginx+supervisor in one container) is
  deprecated in favor of the compose stack, and drop its build instructions.

## Deferred code work (app itself, Django 2.2 kept for now)

- [ ] **Upgrade Django 2.2 (EOL 2022-04) → 4.2 LTS or 5.x** — implies replacing
  `django.conf.urls.url` with `re_path`/`path` in `rssgenerator/urls.py`,
  checking `django-background-tasks` compat, and re-running the full test pass.
- [ ] **Re-enable TLS verification in `rssgenerator/tasks.py`**
  (`ssl.CERT_NONE` today) — security fix, ideally with a setting to override.
- [ ] **Real test suite** — CI currently runs system check + migrations check +
  collectstatic + container smoke test. Add Django `TestCase`s for the main
  views/models.
- [ ] **Progressively enable more ruff rules** — currently limited to `E9,F821`
  so the legacy code stays untouched.
- [ ] **Whitenoise** to serve static files from the app itself (would remove
  the nginx static volume); or keep nginx. Decide with real usage feedback.
- [ ] **PostgreSQL in production** — `DATABASE_URL` is already supported by
  the embedded project settings; validate on a real instance.
- [ ] **Observability** — structured logs, optional Sentry, uptime check on the
  healthcheck endpoint.

## Done in the build modernization (branch `chore/modernize-build`)

- [x] `pyproject.toml` + version from git tags (setuptools_scm)
- [x] Multi-stage Dockerfile, non-root, healthcheck, env-based config
- [x] web/worker/nginx split via docker-compose (+ dev override)
- [x] GitHub Actions CI (lint/build/check/docker smoke test)
- [x] GHCR + Docker Hub image publishing on tags, multi-arch, trivy scan
- [x] Migration guide from the legacy image (same data volume, same env vars)
- [x] Local dev: `scripts/dev.sh` (venv) and compose override (hot reload)
