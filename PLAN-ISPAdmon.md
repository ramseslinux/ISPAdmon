# PLAN DE TRABAJO — ISPAdmon / WIRENET

**Corte:** 22 de diciembre de 2026  
**Repositorio:** ramseslinux/ISPAdmon  
**Rama documental:** docs/ispadmon-plan-readme-2026-12  
**Base de pruebas:** isp_security_demo  
**Estado:** desarrollo activo. Las pruebas descritas se realizaron en el entorno aislado, salvo indicación expresa. No existe autorización para pasar estos cambios a producción.

## 1. Resumen ejecutivo

ISPAdmon administra clientes, planes, servicios, pagos, instalaciones, soporte y operación de red de WIRENET.

La rama main de GitHub contiene el dominio inicial y el núcleo de aprovisionamiento con trabajos persistentes. En la VM existe una evolución local de seguridad y operación, probada sobre una base PostgreSQL aislada. Esa evolución todavía debe integrarse con la línea vigente del repositorio.

El 22/12/2026 se validaron en el entorno aislado:
- Roles y permisos, incluidos permisos individuales que conceden o deniegan permisos heredados.
- Protección CSRF y límite de intentos de inicio de sesión.
- Registro de instalación física por un Instalador con asignación activa.
- Separación entre clasificación del pago de instalación, confirmación y acreditación.
- Restricciones de acceso de Cobranza e Instalador.
- Consulta de cobros propios del Instalador.

**No se ha autorizado modificar la base productiva isp ni operar MikroTik productivo.**

## 2. Estado por área

| Área | Estado | Pendiente principal |
|---|---|---|
| Clientes y planes | Base de dominio publicada | Integrar evolución local |
| Servicios PPPoE/DHCP | Diseño acordado; implementación en evolución | Revisar modelo y pruebas |
| Aprovisionamiento MikroTik | Núcleo de trabajos persistentes publicado | Comparar providers y flujos locales |
| Telegram | Integración existente; flujos administrativos en evolución | Revisar permisos y consistencia |
| Usuarios, roles y permisos | Implementación local probada en demo aislada | Revisar alcance y sesiones |
| Efectivo | Flujos parciales probados en demo | Completar conciliación y regresión |
| Transferencias | Registro/confirmación separados; índice de referencia en demo | Probar duplicados y validación |
| Instalaciones | Dos casos funcionales completos en demo | Integrar con ciclo de servicio |
| Panel de seguridad | Desplegado en localhost | Revisar errores y permisos |
| Dispositivos | Endpoint con permiso | Definir visibilidad de MAC/IP |
| Suspensión/reactivación | Permisos previstos; rutas incompletas | Definir e implementar flujo |
| Documentación | README actualizado; plan consolidado | Revisar PR documental |

## 3. Reglas de trabajo

1. No modificar la base productiva isp, sus volúmenes ni servicios productivos sin autorización expresa.
2. No ejecutar docker compose down -v.
3. No modificar .env, secretos, credenciales, tokens ni claves de cifrado.
4. Mantener servicios de laboratorio ligados a 127.0.0.1.
5. No ejecutar aprovisionamiento, suspensión o reactivación real en MikroTik sin autorización.
6. Crear y verificar un respaldo antes de migraciones o cambios de datos.
7. Aplicar migraciones primero en isp_security_demo.
8. No publicar .env, dumps, cookies, respaldos .bak ni archivos con credenciales.
9. No ejecutar operaciones Git destructivas ni publicar desde la VM sin revisar el estado y tener autorización.
10. Registrar cada acción significativa: acción, resultado, archivos, verificación, respaldo y siguiente pendiente.
11. Distinguir diseño previsto de funciones implementadas y probadas.
12. No eliminar ni reemplazar historial técnico sin copia.

## 4. Decisiones funcionales confirmadas

