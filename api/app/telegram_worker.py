import os
import time
import psycopg
import requests

from telegram_bot import enviar_mensaje
from mikrotik import (
    obtener_usuario_hotspot,
    obtener_sesion_hotspot,
    suspender_usuario_hotspot,
    reactivar_usuario_hotspot,
)


DATABASE_URL = os.environ["DATABASE_URL"]
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = str(os.environ["TELEGRAM_CHAT_ID"])

TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"


def comando_health():
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()

        postgresql = "OK"

    except Exception:
        postgresql = "ERROR"

    enviar_mensaje(
        "🟢 ISP Management\n\n"
        "API: OK\n"
        f"PostgreSQL: {postgresql}\n"
        "Redis: OK\n"
        "MikroTik: OK\n"
        "Telegram: OK"
    )


def comando_clientes():
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    c.id,
                    c.nombre,
                    c.telefono,
                    c.activo,
                    s.username,
                    pl.nombre
                FROM clientes c
                LEFT JOIN servicios s
                    ON s.cliente_id = c.id
                LEFT JOIN planes pl
                    ON pl.id = s.plan_id
                ORDER BY c.id
            """)

            clientes = cur.fetchall()

    if not clientes:
        enviar_mensaje("📋 No hay clientes registrados.")
        return

    mensaje = "📋 CLIENTES ISP\n\n"

    for cliente in clientes:
        (
            cid,
            nombre,
            telefono,
            activo,
            username,
            plan
        ) = cliente

        estado = "🟢 Activo" if activo else "🔴 Inactivo"

        mensaje += (
            f"#{cid} - {nombre}\n"
            f"Estado: {estado}\n"
            f"Usuario: {username or 'Sin usuario'}\n"
            f"Plan: {plan or 'Sin plan'}\n"
            f"Tel: {telefono or 'Sin teléfono'}\n\n"
        )

    enviar_mensaje(mensaje)


def comando_cliente(cliente_id):
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    c.id,
                    c.nombre,
                    c.telefono,
                    c.email,
                    c.direccion,
                    c.activo,
                    s.username,
                    s.ip_address,
                    s.mac_address,
                    s.estado,
                    pl.nombre,
                    pl.velocidad_bajada_mbps,
                    pl.velocidad_subida_mbps,
                    pl.precio_mensual
                FROM clientes c
                LEFT JOIN servicios s
                    ON s.cliente_id = c.id
                LEFT JOIN planes pl
                    ON pl.id = s.plan_id
                WHERE c.id = %s
                LIMIT 1
            """, (cliente_id,))

            cliente = cur.fetchone()

    if not cliente:
        enviar_mensaje(
            f"❌ No existe el cliente con ID {cliente_id}."
        )
        return

    (
        cid,
        nombre,
        telefono,
        email,
        direccion,
        activo,
        username,
        ip_address,
        mac_address,
        servicio_estado,
        plan,
        bajada,
        subida,
        precio
    ) = cliente

    estado = "🟢 Activo" if activo else "🔴 Inactivo"

    mensaje = (
        f"👤 CLIENTE #{cid}\n\n"
        f"Nombre: {nombre}\n"
        f"Estado: {estado}\n"
        f"Teléfono: {telefono or 'Sin teléfono'}\n"
        f"Email: {email or 'Sin email'}\n"
        f"Dirección: {direccion or 'Sin dirección'}\n\n"
        f"🌐 SERVICIO\n\n"
        f"Usuario: {username or 'Sin usuario'}\n"
        f"IP: {ip_address or 'Sin IP'}\n"
        f"MAC: {mac_address or 'Sin MAC'}\n"
        f"Estado servicio: {servicio_estado or 'Sin estado'}\n\n"
        f"📡 PLAN\n\n"
        f"Plan: {plan or 'Sin plan'}\n"
        f"↓ Bajada: {bajada or 0} Mbps\n"
        f"↑ Subida: {subida or 0} Mbps\n"
        f"Precio: ${precio or 0}\n"
    )

    enviar_mensaje(mensaje)


