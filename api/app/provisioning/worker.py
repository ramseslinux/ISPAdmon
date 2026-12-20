import logging
import os
import re
import time
from dataclasses import dataclass
from typing import Callable, Mapping

import psycopg
from psycopg.rows import dict_row

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ProvisioningJob:
    id: int
    type: str
    payload: dict
    idempotency_key: str
    attempts: int
    max_attempts: int


class PermanentProvisioningError(Exception):
    def __init__(self, code: str):
        if re.fullmatch(r"[A-Z0-9_]{1,64}", code) is None:
            raise ValueError("error code must be a stable uppercase identifier")
        self.code = code
        super().__init__(code)


class RetryableProvisioningError(Exception):
    def __init__(self, code: str):
        if re.fullmatch(r"[A-Z0-9_]{1,64}", code) is None:
            raise ValueError("error code must be a stable uppercase identifier")
        self.code = code
        super().__init__(code)


class ProvisioningWorker:
    def __init__(
        self,
        database_url: str,
        worker_id: str,
        handlers: Mapping[str, Callable[[ProvisioningJob], None]],
        lease_seconds: int = 300,
        retry_base_seconds: int = 5,
        retry_max_seconds: int = 300,
    ):
        if not database_url:
            raise ValueError("DATABASE_URL is required")
        if not worker_id:
            raise ValueError("worker_id is required")
        if lease_seconds <= 0:
            raise ValueError("lease_seconds must be positive")
        if retry_base_seconds <= 0 or retry_max_seconds <= 0:
            raise ValueError("retry delays must be positive")

        self.database_url = database_url
        self.worker_id = worker_id
        self.handlers = handlers
        self.lease_seconds = lease_seconds
        self.retry_base_seconds = retry_base_seconds
        self.retry_max_seconds = retry_max_seconds

    @classmethod
    def from_environment(
        cls,
        worker_id: str,
        handlers: Mapping[str, Callable[[ProvisioningJob], None]],
    ):
        return cls(
            database_url=os.environ["DATABASE_URL"],
            worker_id=worker_id,
            handlers=handlers,
        )

    def run_once(self) -> bool:
        job = self._claim_job()
        if job is None:
            return False

        handler = self.handlers.get(job.type)
        if handler is None:
            self._record_failure(job, "HANDLER_NOT_REGISTERED", permanent=True)
            return True

        try:
            handler(job)
        except PermanentProvisioningError as error:
            self._record_failure(job, error.code, permanent=True)
        except RetryableProvisioningError as error:
            self._record_failure(job, error.code, permanent=False)
        except Exception as error:
            logger.error(
                "Unexpected provisioning job failure job_id=%s type=%s error_type=%s",
                job.id,
                job.type,
                type(error).__name__,
            )
            self._record_failure(job, "UNEXPECTED_WORKER_ERROR", permanent=False)
        else:
            self._record_success(job)

        return True

    def run_forever(self, poll_interval_seconds: float = 1.0) -> None:
        if poll_interval_seconds <= 0:
            raise ValueError("poll_interval_seconds must be positive")

        while True:
            if not self.run_once():
                time.sleep(poll_interval_seconds)

    def _claim_job(self) -> ProvisioningJob | None:
        with psycopg.connect(self.database_url, row_factory=dict_row) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE provisioning_jobs
                    SET status = CASE
                            WHEN attempts >= max_attempts THEN 'FAILED'
                            ELSE 'RETRYING'
                        END,
                        next_run_at = CURRENT_TIMESTAMP,
                        locked_by = NULL,
                        lease_expires_at = NULL,
                        last_error = COALESCE(last_error, 'WORKER_LEASE_EXPIRED'),
                        updated_at = CURRENT_TIMESTAMP,
                        completed_at = CASE
                            WHEN attempts >= max_attempts THEN CURRENT_TIMESTAMP
                            ELSE NULL
                        END
                    WHERE status = 'RUNNING'
                      AND lease_expires_at <= CURRENT_TIMESTAMP
                    """
                )
                cursor.execute(
                    """
                    WITH candidate AS (
                        SELECT id
                        FROM provisioning_jobs
                        WHERE status IN ('PENDING', 'RETRYING')
                          AND next_run_at <= CURRENT_TIMESTAMP
                          AND attempts < max_attempts
                        ORDER BY next_run_at, id
                        FOR UPDATE SKIP LOCKED
                        LIMIT 1
                    )
                    UPDATE provisioning_jobs AS job
                    SET status = 'RUNNING',
                        attempts = job.attempts + 1,
                        locked_by = %s,
                        lease_expires_at = CURRENT_TIMESTAMP + (%s * INTERVAL '1 second'),
                        updated_at = CURRENT_TIMESTAMP
                    FROM candidate
                    WHERE job.id = candidate.id
                    RETURNING job.id, job.type, job.payload, job.idempotency_key,
                              job.attempts, job.max_attempts
                    """,
                    (self.worker_id, self.lease_seconds),
                )
                row = cursor.fetchone()

        if row is None:
            return None

        return ProvisioningJob(
            id=row["id"],
            type=row["type"],
            payload=row["payload"],
            idempotency_key=row["idempotency_key"],
            attempts=row["attempts"],
            max_attempts=row["max_attempts"],
        )

    def _record_success(self, job: ProvisioningJob) -> None:
        with psycopg.connect(self.database_url) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE provisioning_jobs
                    SET status = 'SUCCEEDED',
                        locked_by = NULL,
                        lease_expires_at = NULL,
                        last_error = NULL,
                        updated_at = CURRENT_TIMESTAMP,
                        completed_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                      AND status = 'RUNNING'
                      AND locked_by = %s
                    """,
                    (job.id, self.worker_id),
                )
                self._require_owned_job(cursor.rowcount, job.id)

    def _record_failure(
        self,
        job: ProvisioningJob,
        error_code: str,
        permanent: bool,
    ) -> None:
        terminal = permanent or job.attempts >= job.max_attempts
        status = "FAILED" if terminal else "RETRYING"
        retry_delay = self._retry_delay(job.attempts)

        with psycopg.connect(self.database_url) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE provisioning_jobs
                    SET status = %s,
                        next_run_at = CASE
                            WHEN %s THEN CURRENT_TIMESTAMP
                            ELSE CURRENT_TIMESTAMP + (%s * INTERVAL '1 second')
                        END,
                        locked_by = NULL,
                        lease_expires_at = NULL,
                        last_error = %s,
                        updated_at = CURRENT_TIMESTAMP,
                        completed_at = CASE
                            WHEN %s THEN CURRENT_TIMESTAMP
                            ELSE NULL
                        END
                    WHERE id = %s
                      AND status = 'RUNNING'
                      AND locked_by = %s
                    """,
                    (
                        status,
                        terminal,
                        retry_delay,
                        error_code,
                        terminal,
                        job.id,
                        self.worker_id,
                    ),
                )
                self._require_owned_job(cursor.rowcount, job.id)

        logger.warning(
            "Provisioning job failed job_id=%s type=%s code=%s status=%s",
            job.id,
            job.type,
            error_code,
            status,
        )

    def _retry_delay(self, attempts: int) -> int:
        delay = min(self.retry_base_seconds, self.retry_max_seconds)
        for _ in range(max(attempts - 1, 0)):
            delay = min(delay * 2, self.retry_max_seconds)
            if delay == self.retry_max_seconds:
                break
        return delay

    @staticmethod
    def _require_owned_job(row_count: int, job_id: int) -> None:
        if row_count != 1:
            raise RuntimeError(
                f"Provisioning job {job_id} is no longer owned by this worker"
            )