### Clientes, planes y servicios
- Un cliente puede tener uno o más servicios.
- Cada servicio se relaciona con un plan y una modalidad de conexión.
- El estado comercial del servicio y el estado de instalación son distintos.
- El cambio entre PPPoE y DHCP requiere validación, confirmación, auditoría y recuperación ante fallos.

### PPPoE
- Cada servicio tiene credenciales propias.
- La contraseña se almacena cifrada en PostgreSQL; la clave de cifrado queda fuera del repositorio.
- MikroTik mantiene un secreto PPPoE asociado al servicio.
- Suspender deshabilita el secreto; reactivar lo habilita tras validar autorización y estado.
- No usar contraseñas comunes ni valores fijos compartidos.

### DHCP
- La ONU se contempla en modo bridge.
- MikroTik asigna la IP WAN mediante DHCP.
- El abonado puede usar un router propio que realice NAT y DHCP en su LAN.
- La MAC controlada debe ser la que MikroTik observa como cliente DHCP, normalmente la MAC WAN del router del abonado.
- Debe controlarse la asociación servicio-MAC-IP y evitar duplicados.
- El diseño de suspensión usa la lista ISP_SUSPENDIDOS, administrada por ISPAdmon, sin alterar reglas ajenas.
- Una renovación DHCP no debe permitir eludir la suspensión.

### HotSpot
- HotSpot es acceso temporal y se mantiene separado del acceso permanente PPPoE/DHCP.
- El diseño contempla VLAN 666.
- La integración no debe modificar perfiles ni reglas ajenas al sistema.

### Aprovisionamiento
- PostgreSQL conserva el estado del negocio.
- Las operaciones contra MikroTik se ejecutan mediante providers y trabajos persistentes.
- Los trabajos requieren reintentos e idempotencia.
- Los cambios externos y los cambios internos deben quedar relacionados y auditados.
- Debe existir recuperación ante fallos parciales entre PostgreSQL y MikroTik.

### Seguridad y usuarios
Roles definidos en el entorno aislado: Administrador, Operador, Cobranza, Soporte, Consulta e Instalador.

Los permisos se conceden por rol y pueden ajustarse por usuario. Un override activo puede conceder o denegar un permiso heredado. Los overrides vencidos o revocados dejan de prevalecer.

La API debe aplicar mínimo privilegio. Ocultar controles en el navegador no sustituye la autorización del backend.

### Pagos, efectivo y transferencias
- Efectivo y transferencia tienen flujos distintos.
- El Instalador puede tener un permiso opcional para recibir efectivo, habilitado desde su perfil.
- Registrar efectivo no confirma el pago ni activa el servicio.
- El efectivo queda pendiente de entrega y conciliación.
- Administración o un rol autorizado valida la entrega y confirma el pago.
- Las transferencias no requieren entrega física; usan su propio flujo de registro y confirmación.
- La referencia de transferencia debe ser única tras normalizar espacios y mayúsculas/minúsculas.
- No clasificar pagos históricos sin evidencia.

### Instalación y acreditación
1. Administración asigna el servicio a un Instalador.
2. El Instalador registra la instalación física si tiene asignación activa.
3. Administración/Cobranza clasifica explícitamente el pago como instalacion.
4. Se confirma el pago.
5. El servicio pasa a pendiente_acreditacion; esto no activa Internet por sí solo.
6. Un usuario con activaciones.autorizar acredita la instalación.
7. La activación del servicio requiere autorización y verificación propias.

Solo un pago con concepto instalacion puede acreditar la instalación. Una mensualidad no la acredita. El Instalador no puede decidir el concepto del pago.

### Alcance del Instalador
- Solo registra instalaciones de servicios asignados activamente.
- Consulta sus propios cobros en efectivo y el estado de entrega/conciliación.
- No consulta adeudos generales, pagos de otros clientes ni historial financiero general.
- No consulta pagos generales ni el estado de pagos de todos los servicios.