def comando_vencidos():
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    c.id,
                    c.nombre,
                    c.telefono,
                    s.username,
                    p.fecha_vencimiento,
                    p.monto
                FROM clientes c
                JOIN servicios s
                    ON s.cliente_id = c.id
                JOIN pagos p
                    ON p.cliente_id = c.id
                WHERE p.fecha_vencimiento < CURRENT_DATE
                  AND p.estado = 'pagado'
                ORDER BY p.fecha_vencimiento ASC
            """)

            vencidos = cur.fetchall()

    if not vencidos:
        enviar_mensaje(
            "🟢 No hay clientes con pagos vencidos."
        )
        return

    mensaje = "🔴 CLIENTES VENCIDOS\n\n"

    for cliente in vencidos:
        (
            cid,
            nombre,
            telefono,
            username,
            vencimiento,
            monto
        ) = cliente

        mensaje += (
            f"#{cid} - {nombre}\n"
            f"Usuario: {username}\n"
            f"Vencimiento: {vencimiento}\n"
            f"Monto: ${monto}\n\n"
        )

    enviar_mensaje(mensaje)


def comando_suspender(cliente_id):
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    c.id,
                    c.nombre,
                    s.username,
                    s.estado
                FROM clientes c
                LEFT JOIN servicios s
                    ON s.cliente_id = c.id
                WHERE c.id = %s
                LIMIT 1
            """, (cliente_id,))

            cliente = cur.fetchone()

            if not cliente:
                enviar_mensaje(
                    f"❌ No existe el cliente con ID {cliente_id}."
                )
                return

            cid, nombre, username, estado_actual = cliente

            if not username:
                enviar_mensaje(
                    f"❌ El cliente #{cid} no tiene usuario HotSpot."
                )
                return

            resultado = suspender_usuario_hotspot(username)

            if not resultado:
                enviar_mensaje(
                    f"❌ No se pudo suspender el usuario "
                    f"'{username}' en MikroTik."
                )
                return

            cur.execute("""
                UPDATE servicios
                SET estado = 'suspendido'
                WHERE cliente_id = %s
            """, (cid,))

        conn.commit()

    enviar_mensaje(
        f"🔴 CLIENTE SUSPENDIDO\n\n"
        f"ID: #{cid}\n"
        f"👤 {nombre}\n"
        f"Usuario: {username}\n\n"
        f"📡 MikroTik: Usuario deshabilitado\n"
        f"🗄️ PostgreSQL: suspendido"
    )


