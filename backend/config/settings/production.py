import os
from urllib.parse import unquote

from .base import *  # noqa: F401, F403

DEBUG = False

# Render / reverse-proxy HTTPS termination
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True

SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "true").lower() == "true"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = False
SESSION_COOKIE_SAMESITE = os.environ.get("SESSION_COOKIE_SAMESITE", "None")
CSRF_COOKIE_SAMESITE = os.environ.get("CSRF_COOKIE_SAMESITE", "None")
REFRESH_COOKIE_SAMESITE = os.environ.get("REFRESH_COOKIE_SAMESITE", "None")
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True

# Static files via WhiteNoise
if "whitenoise.middleware.WhiteNoiseMiddleware" not in MIDDLEWARE:
    sec_idx = MIDDLEWARE.index("django.middleware.security.SecurityMiddleware")
    MIDDLEWARE.insert(sec_idx + 1, "whitenoise.middleware.WhiteNoiseMiddleware")

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# Supabase / Render PostgreSQL (supports DATABASE_URL or POSTGRES_* env vars with SSL)
_db_url = os.environ.get("DATABASE_URL", "").strip()
if _db_url:
    _scheme_rest = _db_url.split("://", 1)[-1]
    _userinfo, _hostinfo = _scheme_rest.rsplit("@", 1)
    _user, _password = (_userinfo.split(":", 1) + [""])[:2]
    _hostport, _dbname = (_hostinfo.split("/", 1) + ["postgres"])[:2]
    _dbname = _dbname.split("?", 1)[0] or "postgres"
    _host, _port = (_hostport.rsplit(":", 1) + ["5432"])[:2]
    DATABASES["default"] = {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": unquote(_dbname),
        "USER": unquote(_user),
        "PASSWORD": unquote(_password),
        "HOST": _host,
        "PORT": _port or "5432",
        "CONN_MAX_AGE": 60,
        "OPTIONS": {
            "sslmode": os.environ.get("POSTGRES_SSLMODE", "require"),
        },
    }
else:
    DATABASES["default"]["CONN_MAX_AGE"] = 60
    DATABASES["default"]["OPTIONS"] = {
        "sslmode": os.environ.get("POSTGRES_SSLMODE", "require"),
    }
