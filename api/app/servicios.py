from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import psycopg
import os

router = APIRouter(prefix="/servicios", tags=["Servicios"])

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://ispadmin:Cambia_Esta_Clave_123!@postgres:5432/isp"
)


class ServicioCreate(BaseModel):
    cliente_id: int
    plan_id: int
    username: str
    ip_address: str | None = None
    mac_address: str | None = None


@router.post("/")
def crear_servicio(servicio: ServicioCreate):

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:

            # Verificar cliente
            cur.execute(
                "SELECT id FROM clientes WHERE id = %s",
                (servicio.cliente_id,)
            )

            if cur.fetchone() is None:
                raise HTTPException(
                    status_code=404,
                    detail="Cliente no encontrado"
                )

            # Verificar plan
            cur.execute(
                "SELECT id FROM planes WHERE id = %s AND activo = TRUE",
                (servicio.plan_id,)
            )

            if cur.fetchone() is None:
                raise HTTPException(
                    status_code=404,
                    detail="Plan no encontrado o inactivo"
                )

            cur.execute(
                """
                INSERT INTO servicios
                (
                    cliente_id,
                    plan_id,
                    username,
                    ip_address,
                    mac_address
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING
                    id,
                    cliente_id,
                    plan_id,
                    username,
                    ip_address,
                    mac_address,
                    estado,
                    fecha_instalacion
                """,
                (
                    servicio.cliente_id,
                    servicio.plan_id,
                    servicio.username,
                    servicio.ip_address,
                    servicio.mac_address
                )
            )

            row = cur.fetchone()
            conn.commit()

    return {
        "id": row[0],
        "cliente_id": row[1],
        "plan_id": row[2],
        "username": row[3],
        "ip_address": str(row[4]) if row[4] else None,
        "mac_address": str(row[5]) if row[5] else None,
        "estado": row[6],
        "fecha_instalacion": row[7]
    }


@router.get("/")
def listar_servicios():

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    s.id,
                    s.cliente_id,
                    c.nombre AS cliente,
                    s.plan_id,
                    p.nombre AS plan,
                    s.username,
                    s.ip_address,
                    s.mac_address,
                    s.estado,
                    s.fecha_instalacion
                FROM servicios s
                JOIN clientes c ON c.id = s.cliente_id
                JOIN planes p ON p.id = s.plan_id
                ORDER BY s.id
                """
            )

            rows = cur.fetchall()

    return [
        {
            "id": row[0],
            "cliente_id": row[1],
            "cliente": row[2],
            "plan_id": row[3],
            "plan": row[4],
            "username": row[5],
            "ip_address": str(row[6]) if row[6] else None,
            "mac_address": str(row[7]) if row[7] else None,
            "estado": row[8],
            "fecha_instalacion": row[9]
        }
        for row in rows
    ]


@router.get("/{servicio_id}")
def obtener_servicio(servicio_id: int):

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    s.id,
                    s.cliente_id,
                    c.nombre,
                    s.plan_id,
                    p.nombre,
                    p.velocidad_bajada_mbps,
                    p.velocidad_subida_mbps,
                    s.username,
                    s.ip_address,
                    s.mac_address,
                    s.estado,
                    s.fecha_instalacion
                FROM servicios s
                JOIN clientes c ON c.id = s.cliente_id
                JOIN planes p ON p.id = s.plan_id
                WHERE s.id = %s
                """,
                (servicio_id,)
            )

            row = cur.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Servicio no encontrado"
        )

    return {
        "id": row[0],
        "cliente_id": row[1],
        "cliente": row[2],
        "plan_id": row[3],
        "plan": row[4],
        "bajada_mbps": row[5],
        "subida_mbps": row[6],
        "username": row[7],
        "ip_address": str(row[8]) if row[8] else None,
        "mac_address": str(row[9]) if row[9] else None,
        "estado": row[10],
        "fecha_instalacion": row[11]
    }
