from pathlib import Path
from secrets import token_urlsafe

ROOT = Path(__file__).resolve().parent
SECRET_KEY = token_urlsafe(48)
DEBUG = True  # Local demonstration only. Bind to loopback.
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
INSTALLED_APPS = ["django.contrib.staticfiles", "crew"]
MIDDLEWARE = ["django.middleware.csrf.CsrfViewMiddleware"]
ROOT_URLCONF = "crew.views"
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3",
                         "NAME": ROOT / "demo.sqlite3",
                         "OPTIONS": {"transaction_mode": "IMMEDIATE"}}}
TIME_ZONE = "Asia/Colombo"
STATIC_URL = "/static/"
STATICFILES_DIRS = [ROOT / "static"]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
