from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'dev-secret-key')
DEBUG = os.getenv('DJANGO_DEBUG', 'True').lower() == 'true'
ALLOWED_HOSTS = os.getenv('DJANGO_ALLOWED_HOSTS', '*').split(',')
CSRF_TRUSTED_ORIGINS = [origin for origin in os.getenv('DJANGO_CSRF_TRUSTED_ORIGINS', '').split(',') if origin]

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'drf_spectacular',
    'apps.fuel',
    'apps.routing',
    'apps.optimization',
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

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = os.getenv('DJANGO_SECURE_SSL_REDIRECT', 'True').lower() == 'true'
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(os.getenv('DJANGO_SECURE_HSTS_SECONDS', '31536000'))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

ROOT_URLCONF = 'config.urls'
TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [],
    'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.debug',
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
    ]},
}]
WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

DATABASES = {
    'default': {
        'ENGINE': os.getenv('DB_ENGINE', 'django.db.backends.sqlite3'),
        'NAME': os.getenv('DB_NAME', BASE_DIR / 'db.sqlite3'),
        'USER': os.getenv('DB_USER', ''),
        'PASSWORD': os.getenv('DB_PASSWORD', ''),
        'HOST': os.getenv('DB_HOST', ''),
        'PORT': os.getenv('DB_PORT', ''),
    }
}

REDIS_URL = os.getenv('REDIS_URL', 'redis://redis:6379/1')
CACHES = {
    'default': {
        'BACKEND': os.getenv('CACHE_BACKEND', 'django.core.cache.backends.locmem.LocMemCache'),
        'LOCATION': os.getenv('CACHE_LOCATION', 'fuel-route-cache'),
    }
}
if os.getenv('CACHE_BACKEND') == 'django_redis.cache.RedisCache':
    CACHES['default']['LOCATION'] = REDIS_URL
    CACHES['default']['OPTIONS'] = {'CLIENT_CLASS': 'django_redis.client.DefaultClient'}

REST_FRAMEWORK = {
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
}
SPECTACULAR_SETTINGS = {
    'TITLE': 'Fuel Route Optimization API',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
}

ROUTE_CACHE_TTL_SECONDS = int(os.getenv('ROUTE_CACHE_TTL_SECONDS', '86400'))
ROUTING_PROVIDER = os.getenv('ROUTING_PROVIDER', 'osrm')
ORS_API_KEY = os.getenv('ORS_API_KEY', '')
MAPBOX_API_KEY = os.getenv('MAPBOX_API_KEY', '')
FUEL_CSV_PATH = os.getenv('FUEL_CSV_PATH', '/app/data/Fuel Prices Assessment.csv')
ROUTE_CORRIDOR_MILES = float(os.getenv('ROUTE_CORRIDOR_MILES', '10'))
MAX_ROUTE_CALLS = int(os.getenv('MAX_ROUTE_CALLS', '3'))
VEHICLE_MPG = float(os.getenv('VEHICLE_MPG', '10'))
VEHICLE_MAX_RANGE_MILES = float(os.getenv('VEHICLE_MAX_RANGE_MILES', '500'))
VEHICLE_TANK_CAPACITY_GALLONS = float(os.getenv('VEHICLE_TANK_CAPACITY_GALLONS', '50'))
EXTERNAL_REQUEST_TIMEOUT_SECONDS = int(os.getenv('EXTERNAL_REQUEST_TIMEOUT_SECONDS', '15'))
GEOCODING_URL = os.getenv('GEOCODING_URL', 'https://nominatim.openstreetmap.org/search')
GEOCODING_USER_AGENT = os.getenv('GEOCODING_USER_AGENT', 'fuel-route-optimizer/1.0')
GEOCODE_DELAY_SECONDS = float(os.getenv('GEOCODE_DELAY_SECONDS', '1.1'))

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True
STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
