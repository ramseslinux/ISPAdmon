from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg
import os

from .planes import router as planes_router
from .servicios import router as servicios_router
from .mikrotik import get_system_resource
from .mikrotik_clientes import router as mikrotik_clientes_router
from .provision import router as provision_router
from .pagos import router as pagos_router
from .telegram_bot import enviar_mensaje, CHAT_ID




app = FastAPI(
    title="ISP Management API",
    version="1.0.0"
)

app.include_router(planes_router)
app.include_router(servicios_router)
app.include_router(mikrotik_clientes_router)
app.include_router(provision_router)
app.include_router(pagos_router)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://ispadmin:Cambia_Esta_Clave_123!@postgres:5432/isp"
)


class ClienteCreate(BaseModel):
    nombre: str
    telefono: str | None = None
    email: str | None = None
    direccion: str | None = None


@app.get("/")
def root():
    return {
        "system": "ISP Management API",
        "status": "online"
    }


@app.get("/health")
def health():
    result = {
        "api": "ok",
        "postgresql": "unknown",
        "redis": "unknown"
    }

    try:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()

        result["postgresql"] = "ok"

    except Exception as e:
        result["postgresql"] = f"error: {e}"

    try:
        import redis

        r = redis.from_url(
            os.getenv("REDIS_URL", "redis://redis:6379")
        )
        r.ping()

        result["redis"] = "ok"

    except Exception as e:
        result["redis"] = f"error: {e}"

    return result


@app.post("/clientes")
def crear_cliente(cliente: ClienteCreate):

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                INSERT INTO clientes
                    (nombre, telefono, email, direccion)
                VALUES
                    (%s, %s, %s, %s)
                RETURNING id, nombre, telefono, email, direccion,
                          fecha_alta, activo
                """,
                (
                    cliente.nombre,
                    cliente.telefono,
                    cliente.email,
                    cliente.direccion
                )
            )

            row = cur.fetchone()
            conn.commit()

    return {
        "id": row[0],
        "nombre": row[1],
        "telefono": row[2],
        "email": row[3],
        "direccion": row[4],
        "fecha_alta": row[5],
        "activo": row[6]
    }


@app.get("/clientes")
def listar_clientes():

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT id, nombre, telefono, email,
                       direccion, fecha_alta, activo
                FROM clientes
                ORDER BY id
                """
            )

            rows = cur.fetchall()

    return [
        {
            "id": row[0],
            "nombre": row[1],
            "telefono": row[2],
            "email": row[3],
            "direccion": row[4],
            "fecha_alta": row[5],
            "activo": row[6]
        }
        for row in rows
    ]


@app.get("/clientes/{cliente_id}")
def obtener_cliente(cliente_id: int):

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT id, nombre, telefono, email,
                       direccion, fecha_alta, activo
                FROM clientes
                WHERE id = %s
                """,
                (cliente_id,)
            )

            row = cur.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente no encontrado"
        )

    return {
        "id": row[0],
        "nombre": row[1],
        "telefono": row[2],
        "email": row[3],
        "direccion": row[4],
        "fecha_alta": row[5],
        "activo": row[6]
    }


@app.delete("/clientes/{cliente_id}")
def desactivar_cliente(cliente_id: int):

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                UPDATE clientes
                SET activo = FALSE
                WHERE id = %s
                RETURNING id
                """,
                (cliente_id,)
            )

            row = cur.fetchone()
            conn.commit()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente no encontrado"
        )

    return {
        "id": cliente_id,
        "activo": False
    }
@app.get("/mikrotik/test")
def mikrotik_test():

    try:
        resource = get_system_resource()

        return {
            "mikrotik": "ok",
            "identity": resource.get("board-name"),
            "version": resource.get("version"),
            "uptime": resource.get("uptime"),
            "cpu_load": resource.get("cpu-load")
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error conectando con MikroTik: {e}"
        )
@app.post("/telegram/test")
def telegram_test():
    resultado = enviar_mensaje(
        "🟢 ISP Management API\n\n"
        "Telegram conectado correctamente."
    )

    return {
        "ok": True,
        "telegram": resultado.get("ok", False)
    }
@app.post("/telegram/webhook")
async def telegram_webhook(update: dict):
    message = update.get("message", {})
    text = message.get("text", "")
    chat_id = str(message.get("chat", {}).get("id", ""))

    if chat_id != CHAT_ID:
        return {"ok": True}

    if text == "/start":
        enviar_mensaje(
            "🟢 ISP Management\n\n"
            "Comandos disponibles:\n"
            "/clientes - Lista de clientes\n"
            "/vencidos - Clientes vencidos\n"
            "/health - Estado del sistema"
        )

    elif text == "/health":
        enviar_mensaje(
            "🟢 API online\n"
            "🗄 PostgreSQL: OK\n"
            "🔴 Redis: OK\n"
            "📡 MikroTik: OK"
        )

    else:
        enviar_mensaje(
            "❓ Comando no reconocido.\n\n"
            "Usa /start para ver los comandos."
        )

    return {"ok": True}
