"""Production settings. Every value that must be secret comes from the env."""

from .base import *  # noqa: F401,F403
from .base import env, env_bool

DEBUG = False

# Fail loudly rather than booting with the insecure default key.
if SECRET_KEY.startswith("django-insecure"):  # noqa: F405
    raise RuntimeError("Set DJANGO_SECRET_KEY in the environment for production.")
if len(SECRET_KEY.encode("utf-8")) < 32:  # noqa: F405
    raise RuntimeError("DJANGO_SECRET_KEY must be at least 32 bytes for production.")

ALLOWED_HOSTS = env("DJANGO_ALLOWED_HOSTS", "localhost").split(",")  # noqa: F405

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in env("DJANGO_CSRF_TRUSTED_ORIGINS", SITE_URL).split(",")  # noqa: F405
    if origin.strip()
]

# --- Security -------------------------------------------------------------
SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", True)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# --- CORS (Flutter app) ---------------------------------------------------
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in env("CORS_ALLOWED_ORIGINS", "").split(",")  # noqa: F405
    if origin.strip()
]
CORS_ALLOW_ALL_ORIGINS = False

# --- Storage --------------------------------------------------------------
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# --- Email ----------------------------------------------------------------
MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
        "HOST": env("EMAIL_HOST", ""),
        "PORT": int(env("EMAIL_PORT", "587")),
        "USERNAME": env("EMAIL_HOST_USER", ""),
        "PASSWORD": env("EMAIL_HOST_PASSWORD", ""),
        "USE_TLS": env_bool("EMAIL_USE_TLS", True),
    },
}

# --- Logging --------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {"class": "logging.StreamHandler"},
    },
    "root": {"handlers": ["console"], "level": "INFO"},
}
