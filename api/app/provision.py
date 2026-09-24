from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import os
import psycopg

from .mikrotik import get_connection

router = APIRouter(
    prefix="/provision",
    tags=["Provisión ISP"]
)

DATABASE_URL = os.getenv("DATABASE_URL")


class ProvisionCliente(BaseModel):
    nombre: str
    telefono: str | None = None
    email: str | None = None
    direccion: str | None = None

    plan_id: int

    username: str
    password: str

    ip: str | None = None
    mac: str | None = None


def convertir_perfil_mikrotik(nombre_plan: str) -> str:
    """
    Convierte el nombre comercial del plan al nombre
    utilizado por el HotSpot Profile de MikroTik.

    Ejemplos:
        Fibra 50  -> Fibra50
        Fibra 100 -> Fibra100
        Fibra 200 -> Fibra200
    """

    return nombre_plan.replace(" ", "")


@router.post("/cliente")
def provisionar_cliente(data: ProvisionCliente):

    cliente_id = None

    # =====================================================
    # 1. CREAR CLIENTE EN POSTGRESQL
    # =====================================================

    try:

        with psycopg.connect(DATABASE_URL) as conn:

            with conn.cursor() as cur:

                # -----------------------------------------
                # Buscar plan
                # -----------------------------------------

                cur.execute(
                    """
                    SELECT id, nombre
                    FROM planes
                    WHERE id = %s
                    """,
                    (data.plan_id,)
                )

                plan = cur.fetchone()

                if not plan:
                    raise HTTPException(
                        status_code=404,
                        detail="Plan no encontrado"
                    )

                plan_id, plan_nombre = plan

                # -----------------------------------------
                # Convertir nombre a perfil MikroTik
                # -----------------------------------------

                profile_mikrotik = convertir_perfil_mikrotik(
                    plan_nombre
                )

                # -----------------------------------------
                # Crear cliente
                # -----------------------------------------

                cur.execute(
                    """
                    INSERT INTO clientes
                    (
                        nombre,
                        telefono,
                        email,
                        direccion
                    )
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        data.nombre,
                        data.telefono,
                        data.email,
                        data.direccion
                    )
                )

                cliente_id = cur.fetchone()[0]

            conn.commit()

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Error creando cliente en PostgreSQL: {e}"
        )

    # =====================================================
    # 2. CREAR USUARIO EN MIKROTIK
    # =====================================================

    pool = None

    try:

        pool = get_connection()

        api = pool.get_api()

        resource = api.get_resource(
            "/ip/hotspot/user"
        )

        # -----------------------------------------
        # Verificar si usuario ya existe
        # -----------------------------------------

        existente = resource.get(
            name=data.username
        )

        if existente:

            raise HTTPException(
                status_code=409,
                detail=f"El usuario {data.username} ya existe en MikroTik"
            )

        # -----------------------------------------
        # Verificar que el perfil exista
        # -----------------------------------------

        profile_resource = api.get_resource(
            "/ip/hotspot/user/profile"
        )

        perfiles = profile_resource.get(
            name=profile_mikrotik
        )

        if not perfiles:

            raise HTTPException(
                status_code=400,
                detail=(
                    f"El plan '{plan_nombre}' existe en PostgreSQL, "
                    f"pero el perfil '{profile_mikrotik}' "
                    f"no existe en MikroTik"
                )
            )

        # -----------------------------------------
        # Datos del usuario HotSpot
        # -----------------------------------------

        datos = {
            "name": data.username,
            "password": data.password,
            "profile": profile_mikrotik,
            "comment": f"Cliente ISP #{cliente_id}"
        }

        # -----------------------------------------
        # Crear usuario
        # -----------------------------------------

        resultado = resource.add(
            **datos
        )

        # =================================================
        # 3. ACTUALIZAR SERVICIO EN POSTGRESQL
        # =================================================

        with psycopg.connect(DATABASE_URL) as conn:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    INSERT INTO servicios
                    (
                        cliente_id,
                        plan_id,
                        username,
                        ip,
                        mac,
                        activo
                    )
                    VALUES (%s, %s, %s, %s, %s, TRUE)
                    RETURNING id
                    """,
                    (
                        cliente_id,
                        plan_id,
                        data.username,
                        data.ip,
                        data.mac
                    )
                )

                servicio_id = cur.fetchone()[0]

            conn.commit()

        # =================================================
        # 4. RESPUESTA
        # =================================================

        return {
            "ok": True,
            "cliente_id": cliente_id,
            "servicio_id": servicio_id,
            "plan_id": plan_id,
            "plan": plan_nombre,
            "profile_mikrotik": profile_mikrotik,
            "username": data.username,
            "ip": data.ip,
            "mac": data.mac,
            "mikrotik": "provisionado",
            "mensaje": "Cliente provisionado correctamente"
        }

    except HTTPException:

        # -----------------------------------------
        # ROLLBACK DEL CLIENTE
        # -----------------------------------------

        if cliente_id:

            try:

                with psycopg.connect(DATABASE_URL) as conn:

                    with conn.cursor() as cur:

                        cur.execute(
                            """
                            DELETE FROM clientes
                            WHERE id = %s
                            """,
                            (cliente_id,)
                        )

                    conn.commit()

            except Exception:
                pass

        raise

    except Exception as e:

        # =================================================
        # ROLLBACK POSTGRESQL
        # =================================================

        if cliente_id:

            try:

                with psycopg.connect(DATABASE_URL) as conn:

                    with conn.cursor() as cur:

                        cur.execute(
                            """
                            DELETE FROM clientes
                            WHERE id = %s
                            """,
                            (cliente_id,)
                        )

                    conn.commit()

            except Exception:
                pass

        raise HTTPException(
            status_code=500,
            detail=f"Error provisionando MikroTik: {e}"
        )

    finally:

        if pool:

            try:
                pool.disconnect()
            except Exception:
                pass
