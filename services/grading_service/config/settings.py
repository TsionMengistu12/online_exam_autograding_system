import os
from datetime import timedelta

RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "rabbitmq")

RABBITMQ_USER = os.environ.get(
    "RABBITMQ_DEFAULT_USER",
    "exam_app",
)

RABBITMQ_PASSWORD = os.environ.get(
    "RABBITMQ_DEFAULT_PASS",
    "",
)

RABBITMQ_EXCHANGE = "exam.events"
RABBITMQ_NOTIFICATION_QUEUE = os.environ.get(
    "RABBITMQ_NOTIFICATION_QUEUE", "notification.events"
)
RABBITMQ_REPORTING_QUEUE = os.environ.get(
    "RABBITMQ_REPORTING_QUEUE", "reporting.events"
)
RABBITMQ_URL = os.environ.get("RABBITMQ_URL", "")
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "local-grading-secret")

DEBUG = os.environ.get("DEBUG", "False") == "True"

ALLOWED_HOSTS = os.environ.get(
    "ALLOWED_HOSTS", "localhost,127.0.0.1,grading-service"
).split(",")

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "rest_framework",
    "drf_spectacular",
    "drf_spectacular_sidecar",
    "grading",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {"context_processors": []},
    }
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DB_NAME", "grading_db"),
        "USER": os.environ.get("DB_USER", "exam_admin"),
        "PASSWORD": os.environ.get("DB_PASSWORD", ""),
        "HOST": os.environ.get("DB_HOST", "postgres"),
        "PORT": os.environ.get("DB_PORT", "5432"),
    }
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTStatelessUserAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "SIGNING_KEY": SECRET_KEY,
}

INTERNAL_SERVICE_KEY = os.environ.get("INTERNAL_SERVICE_KEY", "")
EXAM_SERVICE_URL = os.environ.get("EXAM_SERVICE_URL", "http://exam-service:8003")

REST_FRAMEWORK["DEFAULT_SCHEMA_CLASS"] = "config.schema.ServiceAutoSchema"
SPECTACULAR_SETTINGS = {
    "TITLE": "Grading Service API",
    "DESCRIPTION": "Automatic grading and student result retrieval.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SWAGGER_UI_DIST": "SIDECAR",
    "SWAGGER_UI_FAVICON_HREF": "SIDECAR",
    "REDOC_DIST": "SIDECAR",
}
