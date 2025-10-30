"""
Settings package initialization
Importa la configuración apropiada según el entorno
"""

from decouple import config

# Determinar el entorno de ejecución
ENVIRONMENT = config('ENVIRONMENT', default='development')

if ENVIRONMENT == 'production':
    from .production import *
elif ENVIRONMENT == 'testing':
    from .testing import *
else:
    from .development import *