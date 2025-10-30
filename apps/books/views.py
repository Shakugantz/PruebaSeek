"""
Views para el módulo de libros
Implementa los endpoints de la API REST con documentación OpenAPI 3.0
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes

from apps.books.services import BookService
from apps.books.serializers import (
    BookSerializer,
    BookUpdateSerializer,
    BookStatisticsByAuthorSerializer,
    BookStatisticsByGenreSerializer,
    BookListResponseSerializer
)
from apps.core.authentication import TokenAuthentication
import logging

logger = logging.getLogger(__name__)


class BookListCreateView(APIView):
    """
    Endpoint para listar y crear libros
    GET /api/books/
    POST /api/books/
    """
    authentication_classes = [TokenAuthentication]
    
    @extend_schema(
        operation_id='list_books',
        summary='Lista todos los libros',
        description='Obtiene lista paginada de libros con filtros opcionales de búsqueda',
        parameters=[
            OpenApiParameter(
                name='page',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description='Número de página',
                default=1
            ),
            OpenApiParameter(
                name='page_size',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description='Tamaño de página (max: 100)',
                default=10
            ),
            OpenApiParameter(
                name='search',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Búsqueda en título y autor'
            ),
            OpenApiParameter(
                name='genre',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Filtrar por género exacto'
            ),
            OpenApiParameter(
                name='author',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Filtrar por autor (búsqueda parcial)'
            ),
            OpenApiParameter(
                name='min_price',
                type=OpenApiTypes.FLOAT,
                location=OpenApiParameter.QUERY,
                description='Precio mínimo'
            ),
            OpenApiParameter(
                name='max_price',
                type=OpenApiTypes.FLOAT,
                location=OpenApiParameter.QUERY,
                description='Precio máximo'
            ),
        ],
        responses={
            200: BookListResponseSerializer,
            401: OpenApiTypes.OBJECT,
        },
        tags=['Libros']
    )
    def get(self, request):
        """Lista libros con paginación y filtros"""
        service = BookService()
        
        # Obtener parámetros de query
        page = int(request.query_params.get('page', 1))
        page_size = min(int(request.query_params.get('page_size', 10)), 100)
        search = request.query_params.get('search')
        genre = request.query_params.get('genre')
        author = request.query_params.get('author')
        min_price = request.query_params.get('min_price')
        max_price = request.query_params.get('max_price')
        
        # Convertir precios a float si existen
        if min_price:
            min_price = float(min_price)
        if max_price:
            max_price = float(max_price)
        
        # Obtener libros
        result = service.list_books(
            page=page,
            page_size=page_size,
            search=search,
            genre=genre,
            author=author,
            min_price=min_price,
            max_price=max_price
        )
        
        logger.info(f"Listado de libros: página {page}, {len(result['results'])} resultados")
        
        return Response(result, status=status.HTTP_200_OK)
    
    @extend_schema(
        operation_id='create_book',
        summary='Crea un nuevo libro',
        description='Registra un nuevo libro en la base de datos. El ISBN debe ser único.',
        request=BookSerializer,
        responses={
            201: BookSerializer,
            400: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                'Ejemplo de creación',
                value={
                    'title': 'Cien años de soledad',
                    'author': 'Gabriel García Márquez',
                    'isbn': '978-0307474728',
                    'published_year': 1967,
                    'genre': 'Realismo mágico',
                    'price': 25.99,
                    'stock': 15,
                    'publisher': 'Editorial Sudamericana',
                    'description': 'Una obra maestra de la literatura latinoamericana',
                    'language': 'es',
                    'pages': 417,
                    'tags': ['clásico', 'latinoamericano']
                },
                request_only=True
            )
        ],
        tags=['Libros']
    )
    def post(self, request):
        """Crea un nuevo libro"""
        # Validar datos de entrada
        serializer = BookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Crear libro
        service = BookService()
        book = service.create_book(serializer.validated_data)
        
        logger.info(f"Libro creado: {book['title']} por usuario {request.user.get('email')}")
        
        return Response(book, status=status.HTTP_201_CREATED)


class BookDetailView(APIView):
    """
    Endpoint para operaciones sobre un libro específico
    GET /api/books/{id}/
    PUT /api/books/{id}/
    PATCH /api/books/{id}/
    DELETE /api/books/{id}/
    """
    authentication_classes = [TokenAuthentication]
    
    @extend_schema(
        operation_id='get_book',
        summary='Obtiene un libro por ID',
        description='Retorna los detalles completos de un libro específico',
        responses={
            200: BookSerializer,
            404: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
        },
        tags=['Libros']
    )
    def get(self, request, book_id):
        """Obtiene detalles de un libro específico"""
        service = BookService()
        book = service.get_book(book_id)
        
        return Response(book, status=status.HTTP_200_OK)
    
    @extend_schema(
        operation_id='update_book',
        summary='Actualiza completamente un libro',
        description='Actualiza todos los campos de un libro existente',
        request=BookSerializer,
        responses={
            200: BookSerializer,
            400: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
        },
        tags=['Libros']
    )
    def put(self, request, book_id):
        """Actualiza completamente un libro (todos los campos)"""
        serializer = BookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        service = BookService()
        book = service.update_book(book_id, serializer.validated_data)
        
        logger.info(f"Libro actualizado (PUT): {book_id} por usuario {request.user.get('email')}")
        
        return Response(book, status=status.HTTP_200_OK)
    
    @extend_schema(
        operation_id='partial_update_book',
        summary='Actualiza parcialmente un libro',
        description='Actualiza solo los campos enviados, sin requerir campos obligatorios',
        request=BookUpdateSerializer,
        responses={
            200: BookSerializer,
            400: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample(
                'Actualizar solo precio y stock',
                value={
                    'price': 29.99,
                    'stock': 50
                },
                request_only=True
            )
        ],
        tags=['Libros']
    )
    def patch(self, request, book_id):
        """Actualiza parcialmente un libro (solo campos enviados)"""
        serializer = BookUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        service = BookService()
        book = service.update_book(book_id, serializer.validated_data)
        
        logger.info(f"Libro actualizado (PATCH): {book_id} por usuario {request.user.get('email')}")
        
        return Response(book, status=status.HTTP_200_OK)
    
    @extend_schema(
        operation_id='delete_book',
        summary='Elimina un libro',
        description='Realiza soft delete del libro (marca como inactivo sin eliminarlo físicamente)',
        responses={
            204: None,
            404: OpenApiTypes.OBJECT,
            401: OpenApiTypes.OBJECT,
        },
        tags=['Libros']
    )
    def delete(self, request, book_id):
        """Elimina un libro (soft delete)"""
        service = BookService()
        service.delete_book(book_id)
        
        logger.info(f"Libro eliminado: {book_id} por usuario {request.user.get('email')}")
        
        return Response(status=status.HTTP_204_NO_CONTENT)


class BookStatisticsByAuthorView(APIView):
    """
    Endpoint para estadísticas agrupadas por autor
    GET /api/books/statistics/by-author/
    """
    authentication_classes = [TokenAuthentication]
    
    @extend_schema(
        operation_id='statistics_by_author',
        summary='Estadísticas por autor',
        description='''Obtiene estadísticas de libros agrupados por autor usando MongoDB aggregation pipeline.
        
Incluye:
- Total de libros por autor
- Stock total
- Precio promedio, mínimo y máximo
- Valor total del inventario
- Géneros en los que escribe
- Lista detallada de libros''',
        responses={
            200: BookStatisticsByAuthorSerializer(many=True),
            401: OpenApiTypes.OBJECT,
        },
        tags=['Estadísticas']
    )
    def get(self, request):
        """Retorna estadísticas agrupadas por autor"""
        service = BookService()
        statistics = service.get_statistics_by_author()
        
        logger.info(f"Estadísticas por autor consultadas: {len(statistics)} autores")
        
        return Response({
            'count': len(statistics),
            'results': statistics
        }, status=status.HTTP_200_OK)


class BookStatisticsByGenreView(APIView):
    """
    Endpoint para estadísticas agrupadas por género
    GET /api/books/statistics/by-genre/
    """
    authentication_classes = [TokenAuthentication]
    
    @extend_schema(
        operation_id='statistics_by_genre',
        summary='Estadísticas por género',
        description='''Obtiene estadísticas de libros agrupados por género literario.
        
Incluye:
- Total de libros por género
- Stock total
- Precio promedio
- Número de autores diferentes
- Valor total del inventario''',
        responses={
            200: BookStatisticsByGenreSerializer(many=True),
            401: OpenApiTypes.OBJECT,
        },
        tags=['Estadísticas']
    )
    def get(self, request):
        """Retorna estadísticas agrupadas por género"""
        service = BookService()
        statistics = service.get_statistics_by_genre()
        
        logger.info(f"Estadísticas por género consultadas: {len(statistics)} géneros")
        
        return Response({
            'count': len(statistics),
            'results': statistics
        }, status=status.HTTP_200_OK)