"""
Tests para el módulo de libros
Implementa pruebas unitarias y de integración
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from bson import ObjectId
from datetime import datetime

from apps.books.services import BookService
from apps.books.repositories import BookRepository
from apps.books.models import BookSchema
from apps.core.exceptions import ValidationError, NotFoundError


class TestBookSchema:
    """
    Tests para BookSchema
    Valida la creación correcta de documentos
    """
    
    def test_create_document_with_required_fields(self):
        """
        Test: Crear documento con campos requeridos
        """
        document = BookSchema.create_document(
            title="Cien años de soledad",
            author="Gabriel García Márquez",
            isbn="978-0307474728",
            published_year=1967,
            genre="Realismo mágico",
            price=25.99,
            stock=15
        )
        
        # Verificar campos requeridos
        assert document['title'] == "Cien años de soledad"
        assert document['author'] == "Gabriel García Márquez"
        assert document['isbn'] == "978-0307474728"
        assert document['published_year'] == 1967
        assert document['genre'] == "Realismo mágico"
        assert document['price'] == 25.99
        assert document['stock'] == 15
        
        # Verificar campos por defecto
        assert document['language'] == "es"
        assert document['tags'] == []
        assert document['is_active'] == True
        assert isinstance(document['created_at'], datetime)
        assert isinstance(document['updated_at'], datetime)
    
    def test_create_document_with_optional_fields(self):
        """
        Test: Crear documento con campos opcionales
        """
        document = BookSchema.create_document(
            title="El amor en los tiempos del cólera",
            author="Gabriel García Márquez",
            isbn="978-0307389732",
            published_year=1985,
            genre="Romance",
            price=22.50,
            stock=10,
            publisher="Editorial Sudamericana",
            description="Una historia de amor que dura 50 años",
            language="es",
            pages=368,
            tags=["clásico", "romance"]
        )
        
        # Verificar campos opcionales
        assert document['publisher'] == "Editorial Sudamericana"
        assert document['description'] == "Una historia de amor que dura 50 años"
        assert document['pages'] == 368
        assert document['tags'] == ["clásico", "romance"]
    
    def test_serialize_document(self):
        """
        Test: Serializar documento convirtiendo ObjectId a string
        """
        document = {
            '_id': ObjectId('507f1f77bcf86cd799439011'),
            'title': "Test Book",
            'author': "Test Author",
            'created_at': datetime(2024, 1, 1, 12, 0, 0),
            'updated_at': datetime(2024, 1, 1, 12, 0, 0)
        }
        
        serialized = BookSchema.serialize(document)
        
        # Verificar conversión de ObjectId
        assert '_id' not in serialized
        assert 'id' in serialized
        assert serialized['id'] == '507f1f77bcf86cd799439011'
        
        # Verificar conversión de datetime
        assert isinstance(serialized['created_at'], str)
        assert isinstance(serialized['updated_at'], str)


class TestBookRepository:
    """
    Tests para BookRepository
    Valida las operaciones de acceso a datos
    """
    
    @patch('apps.books.repositories.get_db')
    def test_find_all_returns_books_and_count(self, mock_get_db):
        """
        Test: find_all retorna lista de libros y total
        """
        # Mock de la base de datos
        mock_collection = MagicMock()
        mock_db = MagicMock()
        mock_db.__getitem__.return_value = mock_collection
        mock_get_db.return_value = mock_db
        
        # Mock de resultados
        mock_books = [
            {'_id': ObjectId(), 'title': 'Book 1', 'author': 'Author 1'},
            {'_id': ObjectId(), 'title': 'Book 2', 'author': 'Author 2'}
        ]
        mock_collection.find.return_value.sort.return_value.skip.return_value.limit.return_value = mock_books
        mock_collection.count_documents.return_value = 2
        
        # Ejecutar
        repository = BookRepository()
        books, total = repository.find_all(filters={'is_active': True}, skip=0, limit=10)
        
        # Verificar
        assert len(books) == 2
        assert total == 2
        mock_collection.find.assert_called_once()
    
    @patch('apps.books.repositories.get_db')
    def test_find_by_id_returns_book(self, mock_get_db):
        """
        Test: find_by_id retorna un libro específico
        """
        # Mock de la base de datos
        mock_collection = MagicMock()
        mock_db = MagicMock()
        mock_db.__getitem__.return_value = mock_collection
        mock_get_db.return_value = mock_db
        
        # Mock de resultado
        book_id = ObjectId()
        mock_book = {'_id': book_id, 'title': 'Test Book', 'is_active': True}
        mock_collection.find_one.return_value = mock_book
        
        # Ejecutar
        repository = BookRepository()
        book = repository.find_by_id(str(book_id))
        
        # Verificar
        assert book is not None
        assert book['title'] == 'Test Book'
        mock_collection.find_one.assert_called_once()
    
    @patch('apps.books.repositories.get_db')
    def test_create_inserts_book(self, mock_get_db):
        """
        Test: create inserta un nuevo libro
        """
        # Mock de la base de datos
        mock_collection = MagicMock()
        mock_db = MagicMock()
        mock_db.__getitem__.return_value = mock_collection
        mock_get_db.return_value = mock_db
        
        # Mock de resultado
        inserted_id = ObjectId()
        mock_result = MagicMock()
        mock_result.inserted_id = inserted_id
        mock_collection.insert_one.return_value = mock_result
        
        # Ejecutar
        repository = BookRepository()
        book_data = {'title': 'New Book', 'author': 'New Author'}
        result_id = repository.create(book_data)
        
        # Verificar
        assert result_id == str(inserted_id)
        mock_collection.insert_one.assert_called_once_with(book_data)


class TestBookService:
    """
    Tests para BookService
    Valida la lógica de negocio
    """
    
    @patch('apps.books.services.BookRepository')
    def test_list_books_with_pagination(self, mock_repository_class):
        """
        Test: list_books retorna libros paginados
        """
        # Mock del repositorio
        mock_repository = MagicMock()
        mock_repository_class.return_value = mock_repository
        
        # Mock de datos
        mock_books = [
            {'_id': ObjectId(), 'title': 'Book 1', 'author': 'Author 1'},
            {'_id': ObjectId(), 'title': 'Book 2', 'author': 'Author 2'}
        ]
        mock_repository.find_all.return_value = (mock_books, 2)
        
        # Ejecutar
        service = BookService()
        result = service.list_books(page=1, page_size=10)
        
        # Verificar
        assert result['count'] == 2
        assert len(result['results']) == 2
        assert result['page'] == 1
        assert result['page_size'] == 10
        mock_repository.find_all.assert_called_once()
    
    @patch('apps.books.services.BookRepository')
    def test_get_book_returns_book(self, mock_repository_class):
        """
        Test: get_book retorna un libro por ID
        """
        # Mock del repositorio
        mock_repository = MagicMock()
        mock_repository_class.return_value = mock_repository
        
        # Mock de datos
        book_id = ObjectId()
        mock_book = {
            '_id': book_id,
            'title': 'Test Book',
            'author': 'Test Author',
            'isbn': '1234567890',
            'price': 19.99,
            'stock': 10
        }
        mock_repository.find_by_id.return_value = mock_book
        
        # Ejecutar
        service = BookService()
        book = service.get_book(str(book_id))
        
        # Verificar
        assert 'id' in book
        assert book['title'] == 'Test Book'
        mock_repository.find_by_id.assert_called_once_with(str(book_id))
    
    @patch('apps.books.services.BookRepository')
    def test_get_book_raises_not_found_error(self, mock_repository_class):
        """
        Test: get_book lanza NotFoundError si el libro no existe
        """
        # Mock del repositorio
        mock_repository = MagicMock()
        mock_repository_class.return_value = mock_repository
        mock_repository.find_by_id.return_value = None
        
        # Ejecutar y verificar excepción
        service = BookService()
        with pytest.raises(NotFoundError):
            service.get_book('507f1f77bcf86cd799439011')
    
    @patch('apps.books.services.BookRepository')
    def test_create_book_success(self, mock_repository_class):
        """
        Test: create_book crea un libro exitosamente
        """
        # Mock del repositorio
        mock_repository = MagicMock()
        mock_repository_class.return_value = mock_repository
        
        # Mock: ISBN no existe
        mock_repository.find_by_isbn.return_value = None
        
        # Mock: Inserción exitosa
        new_id = ObjectId()
        mock_repository.create.return_value = str(new_id)
        
        # Mock: Retornar libro creado
        mock_repository.find_by_id.return_value = {
            '_id': new_id,
            'title': 'New Book',
            'author': 'New Author',
            'isbn': '9781234567890',
            'price': 29.99,
            'stock': 5
        }
        
        # Datos de entrada
        book_data = {
            'title': 'New Book',
            'author': 'New Author',
            'isbn': '9781234567890',
            'published_year': 2024,
            'genre': 'Fiction',
            'price': 29.99,
            'stock': 5
        }
        
        # Ejecutar
        service = BookService()
        book = service.create_book(book_data)
        
        # Verificar
        assert 'id' in book
        assert book['title'] == 'New Book'
        mock_repository.find_by_isbn.assert_called_once_with('9781234567890')
        mock_repository.create.assert_called_once()
    
    @patch('apps.books.services.BookRepository')
    def test_create_book_raises_validation_error_for_duplicate_isbn(self, mock_repository_class):
        """
        Test: create_book lanza ValidationError si el ISBN ya existe
        """
        # Mock del repositorio
        mock_repository = MagicMock()
        mock_repository_class.return_value = mock_repository
        
        # Mock: ISBN ya existe
        mock_repository.find_by_isbn.return_value = {
            '_id': ObjectId(),
            'isbn': '9781234567890'
        }
        
        # Datos de entrada
        book_data = {
            'title': 'Duplicate Book',
            'author': 'Author',
            'isbn': '9781234567890',
            'published_year': 2024,
            'genre': 'Fiction',
            'price': 19.99,
            'stock': 10
        }
        
        # Ejecutar y verificar excepción
        service = BookService()
        with pytest.raises(ValidationError) as exc_info:
            service.create_book(book_data)
        
        assert 'ISBN' in str(exc_info.value)
    
    @patch('apps.books.services.BookRepository')
    def test_delete_book_soft_delete(self, mock_repository_class):
        """
        Test: delete_book realiza soft delete
        """
        # Mock del repositorio
        mock_repository = MagicMock()
        mock_repository_class.return_value = mock_repository
        mock_repository.delete.return_value = True
        
        # Ejecutar
        service = BookService()
        result = service.delete_book('507f1f77bcf86cd799439011')
        
        # Verificar
        assert result == True
        mock_repository.delete.assert_called_once_with('507f1f77bcf86cd799439011')
    
    @patch('apps.books.services.BookRepository')
    def test_get_statistics_by_author(self, mock_repository_class):
        """
        Test: get_statistics_by_author ejecuta aggregation pipeline
        """
        # Mock del repositorio
        mock_repository = MagicMock()
        mock_repository_class.return_value = mock_repository
        
        # Mock de resultados de agregación
        mock_stats = [
            {
                'author': 'Gabriel García Márquez',
                'total_books': 5,
                'total_stock': 87,
                'average_price': 28.50,
                'genres': ['Realismo mágico', 'Novela']
            },
            {
                'author': 'Isabel Allende',
                'total_books': 3,
                'total_stock': 45,
                'average_price': 24.99,
                'genres': ['Ficción histórica']
            }
        ]
        mock_repository.aggregate.return_value = mock_stats
        
        # Ejecutar
        service = BookService()
        statistics = service.get_statistics_by_author()
        
        # Verificar
        assert len(statistics) == 2
        assert statistics[0]['author'] == 'Gabriel García Márquez'
        assert statistics[0]['total_books'] == 5
        mock_repository.aggregate.assert_called_once()


# Ejecutar tests con pytest
if __name__ == '__main__':
    pytest.main([__file__, '-v'])