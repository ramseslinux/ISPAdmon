# Frontend ISPAdmon — prototipos Stitch

## Estado

Esta carpeta conserva las 20 pantallas HTML originales generadas con Stitch: 10 módulos en modo claro y 10 en modo oscuro. Son referencias visuales estáticas, no una aplicación conectada ni una implementación de autenticación, autorización o persistencia.

Abre `web/index.html` en un navegador para recorrerlas localmente.

## Estructura

- `index.html`: catálogo local de prototipos.
- `prototypes/<módulo>/light.html`: variante clara.
- `prototypes/<módulo>/dark.html`: variante oscura.
- `design-system/ispadmon_design_system.md`: tokens, tipografía, componentes y lineamientos visuales.

## Módulos incluidos

Dashboard ejecutivo, clientes, servicios, planes, pagos, aprovisionamiento, MikroTik y diagnóstico de red, soporte técnico, RamAI y administración/RBAC.

## Límites de integración

- Los datos mostrados en las pantallas son de demostración hasta que cada vista consuma un endpoint real.
- Los botones, enlaces y formularios no deben considerarse operaciones implementadas.
- No conectar operaciones de escritura, pagos, aprovisionamiento, suspensión/reactivación ni cambios en MikroTik en esta fase.
- Soporte técnico debe permanecer marcado como módulo futuro mientras su API y flujos no estén implementados.
- RamAI se presenta en modo de solo lectura; esta incorporación no modifica ni prueba sus herramientas.
- La autenticación y RBAC deben definirse y probarse antes de habilitar acciones mutantes.
- La integración se hará módulo por módulo, documentando contratos de API, estados de carga, errores y permisos.

## Compatibilidad de datos

El frontend deberá respetar los nombres y tipos reales del esquema PostgreSQL. En particular:
- `clientes.numero_cliente` es el identificador legible; `clientes.id` es la clave interna.
- `servicios` usa `ip_address`, `mac_address` y `estado`.
- `pagos` no contiene actualmente columnas `estado` ni `fecha_vencimiento`.
- `reportes_soporte`, `tecnicos`, `asignaciones_tecnicos`, `notificaciones` y `encuestas_atencion` tienen estructura preparada, pero su funcionalidad permanece pendiente.

Antes de conectar cada módulo, revisar el contrato vigente de FastAPI y las migraciones aplicadas. No inferir endpoints a partir del diseño visual.
