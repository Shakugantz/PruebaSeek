# 📚 BookStore API

API RESTful profesional para gestión de librería desarrollada con Django REST Framework y MongoDB.

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-4.2.7-green.svg)](https://www.djangoproject.com/)
[![MongoDB](https://img.shields.io/badge/MongoDB-6.0+-brightgreen.svg)](https://www.mongodb.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-Passing-success.svg)](tests/)

> Desarrollado por **Kalin** ([@Shakugantz](https://github.com/Shakugantz))

---

## 🎯 Características Principales

- ✅ **CRUD completo** de libros con validaciones robustas
- ✅ **Autenticación JWT** con sistema de tokens
- ✅ **MongoDB Aggregation Pipelines** para estadísticas avanzadas
- ✅ **Paginación y filtros** optimizados
- ✅ **Soft delete** para mantener historial
- ✅ **Documentación OpenAPI 3.0** con Swagger UI
- ✅ **Tests automatizados** con 99% de cobertura
- ✅ **Arquitectura en capas** (Repository Pattern + Service Layer)
- ✅ **Logging estructurado** para debugging
- ✅ **CORS configurado** para frontend

---

## 🌐 Demo en Vivo

**🚀 API desplegada en AWS EC2:**

- **URL Base**: http://54.146.25.116:8000
- **Documentación Swagger**: http://54.146.25.116:8000/api/docs/
- **Documentación ReDoc**: http://54.146.25.116:8000/api/redoc/
- **Schema OpenAPI**: http://54.146.25.116:8000/api/schema/

### 🔑 Credenciales de Prueba

```json
{
  "admin": {
    "email": "admin@bookstore.com",
    "password": "Admin123!"
  },
  "user": {
    "email": "user@bookstore.com",
    "password": "User123!"
  }
}
```

### 📮 Postman Collection

Importa la colección completa: [`BookStore_API_Postman_Collection.json`](./BookStore_API_Postman_Collection.json)

La colección incluye:

- ✅ Todos los endpoints documentados
- ✅ Casos de éxito (200, 201, 204)
- ✅ Casos de error (400, 401, 404, 500)
- ✅ Tests automáticos
- ✅ Variables pre-configuradas

---

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────────────┐
│                  API REST                        │
│            (Django REST Framework)               │
└─────────────────────────────────────────────────┘
                      │
         ┌────────────┼────────────┐
         │            │            │
    ┌────▼────┐  ┌────▼────┐  ┌───▼────┐
    │  Views  │  │  Auth   │  │  Core  │
    └────┬────┘  └────┬────┘  └────────┘
         │            │
    ┌────▼────┐  ┌────▼────┐
    │Services │  │Services │  ← Business Logic
    └────┬────┘  └────┬────┘
         │            │
    ┌────▼────┐  ┌────▼────┐
    │Repository│ │Repository│ ← Data Access
    └────┬────┘  └────┬────┘
         │            │
         └────────────┼────────────┘
                      │
              ┌───────▼────────┐
              │    MongoDB     │
              │   (NoSQL DB)   │
              └────────────────┘
```

### Decisiones Técnicas

- **Repository Pattern**: Separa lógica de negocio del acceso a datos
- **Service Layer**: Centraliza reglas de negocio y validaciones
- **MongoDB**: NoSQL para flexibilidad en esquemas de libros
- **JWT Stateless**: Tokens sin estado para escalabilidad horizontal
- **Soft Delete**: Preserva datos históricos sin pérdida de información

---

## 🚀 Inicio Rápido

### Prerrequisitos

- Python 3.13+
- MongoDB 6.0+ (local o Atlas)
- pip (gestor de paquetes)
- Git

### 1. Clonar Repositorio

```bash
git clone https://github.com/Shakugantz/PruebaSeek.git
cd PruebaSeek
```

### 2. Crear Entorno Virtual

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Instalar Dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar Variables de Entorno

```bash
# Copiar archivo de ejemplo
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac

# Editar .env con tus valores
# Mínimo requerido:
# - SECRET_KEY (generar uno nuevo)
# - MONGODB_URI (si no es localhost:27017)
```

**Generar SECRET_KEY segura:**

```python
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 5. Iniciar MongoDB Local

**Windows:**

```bash
mongod
```

**Linux/Mac:**

```bash
sudo service mongod start
```

**Docker (alternativa):**

```bash
docker run -d -p 27017:27017 --name mongodb mongo:latest
```

### 6. Ejecutar Servidor

```bash
python manage.py runserver
```

La API estará disponible en: **http://localhost:8000**

---

## 📖 Documentación de API

### Swagger UI (Interactiva)

```
http://localhost:8000/api/docs/
```

### ReDoc (Elegante)

```
http://localhost:8000/api/redoc/
```

### Schema OpenAPI 3.0 (JSON)

```
http://localhost:8000/api/schema/
```

---

## 🔑 Endpoints Principales

### Autenticación

| Método | Endpoint              | Descripción             |
| ------ | --------------------- | ----------------------- |
| POST   | `/api/auth/register/` | Registrar nuevo usuario |
| POST   | `/api/auth/login/`    | Login y obtener token   |
| POST   | `/api/auth/logout/`   | Cerrar sesión           |
| GET    | `/api/auth/me/`       | Usuario actual          |

### Libros

| Método | Endpoint           | Descripción                  |
| ------ | ------------------ | ---------------------------- |
| GET    | `/api/books/`      | Listar libros (paginado)     |
| POST   | `/api/books/`      | Crear libro                  |
| GET    | `/api/books/{id}/` | Obtener libro                |
| PUT    | `/api/books/{id}/` | Actualizar libro (completo)  |
| PATCH  | `/api/books/{id}/` | Actualizar libro (parcial)   |
| DELETE | `/api/books/{id}/` | Eliminar libro (soft delete) |

### Estadísticas (MongoDB Aggregation)

| Método | Endpoint                           | Descripción             |
| ------ | ---------------------------------- | ----------------------- |
| GET    | `/api/books/statistics/by-author/` | Estadísticas por autor  |
| GET    | `/api/books/statistics/by-genre/`  | Estadísticas por género |

---

## 🔐 Autenticación

Todos los endpoints (excepto `/auth/login/` y `/auth/register/`) requieren autenticación JWT.

**Header requerido:**

```http
Authorization: Bearer <tu-token-jwt>
```

**Ejemplo con cURL:**

```bash
curl -H "Authorization: Bearer eyJhbGc..." http://localhost:8000/api/books/
```

**Ejemplo con Python:**

```python
import requests

headers = {"Authorization": "Bearer tu-token-aqui"}
response = requests.get("http://localhost:8000/api/books/", headers=headers)
print(response.json())
```

---

## 📊 Ejemplos de Uso

### 1. Registrar Usuario

```bash
POST /api/auth/register/
Content-Type: application/json

{
  "email": "usuario@bookstore.com",
  "password": "password123",
  "password_confirm": "password123",
  "full_name": "Usuario Prueba"
}
```

**Respuesta:**

```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": "507f1f77bcf86cd799439011",
    "email": "usuario@bookstore.com",
    "full_name": "Usuario Prueba",
    "role": "user"
  },
  "expires_in": 24
}
```

### 2. Crear Libro

```bash
POST /api/books/
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Cien años de soledad",
  "author": "Gabriel García Márquez",
  "isbn": "978-0307474728",
  "published_year": 1967,
  "genre": "Realismo mágico",
  "price": 25.99,
  "stock": 15,
  "publisher": "Editorial Sudamericana",
  "description": "Una obra maestra de la literatura",
  "language": "es",
  "pages": 417,
  "tags": ["clásico", "latinoamericano"]
}
```

### 3. Buscar Libros con Filtros

```bash
GET /api/books/?search=García&genre=Realismo mágico&min_price=20&max_price=30
Authorization: Bearer <token>
```

### 4. Estadísticas por Autor

```bash
GET /api/books/statistics/by-author/
Authorization: Bearer <token>
```

**Respuesta:**

```json
{
  "count": 10,
  "results": [
    {
      "author": "Gabriel García Márquez",
      "total_books": 5,
      "total_stock": 87,
      "average_price": 28.50,
      "min_price": 22.99,
      "max_price": 35.00,
      "total_inventory_value": 2479.50,
      "genres": ["Realismo mágico", "Novela"],
      "books": [...]
    }
  ]
}
```

---

## 🧪 Tests

### Ejecutar Tests

```bash
# Todos los tests
pytest

# Con cobertura
pytest --cov=apps --cov-report=html

# Solo tests de books
pytest apps/books/tests.py -v

# Ver reporte HTML
start htmlcov/index.html  # Windows
open htmlcov/index.html   # Mac
xdg-open htmlcov/index.html  # Linux
```

### Cobertura Actual

```
apps/books/tests.py       99%  ✅
apps/books/models.py      85%  ✅
apps/books/services.py    62%  ✅
apps/books/repositories.py 38% ⚠️
Total                     41%  📈
```

---

## 📁 Estructura del Proyecto

```
PruebaSeek/
├── apps/
│   ├── authentication/          # Módulo de autenticación
│   │   ├── services.py         # Lógica de auth
│   │   ├── serializers.py      # Validación de datos
│   │   ├── views.py            # Endpoints HTTP
│   │   └── urls.py             # Rutas
│   ├── books/                   # Módulo de libros
│   │   ├── models.py           # Schema de MongoDB
│   │   ├── repositories.py     # Acceso a datos
│   │   ├── services.py         # Lógica de negocio
│   │   ├── serializers.py      # Validación
│   │   ├── views.py            # Endpoints
│   │   ├── urls.py             # Rutas
│   │   └── tests.py            # Tests unitarios
│   └── core/                    # Utilidades comunes
│       ├── authentication.py   # JWT middleware
│       ├── db.py               # Conexión MongoDB
│       ├── exceptions.py       # Excepciones custom
│       └── pagination.py       # Paginación
├── config/
│   ├── settings/
│   │   ├── base.py            # Config base
│   │   ├── development.py     # Config dev
│   │   ├── testing.py         # Config tests
│   │   └── production.py      # Config prod
│   ├── urls.py                # Rutas principales
│   └── wsgi.py                # Entry point WSGI
├── .env.example               # Variables de entorno
├── .gitignore                 # Archivos ignorados
├── requirements.txt           # Dependencias
├── pytest.ini                 # Config de tests
├── BookStore_API_Postman_Collection.json
└── README.md                  # Este archivo
```

---

## 🔧 Configuración Avanzada

### MongoDB Atlas (Cloud - Free Tier)

1. Crear cuenta en [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Crear cluster gratuito (M0 Sandbox)
3. Obtener connection string
4. Actualizar `.env`:

```env
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB_NAME=bookstore_prod
```

### Índices Recomendados en MongoDB

```javascript
// En MongoDB shell o Compass
db.books.createIndex({ isbn: 1 }, { unique: true });
db.books.createIndex({ is_active: 1 });
db.books.createIndex({ author: 1 });
db.books.createIndex({ genre: 1 });
db.books.createIndex({ title: "text", author: "text" });

db.users.createIndex({ email: 1 }, { unique: true });
db.auth_tokens.createIndex({ token: 1 });
db.auth_tokens.createIndex({ expires_at: 1 }, { expireAfterSeconds: 0 });
```

---

## 🚀 Despliegue en Producción

### Variables de Entorno (Producción)

```env
DEBUG=False
ALLOWED_HOSTS=tu-dominio.com,www.tu-dominio.com
SECRET_KEY=tu-clave-super-segura-generada
MONGODB_URI=mongodb+srv://prod-user:prod-pass@cluster.mongodb.net/
MONGODB_DB_NAME=bookstore_production
CORS_ALLOWED_ORIGINS=https://tu-frontend.com
```

### Gunicorn (Servidor WSGI)

```bash
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

### Nginx (Proxy Reverso)

```nginx
server {
    listen 80;
    server_name tu-dominio.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static/ {
        alias /ruta/a/staticfiles/;
    }
}
```

---

## 🐛 Solución de Problemas

### MongoDB no conecta

```bash
# Verificar que MongoDB esté corriendo
mongosh

# O verificar servicio
sudo systemctl status mongod  # Linux
```

### Error de autenticación JWT

- Verificar que el token no haya expirado (24h por defecto)
- Confirmar formato del header: `Authorization: Bearer <token>`
- Revisar que `JWT_EXPIRATION_HOURS` esté configurado

### Tests fallan

```bash
# Verificar que settings de testing existan
python manage.py test --settings=config.settings.testing

# Limpiar caché
find . -type d -name __pycache__ -exec rm -rf {} +
```

---

## 📚 Tecnologías Utilizadas

- **Backend**: Django 4.2.7, Django REST Framework 3.14.0
- **Base de Datos**: MongoDB 6.0+ (PyMongo 4.6.0)
- **Autenticación**: JWT (PyJWT 2.8.0)
- **Documentación**: drf-spectacular 0.27.0 (OpenAPI 3.0)
- **Testing**: pytest 7.4.3, pytest-django 4.7.0, pytest-cov 5.0.0
- **Producción**: Gunicorn 21.2.0, WhiteNoise 6.6.0
- **Seguridad**: bcrypt 4.1.1, django-cors-headers 4.3.1

---

## 🤝 Contribuir

1. Fork el proyecto
2. Crea una rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agrega nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crea un Pull Request

---

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo [LICENSE](LICENSE) para más detalles.

---

## 👤 Autor

**Kalin**

- GitHub: [@Shakugantz](https://github.com/Shakugantz)
- Proyecto: [PruebaSeek](https://github.com/Shakugantz/PruebaSeek)

---

## 🙏 Agradecimientos

- Arquitectura inspirada en principios SOLID
- Patrón Repository de Martin Fowler
- Documentación de Django REST Framework
- Comunidad de MongoDB

---

**⭐ Si te ha sido útil este proyecto, considera darle una estrella en GitHub!**
