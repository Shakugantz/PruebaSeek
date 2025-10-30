"""
Schemas y modelos de datos para la colección de libros
Define la estructura de documentos en MongoDB
"""

from datetime import datetime
from typing import Optional, List
from bson import ObjectId


class BookSchema:
    """
    Schema para validación y creación de documentos de libros
    Implementa el patrón Factory para creación de documentos
    """
    
    @staticmethod
    def create_document(
        title: str,
        author: str,
        isbn: str,
        published_year: int,
        genre: str,
        price: float,
        stock: int,
        publisher: Optional[str] = None,
        description: Optional[str] = None,
        language: str = "es",
        pages: Optional[int] = None,
        tags: Optional[List[str]] = None
    ) -> dict:
        """
        Crea un documento completo para inserción en MongoDB
        
        Args:
            title: Título del libro
            author: Autor del libro
            isbn: Código ISBN (debe ser único)
            published_year: Año de publicación
            genre: Género literario
            price: Precio del libro
            stock: Cantidad en inventario
            publisher: Editorial (opcional)
            description: Descripción del libro (opcional)
            language: Idioma del libro (default: 'es')
            pages: Número de páginas (opcional)
            tags: Lista de etiquetas (opcional)
            
        Returns:
            dict: Documento listo para inserción en MongoDB
        """
        return {
            'title': title,
            'author': author,
            'isbn': isbn,
            'published_year': published_year,
            'genre': genre,
            'price': float(price),
            'stock': int(stock),
            'publisher': publisher,
            'description': description,
            'language': language,
            'pages': pages if pages is not None else None,
            'tags': tags if tags else [],
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow(),
            'is_active': True
        }
    
    @staticmethod
    def update_document(data: dict) -> dict:
        """
        Prepara datos para actualización
        
        Args:
            data: Diccionario con campos a actualizar
            
        Returns:
            dict: Documento con timestamp actualizado
        """
        data['updated_at'] = datetime.utcnow()
        return data
    
    @staticmethod
    def get_collection_indexes() -> list:
        """
        Define los índices recomendados para la colección
        
        Returns:
            list: Lista de tuplas (campo, opciones)
        """
        return [
            ('isbn', {'unique': True}),
            ('title', {}),
            ('author', {}),
            ('genre', {}),
            ('published_year', {}),
            ('is_active', {}),
            ('created_at', {}),
        ]
    
    @staticmethod
    def serialize(document: dict) -> dict:
        """
        Serializa un documento de MongoDB para respuesta API
        Convierte ObjectId a string
        
        Args:
            document: Documento de MongoDB
            
        Returns:
            dict: Documento serializado
        """
        if '_id' in document:
            document['id'] = str(document.pop('_id'))
        
        # Convertir datetime a ISO format si es necesario
        if 'created_at' in document and isinstance(document['created_at'], datetime):
            document['created_at'] = document['created_at'].isoformat()
        if 'updated_at' in document and isinstance(document['updated_at'], datetime):
            document['updated_at'] = document['updated_at'].isoformat()
        
        return document


class UserSchema:
    """Schema para usuarios del sistema"""
    
    @staticmethod
    def create_document(
        email: str,
        password_hash: str,
        full_name: str,
        role: str = "user"
    ) -> dict:
        """
        Crea documento de usuario
        
        Args:
            email: Email único del usuario
            password_hash: Hash bcrypt de la contraseña
            full_name: Nombre completo
            role: Rol del usuario (user, admin)
            
        Returns:
            dict: Documento de usuario
        """
        return {
            'email': email,
            'password': password_hash,
            'full_name': full_name,
            'role': role,
            'is_active': True,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }