"""
Excepciones personalizadas y handler global
Centraliza el manejo de errores de la API
"""

from rest_framework.views import exception_handler
from rest_framework.exceptions import APIException
from rest_framework import status
from rest_framework.response import Response
import logging

logger = logging.getLogger(__name__)


class ValidationError(APIException):
    """Excepción para errores de validación de negocio"""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Error de validación'
    default_code = 'validation_error'


class NotFoundError(APIException):
    """Excepción para recursos no encontrados"""
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = 'Recurso no encontrado'
    default_code = 'not_found'


class DatabaseError(APIException):
    """Excepción para errores de base de datos"""
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail = 'Error en la base de datos'
    default_code = 'database_error'


class AuthenticationError(APIException):
    """Excepción para errores de autenticación"""
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = 'Error de autenticación'
    default_code = 'authentication_error'


def custom_exception_handler(exc, context):
    """
    Handler personalizado para excepciones de DRF
    Proporciona respuestas consistentes para todos los errores
    
    Args:
        exc: La excepción lanzada
        context: Contexto de la petición
        
    Returns:
        Response: Respuesta HTTP con formato estandarizado
    """
    # Llamar al handler por defecto de DRF primero
    response = exception_handler(exc, context)
    
    # Si DRF no manejó la excepción, crear respuesta personalizada
    if response is None:
        logger.error(f"Excepción no manejada: {exc}", exc_info=True)
        return Response(
            {
                'error': 'Error interno del servidor',
                'detail': str(exc),
                'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    # Personalizar el formato de respuesta
    custom_response_data = {
        'error': response.data.get('detail', 'Error en la petición'),
        'status_code': response.status_code
    }
    
    # Agregar información adicional si existe
    if isinstance(response.data, dict):
        # Agregar campos de validación si existen
        if 'detail' not in response.data:
            custom_response_data['errors'] = response.data
    
    response.data = custom_response_data
    
    # Log del error
    logger.warning(
        f"Excepción capturada: {exc.__class__.__name__} - "
        f"Status: {response.status_code} - "
        f"Detail: {custom_response_data['error']}"
    )
    
    return response