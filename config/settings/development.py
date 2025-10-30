"""
Configuración para entorno de desarrollo
"""

from .base import *

DEBUG = True

# En desarrollo, permitir todos los hosts
ALLOWED_HOSTS = ['*']

# CORS más permisivo en desarrollo
CORS_ALLOW_ALL_ORIGINS = True

# Logging más verboso en desarrollo
LOGGING['root']['level'] = 'DEBUG'