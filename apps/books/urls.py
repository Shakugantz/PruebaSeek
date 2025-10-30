"""
URLs para el módulo de libros
Define las rutas de los endpoints
"""

from django.urls import path
from apps.books.views import (
    BookListCreateView,
    BookDetailView,
    BookStatisticsByAuthorView,
    BookStatisticsByGenreView
)

app_name = 'books'

urlpatterns = [
    # Estadísticas (deben ir ANTES del patrón genérico <book_id>)
    path('statistics/by-author/', BookStatisticsByAuthorView.as_view(), name='stats-by-author'),
    path('statistics/by-genre/', BookStatisticsByGenreView.as_view(), name='stats-by-genre'),
    
    # CRUD de libros
    path('', BookListCreateView.as_view(), name='book-list-create'),
    path('<str:book_id>/', BookDetailView.as_view(), name='book-detail'),
]