### RamAI
RamAI conserva acceso de solo lectura mediante ramai_readonly. No debe crear abonados, modificar servicios, registrar pagos, aprovisionar, suspender ni reactivar conexiones.

## 5. Entorno técnico y separación

Contenedores conocidos:
| Componente | Puerto local | Uso |
|---|---:|---|
| isp-api | 8000 | API productiva existente; no modificar |
| isp-postgres | 5432 | PostgreSQL; proteger producción |
| isp-web-demo | 8083 | Interfaz demo |
| isp-api-demo | 8002 | API demo |
| isp-api-prueba | 8001 | API de pruebas |
| isp-api-security-demo | 8004 | API aislada de seguridad |
| isp-web-admin-security | 8084 | Panel aislado de seguridad |
| isp-redis | — | Redis |
| isp-telegram-worker | — | Worker Telegram |

La API aislada usa isp_security_demo. No imprimir ni copiar la configuración sensible del contenedor.

La base isp_security_demo se creó desde database/demo.sql. No confundirla con isp ni isp_demo. Datos iniciales documentados: 10 clientes, 5 planes, 12 servicios, 15 pagos, 6 tickets y 12 dispositivos. Se agregaron pagos ficticios y asignaciones temporales durante las pruebas. Las referencias TEST-INST son datos de laboratorio.

La API de seguridad usa cap-drop ALL, no-new-privileges, sistema de archivos de solo lectura, /tmp temporal y puerto ligado a localhost. Se retiró read-only del contenedor Nginx porque impedía escribir en el directorio temporal de cliente.

## 6. Migraciones aplicadas exclusivamente a isp_security_demo

| Migración | Propósito |
|---|---|
| 20261221_001_seguridad_y_operacion.sql | Usuarios, roles, permisos, sesiones, asignaciones, cobros, entregas, activaciones y auditoría |
| 20261222_002_reentrega_efectivo.sql | Reentregas sin duplicar cobros en entregas activas |
| 20261222_003_login_rate_limit.sql | Límite de intentos de inicio de sesión |
| 20261222_004_concepto_y_pago_instalacion.sql | Concepto del pago, vínculo del pago de instalación y permiso de clasificación |
| 20261222_005_estado_instalacion_longitud.sql | Ampliar estado para pendiente_acreditacion |

### Respaldos identificados
- Antes de migración inicial: isp_security_demo-antes-migracion-20261222-003118.dump — SHA256 1b256f6c6be2d51b2faa5c01913f565ba95cbe643a74c5e4eea40ac9e96b4225
- Antes de reentregas: isp_security_demo-antes-entregas-20261222-103514.dump — SHA256 210500c5053af7c1b96c34697010de489e8c36ce509495625bb784ec51a62f43
- Antes de índice de transferencias: isp_security_demo-antes-indice-transferencias-20261222-105522.dump — SHA256 7dde2898c087f26f63915560c0aa40f4c5a943f71069cf57a0baf329f80288c5
- Antes de clasificación de instalación: isp_security_demo-antes-clasificacion-20261222-150150.dump — SHA256 c80ff83f7548da9b11e326fca61ca3e5b1fff93265073d7301386744c5c96cdc
- Antes de ampliar estado: isp_security_demo-antes-ampliar-estado-20261222-154859.dump — SHA256 ef33c4506cd1180577bea79fa7a6bc641cab18ae381d25d48da436a2c48831c2
- Antes del segundo caso funcional: isp_security_demo-antes-segundo-caso-20261222-162804.dump
- Antes de asignación temporal del Instalador: isp_security_demo-antes-asignacion-temporal-20261222-172159.dump

Los respaldos permanecen en la VM y no se publican en GitHub.

## 7. Pruebas realizadas

