from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import psycopg
import os

router = APIRouter(prefix="/planes", tags=["Planes"])

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://ispadmin:Cambia_Esta_Clave_123!@postgres:5432/isp"
)


class PlanCreate(BaseModel):
    nombre: str
    velocidad_bajada_mbps: int
    velocidad_subida_mbps: int
    precio_mensual: float


@router.post("/")
def crear_plan(plan: PlanCreate):

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                INSERT INTO planes
                (
                    nombre,
                    velocidad_bajada_mbps,
                    velocidad_subida_mbps,
                    precio_mensual
                )
                VALUES (%s, %s, %s, %s)
                RETURNING
                    id,
                    nombre,
                    velocidad_bajada_mbps,
                    velocidad_subida_mbps,
                    precio_mensual,
                    activo
                """,
                (
                    plan.nombre,
                    plan.velocidad_bajada_mbps,
                    plan.velocidad_subida_mbps,
                    plan.precio_mensual
                )
            )

            row = cur.fetchone()
            conn.commit()

    return {
        "id": row[0],
        "nombre": row[1],
        "bajada_mbps": row[2],
        "subida_mbps": row[3],
        "precio_mensual": float(row[4]),
        "activo": row[5]
    }


@router.get("/")
def listar_planes():

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    id,
                    nombre,
                    velocidad_bajada_mbps,
                    velocidad_subida_mbps,
                    precio_mensual,
                    activo
                FROM planes
                ORDER BY id
                """
            )

            rows = cur.fetchall()

    return [
        {
            "id": row[0],
            "nombre": row[1],
            "bajada_mbps": row[2],
            "subida_mbps": row[3],
            "precio_mensual": float(row[4]),
            "activo": row[5]
        }
        for row in rows
    ]


@router.get("/{plan_id}")
def obtener_plan(plan_id: int):

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    id,
                    nombre,
                    velocidad_bajada_mbps,
                    velocidad_subida_mbps,
                    precio_mensual,
                    activo
                FROM planes
                WHERE id = %s
                """,
                (plan_id,)
            )

            row = cur.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Plan no encontrado"
        )

    return {
        "id": row[0],
        "nombre": row[1],
        "bajada_mbps": row[2],
        "subida_mbps": row[3],
        "precio_mensual": float(row[4]),
        "activo": row[5]
    }