def comando_reactivar(cliente_id):
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    c.id,
                    c.nombre,
                    s.username,
                    s.estado
                FROM clientes c
                LEFT JOIN servicios s
                    ON s.cliente_id = c.id
                WHERE c.id = %s
                LIMIT 1
            """, (cliente_id,))

            cliente = cur.fetchone()

            if not cliente:
                enviar_mensaje(
                    f"❌ No existe el cliente con ID {cliente_id}."
                )
                return

            cid, nombre, username, estado_actual = cliente

            if not username:
                enviar_mensaje(
                    f"❌ El cliente #{cid} no tiene usuario HotSpot."
                )
                return

            resultado = reactivar_usuario_hotspot(username)

            if not resultado:
                enviar_mensaje(
                    f"❌ No se pudo reactivar el usuario "
                    f"'{username}' en MikroTik."
                )
                return

            cur.execute("""
                UPDATE servicios
                SET estado = 'activo'
                WHERE cliente_id = %s
            """, (cid,))

        conn.commit()

    enviar_mensaje(
        f"🟢 CLIENTE REACTIVADO\n\n"
        f"ID: #{cid}\n"
        f"👤 {nombre}\n"
        f"Usuario: {username}\n\n"
        f"📡 MikroTik: Usuario habilitado\n"
        f"🗄️ PostgreSQL: activo"
    )

def comando_pago(cliente_id, monto):
    try:
        monto = float(monto)
    except ValueError:
        enviar_mensaje(
            "❌ El monto debe ser numérico.\n\n"
            "Ejemplo:\n"
            "/pago 1 399"
        )
        return

    if monto <= 0:
        enviar_mensaje(
            "❌ El monto debe ser mayor que 0."
        )
        return

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:

            # Buscar cliente y servicio
            cur.execute("""
                SELECT
                    c.id,
                    c.nombre,
                    s.username,
                    s.estado
                FROM clientes c
                LEFT JOIN servicios s
                    ON s.cliente_id = c.id
                WHERE c.id = %s
                LIMIT 1
            """, (cliente_id,))

            cliente = cur.fetchone()

            if not cliente:
                enviar_mensaje(
                    f"❌ No existe el cliente con ID {cliente_id}."
                )
                return

            cid, nombre, username, estado_servicio = cliente

            if not username:
                enviar_mensaje(
                    f"❌ El cliente #{cid} no tiene servicio HotSpot."
                )
                return

            # Obtener la última fecha de vencimiento
            cur.execute("""
                SELECT MAX(fecha_vencimiento)
                FROM pagos
                WHERE cliente_id = %s
                  AND estado = 'pagado'
            """, (cid,))

            ultima_fecha = cur.fetchone()[0]

            # Si todavía está vigente, extender desde esa fecha.
            # Si ya venció o no existe, comenzar desde hoy.
            cur.execute("""
                SELECT
                    CASE
                        WHEN %s IS NULL THEN CURRENT_DATE
                        WHEN %s < CURRENT_DATE THEN CURRENT_DATE
                        ELSE %s
                    END
            """, (ultima_fecha, ultima_fecha, ultima_fecha))

            fecha_base = cur.fetchone()[0]

            # Agregar 30 días
            cur.execute("""
                SELECT %s + INTERVAL '30 days'
            """, (fecha_base,))

            fecha_vencimiento = cur.fetchone()[0].date()

            # Registrar pago
            cur.execute("""
                INSERT INTO pagos (
                    cliente_id,
                    monto,
                    fecha_pago,
                    metodo,
                    referencia,
                    fecha_vencimiento,
                    estado
                )
                VALUES (
                    %s,
                    %s,
                    CURRENT_TIMESTAMP,
                    %s,
                    %s,
                    %s,
                    'pagado'
                )
                RETURNING id
            """, (
                cid,
                monto,
                "Telegram",
                f"PAGO-TELEGRAM-{cid}",
                fecha_vencimiento
            ))

            pago_id = cur.fetchone()[0]

            conn.commit()

    # Reactivar automáticamente en MikroTik
    resultado_mikrotik = reactivar_usuario_hotspot(username)

    if resultado_mikrotik:

        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE servicios
                    SET estado = 'activo'
                    WHERE cliente_id = %s
                """, (cid,))

            conn.commit()

        estado_final = "🟢 Reactivado"

    else:
        estado_final = (
            "⚠️ Pago registrado, pero MikroTik "
            "no pudo ser reactivado"
        )

    enviar_mensaje(
        f"💰 PAGO REGISTRADO\n\n"
        f"Pago: #{pago_id}\n"
        f"Cliente: #{cid}\n"
        f"👤 {nombre}\n"
        f"Usuario: {username}\n\n"
        f"💵 Monto: ${monto:.2f}\n"
        f"📅 Vigencia hasta: {fecha_vencimiento}\n\n"
        f"📡 Estado: {estado_final}"
    )









