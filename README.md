# django-rssgenerator

A simple RSS generator created for personal needs: create RSS feeds, manage
items, download linked media locally and browse them in a gallery.

The `rssgenerator` package is a standard reusable Django app. A ready-to-use
Django project is embedded in [`deploy/project/`](deploy/project) and is what
the Docker image runs.

## Quick start with Docker Compose

```sh
cp .env.example .env   # then edit SECRET_KEY / ALLOWED_HOSTS
 docker compose pull && docker compose up -d
```

Then connect to `http://<host>/admin` (create an admin account with
`docker compose exec web python manage.py createsuperuser`).

The stack is split into three services (one process per container):

```
nginx (:80) ──► web (gunicorn :8000)      ─┐
                                            ├─► data volume (/opt/rssgenerator-data: SQLite + local media)
worker (manage.py process_tasks) ─────────┘
```

- `web` — the Django app served by gunicorn
- `worker` — processes the async tasks (media download / thumbnails)
- `nginx` — reverse proxy + static files (`/static/`)

Useful commands:

```sh
docker compose logs -f web          # app logs (stdout)
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py process_tasks   # run tasks manually
docker compose restart worker
docker compose pull && docker compose up -d              # upgrade
```

## Configuration (environment variables)

All configuration is done through environment variables (see
[`.env.example`](.env.example)):

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | *(required if DEBUG=false)* | Django secret key |
| `DEBUG` | `false` | Django debug mode |
| `ALLOWED_HOSTS` | `*` | Comma-separated allowed hosts |
| `DATABASE_URL` | *(empty = SQLite)* | e.g. `postgres://user:pass@db:5432/rssgenerator` |
| `DATABASE_PATH` | `$RSSGENERATOR_DATA_DIR/rssgenerator.sqlite3` | SQLite file path |
| `RSSGENERATOR_DATA_DIR` | `/opt/rssgenerator-data` | Data dir (DB + local media) |
| `RSSGENERATOR_LOCAL_DATA` | `$RSSGENERATOR_DATA_DIR/localData` | Downloaded media |
| `STATIC_ROOT` | `/opt/rssgenerator-static` | collectstatic target |
| `HTTP_PORT` | `80` | Host port published by nginx |
| `IMAGE_TAG` | `latest` | Image tag used by compose |
| `GUNICORN_WORKERS` | `2` | gunicorn worker count |
| `LOG_LEVEL` | `INFO` | Log level (logs go to stdout) |

## Install with pip (no Docker)

The package is not published on PyPI yet; install straight from the git
repository (pin a tag for reproducible deployments):

```sh
python3 -m venv rssgenerator-env
. rssgenerator-env/bin/activate
pip install "git+https://github.com/toony/django-rssgenerator.git@1.14" gunicorn dj-database-url
# or clone the repo and: pip install -r requirements.txt

# Reuse the env-based settings shipped in the repository
# ('rssgenerator' and 'background_task' are already in INSTALLED_APPS):
cp -r deploy/project mysite
cd mysite

export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
export ALLOWED_HOSTS=example.com
export RSSGENERATOR_DATA_DIR=/var/lib/rssgenerator
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser

gunicorn -c deploy/gunicorn.conf.py rssgenerator_project.wsgi:application   # web
python manage.py process_tasks                                              # worker (systemd/cron)
```

Serve `/static/` (i.e. `$STATIC_ROOT`) with your web server (nginx, ...).

A pinned `requirements.txt` is provided for reproducible deployments.

## Local development

### With Docker (recommended — same image as prod/CI)

`docker-compose.override.yml` is applied automatically: hot reload of the
`rssgenerator/` source, Django dev server on :8000, no nginx.

```sh
cp .env.example .env
docker compose up            # http://127.0.0.1:8000/admin
```

Create an admin account once:
`docker compose exec web python manage.py createsuperuser`

Background tasks run in the `worker` service: `docker compose logs -f worker`.

