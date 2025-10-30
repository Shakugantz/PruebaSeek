"""
Sistema de autenticación personalizado usando JWT y MongoDB
Implementa autenticación por token Bearer
"""

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from apps.core.db import get_db
from django.conf import settings
import jwt
from datetime import datetime
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)


class AnonymousUser:
    """Usuario anónimo para requests sin autenticación"""
    is_authenticated = False
    is_active = False
    is_anonymous = True


class AuthenticatedUser:
    """Clase simple para representar un usuario autenticado"""
    
    def __init__(self, user_data):
        self.id = str(user_data.get('_id', ''))
        self.email = user_data.get('email', '')
        self.full_name = user_data.get('full_name', '')
        self.role = user_data.get('role', 'user')
        self.is_active = user_data.get('is_active', True)
        self.is_authenticated = True
        self.is_anonymous = False
        self._data = user_data
    
    def get(self, key, default=None):
        """Permite acceso tipo diccionario"""
        return self._data.get(key, default)
    
    def __getitem__(self, key):
        """Permite acceso con corchetes"""
        return self._data[key]
    
    def __repr__(self):
        return f"<AuthenticatedUser: {self.email}>"


class TokenAuthentication(BaseAuthentication):
    """
    Autenticación personalizada basada en JWT con almacenamiento en MongoDB
    
    El token debe enviarse en el header:
    Authorization: Bearer <token>
    """
    
    def authenticate(self, request):
        """
        Autentica la petición usando el token JWT
        
        Args:
            request: Objeto HttpRequest de Django
            
        Returns:
            tuple: (user, token) si la autenticación es exitosa
            None: Si no hay token (permite autenticación opcional)
            
        Raises:
            AuthenticationFailed: Si el token es inválido o expirado
        """
        # Extraer el header de autorización
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header:
            return None
        
        if not auth_header.startswith('Bearer '):
            raise AuthenticationFailed('Formato de token inválido. Use: Bearer <token>')
        
        # Extraer el token
        token = auth_header.split(' ')[1]
        
        try:
            # Decodificar el JWT
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=['HS256']
            )
            
            # Verificar que el token existe en la base de datos
            db = get_db()
            token_doc = db[settings.MONGODB_COLLECTIONS['TOKENS']].find_one({
                'token': token,
                'user_id': ObjectId(payload['user_id']),
                'expires_at': {'$gt': datetime.utcnow()}
            })
            
            if not token_doc:
                raise AuthenticationFailed('Token inválido o expirado')
            
            # Obtener el usuario
            user_doc = db[settings.MONGODB_COLLECTIONS['USERS']].find_one({
                '_id': ObjectId(payload['user_id']),
                'is_active': True
            })
            
            if not user_doc:
                raise AuthenticationFailed('Usuario no encontrado o inactivo')
            
            # Crear instancia de usuario autenticado
            user = AuthenticatedUser(user_doc)
            
            logger.info(f"Usuario autenticado: {user.email}")
            
            # Retornar tupla (user, token)
            return (user, token)
            
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('El token ha expirado')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Token inválido')
        except Exception as e:
            logger.error(f"Error en autenticación: {e}")
            raise AuthenticationFailed(f'Error al autenticar: {str(e)}')
    
    def authenticate_header(self, request):
        """
        Retorna el string que debe usarse en el header WWW-Authenticate
        cuando falla la autenticación
        """
        return 'Bearer realm="api"'