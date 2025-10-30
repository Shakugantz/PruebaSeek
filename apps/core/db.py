"""
Gestión de conexión a MongoDB usando pymongo
Implementa patrón Singleton para conexión eficiente
"""

from pymongo import MongoClient
from pymongo.database import Database
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class MongoDBConnection:
    """
    Singleton para gestionar la conexión a MongoDB
    Garantiza una única instancia de conexión en toda la aplicación
    """
    _instance = None
    _client = None
    _db = None
    
    def __new__(cls):
        """Implementación del patrón Singleton"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def connect(self) -> Database:
        """
        Establece conexión con MongoDB
        
        Returns:
            Database: Instancia de la base de datos MongoDB
            
        Raises:
            Exception: Si falla la conexión
        """
        if self._client is None:
            try:
                self._client = MongoClient(
                    settings.MONGODB_URI,
                    maxPoolSize=settings.MONGODB_MAX_POOL_SIZE,
                    minPoolSize=settings.MONGODB_MIN_POOL_SIZE,
                    serverSelectionTimeoutMS=5000,
                )
                self._db = self._client[settings.MONGODB_DB_NAME]
                
                # Test de conexión
                self._client.server_info()
                logger.info(f"MongoDB conectado exitosamente a {settings.MONGODB_DB_NAME}")
                
                # Crear índices
                self._create_indexes()
                
            except Exception as e:
                logger.error(f"Error al conectar con MongoDB: {e}")
                raise
        
        return self._db
    
    def _create_indexes(self):
        """Crea índices necesarios en las colecciones"""
        try:
            # Índices para colección de libros
            books_collection = self._db[settings.MONGODB_COLLECTIONS['BOOKS']]
            books_collection.create_index('isbn', unique=True)
            books_collection.create_index('title')
            books_collection.create_index('author')
            books_collection.create_index('genre')
            books_collection.create_index('is_active')
            
            # Índices para colección de usuarios
            users_collection = self._db[settings.MONGODB_COLLECTIONS['USERS']]
            users_collection.create_index('email', unique=True)
            
            # Índices para colección de tokens
            tokens_collection = self._db[settings.MONGODB_COLLECTIONS['TOKENS']]
            tokens_collection.create_index('token', unique=True)
            tokens_collection.create_index('expires_at')
            
            logger.info("Índices de MongoDB creados exitosamente")
        except Exception as e:
            logger.warning(f"Error al crear índices: {e}")
    
    def get_database(self) -> Database:
        """
        Obtiene la instancia de la base de datos
        
        Returns:
            Database: Instancia de la base de datos MongoDB
        """
        if self._db is None:
            return self.connect()
        return self._db
    
    def close(self):
        """Cierra la conexión a MongoDB"""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
            logger.info("Conexión a MongoDB cerrada")


# Instancia global del singleton
mongo_connection = MongoDBConnection()


def get_db() -> Database:
    """
    Función helper para obtener la base de datos
    
    Returns:
        Database: Instancia de la base de datos MongoDB
    """
    return mongo_connection.get_database()