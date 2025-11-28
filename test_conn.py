# test_conn.py
import asyncio
import asyncpg

DATABASE_URL = "postgresql://postgres:TU_PASS@localhost:5432/TU_DB"

async def main():
    try:
        print("Intentando conectar a:", DATABASE_URL)
        conn = await asyncpg.connect(DATABASE_URL, timeout=10)
        row = await conn.fetchrow("SELECT now() as now")
        print("Conectado. Hora DB:", row["now"])
        await conn.close()
        print("Conexión cerrada correctamente.")
    except Exception as e:
        print("Error al conectar:", type(e).__name__, e)

if __name__ == "__main__":
    asyncio.run(main())
# test_conn.py
import asyncio
import asyncpg

DATABASE_URL = "postgresql://postgres:estaesminuevacontra@localhost:5432/gitas_soft"

async def main():
    try:
        print("Intentando conectar a:", DATABASE_URL)
        conn = await asyncpg.connect(DATABASE_URL, timeout=10)
        row = await conn.fetchrow("SELECT now() as now")
        print("Conectado. Hora DB:", row["now"])
        await conn.close()
        print("Conexión cerrada correctamente.")
    except Exception as e:
        print("Error al conectar:", type(e).__name__, e)

if __name__ == "__main__":
    asyncio.run(main())
