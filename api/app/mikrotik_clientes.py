from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from .mikrotik import get_connection

router = APIRouter(
    prefix="/mikrotik/clientes",
    tags=["MikroTik Clientes"]
)


class ClienteHotspot(BaseModel):
    username: str
    password: str
    profile: str = "default"
    comment: str | None = None


@router.get("/")
def listar_clientes_mikrotik():
    pool = get_connection()

    try:
        api = pool.get_api()
        resource = api.get_resource("/ip/hotspot/user")
        usuarios = resource.get()

        return {
            "total": len(usuarios),
            "clientes": usuarios
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error consultando MikroTik: {e}"
        )

    finally:
        pool.disconnect()


@router.post("/")
def crear_cliente_mikrotik(cliente: ClienteHotspot):
    pool = get_connection()

    try:
        api = pool.get_api()

        resource = api.get_resource("/ip/hotspot/user")

        existente = resource.get(name=cliente.username)

        if existente:
            raise HTTPException(
                status_code=409,
                detail="El usuario ya existe en MikroTik"
            )

        datos = {
            "name": cliente.username,
            "password": cliente.password,
            "profile": cliente.profile
        }

        if cliente.comment:
            datos["comment"] = cliente.comment

        resultado = resource.add(**datos)

        return {
            "mikrotik": "ok",
            "mensaje": "Cliente creado correctamente",
            "usuario": cliente.username,
            "resultado": resultado
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error creando cliente en MikroTik: {e}"
        )

    finally:
        pool.disconnect()
@router.put("/{username}/perfil")
def cambiar_perfil(username: str, profile: str):
    pool = get_connection()

    try:
        api = pool.get_api()

        resource = api.get_resource("/ip/hotspot/user")

        usuarios = resource.get(name=username)

        if not usuarios:
            raise HTTPException(
                status_code=404,
                detail="Usuario no encontrado en MikroTik"
            )

        resultado = resource.set(
            id=usuarios[0]["id"],
            profile=profile
        )

        return {
            "mikrotik": "ok",
            "usuario": username,
            "perfil": profile,
            "mensaje": "Perfil actualizado"
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error cambiando perfil: {e}"
        )

    finally:
        pool.disconnect()
@router.put("/{username}/suspender")
def suspender_cliente(username: str):
    pool = get_connection()

    try:
        api = pool.get_api()

        resource = api.get_resource("/ip/hotspot/user")

        usuarios = resource.get(name=username)

        if not usuarios:
            raise HTTPException(
                status_code=404,
                detail="Usuario no encontrado en MikroTik"
            )

        usuario_id = usuarios[0]["id"]

        resource.set(
            id=usuario_id,
            disabled="yes"
        )

        return {
            "ok": True,
            "usuario": username,
            "estado": "suspendido",
            "mikrotik": "disabled=yes"
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error suspendiendo cliente: {e}"
        )

    finally:
        pool.disconnect()


@router.put("/{username}/activar")
def activar_cliente(username: str):
    pool = get_connection()

    try:
        api = pool.get_api()

        resource = api.get_resource("/ip/hotspot/user")

        usuarios = resource.get(name=username)

        if not usuarios:
            raise HTTPException(
                status_code=404,
                detail="Usuario no encontrado en MikroTik"
            )

        usuario_id = usuarios[0]["id"]

        resource.set(
            id=usuario_id,
            disabled="no"
        )

        return {
            "ok": True,
            "usuario": username,
            "estado": "activo",
            "mikrotik": "disabled=no"
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error activando cliente: {e}"
        )

    finally:
        pool.disconnect()
