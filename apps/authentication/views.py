"""
Views para autenticación
Maneja endpoints de login, registro y logout con documentación OpenAPI 3.0
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from drf_spectacular.utils import extend_schema, OpenApiExample
from drf_spectacular.types import OpenApiTypes

from apps.authentication.services import AuthService
from apps.authentication.serializers import (
    LoginSerializer,
    RegisterSerializer,
    TokenResponseSerializer,
    UserSerializer
)
from apps.core.authentication import TokenAuthentication
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class LoginView(APIView):
    """
    Endpoint para autenticación de usuarios
    POST /api/auth/login/
    """
    permission_classes = [AllowAny]
    
    @extend_schema(
        operation_id='login',
        summary='Autenticación de usuario',
        description='Autentica un usuario con email y contraseña, retorna token JWT válido por 24 horas',
        request=LoginSerializer,
        responses={
            200: TokenResponseSerializer,
            401: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                'Login exitoso',
                value={
                    'email': 'admin@bookstore.com',
                    'password': 'password123'
                },
                request_only=True
            ),
            OpenApiExample(
                'Respuesta exitosa',
                value={
                    'token': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
                    'user': {
                        'id': '507f1f77bcf86cd799439011',
                        'email': 'admin@bookstore.com',
                        'full_name': 'Administrador',
                        'role': 'admin'
                    },
                    'expires_in': 24
                },
                response_only=True,
                status_codes=['200']
            ),
            OpenApiExample(
                'Credenciales inválidas',
                value={
                    'error': 'Credenciales inválidas',
                    'detail': 'Email o contraseña incorrectos'
                },
                response_only=True,
                status_codes=['401']
            )
        ],
        tags=['Autenticación']
    )
    def post(self, request):
        """
        Autentica usuario y genera token JWT
        
        Returns:
            - token: Token JWT para autenticación
            - user: Información del usuario autenticado
            - expires_in: Horas de validez del token
        """
        # Validar datos de entrada
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Autenticar usuario
        auth_service = AuthService()
        user = auth_service.authenticate_user(
            email=serializer.validated_data['email'],
            password=serializer.validated_data['password']
        )
        
        # Generar token
        token = auth_service.create_token(str(user['_id']))
        
        # Preparar respuesta (eliminar datos sensibles)
        user_data = {
            'id': str(user['_id']),
            'email': user['email'],
            'full_name': user['full_name'],
            'role': user['role']
        }
        
        logger.info(f"Login exitoso para usuario: {user['email']}")
        
        return Response({
            'token': token,
            'user': user_data,
            'expires_in': settings.JWT_EXPIRATION_HOURS
        }, status=status.HTTP_200_OK)


class RegisterView(APIView):
    """
    Endpoint para registro de nuevos usuarios
    POST /api/auth/register/
    """
    permission_classes = [AllowAny]
    
    @extend_schema(
        operation_id='register',
        summary='Registro de usuario',
        description='Registra un nuevo usuario en el sistema y retorna token JWT automáticamente',
        request=RegisterSerializer,
        responses={
            201: TokenResponseSerializer,
            400: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                'Registro exitoso',
                value={
                    'email': 'nuevo@bookstore.com',
                    'password': 'password123',
                    'password_confirm': 'password123',
                    'full_name': 'Nuevo Usuario'
                },
                request_only=True
            ),
            OpenApiExample(
                'Usuario creado',
                value={
                    'token': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
                    'user': {
                        'id': '507f1f77bcf86cd799439012',
                        'email': 'nuevo@bookstore.com',
                        'full_name': 'Nuevo Usuario',
                        'role': 'user'
                    },
                    'expires_in': 24
                },
                response_only=True,
                status_codes=['201']
            ),
            OpenApiExample(
                'Email duplicado',
                value={
                    'error': 'Email ya existe',
                    'detail': 'Ya existe un usuario registrado con este email'
                },
                response_only=True,
                status_codes=['400']
            )
        ],
        tags=['Autenticación']
    )
    def post(self, request):
        """
        Registra nuevo usuario y genera token automáticamente
        
        Request body:
            - email: Email único
            - password: Contraseña (mínimo 8 caracteres)
            - password_confirm: Confirmación de contraseña
            - full_name: Nombre completo
        """
        # Validar datos de entrada
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Registrar usuario
        auth_service = AuthService()
        user = auth_service.register_user(
            email=serializer.validated_data['email'],
            password=serializer.validated_data['password'],
            full_name=serializer.validated_data['full_name']
        )
        
        # Generar token automáticamente
        token = auth_service.create_token(str(user['_id']))
        
        # Preparar respuesta
        user_data = {
            'id': str(user['_id']),
            'email': user['email'],
            'full_name': user['full_name'],
            'role': user['role']
        }
        
        logger.info(f"Usuario registrado: {user['email']}")
        
        return Response({
            'token': token,
            'user': user_data,
            'expires_in': settings.JWT_EXPIRATION_HOURS
        }, status=status.HTTP_201_CREATED)


class LogoutView(APIView):
    """
    Endpoint para cerrar sesión (invalidar token)
    POST /api/auth/logout/
    """
    authentication_classes = [TokenAuthentication]
    
    @extend_schema(
        operation_id='logout',
        summary='Cerrar sesión',
        description='Invalida el token JWT actual, cerrando la sesión del usuario',
        request=None,
        responses={
            200: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                'Logout exitoso',
                value={
                    'message': 'Sesión cerrada exitosamente'
                },
                response_only=True,
                status_codes=['200']
            )
        ],
        tags=['Autenticación']
    )
    def post(self, request):
        """
        Cierra sesión invalidando el token actual
        
        Headers:
            Authorization: Bearer <token>
        """
        # Obtener token del request
        token = request.auth
        
        # Invalidar token
        auth_service = AuthService()
        auth_service.logout(token)
        
        logger.info(f"Logout exitoso para usuario: {request.user.get('email')}")
        
        return Response({
            'message': 'Sesión cerrada exitosamente'
        }, status=status.HTTP_200_OK)


class MeView(APIView):
    """
    Endpoint para obtener información del usuario actual
    GET /api/auth/me/
    """
    authentication_classes = [TokenAuthentication]
    
    @extend_schema(
        operation_id='current_user',
        summary='Usuario actual',
        description='Obtiene la información completa del usuario autenticado',
        responses={
            200: UserSerializer,
            401: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                'Usuario autenticado',
                value={
                    'id': '507f1f77bcf86cd799439011',
                    'email': 'admin@bookstore.com',
                    'full_name': 'Administrador',
                    'role': 'admin',
                    'is_active': True,
                    'created_at': '2024-01-15T10:30:00Z'
                },
                response_only=True,
                status_codes=['200']
            )
        ],
        tags=['Autenticación']
    )
    def get(self, request):
        """
        Retorna información del usuario actual
        
        Headers:
            Authorization: Bearer <token>
        """
        user = request.user
        
        # Serializar usuario
        serializer = UserSerializer(user)
        
        return Response(serializer.data, status=status.HTTP_200_OK)