# app/loaders/database.py
# Centraliza la creación del engine y la session async para toda la app.

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.config import settings

# Crea el engine async de SQLAlchemy usando asyncpg.
# pool_pre_ping verifica que la conexión siga viva antes de usarla.
engine = create_async_engine(
    settings.DATABASE_URL,     # debe ser "postgresql+asyncpg://user:pass@host:port/db"
    future=True,
    echo=False,
    pool_pre_ping=True,        # **importante**: evita usar conexiones muertas
    # opcional: ajustar tamaño del pool si tu Postgres lo permite
    # pool_size=5, max_overflow=10
)

# session factory async (útil para dependencias get_db)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
