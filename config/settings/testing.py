"""
Configuración de Django para tests
Usa MongoDB de prueba y deshabilita autenticación real
"""

import os
from .base import *

# Configuración de testing
DEBUG = True
TESTING = True

# Base de datos dummy para Django (requerido por el framework)
# Como usamos MongoDB, esto es solo para que Django no se queje
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',  # Base de datos en memoria (no se usa realmente)
    }
}

# MongoDB de prueba
MONGODB_URI = os.getenv('MONGODB_TEST_URI', 'mongodb://localhost:27017/')
MONGODB_DB_NAME = os.getenv('MONGODB_TEST_DB', 'bookstore_test')

# Colecciones de MongoDB
MONGODB_COLLECTIONS = {
    'BOOKS': 'books_test',
    'USERS': 'users_test',
}

# JWT para tests (token más simple)
JWT_SECRET_KEY = 'test-secret-key-for-testing-only'
JWT_EXPIRATION_HOURS = 24

# Logging simplificado para tests
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'WARNING',  # Solo mostrar warnings y errores en tests
    },
}

# Deshabilitar migraciones reales (no necesarias con MongoDB)
class DisableMigrations:
    def __contains__(self, item):
        return True

    def __getitem__(self, item):
        return None

MIGRATION_MODULES = DisableMigrations()

# Password hashers más rápidos para tests
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]