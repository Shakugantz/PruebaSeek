"""
Script para cargar datos iniciales en MongoDB
Crea usuarios de prueba y libros de ejemplo
"""

import os
import sys
import django
import bcrypt
from datetime import datetime

# Configurar Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.core.db import get_db
from django.conf import settings
from apps.books.models import BookSchema, UserSchema


def create_users():
    """
    Crea usuarios de prueba
    """
    db = get_db()
    users_collection = db[settings.MONGODB_COLLECTIONS['USERS']]
    
    # Limpiar colección
    users_collection.delete_many({})
    
    users = [
        {
            'email': 'admin@bookstore.com',
            'password': 'Admin123!',
            'full_name': 'Administrador Principal',
            'role': 'admin'
        },
        {
            'email': 'user@bookstore.com',
            'password': 'User123!',
            'full_name': 'Usuario Estándar',
            'role': 'user'
        }
    ]
    
    print("\n📝 Creando usuarios...")
    for user_data in users:
        # Encriptar password
        password_hash = bcrypt.hashpw(
            user_data['password'].encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')
        
        # Crear documento
        user_doc = UserSchema.create_document(
            email=user_data['email'],
            password_hash=password_hash,
            full_name=user_data['full_name'],
            role=user_data['role']
        )
        
        result = users_collection.insert_one(user_doc)
        print(f"   ✅ Usuario creado: {user_data['email']} (password: {user_data['password']})")
    
    print(f"\n✨ Total usuarios creados: {len(users)}")


def create_books():
    """
    Crea libros de ejemplo
    """
    db = get_db()
    books_collection = db[settings.MONGODB_COLLECTIONS['BOOKS']]
    
    # Limpiar colección
    books_collection.delete_many({})
    
    books_data = [
        {
            'title': 'Cien años de soledad',
            'author': 'Gabriel García Márquez',
            'isbn': '978-0307474728',
            'published_year': 1967,
            'genre': 'Realismo mágico',
            'price': 25.99,
            'stock': 15,
            'publisher': 'Editorial Sudamericana',
            'description': 'La historia de la familia Buendía a lo largo de siete generaciones en el pueblo ficticio de Macondo.',
            'language': 'es',
            'pages': 417,
            'tags': ['clásico', 'literatura latinoamericana', 'realismo mágico']
        },
        {
            'title': 'El amor en los tiempos del cólera',
            'author': 'Gabriel García Márquez',
            'isbn': '978-0307389732',
            'published_year': 1985,
            'genre': 'Romance',
            'price': 22.50,
            'stock': 20,
            'publisher': 'Editorial Sudamericana',
            'description': 'Una historia de amor que transcurre a lo largo de más de 50 años.',
            'language': 'es',
            'pages': 368,
            'tags': ['romance', 'clásico', 'literatura latinoamericana']
        },
        {
            'title': 'La casa de los espíritus',
            'author': 'Isabel Allende',
            'isbn': '978-0525433446',
            'published_year': 1982,
            'genre': 'Ficción histórica',
            'price': 24.99,
            'stock': 12,
            'publisher': 'Plaza & Janés',
            'description': 'La saga de la familia Trueba en el Chile del siglo XX.',
            'language': 'es',
            'pages': 433,
            'tags': ['ficción histórica', 'familia', 'chile']
        },
        {
            'title': '1984',
            'author': 'George Orwell',
            'isbn': '978-0451524935',
            'published_year': 1949,
            'genre': 'Distopía',
            'price': 18.99,
            'stock': 30,
            'publisher': 'Secker & Warburg',
            'description': 'Una visión distópica de una sociedad totalitaria bajo vigilancia constante.',
            'language': 'en',
            'pages': 328,
            'tags': ['distopía', 'ciencia ficción', 'clásico']
        },
        {
            'title': 'Don Quijote de la Mancha',
            'author': 'Miguel de Cervantes',
            'isbn': '978-0142437230',
            'published_year': 1605,
            'genre': 'Novela',
            'price': 29.99,
            'stock': 8,
            'publisher': 'Francisco de Robles',
            'description': 'Las aventuras del ingenioso hidalgo Don Quijote de la Mancha.',
            'language': 'es',
            'pages': 863,
            'tags': ['clásico', 'literatura española', 'aventuras']
        },
        {
            'title': 'El principito',
            'author': 'Antoine de Saint-Exupéry',
            'isbn': '978-0156012195',
            'published_year': 1943,
            'genre': 'Fábula',
            'price': 15.99,
            'stock': 25,
            'publisher': 'Reynal & Hitchcock',
            'description': 'La historia de un pequeño príncipe que viaja de planeta en planeta.',
            'language': 'fr',
            'pages': 96,
            'tags': ['infantil', 'fábula', 'filosofía']
        },
        {
            'title': 'Rayuela',
            'author': 'Julio Cortázar',
            'isbn': '978-8437604572',
            'published_year': 1963,
            'genre': 'Novela experimental',
            'price': 27.50,
            'stock': 10,
            'publisher': 'Editorial Sudamericana',
            'description': 'Una novela que puede leerse en múltiples órdenes.',
            'language': 'es',
            'pages': 600,
            'tags': ['experimental', 'literatura argentina', 'vanguardia']
        },
        {
            'title': 'Ficciones',
            'author': 'Jorge Luis Borges',
            'isbn': '978-0802130303',
            'published_year': 1944,
            'genre': 'Cuentos',
            'price': 19.99,
            'stock': 18,
            'publisher': 'Sur',
            'description': 'Colección de cuentos que exploran temas metafísicos y filosóficos.',
            'language': 'es',
            'pages': 174,
            'tags': ['cuentos', 'metafísica', 'literatura argentina']
        },
        {
            'title': 'Crimen y castigo',
            'author': 'Fiódor Dostoyevski',
            'isbn': '978-0143058144',
            'published_year': 1866,
            'genre': 'Novela psicológica',
            'price': 26.99,
            'stock': 14,
            'publisher': 'The Russian Messenger',
            'description': 'La historia de Raskólnikov, un estudiante que comete un asesinato.',
            'language': 'ru',
            'pages': 671,
            'tags': ['clásico', 'psicológica', 'rusia']
        },
        {
            'title': 'Matar a un ruiseñor',
            'author': 'Harper Lee',
            'isbn': '978-0061120084',
            'published_year': 1960,
            'genre': 'Ficción',
            'price': 21.99,
            'stock': 22,
            'publisher': 'J. B. Lippincott & Co.',
            'description': 'Una historia sobre justicia racial en el sur de Estados Unidos.',
            'language': 'en',
            'pages': 324,
            'tags': ['ficción', 'justicia', 'clásico americano']
        }
    ]
    
    print("\n📚 Creando libros...")
    for book_data in books_data:
        # Crear documento
        book_doc = BookSchema.create_document(**book_data)
        
        result = books_collection.insert_one(book_doc)
        print(f"   ✅ Libro creado: {book_data['title']} - {book_data['author']}")
    
    print(f"\n✨ Total libros creados: {len(books_data)}")


def create_indexes():
    """
    Crea índices en las colecciones
    """
    db = get_db()
    
    print("\n🔍 Creando índices...")
    
    # Índices para libros
    books_collection = db[settings.MONGODB_COLLECTIONS['BOOKS']]
    books_collection.create_index('isbn', unique=True)
    books_collection.create_index('title')
    books_collection.create_index('author')
    books_collection.create_index('genre')
    books_collection.create_index('is_active')
    print("   ✅ Índices de libros creados")
    
    # Índices para usuarios
    users_collection = db[settings.MONGODB_COLLECTIONS['USERS']]
    users_collection.create_index('email', unique=True)
    print("   ✅ Índices de usuarios creados")
    
    # Índices para tokens
    tokens_collection = db[settings.MONGODB_COLLECTIONS['TOKENS']]
    tokens_collection.create_index('token', unique=True)
    tokens_collection.create_index('expires_at')
    print("   ✅ Índices de tokens creados")


def main():
    """
    Función principal que ejecuta el seeding
    """
    print("=" * 60)
    print("🌱 INICIANDO SEED DE DATOS")
    print("=" * 60)
    
    try:
        create_users()
        create_books()
        create_indexes()
        
        print("\n" + "=" * 60)
        print("✅ SEED COMPLETADO EXITOSAMENTE")
        print("=" * 60)
        print("\n📋 Credenciales de acceso:")
        print("   Admin: admin@bookstore.com / Admin123!")
        print("   User:  user@bookstore.com / User123!")
        print("\n🚀 Puedes iniciar el servidor con: python manage.py runserver")
        print("📖 Documentación API: http://localhost:8000/swagger/")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()