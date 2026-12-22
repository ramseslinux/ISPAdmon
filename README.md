# ISPAdmon / WIRENET

Sistema de administración para un proveedor de Internet. Centraliza clientes, planes, servicios, pagos, soporte y operaciones de red. PostgreSQL conserva el estado del negocio; los componentes de integración aplican y verifican los cambios en la infraestructura.

> **Estado del repositorio:** la rama `main` contiene la base de dominio y el trabajo de aprovisionamiento integrado. La evolución de seguridad y operación descrita en `PLAN-ISPAdmon.md` se ha desarrollado y probado en un entorno aislado local; no debe considerarse publicada ni lista para producción hasta integrar y validar esos cambios.

## Capacidades y alcance

- Gestión de clientes, planes y servicios.
- Acceso permanente mediante PPPoE y DHCP.
- Integración con MikroTik RouterOS v7 para aprovisionamiento y control del servicio.
- Arquitectura de trabajos y workers para ejecutar operaciones externas con reintentos.
- HotSpot sobre VLAN 666 como modalidad de acceso temporal contemplada en el diseño.
- Administración web, Telegram y automatización como interfaces de operación previstas o en desarrollo.

La disponibilidad de cada función depende de su implementación y pruebas. La documentación distingue el diseño acordado de las funciones verificadas.

## Arquitectura

```text
Operadores / interfaces
        |
        v
     API / dominio -------- PostgreSQL
        |                       |
        v                       v
  Casos de uso             Estado y auditoría
        |
        v
  Trabajos / workers
        |
        v
  Providers de infraestructura
        |
        +------ MikroTik RouterOS
        +------ ONU / OLT (integración futura)
```

Principios:

1. PostgreSQL es la fuente de verdad de clientes, servicios, planes, pagos y estados.
2. MikroTik es un sistema externo que ejecuta la configuración de acceso y las políticas de red.
3. La API valida permisos y reglas de negocio; las operaciones externas se delegan a componentes de integración.
4. Los trabajos deben poder reintentarse sin duplicar recursos. Las operaciones externas requieren idempotencia y registro de resultados.
5. Las credenciales y secretos se mantienen fuera del repositorio.
6. Los cambios de infraestructura y de estado comercial deben quedar relacionados y auditados.

## Modalidades de conexión

| Modalidad | Identidad técnica | Control |
|---|---|---|
| PPPoE | Usuario y contraseña por servicio | Secreto PPPoE en MikroTik |
| DHCP | Asociación de MAC e IP por servicio | DHCP y políticas de red en MikroTik |

En PPPoE, cada servicio debe tener credenciales propias. Las contraseñas se almacenan cifradas y la clave de cifrado permanece fuera del repositorio.

En DHCP, la MAC debe identificar el equipo que MikroTik observa como cliente WAN. Puede ser la ONU en bridge o la WAN del router del abonado. La asignación y la suspensión deben considerar la asociación MAC-IP para evitar que una renovación DHCP eluda el control.

El cambio entre modalidades requiere validación, confirmación, auditoría y recuperación ante fallos. No se debe retirar la modalidad anterior antes de validar la nueva.

## Seguridad y operación

El diseño separa permisos por función y limita la información que cada rol puede consultar. Las operaciones de instalación, cobro, confirmación de pagos y activación son pasos distintos.

En el entorno aislado de pruebas se han validado, entre otros, estos comportamientos:

- El Instalador registra una instalación física únicamente cuando tiene asignado el servicio.
- El Instalador consulta sus propios cobros y no accede al listado general de pagos.
- La clasificación de un pago como instalación está separada de la confirmación del pago.
- La acreditación de instalación requiere instalación física registrada y pago de instalación confirmado.
- La confirmación del pago no activa por sí sola el servicio.
- Cobranza no puede administrar usuarios y roles.
- La protección CSRF y el límite de intentos de inicio de sesión se probaron en el entorno aislado.

Estas pruebas no autorizan cambios en la base productiva ni en MikroTik. Consulta el plan para conocer el alcance, respaldos y pendientes.

## Entornos

El desarrollo usa Docker, FastAPI y PostgreSQL. Los entornos de demostración y seguridad deben permanecer separados de la base productiva.

- No publiques archivos `.env`, contraseñas, tokens, claves privadas, respaldos de bases de datos ni archivos de sesión.
- Mantén los puertos de laboratorio ligados a `127.0.0.1`, salvo revisión y autorización explícitas.
- No uses `docker compose down -v` en entornos con datos.
- Aplica migraciones primero en una base aislada y crea un respaldo verificable antes de cualquier cambio de esquema.
- No ejecutes pruebas de aprovisionamiento real contra MikroTik sin autorización.

## Documentación

- [PLAN-ISPAdmon.md](PLAN-ISPAdmon.md): estado del proyecto, decisiones confirmadas, bitácora resumida y pendientes.
- El código y las migraciones son la referencia de implementación; el plan indica qué se ha probado y en qué entorno.

## Flujo de trabajo

1. Identificar la rama y el entorno antes de modificar.
2. Revisar el alcance y respaldar archivos o datos afectados.
3. Implementar en entorno aislado.
4. Ejecutar pruebas funcionales y de permisos.
5. Registrar resultado, archivos afectados, respaldo y siguiente pendiente en el plan.
6. Publicar cambios mediante una rama de trabajo y revisión. No integrar directamente a `main` cambios no verificados.

## Estado

La documentación refleja el estado conocido al **22 de diciembre de 2026**. Las pruebas locales de seguridad y operación se ejecutaron sobre una base de demostración aislada. La integración de ese código con la línea actual de GitHub, la revisión de permisos y el paso a producción siguen pendientes.
