import unittest
from unittest.mock import Mock, patch

from app.provisioning.worker import (
    PermanentProvisioningError,
    ProvisioningJob,
    ProvisioningWorker,
)


class ProvisioningWorkerTests(unittest.TestCase):
    def setUp(self):
        self.worker = ProvisioningWorker(
            database_url="postgresql://test",
            worker_id="worker-test",
            handlers={},
        )

    def test_retry_delay_uses_exponential_backoff_and_cap(self):
        self.assertEqual(self.worker._retry_delay(1), 5)
        self.assertEqual(self.worker._retry_delay(2), 10)
        self.assertEqual(self.worker._retry_delay(3), 20)
        self.assertEqual(self.worker._retry_delay(20), 300)

    def test_retry_delay_does_not_exceed_cap_on_first_attempt(self):
        worker = ProvisioningWorker(
            database_url="postgresql://test",
            worker_id="worker-test",
            handlers={},
            retry_base_seconds=10,
            retry_max_seconds=3,
        )

        self.assertEqual(worker._retry_delay(1), 3)

    def test_run_once_returns_false_when_queue_is_empty(self):
        with patch.object(self.worker, "_claim_job", return_value=None):
            self.assertFalse(self.worker.run_once())

    def test_permanent_handler_error_marks_job_failed(self):
        job = ProvisioningJob(
            id=7,
            type="provision_service",
            payload={},
            idempotency_key="provision-service:7:revision:1",
            attempts=1,
            max_attempts=5,
        )
        handler = Mock(side_effect=PermanentProvisioningError("INVALID_SERVICE"))
        self.worker.handlers = {"provision_service": handler}

        with (
            patch.object(self.worker, "_claim_job", return_value=job),
            patch.object(self.worker, "_record_failure") as record_failure,
        ):
            self.assertTrue(self.worker.run_once())

        handler.assert_called_once_with(job)
        record_failure.assert_called_once_with(
            job,
            "INVALID_SERVICE",
            permanent=True,
        )

    def test_unexpected_handler_error_is_retried_without_persisting_message(self):
        job = ProvisioningJob(
            id=8,
            type="provision_service",
            payload={},
            idempotency_key="provision-service:8:revision:1",
            attempts=1,
            max_attempts=5,
        )
        self.worker.handlers = {
            "provision_service": Mock(
                side_effect=RuntimeError("unexpected password=secret")
            )
        }

        with (
            patch.object(self.worker, "_claim_job", return_value=job),
            patch.object(self.worker, "_record_failure") as record_failure,
            self.assertLogs("app.provisioning.worker", level="ERROR") as logs,
        ):
            self.assertTrue(self.worker.run_once())

        record_failure.assert_called_once_with(
            job,
            "UNEXPECTED_WORKER_ERROR",
            permanent=False,
        )
        self.assertNotIn("secret", "\n".join(logs.output))

    def test_error_codes_must_not_be_free_form_messages(self):
        with self.assertRaises(ValueError):
            PermanentProvisioningError("password=not-a-code")


if __name__ == "__main__":
    unittest.main()
