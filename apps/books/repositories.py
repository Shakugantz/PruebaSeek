"""
Repository pattern para acceso a datos
Implementa la capa de acceso a datos separada de la lógica de negocio
"""

from bson import ObjectId
from typing import List, Optional, Dict, Tuple
from apps.core.db import get_db
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class BookRepository:
    """
    Repositorio para operaciones CRUD de libros
    Implementa patrón Repository (SOLID - Dependency Inversion)
    """
    
    def __init__(self):
        """Inicializa el repositorio con acceso a la colección"""
        self.db = get_db()
        self.collection = self.db[settings.MONGODB_COLLECTIONS['BOOKS']]
    
    def find_all(
        self,
        filters: Optional[Dict] = None,
        skip: int = 0,
        limit: int = 10,
        sort_by: str = 'created_at',
        sort_order: int = -1
    ) -> Tuple[List[Dict], int]:
        """
        Obtiene lista de libros con paginación
        
        Args:
            filters: Filtros de búsqueda (opcional)
            skip: Número de registros a saltar (paginación)
            limit: Máximo de registros a retornar
            sort_by: Campo por el cual ordenar
            sort_order: Orden (1 ascendente, -1 descendente)
            
        Returns:
            tuple: (lista_de_libros, total_de_registros)
        """
        try:
            query = filters or {'is_active': True}
            
            # Ejecutar consulta con paginación
            cursor = self.collection.find(query).sort(sort_by, sort_order).skip(skip).limit(limit)
            books = list(cursor)
            
            # Contar total de registros
            total = self.collection.count_documents(query)
            
            logger.debug(f"find_all: Encontrados {len(books)} libros de {total} totales")
            return books, total
            
        except Exception as e:
            logger.error(f"Error en find_all: {e}")
            raise
    
    def find_by_id(self, book_id: str) -> Optional[Dict]:
        """
        Busca un libro por ID
        
        Args:
            book_id: ID del libro (string)
            
        Returns:
            dict: Documento del libro o None si no existe
        """
        try:
            return self.collection.find_one({'_id': ObjectId(book_id), 'is_active': True})
        except Exception as e:
            logger.error(f"Error en find_by_id: {e}")
            return None
    
    def find_by_isbn(self, isbn: str) -> Optional[Dict]:
        """
        Busca un libro por ISBN
        
        Args:
            isbn: Código ISBN
            
        Returns:
            dict: Documento del libro o None si no existe
        """
        try:
            return self.collection.find_one({'isbn': isbn})
        except Exception as e:
            logger.error(f"Error en find_by_isbn: {e}")
            return None
    
    def create(self, data: Dict) -> str:
        """
        Crea un nuevo libro
        
        Args:
            data: Documento del libro a crear
            
        Returns:
            str: ID del libro creado
            
        Raises:
            Exception: Si falla la inserción
        """
        try:
            result = self.collection.insert_one(data)
            logger.info(f"Libro creado con ID: {result.inserted_id}")
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error en create: {e}")
            raise
    
    def update(self, book_id: str, data: Dict) -> bool:
        """
        Actualiza un libro existente
        
        Args:
            book_id: ID del libro
            data: Campos a actualizar
            
        Returns:
            bool: True si se actualizó, False si no se encontró
        """
        try:
            result = self.collection.update_one(
                {'_id': ObjectId(book_id), 'is_active': True},
                {'$set': data}
            )
            
            if result.modified_count > 0:
                logger.info(f"Libro actualizado: {book_id}")
                return True
            
            logger.warning(f"No se encontró libro para actualizar: {book_id}")
            return False
            
        except Exception as e:
            logger.error(f"Error en update: {e}")
            raise
    
    def delete(self, book_id: str) -> bool:
        """
        Elimina un libro (soft delete)
        
        Args:
            book_id: ID del libro
            
        Returns:
            bool: True si se eliminó, False si no se encontró
        """
        try:
            result = self.collection.update_one(
                {'_id': ObjectId(book_id), 'is_active': True},
                {'$set': {'is_active': False}}
            )
            
            if result.modified_count > 0:
                logger.info(f"Libro eliminado (soft delete): {book_id}")
                return True
            
            logger.warning(f"No se encontró libro para eliminar: {book_id}")
            return False
            
        except Exception as e:
            logger.error(f"Error en delete: {e}")
            raise
    
    def aggregate(self, pipeline: List[Dict]) -> List[Dict]:
        """
        Ejecuta un pipeline de agregación
        
        Args:
            pipeline: Lista de stages de agregación
            
        Returns:
            list: Resultados de la agregación
        """
        try:
            result = list(self.collection.aggregate(pipeline))
            logger.debug(f"Agregación ejecutada, {len(result)} resultados")
            return result
        except Exception as e:
            logger.error(f"Error en aggregate: {e}")
            raise
    
    def search(self, search_term: str, skip: int = 0, limit: int = 10) -> Tuple[List[Dict], int]:
        """
        Búsqueda de texto en título y autor
        
        Args:
            search_term: Término de búsqueda
            skip: Registros a saltar
            limit: Máximo de registros
            
        Returns:
            tuple: (resultados, total)
        """
        try:
            # Crear query con regex (case-insensitive)
            query = {
                'is_active': True,
                '$or': [
                    {'title': {'$regex': search_term, '$options': 'i'}},
                    {'author': {'$regex': search_term, '$options': 'i'}}
                ]
            }
            
            cursor = self.collection.find(query).skip(skip).limit(limit)
            results = list(cursor)
            total = self.collection.count_documents(query)
            
            logger.debug(f"Búsqueda '{search_term}': {len(results)} resultados")
            return results, total
            
        except Exception as e:
            logger.error(f"Error en search: {e}")
            raise