### Despliegue aislado
- API de seguridad disponible en 127.0.0.1:8004.
- Panel web disponible en 127.0.0.1:8084.
- OpenAPI y panel respondieron HTTP 200.
- Se verificó visualmente el acceso de Administrador e Instalador.
- Imagen API: sha256:07179556b4e02ea3b35c83625032a66eab46479bbb60a1064275e4b451488de3.
- Imagen panel: sha256:852a2a869ab6c8316ecec69e4b186a3a371f1f3b1af4e6b64d32c21a852af81f.

### Instalación — servicio 1
- Instalador registró instalación física.
- Administración registró transferencia ficticia de $399, referencia TEST-INST-20261222-S1.
- Se clasificó el pago como instalación, se confirmó y después se acreditó.
- Resultado: servicio activo, instalación acreditada y pago vinculado.
- Eventos y auditoría registraron instalación física, confirmación y acreditación.

### Instalación — servicio 2
- Se asignó temporalmente el servicio al Instalador y se registró la instalación física.
- Administración registró transferencia ficticia de $399, referencia TEST-INST-20261222-S2.
- El pago 17 se clasificó como instalación, se confirmó y se acreditó.
- Resultado: servicio activo, instalación acreditada, pago vinculado y eventos/auditoría correctos.
- El pago histórico 2 permaneció sin cambios.
- Son datos ficticios de prueba.

### Cobranza
- La interfaz oculta administración de usuarios y roles.
- Abrir la vista desde JavaScript no permite acceder.
- GET /api/security/security/users devolvió HTTP 403 por falta de usuarios.gestionar.
- Prueba satisfactoria para esa ruta y ese permiso.

### Instalador
- La interfaz muestra instalaciones y cobros propios, pero no pagos generales.
- GET /api/security/security/cobros-propios devolvió HTTP 200 con filas limitadas al Instalador autenticado.
- GET de pagos generales y estado de pagos devolvieron HTTP 403.
- Registrar instalación sin asignación activa devolvió HTTP 403.
- Con asignación activa, registrar instalación devolvió HTTP 201.
- La asignación temporal se cerró; se conservaron el estado y el evento como evidencia.
- En esa prueba no hubo pago, acreditación ni activación del servicio 3.

### Otras verificaciones
- Se probaron permisos individuales y precedencia de overrides.
- CSRF rechazó una petición sin Origin válido y aceptó una petición legítima con Origin y token válidos.
- Se probó el límite de intentos de inicio de sesión.
- Las pruebas son específicas; no equivalen a una auditoría completa de seguridad.

## 8. Pendientes priorizados

### P0 — Integración segura del código
1. Comparar la rama local feature/provisioning-foundation, que parte de 8977eb1, con GitHub main en 8985844. La rama remota feature/isp-stack-provisioning conserva commits de aprovisionamiento ya integrados en main. No reemplazar una línea por otra.
2. Revisar las eliminaciones en api/app/main.py y api/app/provision.py. El diff local elimina rutas y funciones; confirmar qué se reemplazó antes de integrar.
3. Revisar módulos alternativos o duplicados: main2.py, provision2.py, provision_service.py y api/app/services/provision_service.py.
4. Revisar todos los archivos nuevos para excluir secretos, credenciales, dumps, cookies y respaldos.
5. Crear rama de integración basada en el main vigente; integrar por partes y probar. No hacer push directo desde la VM ni modificar main.

### P1 — Seguridad y permisos
1. Definir alcance por usuario/sector para GET /security/pagos/estado, que en el estado conocido devuelve el último estado de todos los servicios a quien tenga pagos.ver_estado.
2. Revisar exposición de MAC e IP en GET /security/dispositivos y limitar datos por rol.
3. Comprobar que cada permiso del catálogo tenga endpoint real o quede marcado como pendiente.
4. Implementar o definir servicios.activar_autorizado, servicios.solicitar_activacion, servicios.solicitar_suspension y servicios.suspender.
5. Revisar expiración, revocación y cierre de sesiones.
6. Completar pruebas positivas y negativas para Administrador, Operador, Cobranza, Soporte, Consulta e Instalador.

