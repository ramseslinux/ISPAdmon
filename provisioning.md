# Aprovisionamiento

## Problema

Una operación comercial puede requerir varios pasos: PostgreSQL, RouterOS y posteriormente ONU/OLT. No se debe intentar mantener una transacción SQL abierta mientras se realizan llamadas de red.

## Patrón

```text
Command
  |
  v
DB transaction -> persist desired state + outbox event
  |
  v
Worker
  |
  +--> Provider
  |
  +--> success -> mark synchronized
  |
  +--> transient error -> retry
  |
  +--> permanent error -> failed + alert
```

## Job

La migración aditiva `database/migrations/0001_provisioning_jobs.sql` agrega `provisioning_jobs` y `outbox_events` sin renombrar las tablas comerciales actuales. Aplicarla una vez a cada base existente:

```sh
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/migrations/0001_provisioning_jobs.sql
```

La migración es transaccional. `idempotency_key` es única; los índices parciales soportan la búsqueda de trabajos pendientes y la recuperación de leases vencidos. El payload se guarda como JSONB y no debe contener contraseñas, tokens ni otros secretos.

Campos del job:

- `id`
- `type`
- `aggregate_type`
- `aggregate_id`
- `device_id`
- `payload`
- `idempotency_key`
- `status`
- `attempts`
- `next_run_at`
- `last_error`
- `created_at`
- `updated_at`
- `max_attempts`
- `locked_by`
- `lease_expires_at`
- `completed_at`

## Workers

Un worker obtiene jobs `PENDING` o `RETRYING` cuyo `next_run_at` ya venció, los reclama en una transacción con `FOR UPDATE SKIP LOCKED`, cambia a `RUNNING` y asigna `locked_by` y `lease_expires_at`. Ejecuta el provider fuera de la transacción y luego persiste el resultado.

Un worker puede recuperar jobs `RUNNING` cuyo lease venció. El mismo mecanismo de lease se aplica al procesamiento de eventos Outbox no publicados. Las llamadas externas no deben ocurrir mientras se mantiene abierta la transacción de reclamo.

`api/app/provisioning/worker.py` implementa el reclamo concurrente, la recuperación de leases, el estado final y el backoff exponencial. El worker recibe handlers por tipo de job; cada handler debe ser idempotente usando `idempotency_key`, configurar timeouts de red menores que el lease y lanzar `PermanentProvisioningError` o `RetryableProvisioningError` con un código estable. El código del error se persiste en `last_error`; no se guardan mensajes arbitrarios que puedan contener secretos. La conexión del worker a Docker Compose y los handlers de RouterOS se integran en las etapas siguientes.

## Reintentos

Usar backoff progresivo para errores transitorios. Ejemplos:

- timeout de conexión;
- router temporalmente no disponible;
- límite temporal de API.

No reintentar ciegamente errores de validación, credenciales inválidas permanentes o recursos mal configurados.

## Idempotencia

La clave debe derivarse de la intención, por ejemplo:

```text
provision-service:{service_id}:revision:{desired_revision}
```

Una segunda ejecución de la misma revisión debe dejar el mismo estado.

## Outbox

El cambio de estado y el evento pendiente deben guardarse en la misma transacción PostgreSQL. Un worker publica/procesa después.

Esto evita el problema:

```text
COMMIT DB
   X
evento perdido
```

## Reconciliación

Debe existir un job periódico para detectar diferencias entre el estado deseado y RouterOS. La reconciliación no sustituye los jobs de provisión; corrige divergencias.
