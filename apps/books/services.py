"""
Servicios de lógica de negocio para libros
Implementa la capa de servicios (SOLID - Single Responsibility)
"""

from typing import List, Dict, Optional
from apps.books.repositories import BookRepository
from apps.books.models import BookSchema
from apps.core.exceptions import ValidationError, NotFoundError
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class BookService:
    """
    Servicio para lógica de negocio de libros
    Coordina operaciones entre controllers y repositories
    """
    
    def __init__(self):
        """Inicializa el servicio con su repositorio"""
        self.repository = BookRepository()
    
    def list_books(
        self,
        page: int = 1,
        page_size: int = 10,
        search: Optional[str] = None,
        genre: Optional[str] = None,
        author: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None
    ) -> Dict:
        """
        Lista libros con filtros opcionales
        
        Args:
            page: Número de página
            page_size: Tamaño de página
            search: Término de búsqueda en título/autor
            genre: Filtrar por género
            author: Filtrar por autor
            min_price: Precio mínimo
            max_price: Precio máximo
            
        Returns:
            dict: Resultados paginados con metadata
        """
        skip = (page - 1) * page_size
        
        # Si hay búsqueda de texto, usar método de búsqueda
        if search:
            books, total = self.repository.search(search, skip, page_size)
        else:
            # Construir filtros
            filters = {'is_active': True}
            
            if genre:
                filters['genre'] = genre
            if author:
                filters['author'] = {'$regex': author, '$options': 'i'}
            if min_price is not None or max_price is not None:
                price_filter = {}
                if min_price is not None:
                    price_filter['$gte'] = float(min_price)
                if max_price is not None:
                    price_filter['$lte'] = float(max_price)
                filters['price'] = price_filter
            
            books, total = self.repository.find_all(filters, skip, page_size)
        
        # Serializar libros
        serialized_books = [BookSchema.serialize(book.copy()) for book in books]
        
        return {
            'results': serialized_books,
            'count': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        }
    
    def get_book(self, book_id: str) -> Dict:
        """
        Obtiene un libro por ID
        
        Args:
            book_id: ID del libro
            
        Returns:
            dict: Libro encontrado
            
        Raises:
            NotFoundError: Si el libro no existe
        """
        book = self.repository.find_by_id(book_id)
        if not book:
            raise NotFoundError(f'Libro con ID {book_id} no encontrado')
        
        return BookSchema.serialize(book.copy())
    
    def create_book(self, data: Dict) -> Dict:
        """
        Crea un nuevo libro
        
        Args:
            data: Datos del libro
            
        Returns:
            dict: Libro creado
            
        Raises:
            ValidationError: Si el ISBN ya existe
        """
        # Validar ISBN único
        existing = self.repository.find_by_isbn(data['isbn'])
        if existing:
            raise ValidationError(f"El ISBN {data['isbn']} ya existe")
        
        # Crear documento
        document = BookSchema.create_document(**data)
        
        # Insertar en BD
        book_id = self.repository.create(document)
        
        logger.info(f"Libro creado exitosamente: {data['title']}")
        
        # Retornar libro creado
        return self.get_book(book_id)
    
    def update_book(self, book_id: str, data: Dict) -> Dict:
        """
        Actualiza un libro existente
        
        Args:
            book_id: ID del libro
            data: Campos a actualizar
            
        Returns:
            dict: Libro actualizado
            
        Raises:
            NotFoundError: Si el libro no existe
            ValidationError: Si el ISBN ya existe en otro libro
        """
        # Verificar que el libro existe
        existing_book = self.repository.find_by_id(book_id)
        if not existing_book:
            raise NotFoundError(f'Libro con ID {book_id} no encontrado')
        
        # Si se actualiza el ISBN, verificar que no exista en otro libro
        if 'isbn' in data and data['isbn'] != existing_book['isbn']:
            isbn_exists = self.repository.find_by_isbn(data['isbn'])
            if isbn_exists:
                raise ValidationError(f"El ISBN {data['isbn']} ya existe en otro libro")
        
        # Preparar datos para actualización
        update_data = BookSchema.update_document(data)
        
        # Actualizar
        success = self.repository.update(book_id, update_data)
        if not success:
            raise NotFoundError(f'No se pudo actualizar el libro {book_id}')
        
        logger.info(f"Libro actualizado: {book_id}")
        
        # Retornar libro actualizado
        return self.get_book(book_id)
    
    def delete_book(self, book_id: str) -> bool:
        """
        Elimina un libro (soft delete)
        
        Args:
            book_id: ID del libro
            
        Returns:
            bool: True si se eliminó
            
        Raises:
            NotFoundError: Si el libro no existe
        """
        success = self.repository.delete(book_id)
        if not success:
            raise NotFoundError(f'Libro con ID {book_id} no encontrado')
        
        logger.info(f"Libro eliminado: {book_id}")
        return True
    
    def get_statistics_by_author(self) -> List[Dict]:
        """
        Obtiene estadísticas de libros agrupados por autor
        Usa aggregation pipeline de MongoDB
        
        Returns:
            list: Estadísticas por autor
        """
        pipeline = [
            # Stage 1: Filtrar solo libros activos
            {
                '$match': {'is_active': True}
            },
            
            # Stage 2: Agrupar por autor
            {
                '$group': {
                    '_id': '$author',
                    'total_books': {'$sum': 1},
                    'total_stock': {'$sum': '$stock'},
                    'average_price': {'$avg': '$price'},
                    'min_price': {'$min': '$price'},
                    'max_price': {'$max': '$price'},
                    'genres': {'$addToSet': '$genre'},
                    'books': {
                        '$push': {
                            'title': '$title',
                            'isbn': '$isbn',
                            'price': '$price',
                            'stock': '$stock',
                            'published_year': '$published_year',
                            'genre': '$genre'
                        }
                    }
                }
            },
            
            # Stage 3: Calcular valor total del inventario por autor
            {
                '$addFields': {
                    'total_inventory_value': {
                        '$reduce': {
                            'input': '$books',
                            'initialValue': 0,
                            'in': {
                                '$add': [
                                    '$value',
                                    {'$multiply': ['$this.price', '$this.stock']}
                                ]
                            }
                        }
                    }
                }
            },
            
            # Stage 4: Ordenar por total de libros (descendente)
            {
                '$sort': {'total_books': -1}
            },
            
            # Stage 5: Proyectar formato final
            {
                '$project': {
                    '_id': 0,
                    'author': '$_id',
                    'total_books': 1,
                    'total_stock': 1,
                    'average_price': {'$round': ['$average_price', 2]},
                    'min_price': {'$round': ['$min_price', 2]},
                    'max_price': {'$round': ['$max_price', 2]},
                    'total_inventory_value': {'$round': ['$total_inventory_value', 2]},
                    'genres': 1,
                    'books': 1
                }
            }
        ]
        
        results = self.repository.aggregate(pipeline)
        logger.info(f"Estadísticas por autor: {len(results)} autores")
        return results
    
    def get_statistics_by_genre(self) -> List[Dict]:
        """
        Obtiene estadísticas de libros agrupados por género
        
        Returns:
            list: Estadísticas por género
        """
        pipeline = [
            # Filtrar libros activos
            {
                '$match': {
                    'is_active': True
                }
            },
            
            # Agrupar por género
            {
                '$group': {
                    '_id': '$genre',
                    'total_books': {'$sum': 1},
                    'total_stock': {'$sum': '$stock'},
                    'average_price': {'$avg': '$price'},
                    'authors': {'$addToSet': '$author'},
                    'total_value': {
                        '$sum': {'$multiply': ['$price', '$stock']}
                    }
                }
            },
            
            # Ordenar por total de libros
            {
                '$sort': {'total_books': -1}
            },
            
            # Proyectar resultado
            {
                '$project': {
                    '_id': 0,
                    'genre': '$_id',
                    'total_books': 1,
                    'total_stock': 1,
                    'average_price': {'$round': ['$average_price', 2]},
                    'total_authors': {'$size': '$authors'},
                    'total_value': {'$round': ['$total_value', 2]}
                }
            }
        ]
        
        results = self.repository.aggregate(pipeline)
        logger.info(f"Estadísticas por género: {len(results)} géneros")
        return results