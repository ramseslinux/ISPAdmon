import os
from routeros_api import RouterOsApiPool


HOST = os.getenv("MIKROTIK_HOST", "10.66.20.1")
PORT = int(os.getenv("MIKROTIK_PORT", "8728"))
USER = os.getenv("MIKROTIK_USER", "admin")
PASSWORD = os.getenv("MIKROTIK_PASSWORD")


def get_connection():
    if not PASSWORD:
        raise RuntimeError("MIKROTIK_PASSWORD no está configurada")

    pool = RouterOsApiPool(
        host=HOST,
        username=USER,
        password=PASSWORD,
        port=PORT,
        plaintext_login=True,
        use_ssl=False,
        ssl_verify=False,
    )

    return pool


def get_system_resource():
    pool = get_connection()

    try:
        api = pool.get_api()
        resource = api.get_resource("/system/resource")
        result = resource.get()

        if not result:
            return {}

        return result[0]

    finally:
        pool.disconnect()
def obtener_usuario_hotspot(username):
    pool = get_connection()

    try:
        api = pool.get_api()
        resource = api.get_resource("/ip/hotspot/user")

        resultado = resource.get(name=username)

        if not resultado:
            return None

        return resultado[0]

    finally:
        pool.disconnect()
def obtener_sesion_hotspot(username):
    pool = get_connection()

    try:
        api = pool.get_api()
        resource = api.get_resource("/ip/hotspot/active")

        resultado = resource.get(user=username)

        if not resultado:
            return None

        return resultado[0]

    finally:
        pool.disconnect()
def suspender_usuario_hotspot(username):
    pool = get_connection()

    try:
        api = pool.get_api()
        resource = api.get_resource("/ip/hotspot/user")

        usuarios = resource.get(name=username)

        if not usuarios:
            return False

        usuario_id = usuarios[0]["id"]

        resource.set(
            id=usuario_id,
            disabled="yes"
        )

        return True

    finally:
        pool.disconnect()


def reactivar_usuario_hotspot(username):
    pool = get_connection()

    try:
        api = pool.get_api()
        resource = api.get_resource("/ip/hotspot/user")

        usuarios = resource.get(name=username)

        if not usuarios:
            return False

        usuario_id = usuarios[0]["id"]

        resource.set(
            id=usuario_id,
            disabled="no"
        )

        return True

    finally:
        pool.disconnect()
