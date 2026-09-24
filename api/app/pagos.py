from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import date, timedelta
import os
import psycopg

from .mikrotik import get_connection

router = APIRouter(
    prefix="/pagos",
    tags=["Pagos"]
)

DATABASE_URL = os.getenv("DATABASE_URL")


class PagoCrear(BaseModel):
    cliente_id: int
    monto: float
    metodo: str | None = None
    referencia: str | None = None
    dias_vigencia: int = 30


# =========================================================
# REGISTRAR PAGO
# =========================================================

@router.post("/")
def registrar_pago(data: PagoCrear):

    if data.monto <= 0:
        raise HTTPException(
            status_code=400,
            detail="El monto debe ser mayor que cero"
        )

    if data.dias_vigencia <= 0:
        raise HTTPException(
            status_code=400,
            detail="Los días de vigencia deben ser mayores que cero"
        )

    cliente_id = data.cliente_id
    fecha_pago = date.today()
    fecha_vencimiento = (
        fecha_pago + timedelta(days=data.dias_vigencia)
    )

    cliente = None
    servicio = None
    pago_id = None

    # =====================================================
    # 1. CONSULTAR CLIENTE Y SERVICIO
    # =====================================================

    try:

        with psycopg.connect(DATABASE_URL) as conn:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    SELECT id, nombre
                    FROM clientes
                    WHERE id = %s
                    AND activo = TRUE
                    """,
                    (cliente_id,)
                )

                cliente = cur.fetchone()

                if not cliente:
                    raise HTTPException(
                        status_code=404,
                        detail="Cliente no encontrado o inactivo"
                    )

                cur.execute(
                    """
                    SELECT
                        id,
                        username,
                        estado
                    FROM servicios
                    WHERE cliente_id = %s
                    ORDER BY id DESC
                    LIMIT 1
                    """,
                    (cliente_id,)
                )

                servicio = cur.fetchone()

                if not servicio:
                    raise HTTPException(
                        status_code=404,
                        detail="El cliente no tiene un servicio"
                    )

                servicio_id, username, estado_servicio = servicio

                if not username:
                    raise HTTPException(
                        status_code=400,
                        detail="El servicio no tiene username de MikroTik"
                    )

                # =================================================
                # 2. REGISTRAR PAGO
                # =================================================

                cur.execute(
                    """
                    INSERT INTO pagos
                    (
                        cliente_id,
                        monto,
                        fecha_pago,
                        metodo,
                        referencia,
                        fecha_vencimiento,
                        estado
                    )
                    VALUES
                    (%s, %s, CURRENT_TIMESTAMP, %s, %s, %s, 'pagado')
                    RETURNING id
                    """,
                    (
                        cliente_id,
                        data.monto,
                        data.metodo,
                        data.referencia,
                        fecha_vencimiento
                    )
                )

                pago_id = cur.fetchone()[0]

                # =================================================
                # 3. ACTIVAR SERVICIO EN POSTGRESQL
                # =================================================

                cur.execute(
                    """
                    UPDATE servicios
                    SET estado = 'activo'
                    WHERE id = %s
                    """,
                    (servicio_id,)
                )

            conn.commit()

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Error registrando pago: {e}"
        )

    # =========================================================
    # 4. ACTIVAR USUARIO EN MIKROTIK
    # =========================================================

    pool = None

    try:

        pool = get_connection()

        api = pool.get_api()

        resource = api.get_resource(
            "/ip/hotspot/user"
        )

        usuarios = resource.get(
            name=username
        )

        if not usuarios:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"El usuario {username} "
                    "no existe en MikroTik"
                )
            )

        usuario_id = usuarios[0]["id"]

        resource.set(
            id=usuario_id,
            disabled="no"
        )

        return {
            "ok": True,
            "pago_id": pago_id,
            "cliente_id": cliente_id,
            "cliente": cliente[1],
            "servicio_id": servicio_id,
            "username": username,
            "monto": data.monto,
            "metodo": data.metodo,
            "referencia": data.referencia,
            "fecha_pago": str(fecha_pago),
            "fecha_vencimiento": str(fecha_vencimiento),
            "estado": "pagado",
            "servicio": "activo",
            "mikrotik": "activo"
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Pago registrado pero error activando MikroTik: {e}"
        )

    finally:

        if pool:

            try:
                pool.disconnect()
            except Exception:
                pass


# =========================================================
# LISTAR PAGOS
# =========================================================

@router.get("/")
def listar_pagos():

    try:

        with psycopg.connect(DATABASE_URL) as conn:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    SELECT
                        p.id,
                        p.cliente_id,
                        c.nombre,
                        p.monto,
                        p.fecha_pago,
                        p.metodo,
                        p.referencia,
                        p.fecha_vencimiento,
                        p.estado
                    FROM pagos p
                    JOIN clientes c
                        ON c.id = p.cliente_id
                    ORDER BY p.id DESC
                    """
                )

                filas = cur.fetchall()

                pagos = []

                for fila in filas:

                    pagos.append({
                        "id": fila[0],
                        "cliente_id": fila[1],
                        "cliente": fila[2],
                        "monto": float(fila[3]),
                        "fecha_pago": str(fila[4]),
                        "metodo": fila[5],
                        "referencia": fila[6],
                        "fecha_vencimiento": (
                            str(fila[7])
                            if fila[7]
                            else None
                        ),
                        "estado": fila[8]
                    })

                return {
                    "total": len(pagos),
                    "pagos": pagos
                }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Error consultando pagos: {e}"
        )


