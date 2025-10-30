"""
Servicios de autenticación y gestión de usuarios
Contiene la lógica de negocio para login, registro y tokens
"""

import jwt
import bcrypt
from datetime import datetime, timedelta
from django.conf import settings
from bson import ObjectId
from apps.core.db import get_db
from apps.core.exceptions import ValidationError, AuthenticationError
import logging

logger = logging.getLogger(__name__)


class AuthService:
    """
    Servicio para gestión de autenticación
    Implementa principio de responsabilidad única (SOLID)
    """
    
    def __init__(self):
        """Inicializa el servicio con acceso a la base de datos"""
        self.db = get_db()
        self.users_collection = self.db[settings.MONGODB_COLLECTIONS['USERS']]
        self.tokens_collection = self.db[settings.MONGODB_COLLECTIONS['TOKENS']]
    
    def create_token(self, user_id: str, expires_in_hours: int = None) -> str:
        """
        Genera un token JWT y lo almacena en MongoDB
        
        Args:
            user_id: ID del usuario
            expires_in_hours: Horas de validez del token (opcional)
            
        Returns:
            str: Token JWT generado
        """
        if expires_in_hours is None:
            expires_in_hours = settings.JWT_EXPIRATION_HOURS
        
        expires_at = datetime.utcnow() + timedelta(hours=expires_in_hours)
        
        # Payload del JWT
        payload = {
            'user_id': str(user_id),
            'exp': expires_at,
            'iat': datetime.utcnow()
        }
        
        # Generar token
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
        
        # Almacenar en MongoDB
        try:
            self.tokens_collection.insert_one({
                'user_id': ObjectId(user_id),
                'token': token,
                'expires_at': expires_at,
                'created_at': datetime.utcnow()
            })
            
            logger.info(f"Token creado para usuario: {user_id}")
            return token
            
        except Exception as e:
            logger.error(f"Error al crear token: {e}")
            raise ValidationError("Error al generar token de autenticación")
    
    def authenticate_user(self, email: str, password: str) -> dict:
        """
        Autentica un usuario con email y password
        
        Args:
            email: Email del usuario
            password: Contraseña sin encriptar
            
        Returns:
            dict: Documento del usuario si la autenticación es exitosa
            
        Raises:
            AuthenticationError: Si las credenciales son inválidas
        """
        # Buscar usuario por email
        user = self.users_collection.find_one({'email': email, 'is_active': True})
        
        if not user:
            logger.warning(f"Intento de login fallido para email: {email}")
            raise AuthenticationError("Credenciales inválidas")
        
        # Verificar password
        if not bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
            logger.warning(f"Password incorrecta para usuario: {email}")
            raise AuthenticationError("Credenciales inválidas")
        
        logger.info(f"Usuario autenticado exitosamente: {email}")
        return user
    
    def register_user(self, email: str, password: str, full_name: str) -> dict:
        """
        Registra un nuevo usuario
        
        Args:
            email: Email del usuario
            password: Contraseña sin encriptar
            full_name: Nombre completo
            
        Returns:
            dict: Usuario creado
            
        Raises:
            ValidationError: Si el email ya existe
        """
        # Verificar si el email ya existe
        if self.users_collection.find_one({'email': email}):
            raise ValidationError("El email ya está registrado")
        
        # Encriptar password
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Crear documento de usuario
        user_doc = {
            'email': email,
            'password': password_hash,
            'full_name': full_name,
            'role': 'user',
            'is_active': True,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        try:
            result = self.users_collection.insert_one(user_doc)
            user_doc['_id'] = result.inserted_id
            logger.info(f"Usuario registrado: {email}")
            return user_doc
        except Exception as e:
            logger.error(f"Error al registrar usuario: {e}")
            raise ValidationError("Error al registrar usuario")
    
    def logout(self, token: str) -> bool:
        """
        Invalida un token (logout)
        
        Args:
            token: Token a invalidar
            
        Returns:
            bool: True si se invalidó correctamente
        """
        try:
            result = self.tokens_collection.delete_one({'token': token})
            logger.info(f"Token invalidado: {token[:20]}...")
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error al invalidar token: {e}")
            return False