### P1 — Pagos e instalación
1. Completar pruebas de efectivo: recepción, entrega, reentrega, conciliación, confirmación y auditoría.
2. Probar referencias de transferencia duplicadas, espacios, mayúsculas/minúsculas y valores vacíos.
3. Verificar que Instalador no pueda cambiar el concepto ni confirmar pagos.
4. Verificar que un pago mensual no acredite instalación.
5. Probar instalación sin pago, pago sin instalación, pago confirmado sin acreditación y reintentos.
6. Definir corrección de errores sin borrar auditoría ni eventos append-only.

### P1 — Arquitectura y aprovisionamiento
1. Comparar provisioning jobs/workers publicados con los módulos locales.
2. Unificar el servicio de aprovisionamiento y eliminar implementaciones paralelas solo después de identificar dependencias.
3. Revisar idempotencia, reintentos, estados intermedios, fallos parciales y compensaciones.
4. Definir sincronización entre PostgreSQL y MikroTik; una transacción SQL no revierte una operación externa.
5. Revisar concurrencia entre Telegram, API web y workers.

### P2 — Producto y operación
1. Completar alta y actualización administrativa de abonados.
2. Probar PPPoE: alta, cambio de plan, suspensión, reactivación y migración a DHCP.
3. Probar DHCP: reserva, asociación MAC-IP, renovación, suspensión y reactivación.
4. Probar cambio PPPoE↔DHCP con recuperación ante fallos.
5. Completar interfaz web por rol y mensajes de error.
6. Definir alcance de dispositivos, tickets, reportes y consultas para Soporte y Consulta.
7. Documentar despliegue, actualización, restauración y operación diaria.

### P2 — Calidad y documentación
1. Incorporar pruebas automatizadas de API y permisos.
2. Probar migraciones sobre una copia representativa.
3. Mantener README y plan alineados con el código.
4. Registrar alcance, archivos, pruebas, respaldo, riesgos y pendientes por entrega.
5. Actualizar diagramas cuando cambien contratos o flujos.

## 9. Criterios de terminado

Una función solo se marca como terminada cuando:
- Está implementada en la rama objetivo.
- Valida entradas y autorización en backend.
- Tiene pruebas positivas y negativas.
- Maneja errores y reintentos si usa sistemas externos.
- No expone datos fuera del alcance del rol.
- Audita cambios financieros, permisos y estados de servicio.
- Fue probada en entorno aislado y el resultado quedó registrado.
- Tiene respaldo previo cuando modifica datos o esquema.
- La documentación coincide con el comportamiento real.
- El paso a producción tiene autorización y plan de reversión.

## 10. Estado de GitHub

- Repositorio: ramseslinux/ISPAdmon.
- main no se modificó durante esta actualización documental.
- README actualizado en docs/ispadmon-plan-readme-2026-12.
- Este plan se incorpora a la misma rama.
- El código de seguridad y panel probado localmente no se ha publicado con esta actualización.
- La integración de código requiere una rama basada en main y revisión de diferencias.
- No publicar respaldos ni datos de laboratorio.

## 11. Bitácora — 21 y 22 de diciembre de 2026

### 21/12 — Preparación del entorno de seguridad
- Se separó una base de demostración para seguridad y operación.
- Se definió el modelo de usuarios, roles, permisos, sesiones, asignaciones de Instalador, cobros, entregas, autorizaciones, eventos y auditoría.
- Se mantuvo separada de las bases productiva y demo anteriores.
- Se documentaron reglas para permisos, recepción de efectivo y activación.

### 22/12 — Permisos y control de acceso
- Se validaron roles y permisos individuales.
- Los overrides activos pueden conceder o denegar permisos del rol; revocados o vencidos dejan de prevalecer.
- Se probaron restricciones de Cobranza e Instalador desde interfaz y API.
- Cobranza no pudo acceder a usuarios y roles; API devolvió HTTP 403.
- Instalador no pudo consultar pagos generales ni estado de pagos de todos los servicios.
- Instalador consultó únicamente sus cobros propios.
- Se verificó que el registro físico requiere asignación activa.