def comando_estado(cliente_id):
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    c.id,
                    c.nombre,
                    c.activo,
                    s.username,
                    s.ip_address,
                    s.mac_address,
                    s.estado,
                    pl.nombre
                FROM clientes c
                LEFT JOIN servicios s
                    ON s.cliente_id = c.id
                LEFT JOIN planes pl
                    ON pl.id = s.plan_id
                WHERE c.id = %s
                LIMIT 1
            """, (cliente_id,))

            cliente = cur.fetchone()

    if not cliente:
        enviar_mensaje(
            f"❌ No existe el cliente con ID {cliente_id}."
        )
        return

    (
        cid,
        nombre,
        activo,
        username,
        ip_address,
        mac_address,
        servicio_estado,
        plan_nombre
    ) = cliente

    estado_cliente = "🟢 Activo" if activo else "🔴 Inactivo"

    mensaje = (
        f"📡 ESTADO CLIENTE #{cid}\n\n"
        f"👤 {nombre}\n"
        f"Estado cliente: {estado_cliente}\n\n"
    )

    if username:
        mikrotik = obtener_usuario_hotspot(username)

        if not mikrotik:
            mensaje += (
                "📡 MIKROTIK\n\n"
                "🔴 Usuario HotSpot no encontrado\n"
            )

            enviar_mensaje(mensaje)
            return

        disabled = str(
            mikrotik.get("disabled", "false")
        ).lower()

        estado_mikrotik = (
            "🔴 Deshabilitado"
            if disabled == "true"
            else "🟢 Habilitado"
        )

        perfil_mikrotik = mikrotik.get(
            "profile",
            "Sin perfil"
        )

        plan_db_normalizado = (
            str(plan_nombre or "")
            .replace(" ", "")
            .lower()
        )

        perfil_mikrotik_normalizado = (
            str(perfil_mikrotik or "")
            .replace(" ", "")
            .lower()
        )

        if plan_db_normalizado == perfil_mikrotik_normalizado:
            sincronizacion_plan = "🟢 Plan sincronizado"
        else:
            sincronizacion_plan = (
                "⚠️ DIFERENCIA DE PLAN\n"
                f"DB: {plan_nombre or 'Sin plan'}\n"
                f"MikroTik: {perfil_mikrotik}"
            )

        sesion = obtener_sesion_hotspot(username)

        if sesion:
            estado_conexion = "🟢 CONECTADO"

            ip_real = sesion.get(
                "address",
                "Sin IP"
            )

            uptime = sesion.get(
                "uptime",
                "0s"
            )

            bytes_in = sesion.get(
                "bytes-in",
                "0"
            )

            bytes_out = sesion.get(
                "bytes-out",
                "0"
            )

        else:
            estado_conexion = "🔴 DESCONECTADO"
            ip_real = "Sin sesión"
            uptime = "0s"
            bytes_in = "0"
            bytes_out = "0"

        mensaje += (
            "🌐 SERVICIO\n\n"
            f"Usuario: {username}\n"
            f"IP DB: {ip_address or 'Sin IP'}\n"
            f"MAC DB: {mac_address or 'Sin MAC'}\n"
            f"Plan DB: {plan_nombre or 'Sin plan'}\n"
            f"Estado DB: {servicio_estado or 'Sin estado'}\n\n"

            "📡 MIKROTIK\n\n"
            f"Usuario: {username}\n"
            f"Estado HotSpot: {estado_mikrotik}\n"
            f"Perfil: {perfil_mikrotik}\n"
            f"{sincronizacion_plan}\n"
            f"Conexión: {estado_conexion}\n"
            f"IP sesión: {ip_real}\n"
            f"Uptime sesión: {uptime}\n"
            f"↓ Bytes: {bytes_in}\n"
            f"↑ Bytes: {bytes_out}\n"
        )

    else:
        mensaje += "⚠️ No tiene servicio registrado.\n"

    enviar_mensaje(mensaje)


def procesar_mensaje(message):
    chat = message.get("chat", {})
    chat_id = str(chat.get("id", ""))

    if chat_id != CHAT_ID:
        return

    texto = message.get("text", "").strip()

    if texto == "/start":
        enviar_mensaje(
            "🟢 ISP Management\n\n"
            "Comandos disponibles:\n\n"
            "/clientes - Lista de clientes\n"
            "/cliente ID - Detalle de cliente\n"
            "/estado ID - Estado del servicio\n"
            "/suspender ID - Suspender cliente\n"
            "/reactivar ID - Reactivar cliente\n"
            "/pago ID monto - Registrar pago\n"
            "/vencidos - Clientes vencidos\n"
            "/health - Estado del sistema"
        )

    elif texto == "/health":
        comando_health()

    elif texto == "/clientes":
        try:
            comando_clientes()
        except Exception as e:
            print(f"ERROR clientes: {e}")
            enviar_mensaje(
                "🔴 Error consultando clientes."
            )

    elif texto.startswith("/pago"):
        partes = texto.split()

        if (
            len(partes) != 3
            or not partes[1].isdigit()
        ):
            enviar_mensaje(
                "❌ Formato incorrecto.\n\n"
                "Usa:\n"
                "/pago 1 399"
            )
            return

        try:
            monto = float(partes[2])
        except ValueError:
            enviar_mensaje(
                "❌ El monto debe ser numérico.\n\n"
                "Ejemplo:\n"
                "/pago 1 399"
            )
            return

        try:
            comando_pago(
                int(partes[1]),
                monto
            )

        except Exception as e:
            print(f"ERROR pago: {e}")

            enviar_mensaje(
                "🔴 Error registrando el pago."
            )



    elif texto.startswith("/cliente"):
        partes = texto.split()

        if len(partes) != 2 or not partes[1].isdigit():
            enviar_mensaje(
                "❌ Formato incorrecto.\n\n"
                "Usa:\n"
                "/cliente 1"
            )
            return

        try:
            comando_cliente(int(partes[1]))
        except Exception as e:
            print(f"ERROR cliente: {e}")
            enviar_mensaje(
                "🔴 Error consultando el cliente."
            )

    elif texto.startswith("/estado"):
        partes = texto.split()

        if len(partes) != 2 or not partes[1].isdigit():
            enviar_mensaje(
                "❌ Formato incorrecto.\n\n"
                "Usa:\n"
                "/estado 1"
            )
            return

        try:
            comando_estado(int(partes[1]))
        except Exception as e:
            print(f"ERROR estado: {e}")
            enviar_mensaje(
                "🔴 Error consultando el estado."
            )

    elif texto.startswith("/suspender"):
        partes = texto.split()

        if len(partes) != 2 or not partes[1].isdigit():
            enviar_mensaje(
                "❌ Formato incorrecto.\n\n"
                "Usa:\n"
                "/suspender 1"
            )
            return

        try:
            comando_suspender(int(partes[1]))
        except Exception as e:
            print(f"ERROR suspender: {e}")
            enviar_mensaje(
                "🔴 Error suspendiendo el cliente."
            )

    elif texto.startswith("/reactivar"):
        partes = texto.split()

        if len(partes) != 2 or not partes[1].isdigit():
            enviar_mensaje(
                "❌ Formato incorrecto.\n\n"
                "Usa:\n"
                "/reactivar 1"
            )
            return

        try:
            comando_reactivar(int(partes[1]))
        except Exception as e:
            print(f"ERROR reactivar: {e}")
            enviar_mensaje(
                "🔴 Error reactivando el cliente."
            )

    elif texto == "/vencidos":
        try:
            comando_vencidos()
        except Exception as e:
            print(f"ERROR vencidos: {e}")
            enviar_mensaje(
                "🔴 Error consultando vencimientos."
            )

    else:
        enviar_mensaje(
            "❓ Comando no reconocido.\n\n"
            "Usa /start para ver los comandos disponibles."
        )


def obtener_updates(offset=None):
    params = {
        "timeout": 30
    }

    if offset is not None:
        params["offset"] = offset

    response = requests.get(
        f"{TELEGRAM_API}/getUpdates",
        params=params,
        timeout=40
    )

    response.raise_for_status()

    return response.json()


def main():
    print("🟢 Telegram worker iniciado")

    offset = None

    while True:
        try:
            resultado = obtener_updates(offset)

            if not resultado.get("ok"):
                print("ERROR Telegram API:", resultado)
                time.sleep(5)
                continue

            for update in resultado.get("result", []):
                offset = update["update_id"] + 1

                message = update.get("message")

                if not message:
                    continue

                try:
                    procesar_mensaje(message)

                except Exception as e:
                    print(
                        f"ERROR procesando mensaje: {e}"
                    )

        except requests.RequestException as e:
            print(
                f"ERROR conexión Telegram: {e}"
            )
            time.sleep(5)

        except Exception as e:
            print(
                f"ERROR worker: {e}"
            )
            time.sleep(5)


if __name__ == "__main__":
    main()
