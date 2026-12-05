"""Local development. DEBUG on, permissive hosts, verbose errors."""

from .base import *  # noqa: F401,F403

DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]", "0.0.0.0", "*"]

# Show emails in the console instead of sending them.
MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    },
}

INTERNAL_IPS = ["127.0.0.1"]

# Flutter web dev serves from a random localhost port, so allow all origins
# locally. Production must list explicit origins (see prod.py).
CORS_ALLOW_ALL_ORIGINS = True

# WhiteNoise still serves static files locally so the built CSS is picked up
# even with DEBUG on.
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}
