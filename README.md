# ISPAdmon / WIRENET

Sistema de administración para un proveedor de Internet. ISPAdmon centraliza clientes, planes, servicios, pagos, instalaciones, soporte y operaciones de red. PostgreSQL conserva el estado del negocio; los componentes de integración aplican y verifican los cambios en la infraestructura.

> **Estado del proyecto — 22 de diciembre de 2026:** la rama `main` contiene el dominio inicial y el núcleo de aprovisionamiento. La evolución de seguridad y operación descrita en [PLAN-ISPAdmon.md](PLAN-ISPAdmon.md) se desarrolló y probó localmente sobre la base aislada `isp_security_demo`. Esa evolución aún debe integrarse y validarse sobre la línea vigente del repositorio. No está autorizada para producción.

## Índice

- [Funciones y estado](#funciones-y-estado)
- [Arquitectura](#arquitectura)
- [Requisitos previos](#requisitos-previos)
- [Instalación local con Docker Compose](#instalación-local-con-docker-compose)
- [Inicialización de PostgreSQL](#inicialización-de-postgresql)
- [Verificación y operación](#verificación-y-operación)
- [Configuración de MikroTik](#configuración-de-mikrotik)
- [Roles y permisos](#roles-y-permisos)
- [Flujos de cobranza](#flujos-de-cobranza)
- [Flujo del Instalador](#flujo-del-instalador)
- [Instalación, pago y acreditación](#instalación-pago-y-acreditación)
- [Flujos propuestos pendientes](#flujos-propuestos-pendientes)
- [Seguridad y respaldos](#seguridad-y-respaldos)
- [Pruebas](#pruebas)
- [Documentación relacionada](#documentación-relacionada)

## Funciones y estado

| Área | Estado documentado |
|---|---|
| Clientes, planes y servicios | Base de dominio publicada |
| API FastAPI y PostgreSQL | Implementación publicada |
| MikroTik RouterOS v7 | Integración inicial publicada; revisar seguridad antes de producción |
| Trabajos de aprovisionamiento | Esquema y worker de trabajos persistentes publicados; handlers y operación completa siguen en evolución |
| PPPoE y DHCP | Diseño funcional acordado; revisar integración completa por modalidad |
| HotSpot / VLAN 666 | Diseño documentado; no asumir despliegue automático |
| Telegram | Bot y worker presentes; revisar permisos y flujos antes de producción |
| Usuarios, roles y permisos | Implementación local aislada; pendiente de integración a la rama principal |
| Cobranza e Instalador | Flujos parciales probados en entorno aislado; pendientes de integración y regresión |
| Panel administrativo de seguridad | Panel local aislado; no forma parte todavía del despliegue base publicado |

La palabra *publicado* indica que el código está en esta línea del repositorio. *Probado en entorno aislado* indica que se ejecutó en la VM contra `isp_security_demo`, no contra la base productiva. *Propuesto* indica una decisión o flujo por implementar o completar.

## Arquitectura

```text
Operadores / interfaces
        |
        v
    API FastAPI
        |
        +-------- PostgreSQL
        |          estado comercial, pagos y auditoría
        |
        v
 Casos de uso / servicios
        |
        v
 Trabajos persistentes / workers
        |
        v
 Providers de infraestructura
        |
        +-------- MikroTik RouterOS
        +-------- ONU / OLT (integración futura)
```

Principios:

1. PostgreSQL es la fuente de verdad de clientes, servicios, planes, pagos y estados.
2. MikroTik ejecuta la configuración de acceso y las políticas de red; no sustituye el registro comercial.
3. La API valida reglas de negocio y permisos.
4. Los trabajos externos deben ser idempotentes, tener reintentos controlados y registrar sus resultados.
5. Las credenciales se mantienen fuera del repositorio.
6. Los cambios financieros y de infraestructura deben ser auditables.
7. No mantener una transacción SQL abierta mientras se realizan llamadas de red a MikroTik.

## Requisitos previos

### Equipo y sistema operativo

Para un entorno local o de laboratorio:

- Linux de 64 bits (Ubuntu Server 22.04/24.04 recomendado) o Windows con WSL2.
- 2 CPU como mínimo; 4 CPU recomendadas.
- 4 GB de RAM como mínimo; 8 GB recomendados.
- 10 GB libres para imágenes, contenedores y datos; más espacio si se conservarán respaldos.
- Conectividad de red hacia el MikroTik solo si se van a probar funciones de RouterOS.

### Software

| Componente | Versión / requisito |
|---|---|
| Git | Versión reciente |
| Docker Engine | Versión compatible con Compose v2 |
| Docker Compose | Plugin `docker compose` |
| Python | 3.12 para ejecutar la API fuera de Docker |
| PostgreSQL | 16 (el contenedor se crea desde `postgres:16`) |
| Redis | 7 (el contenedor se crea desde `redis:7-alpine`) |
| MikroTik | RouterOS v7 para pruebas de integración |

La instalación estándar usa Docker; no requiere instalar PostgreSQL, Redis ni Python en el host. Python 3.12 es necesario solo para desarrollo o ejecución directa fuera de contenedores.

Comprueba las herramientas:

```bash
git --version
docker --version
docker compose version
```

Si Docker no está instalado, instala Docker Engine y el plugin Compose siguiendo la documentación oficial de Docker para tu distribución. No uses scripts de instalación de terceros sin revisarlos.

## Instalación local con Docker Compose

> Estos pasos levantan el stack definido por el `compose.yml` de esta rama. Hazlo en una VM o equipo de laboratorio. No lo ejecutes sobre una instalación que ya tenga datos sin revisar primero los volúmenes y el archivo `.env`.

### 1. Descargar el repositorio

```bash
git clone https://github.com/ramseslinux/ISPAdmon.git
cd ISPAdmon
```

Para probar esta rama documental:

```bash
git switch docs/ispadmon-plan-readme-2026-12
```

Para trabajar con la línea estable publicada, usa `main` en lugar de la rama documental. No mezcles los archivos locales de otra rama sin comparar los cambios.

### 2. Crear la configuración local

```bash
cp .env.example .env
nano .env
```

Completa los valores que correspondan:

| Variable | Uso |
|---|---|
| `POSTGRES_DB` | Nombre de la base inicial; el ejemplo usa `isp` |
| `POSTGRES_USER` | Usuario de PostgreSQL |
| `POSTGRES_PASSWORD` | Contraseña fuerte y exclusiva |
| `MIKROTIK_HOST` | IP o nombre del router de laboratorio |
| `MIKROTIK_PORT` | Puerto de API RouterOS configurado |
| `MIKROTIK_USER` | Usuario de API con permisos mínimos |
| `MIKROTIK_PASSWORD` | Contraseña del usuario de API |
| `TELEGRAM_BOT_TOKEN` | Token del bot, si se habilita Telegram |
| `TELEGRAM_CHAT_ID` | Chat autorizado para las notificaciones |

No compartas el contenido de `.env`, no lo subas a Git y no pegues sus secretos en tickets o logs. Para una primera prueba sin MikroTik o Telegram, deja esos valores sin configurar solo si no vas a invocar esas funciones.

### 3. Validar Compose y construir imágenes

```bash
docker compose config --quiet
docker compose build
```

Si el primer comando termina sin error, la configuración Compose es válida. El segundo construye la imagen de la API.

### 4. Levantar los servicios

```bash
docker compose up -d
docker compose ps
```

El stack base define:

- PostgreSQL 16.
- Redis 7.
- API FastAPI en el puerto 8000 del contenedor.
- Worker de Telegram.

Los datos de PostgreSQL y Redis se guardan en volúmenes Docker persistentes.

### 5. Inicializar el esquema base

El archivo `database/init.sql` crea las tablas comerciales iniciales. Compose no lo ejecuta automáticamente. En una base nueva y vacía, ejecútalo una sola vez:

```bash
docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1' < database/init.sql
```

No vuelvas a ejecutar este archivo sobre una base existente: contiene instrucciones de creación de tablas que no están diseñadas como migración repetible. Para actualizar una base existente usa únicamente las migraciones correspondientes, después de revisar su alcance y crear un respaldo.

### 6. Aplicar la migración de trabajos persistentes

El repositorio incluye `database/migrations/0001_provisioning_jobs.sql`. Aplícala una sola vez a la base que acabas de inicializar:

```bash
docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1' < database/migrations/0001_provisioning_jobs.sql
```

Esta migración agrega las estructuras de trabajos y Outbox. No reemplaza el esquema comercial inicial.

### 7. Consultar la API

```bash
curl http://localhost:8000/
curl http://localhost:8000/health
```

Documentación interactiva de FastAPI:

- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- OpenAPI: [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json)

El archivo Compose actual publica el puerto 8000 en todas las interfaces del host. En un servidor compartido o conectado a Internet, no lo dejes expuesto directamente: limita el acceso con firewall y proxy inverso, o cambia el mapeo a `127.0.0.1:8000:8000` antes de desplegar. No publiques PostgreSQL ni Redis.

## Inicialización de PostgreSQL

El esquema inicial está en `database/init.sql`. Incluye las tablas de:

- `clientes`
- `planes`
- `servicios`
- `pagos`
- `tickets`
- `dispositivos`

La migración `0001_provisioning_jobs.sql` agrega las tablas de trabajos persistentes y eventos Outbox.

Para revisar las tablas:

```bash
docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\\dt"'
```

No confundas las bases:

- `isp`: nombre configurado por defecto en `.env.example`; debe tratarse como productiva si contiene datos reales.
- `isp_demo`: base de demostración anterior, cuando exista en el entorno.
- `isp_security_demo`: base aislada utilizada para las pruebas locales de seguridad y operación; no forma parte del despliegue base de Compose.

No ejecutes migraciones de seguridad de laboratorio sobre `isp`. Su integración y migraciones están pendientes de revisión.

## Verificación y operación

### Ver estado de los contenedores

```bash
docker compose ps
```

### Consultar logs

```bash
docker compose logs --tail=100 api
docker compose logs --tail=100 postgres
docker compose logs --tail=100 redis
docker compose logs --tail=100 telegram-worker
```

### Seguir logs en tiempo real

```bash
docker compose logs -f api
```

### Reiniciar un servicio

```bash
docker compose restart api
```

### Detener el stack sin borrar los datos

```bash
docker compose stop
```

Para volver a iniciarlo:

```bash
docker compose start
```

**No uses `docker compose down -v`** en un entorno que conserve datos: elimina los volúmenes declarados y puede destruir la base.

## Configuración de MikroTik

La integración publicada usa RouterOS API. El archivo `.env.example` muestra el puerto 8728 como valor inicial de laboratorio. La documentación técnica identifica que el código actual usa conexión sin TLS; no debe considerarse una configuración segura para producción.

Antes de conectar un router:

1. Usa un MikroTik de laboratorio o CHR.
2. Crea un usuario de API exclusivo para ISPAdmon, con permisos mínimos.
3. Restringe el acceso por dirección IP de origen.
4. Prefiere API-SSL (8729) cuando el provider y la configuración estén preparados.
5. No uses el usuario `admin` ni compartas credenciales.
6. Comprueba primero lectura y estado; después prueba cambios controlados.
7. No ejecutes altas, suspensiones ni reactivaciones reales sin autorización.

Documentación relacionada: [mikrotik.md](mikrotik.md), [provisioning.md](provisioning.md) y [architecture.md](architecture.md).

## Roles y permisos

El modelo de seguridad probado localmente contempla estos roles:

| Rol | Responsabilidad funcional |
|---|---|
| Administrador | Administración general, usuarios, roles, asignaciones y autorizaciones que le correspondan |
| Operador | Operación diaria de clientes y servicios dentro de los permisos asignados |
| Cobranza | Registro y control de pagos, conciliación y clasificación autorizada |
| Soporte | Atención de incidencias y consulta técnica según permisos |
| Consulta | Lectura limitada a la información autorizada |
| Instalador | Instalaciones asignadas y, si se habilita expresamente, recepción de efectivo |

La matriz exacta de permisos se controla en backend. Los nombres de los roles no conceden acceso por sí solos. La interfaz puede ocultar opciones, pero cada endpoint debe validar el permiso.

**Estado:** los roles y restricciones descritos se probaron en la API/panel local de seguridad. Esa implementación todavía no está integrada en la rama base publicada. La matriz definitiva debe mantenerse junto con los permisos reales del backend, no inferirse únicamente de esta tabla.

## Flujos de cobranza

El sistema separa el registro del dinero, la entrega física, la conciliación y la confirmación del pago. Registrar un cobro no debe activar Internet automáticamente.

### A. Pago en efectivo recibido directamente por Administración

1. Administración localiza al cliente y el servicio.
2. Registra el pago en efectivo con importe, fecha y concepto correspondiente.
3. Verifica el dinero recibido.
4. Confirma el pago con el permiso correspondiente.
5. El sistema registra el resultado y la auditoría.
6. La activación o reactivación del servicio sigue su propio flujo y autorización.

### B. Efectivo recibido por un Instalador

El permiso para recibir efectivo es opcional y se habilita desde el perfil del Instalador.

```text
Cliente entrega efectivo
        |
        v
Instalador registra el cobro
        |
        v
Cobro pendiente de entrega
        |
        v
Instalador entrega el efectivo
        |
        v
Administración revisa y concilia
        |
        v
Administración confirma el pago
        |
        v
Pago confirmado y auditado
```

Reglas:

- El Instalador solo registra efectivo si tiene habilitado `efectivo.recibir`.
- El registro queda asociado al Instalador autenticado.
- El registro no confirma el pago ni autoriza la activación.
- El cobro queda pendiente de entrega y conciliación.
- Administración o el rol autorizado valida el importe entregado y concilia.
- Solo después de la validación se confirma el pago.
- El Instalador consulta exclusivamente sus propios cobros y el estado de entrega/conciliación.
- No puede consultar adeudos generales, pagos de otros clientes ni el historial financiero general.

La base aislada permite reentregas: un cobro no debe estar simultáneamente en dos entregas activas o pendientes. Las entregas anteriores y su auditoría se conservan.

### C. Pago por transferencia bancaria

```text
Cliente realiza transferencia
        |
        v
Cobranza / Administración registra
importe, referencia y servicio
        |
        v
Verificación de la transferencia
        |
        v
Usuario autorizado confirma el pago
        |
        v
Pago confirmado y auditado
```

Reglas:

- La transferencia usa un flujo propio; no se registra como efectivo recibido por el Instalador.
- Se captura la referencia bancaria y se valida antes de confirmar.
- La referencia no vacía debe ser única después de normalizar espacios y mayúsculas/minúsculas.
- El registro de la transferencia no equivale a confirmación.
- La confirmación requiere el permiso correspondiente y debe quedar auditada.
- No se crea una entrega física de efectivo para una transferencia.

**Probado en entorno aislado:** registro de transferencia, rechazo por falta de Origin/CSRF válido, aceptación con Origin y token válidos, clasificación, confirmación y unicidad normalizada de referencias. La conciliación bancaria automática y la integración con bancos siguen propuestas, no implementadas.

## Flujo del Instalador

### Asignación de trabajo

1. Administración asigna un servicio a un Instalador.
2. La asignación queda activa y vinculada al usuario y servicio.
3. Solo puede existir un Instalador activo asignado al mismo servicio, de acuerdo con la regla probada en la base aislada.
4. Al terminar o retirar la asignación, Administración la cierra; se conserva el historial.

### Registro de instalación física

1. El Instalador inicia sesión.
2. Consulta sus servicios asignados.
3. Selecciona un servicio con asignación activa.
4. Registra la instalación física y observaciones.
5. La API verifica el permiso, el rol y la asignación activa.
6. El sistema guarda el evento y la auditoría.
7. El Instalador no puede acreditar la instalación ni confirmar pagos por el hecho de haberla realizado.

### Cobros propios

Si tiene habilitada la recepción de efectivo, el Instalador puede consultar:

- sus propios cobros registrados;
- importe de cada cobro propio;
- estado de entrega;
- fecha de entrega/conciliación cuando exista.

No puede consultar el estado financiero general de los clientes ni los cobros de otros Instaladores.

**Probado en entorno aislado:** acceso limitado a cobros propios; rechazo HTTP 403 para pagos generales y estado global de pagos; rechazo del registro de instalación sin asignación activa; aceptación HTTP 201 con asignación activa. La asignación temporal usada en la prueba fue cerrada al terminar.

## Instalación, pago y acreditación

La instalación física, el pago de instalación y la acreditación administrativa son pasos diferentes.

```text
Asignación al Instalador
        |
        v
Instalación física registrada
        |
        v
Pago clasificado como "instalacion"
        |
        v
Pago confirmado
        |
        v
Instalación pendiente de acreditación
        |
        v
Acreditación por usuario autorizado
        |
        v
Instalación acreditada
```

Reglas:

- Solo un pago clasificado explícitamente como `instalacion` puede acreditar la instalación.
- Una mensualidad nunca acredita una instalación.
- Solo los roles con `pagos.clasificar_instalacion` pueden cambiar el concepto.
- El Instalador no puede asignar ni modificar el concepto del pago.
- Para confirmar un pago de instalación debe existir la instalación física registrada y el vínculo con el servicio.
- La confirmación mueve el estado de instalación a `pendiente_acreditacion`; no equivale por sí sola a acreditar.
- La acreditación exige `activaciones.autorizar`, instalación física y pago de instalación confirmado.
- La activación o reactivación de Internet debe obedecer sus propias reglas y permisos; no debe inferirse únicamente del registro físico o del pago.

**Probado en entorno aislado:** dos casos completos de instalación física, pago ficticio por transferencia, clasificación, confirmación y acreditación. Se verificaron estados, eventos y auditoría. Los pagos de prueba no son transacciones reales.

## Flujos propuestos pendientes

Los siguientes flujos forman parte del diseño funcional, pero no deben anunciarse como funciones disponibles hasta que estén implementados, integrados y probados:

### Suspensión por falta de pago

1. El sistema identifica servicios vencidos conforme a la política de cobranza.
2. Genera una propuesta de suspensión y la deja visible para el rol autorizado.
3. El usuario autorizado revisa excepciones, pagos recientes y disputas.
4. Confirma la suspensión.
5. ISPAdmon registra la orden y crea el trabajo de aprovisionamiento.
6. El worker aplica la política correspondiente en MikroTik.
7. El resultado se guarda; si falla, queda pendiente de reintento o revisión.
8. La auditoría conserva quién solicitó y autorizó la acción.

No suspender únicamente porque una consulta aislada devuelva un pago vencido. Se requiere política de gracia, conciliación y control de errores.

### Reactivación después del pago

1. Se confirma el pago pendiente.
2. El sistema determina si el servicio cumple las condiciones de reactivación.
3. Un usuario o regla autorizada solicita la reactivación.
4. Se genera un trabajo idempotente.
5. MikroTik aplica la configuración.
6. El worker verifica el resultado y actualiza el estado sincronizado.
7. Se registra auditoría.

Confirmar el pago no debe reactivar automáticamente el servicio sin validar las condiciones y la autorización.

### Cambio de PPPoE a DHCP o de DHCP a PPPoE

1. Validar que el servicio y el plan permiten el cambio.
2. Capturar y verificar los datos requeridos por la nueva modalidad.
3. Preparar la nueva configuración sin eliminar la anterior.
4. Aplicar el cambio mediante trabajo idempotente.
5. Verificar conectividad y asociación de identidad.
6. Confirmar el nuevo método y retirar el anterior solo después de una transición correcta.
7. Si falla, conservar o restaurar el estado anterior y dejar evidencia.

### Conciliación automática de transferencias

Se propone integrar estados bancarios o comprobantes para reducir la revisión manual. Hasta contar con integración y evidencia verificable, la confirmación debe hacerla un usuario autorizado.

### Dispositivos y alcance de Soporte

Se debe definir qué datos técnicos (MAC, IP, fabricante, modelo y estado) pueden ver Soporte, Operador y Consulta, con filtrado por servicio o ámbito de trabajo. La existencia del permiso general de consulta no significa que todos los roles deban ver todos los dispositivos.

### Autorización y ejecución de operaciones de servicio

En la implementación local se identificaron permisos para solicitar activación, autorizar activación, solicitar suspensión y suspender. Las rutas correspondientes no están todas implementadas. Deben definirse transiciones válidas, separación entre solicitante y autorizador cuando aplique, idempotencia, auditoría y tratamiento de fallos.

## Seguridad y respaldos

- No guardar secretos en Git.
- No publicar `.env`, dumps, cookies, tokens, claves privadas ni respaldos.
- Usar credenciales de mínimo privilegio para PostgreSQL y MikroTik.
- Restringir los puertos de administración y no publicar PostgreSQL/Redis.
- Hacer respaldos antes de migraciones y probar restauraciones.
- Mantener separadas las bases `isp`, `isp_demo` e `isp_security_demo`.
- No ejecutar `docker compose down -v` para detener el stack.
- No aplicar las migraciones locales de seguridad a producción sin integración, revisión y autorización.
- Los eventos y registros de auditoría deben conservarse; no corregir errores borrando evidencia.

## Pruebas

Prueba básica de humo incluida en el repositorio:

```bash
python3 -m pip install -r api/requirements.txt
python3 -m pip install pytest
python3 -m pytest -q
```

La prueba de humo no reemplaza pruebas de integración con PostgreSQL, Redis ni RouterOS. Las pruebas de seguridad y los dos casos completos de instalación descritos en este README se realizaron en la VM sobre `isp_security_demo`; todavía deben convertirse en pruebas automatizadas e integrarse a la rama principal.

## Documentación relacionada

- [PLAN-ISPAdmon.md](PLAN-ISPAdmon.md): estado del proyecto, decisiones confirmadas, pruebas, respaldos y pendientes priorizados.
- [architecture.md](architecture.md): arquitectura y capas.
- [domain.md](domain.md): modelo de dominio.
- [database.md](database.md): esquema y persistencia.
- [provisioning.md](provisioning.md): trabajos, worker, Outbox e idempotencia.
- [mikrotik.md](mikrotik.md): integración RouterOS y VLAN 666.
- [security.md](security.md): criterios generales de seguridad.
- [api.md](api.md): contrato REST objetivo y compatibilidad con rutas actuales.
- [conventions.md](conventions.md): convenciones de desarrollo.

## Estado de esta documentación

Este README describe el despliegue base que se puede reconstruir a partir de los archivos publicados y documenta por separado los flujos probados localmente y los flujos propuestos. Antes de usarlo como procedimiento productivo, hay que integrar el módulo de seguridad, completar pruebas de regresión, endurecer la configuración de red y preparar un procedimiento de backup/restore y reversión.
