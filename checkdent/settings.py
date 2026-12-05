"""
Django settings for CheckDent project.
Configurado con python-dotenv, soporte multimedia y Context Processor de sesión.
"""

import os
from datetime import timedelta
from pathlib import Path
import dj_database_url
from dotenv import load_dotenv
from django.contrib.messages import constants as messages

# Directorio raíz del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# Carga de variables de entorno desde archivo .env
load_dotenv(BASE_DIR / '.env')

SECRET_KEY = os.getenv(
    'SECRET_KEY',
    'django-insecure-y(l@1@xsesco4wa!mowv$v6i-n0wp$)*3%-gp_z7p6jacryl*7'
)

DEBUG = os.getenv('DEBUG', 'True').lower() in ('true', '1', 'yes')

ALLOWED_HOSTS = [
    hst.strip()
    for hst in os.getenv('ALLOWED_HOSTS', '127.0.0.1,localhost,*').split(',')
    if hst.strip()
]

# 1. Registro de Aplicaciones
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # API REST y Autenticación JWT (Evaluación 4)
    'rest_framework',
    'rest_framework_simplejwt',

    # Módulos del Proyecto CheckDent
    'apps.core',
    'apps.usuarios',
    'apps.disponibilidad',
    'apps.citas',
]

# 2. Middlewares
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'checkdent.urls'

# 3. Configuración de Plantillas DTL y Context Processors
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.media',
                'apps.core.context_processors.presupuesto_dental',
            ],
        },
    },
]

WSGI_APPLICATION = 'checkdent.wsgi.application'

# 4. Base de Datos (Supabase PostgreSQL vía .env, con respaldo automático a SQLite)
DATABASE_URL = os.getenv('DATABASE_URL', '').strip()
DB_HOST = os.getenv('DB_HOST', '').strip()

if DATABASE_URL:
    _is_tx_pooler = ':6543/' in DATABASE_URL
    DATABASES = {
        'default': dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=0 if _is_tx_pooler else 60,
            conn_health_checks=True,
            ssl_require=True,
        )
    }
    if _is_tx_pooler:
        DATABASES['default']['DISABLE_SERVER_SIDE_CURSORS'] = True
elif DB_HOST:
    _db_port = os.getenv('DB_PORT', '5432').strip()
    _is_tx_pooler = _db_port == '6543'
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.getenv('DB_NAME', 'postgres').strip(),
            'USER': os.getenv('DB_USER', 'postgres').strip(),
            'PASSWORD': os.getenv('DB_PASSWORD', '').strip(),
            'HOST': DB_HOST,
            'PORT': _db_port,
            'CONN_MAX_AGE': 0 if _is_tx_pooler else 60,
            'CONN_HEALTH_CHECKS': True,
            'DISABLE_SERVER_SIDE_CURSORS': _is_tx_pooler,
            'OPTIONS': {
                'sslmode': os.getenv('DB_SSLMODE', 'require').strip(),
            },
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

# 5. Validadores de Contraseña
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# 6. Internacionalización y Zona Horaria
LANGUAGE_CODE = 'es-ES'
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True

# 7. Archivos Estáticos y Multimedia
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# 8. Rutas de Control de Autenticación
LOGIN_URL = 'usuarios:login'
LOGIN_REDIRECT_URL = 'usuarios:redireccion_rol'
LOGOUT_REDIRECT_URL = 'core:inicio'

# 9. Mapeo de Mensajes Flash para Bootstrap 5
MESSAGE_TAGS = {
    messages.DEBUG: 'secondary',
    messages.INFO: 'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR: 'danger',
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# 10. Configuración de Django REST Framework y JWT (Evaluación 4)
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ),
}

# Duración de los tokens JWT (por defecto el access dura solo 5 minutos)
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
}