To work on an **existing database / media** (e.g. a copy of production data),
drop them into the git-ignored `./localData/` directory — it is mounted as the
app data dir inside the container:

```sh
mkdir -p localData
cp /path/to/rssgenerator.sqlite3 localData/    # used as the SQLite DB
cp -r /path/to/localData localData/localData    # downloaded media
chmod -R a+rwX localData                        # the container user must be able to write
docker compose up
```

### Without Docker (virtualenv fallback)

```sh
./scripts/dev.sh             # http://127.0.0.1:8000/admin
# Django 2.2 needs Python <= 3.9; on hosts where python3 is newer:
#   PYTHONBIN=python3.10 ./scripts/dev.sh
```

## CI / CD

GitHub Actions workflows (`.github/workflows/`):

- `ci.yml` — on every push/PR: ruff (hard errors), package build (sdist+wheel),
  Django system check + migrations check + collectstatic, multi-arch Docker
  build + container smoke test.
- `docker.yml` — on version tags (`1.13`, `v1.14.0`, ...): builds
  `linux/amd64` + `linux/arm64` images and pushes them to
  `ghcr.io/toony/django-rssgenerator:<tag>` and (mirror)
  `docker.io/toony/rssgenerator:<tag>` (+ `latest`), then scans them with trivy.
  Docker Hub credentials are read from the `DOCKERHUB_USERNAME` /
  `DOCKERHUB_TOKEN` repository secrets.
- `pypi.yml.disabled` — PyPI publishing (trusted publishing via OIDC) is
  prepared but **disabled until the package name is decided** — see
  [ROADMAP.md](ROADMAP.md).

## Migrating from the legacy all-in-one image

The legacy image (`toony/rssgenerator`, built from the old monolithic
Dockerfile with nginx+supervisor+gunicorn in a single container) stored all
its state in `/opt/rssgenerator-data`. The new stack keeps the same default
paths and the same `ALLOWED_HOSTS` variable, so the data volume can be
remounted unchanged:

1. **Backup the data volume** (and keep it untouched):
   ```sh
   docker run --rm -v <your-data-volume>:/data -v "$PWD":/backup \
     alpine tar czf /backup/rssgenerator-data-$(date +%F).tar.gz -C /data .
   # extra safety: logical dump of the database
   docker exec <old-container> python manage.py dumpdata > dumpdata.json
   ```
2. **Generate a stable secret key** and put it in `.env` (the legacy image
   regenerated `SECRET_KEY` at every image rebuild, invalidating sessions;
   fixing it once is an improvement):
   ```sh
   python -c "import secrets; print(secrets.token_hex(32))"   # -> SECRET_KEY in .env
   ```
3. **Stop the old container** but keep it for rollback:
   ```sh
   docker stop rssgenerator && docker rename rssgenerator rssgenerator-old
   ```
4. **Start the new stack with the same data volume** mounted at the same
   path, the same `ALLOWED_HOSTS`, and the same published port:
   ```sh
   cp .env.example .env   # set SECRET_KEY, ALLOWED_HOSTS, HTTP_PORT=80, ...
   # If your data volume is a named Docker volume, make compose reuse it:
   #   volumes: { data: { external: true, name: <your-data-volume> } }
   # If it is a bind mount, point the volume source to the host path instead.
   docker compose pull && docker compose up -d
   ```
   The container entrypoint runs `migrate` and `collectstatic` automatically
   on startup, so the existing database is upgraded in place. No superuser is
   created automatically anymore — your existing admin account keeps working.
5. **Verify**: home page, `/admin` login, an RSS feed, local media, and that
   the `worker` service processes tasks (`docker compose logs -f worker`).
6. **Rollback** if needed: `docker compose down`, then start the old
   container again with the same volume:
   `docker rename rssgenerator-old rssgenerator && docker start rssgenerator`.

## License

GPLv3+ — see [LICENSE](LICENSE).