# =========================================================
# PAGOS DE UN CLIENTE
# =========================================================

@router.get("/cliente/{cliente_id}")
def pagos_cliente(cliente_id: int):

    try:

        with psycopg.connect(DATABASE_URL) as conn:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    SELECT
                        id,
                        monto,
                        fecha_pago,
                        metodo,
                        referencia,
                        fecha_vencimiento,
                        estado
                    FROM pagos
                    WHERE cliente_id = %s
                    ORDER BY id DESC
                    """,
                    (cliente_id,)
                )

                filas = cur.fetchall()

                pagos = []

                for fila in filas:

                    pagos.append({
                        "id": fila[0],
                        "monto": float(fila[1]),
                        "fecha_pago": str(fila[2]),
                        "metodo": fila[3],
                        "referencia": fila[4],
                        "fecha_vencimiento": (
                            str(fila[5])
                            if fila[5]
                            else None
                        ),
                        "estado": fila[6]
                    })

                return {
                    "cliente_id": cliente_id,
                    "total": len(pagos),
                    "pagos": pagos
                }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Error consultando pagos: {e}"
        )
# =========================================================
# VERIFICAR PAGOS VENCIDOS
# =========================================================

@router.post("/verificar-vencidos")
def verificar_vencidos():

    hoy = date.today()
    vencidos = []
    resultados = []

    # =====================================================
    # 1. BUSCAR CLIENTES CUYO ÚLTIMO PAGO YA VENCIÓ
    # =====================================================

    try:

        with psycopg.connect(DATABASE_URL) as conn:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    SELECT
                        p.id,
                        p.cliente_id,
                        c.nombre,
                        s.id,
                        s.username,
                        p.fecha_vencimiento
                    FROM pagos p
                    JOIN clientes c
                        ON c.id = p.cliente_id
                    JOIN servicios s
                        ON s.cliente_id = p.cliente_id
                    WHERE p.estado = 'pagado'
                      AND s.estado = 'activo'
                      AND p.id = (
                          SELECT MAX(p2.id)
                          FROM pagos p2
                          WHERE p2.cliente_id = p.cliente_id
                            AND p2.estado = 'pagado'
                      )
                      AND p.fecha_vencimiento < %s
                    ORDER BY p.fecha_vencimiento ASC
                    """,
                    (hoy,)
                )

                filas = cur.fetchall()

                for fila in filas:

                    pago_id = fila[0]
                    cliente_id = fila[1]
                    cliente_nombre = fila[2]
                    servicio_id = fila[3]
                    username = fila[4]
                    fecha_vencimiento = fila[5]

                    vencidos.append({
                        "pago_id": pago_id,
                        "cliente_id": cliente_id,
                        "cliente": cliente_nombre,
                        "servicio_id": servicio_id,
                        "username": username,
                        "fecha_vencimiento": str(fecha_vencimiento)
                    })

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Error buscando vencidos: {e}"
        )

    # =====================================================
    # 2. SUSPENDER EN MIKROTIK
    # =====================================================

    for cliente in vencidos:

        username = cliente["username"]
        pool = None

        try:

            pool = get_connection()

            api = pool.get_api()

            resource = api.get_resource(
                "/ip/hotspot/user"
            )

            usuarios = resource.get(
                name=username
            )

            if not usuarios:

                resultados.append({
                    **cliente,
                    "resultado": "usuario_no_encontrado"
                })

                continue

            usuario_id = usuarios[0]["id"]

            resource.set(
                id=usuario_id,
                disabled="yes"
            )

            # =============================================
            # 3. ACTUALIZAR POSTGRESQL
            # =============================================

            with psycopg.connect(DATABASE_URL) as conn:

                with conn.cursor() as cur:

                    cur.execute(
                        """
                        UPDATE pagos
                        SET estado = 'vencido'
                        WHERE id = %s
                        """,
                        (cliente["pago_id"],)
                    )

                    cur.execute(
                        """
                        UPDATE servicios
                        SET estado = 'suspendido'
                        WHERE id = %s
                        """,
                        (cliente["servicio_id"],)
                    )

                conn.commit()

            resultados.append({
                **cliente,
                "resultado": "suspendido"
            })

        except Exception as e:

            resultados.append({
                **cliente,
                "resultado": "error",
                "error": str(e)
            })

        finally:

            if pool:

                try:
                    pool.disconnect()
                except Exception:
                    pass

    return {
        "ok": True,
        "fecha": str(hoy),
        "detectados": len(vencidos),
        "resultados": resultados
    }