### 22/12 — Efectivo y transferencias
- Se separó recepción de efectivo del flujo de transferencia.
- Se permitió reentrega sin que un cobro quede simultáneamente en dos entregas activas.
- Se creó índice único normalizado para referencias de transferencia no vacías.
- La confirmación de pago se mantiene separada de la conciliación del efectivo.
- No se clasificaron pagos históricos sin evidencia.

### 22/12 — Instalación y acreditación
- Se añadió concepto de pago y vínculo explícito al pago de instalación.
- Solo Administrador/Cobranza clasifican pagos como instalación.
- Instalador registra instalación física con asignación activa.
- Confirmar pago mueve el estado a pendiente_acreditacion.
- Se amplió la columna de estado para aceptar ese valor.
- Se probaron dos casos completos con pagos ficticios y acreditación.
- Se verificaron eventos y auditoría.
- El pago mensual histórico no se modificó ni se usó para acreditar.

### 22/12 — Panel web aislado
- API de seguridad desplegada en localhost:8004.
- Panel desplegado en localhost:8084.
- Se verificaron OpenAPI, panel y visibilidad de pantallas según permisos.
- El entorno permaneció separado de producción.

### 22/12 — Protección de sesión
- CSRF rechazó petición sin origen válido y aceptó petición legítima con Origin y token.
- Se verificó el límite de intentos de inicio de sesión.
- Se requiere regresión automatizada antes de integrar.

### 22/12 — GitHub y documentación
- Se identificó el repositorio ramseslinux/ISPAdmon.
- La rama local feature/provisioning-foundation no corresponde a la rama remota de aprovisionamiento.
- main contiene cambios posteriores de dominio y el aprovisionamiento ya fue integrado en esa línea.
- Se creó docs/ispadmon-plan-readme-2026-12 desde main.
- Se actualizó y verificó el README.
- Este plan organiza estado, decisiones, pruebas y pendientes.
- No se modificó main ni se publicó código local en esta operación.

## 12. Siguiente paso

Crear una rama de integración desde el main vigente y comparar, por archivo, la evolución local de seguridad y operación con el código publicado. Resolver primero main.py y provision.py, revisar módulos duplicados y ejecutar pruebas en entorno aislado. Mantener la rama documental separada hasta que la integración del código esté revisada.

## 13. Bitácora — actualización del README (22/12/2026)

- **Acción:** reorganización del README para convertirlo en guía de instalación y operación, además de descripción del proyecto.
- **Contenido:** requisitos previos; instalación con Docker Compose; configuración de `.env`; inicialización de PostgreSQL; migración de provisioning jobs; comandos de verificación, logs y operación; advertencias de red y secretos.
- **Flujos documentados:** cobranza en efectivo por Administración; efectivo recibido por Instalador con entrega y conciliación; transferencia bancaria; asignación del Instalador; registro de instalación física; clasificación, confirmación y acreditación del pago de instalación.
- **Flujos propuestos identificados:** suspensión por falta de pago; reactivación; cambio PPPoE/DHCP; conciliación bancaria automática; alcance técnico por rol; autorización y ejecución de operaciones de servicio.
- **Archivos afectados:** README.md.
- **Verificación:** GitHub devolvió el README actualizado; se comprobaron las secciones de instalación, cobranza, Instalador, flujos propuestos y advertencias de secretos.
- **Respaldo:** versión anterior conservada en el historial de commits de la rama documental; no se modificó `main`.
- **Siguiente pendiente:** revisar los comandos en una instalación limpia de laboratorio y validar el flujo completo de inicialización/restauración antes de presentar el procedimiento como apto para producción.
