from .settings import *  # import base

DEBUG = False
ALLOWED_HOSTS = ["talentie.pythonanywhere.com"]
CSRF_TRUSTED_ORIGINS = ["https://talentie.pythonanywhere.com"]

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 0

TIME_ZONE = "America/Paramaribo"
USE_TZ = True

import os
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "CHANGE-ME")

