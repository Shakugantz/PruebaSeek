"""
Serializers para el módulo de libros
Define la estructura de entrada/salida de datos
"""

from rest_framework import serializers
from datetime import datetime


class BookSerializer(serializers.Serializer):
    """
    Serializer principal para operaciones CRUD de libros
    """
    id = serializers.CharField(read_only=True, help_text="ID único del libro")
    
    title = serializers.CharField(
        max_length=200,
        required=True,
        help_text="Título del libro"
    )
    
    author = serializers.CharField(
        max_length=100,
        required=True,
        help_text="Autor del libro"
    )
    
    isbn = serializers.CharField(
        max_length=17,
        required=True,
        help_text="Código ISBN único (10 o 13 dígitos)"
    )
    
    published_year = serializers.IntegerField(
        min_value=1000,
        max_value=2100,
        required=True,
        help_text="Año de publicación"
    )
    
    genre = serializers.CharField(
        max_length=50,
        required=True,
        help_text="Género literario"
    )
    
    price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0,
        required=True,
        help_text="Precio del libro"
    )
    
    stock = serializers.IntegerField(
        min_value=0,
        required=True,
        help_text="Cantidad en inventario"
    )
    
    publisher = serializers.CharField(
        max_length=100,
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text="Editorial del libro"
    )
    
    description = serializers.CharField(
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text="Descripción o sinopsis del libro"
    )
    
    language = serializers.CharField(
        max_length=10,
        default='es',
        help_text="Idioma del libro (código ISO)"
    )
    
    pages = serializers.IntegerField(
        min_value=1,
        required=False,
        allow_null=True,
        help_text="Número de páginas"
    )
    
    tags = serializers.ListField(
        child=serializers.CharField(max_length=50),
        required=False,
        allow_null=True,
        help_text="Etiquetas del libro"
    )
    
    created_at = serializers.DateTimeField(
        read_only=True,
        help_text="Fecha de creación del registro"
    )
    
    updated_at = serializers.DateTimeField(
        read_only=True,
        help_text="Fecha de última actualización"
    )
    
    is_active = serializers.BooleanField(
        read_only=True,
        help_text="Estado del libro"
    )
    
    def validate_isbn(self, value):
        """
        Valida formato de ISBN (10 o 13 dígitos)
        """
        # Remover guiones y espacios
        isbn_clean = value.replace('-', '').replace(' ', '')
        
        if not isbn_clean.isdigit():
            raise serializers.ValidationError(
                "El ISBN debe contener solo números (puede incluir guiones)"
            )
        
        if len(isbn_clean) not in [10, 13]:
            raise serializers.ValidationError(
                "El ISBN debe tener 10 o 13 dígitos"
            )
        
        return value
    
    def validate_published_year(self, value):
        """
        Valida que el año no sea futuro
        """
        current_year = datetime.now().year
        if value > current_year + 1:
            raise serializers.ValidationError(
                f"El año de publicación no puede ser mayor a {current_year + 1}"
            )
        return value


class BookUpdateSerializer(serializers.Serializer):
    """
    Serializer para actualizaciones parciales de libros
    Todos los campos son opcionales
    """
    title = serializers.CharField(max_length=200, required=False)
    author = serializers.CharField(max_length=100, required=False)
    isbn = serializers.CharField(max_length=17, required=False)
    published_year = serializers.IntegerField(min_value=1000, max_value=2100, required=False)
    genre = serializers.CharField(max_length=50, required=False)
    price = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0, required=False)
    stock = serializers.IntegerField(min_value=0, required=False)
    publisher = serializers.CharField(max_length=100, required=False, allow_null=True)
    description = serializers.CharField(required=False, allow_null=True)
    language = serializers.CharField(max_length=10, required=False)
    pages = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    tags = serializers.ListField(child=serializers.CharField(max_length=50), required=False)


class BookStatisticsByAuthorSerializer(serializers.Serializer):
    """
    Serializer para estadísticas agrupadas por autor
    """
    author = serializers.CharField(help_text="Nombre del autor")
    total_books = serializers.IntegerField(help_text="Total de libros del autor")
    total_stock = serializers.IntegerField(help_text="Stock total de libros")
    average_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Precio promedio"
    )
    min_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Precio mínimo"
    )
    max_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Precio máximo"
    )
    total_inventory_value = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        help_text="Valor total del inventario"
    )
    genres = serializers.ListField(
        child=serializers.CharField(),
        help_text="Géneros en los que escribe"
    )
    books = serializers.ListField(
        child=serializers.DictField(),
        help_text="Lista de libros del autor"
    )


class BookStatisticsByGenreSerializer(serializers.Serializer):
    """
    Serializer para estadísticas agrupadas por género
    """
    genre = serializers.CharField(help_text="Nombre del género")
    total_books = serializers.IntegerField(help_text="Total de libros del género")
    total_stock = serializers.IntegerField(help_text="Stock total")
    average_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Precio promedio"
    )
    total_authors = serializers.IntegerField(help_text="Número de autores diferentes")
    total_value = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        help_text="Valor total del inventario"
    )


class BookListResponseSerializer(serializers.Serializer):
    """
    Serializer para respuesta de lista paginada
    """
    count = serializers.IntegerField(help_text="Total de registros")
    page = serializers.IntegerField(help_text="Página actual")
    page_size = serializers.IntegerField(help_text="Tamaño de página")
    total_pages = serializers.IntegerField(help_text="Total de páginas")
    results = BookSerializer(many=True, help_text="Lista de libros")