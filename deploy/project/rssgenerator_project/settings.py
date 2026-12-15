"""
Settings of the embedded rssgenerator Django project.

Everything is configured through environment variables (12-factor app):

  SECRET_KEY              (required when DEBUG=false) Django secret key
  DEBUG                   "true"/"false" (default: false)
  ALLOWED_HOSTS           comma-separated list (default: *)
  DATABASE_URL            e.g. postgres://user:pass@host:5432/dbname
                          (default: SQLite at $DATABASE_PATH or
                           $RSSGENERATOR_DATA_DIR/rssgenerator.sqlite3)
  DATABASE_PATH           SQLite file path (overrides the default above)
  RSSGENERATOR_DATA_DIR   base directory for app data
                          (default: /opt/rssgenerator-data)
  RSSGENERATOR_LOCAL_DATA directory where downloaded media are stored
                          (default: $RSSGENERATOR_DATA_DIR/localData)
  STATIC_ROOT             collectstatic target (default: /opt/rssgenerator-static)
  TIME_ZONE               (default: Europe/Paris)
  LOG_LEVEL               (default: INFO)

The defaults intentionally match the paths used by the legacy all-in-one
Docker image, so an existing data volume can be remounted as-is.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def env_bool(name, default=False):
    return os.environ.get(name, str(default)).strip().lower() in ('1', 'true', 'yes', 'on')


def env_list(name, default=None):
    value = os.environ.get(name)
    if not value:
        return list(default or [])
    return [item.strip() for item in value.split(',') if item.strip()]


DEBUG = env_bool('DEBUG', False)

SECRET_KEY = os.environ.get('SECRET_KEY')
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = 'dev-only-insecure-secret-key'
    else:
        from django.core.exceptions import ImproperlyConfigured
        raise ImproperlyConfigured(
            'The SECRET_KEY environment variable must be set when DEBUG is false.'
        )

# Legacy behaviour: default to '*' (the old image did the same when the
# variable was empty). Always allow localhost for container healthchecks.
ALLOWED_HOSTS = env_list('ALLOWED_HOSTS', ['*']) + ['127.0.0.1', 'localhost']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rssgenerator',
    'background_task',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'rssgenerator_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'rssgenerator_project.wsgi.application'

DATA_DIR = os.environ.get('RSSGENERATOR_DATA_DIR', '/opt/rssgenerator-data')

# The app stores its SQLite DB (by default) and downloaded media under
# DATA_DIR: make sure it exists (no-op when already there, e.g. mounted volume)
os.makedirs(DATA_DIR, exist_ok=True)

DATABASE_URL = os.environ.get('DATABASE_URL', '')
if DATABASE_URL:
    import dj_database_url
    DATABASES = {'default': dj_database_url.parse(DATABASE_URL, conn_max_age=600)}
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': os.environ.get(
                'DATABASE_PATH',
                os.path.join(DATA_DIR, 'rssgenerator.sqlite3'),
            ),
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = os.environ.get('TIME_ZONE', 'Europe/Paris')
USE_I18N = True
USE_TZ = True

# Keep the historical primary-key type so upgrading Django does not alter
# the existing database schema (no BigAutoField migration on existing installs)
DEFAULT_AUTO_FIELD = 'django.db.models.AutoField'

STATIC_URL = '/static/'
STATIC_ROOT = os.environ.get('STATIC_ROOT', '/opt/rssgenerator-static')

# Application-specific settings
RSSGENERATOR_LOCAL_DATA = os.environ.get(
    'RSSGENERATOR_LOCAL_DATA',
    os.path.join(DATA_DIR, 'localData'),
)

# Use only TemporaryFileUploadHandler for uploaded files (legacy behaviour,
# avoids memory pressure on large media uploads)
FILE_UPLOAD_HANDLERS = (
    'django.core.files.uploadhandler.TemporaryFileUploadHandler',
)

ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'toony.github@chezouam.net')
ADMINS = [('Anthony Prades', ADMIN_EMAIL)] if ADMIN_EMAIL else []
MANAGERS = ADMINS
SERVER_EMAIL = os.environ.get('SERVER_EMAIL', 'rssgenerator@localhost')

# 12-factor: log to stdout/stderr, collected by `docker logs` / journald
LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'app': {
            'format': '%(asctime)s [%(levelname)-8s] (%(module)s.%(funcName)s) %(message)s',
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'app',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': LOG_LEVEL,
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': LOG_LEVEL,
            'propagate': False,
        },
    },
}
