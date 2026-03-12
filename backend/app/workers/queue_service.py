from __future__ import annotations

from dataclasses import dataclass

from app.core.config import settings


@dataclass
class QueueDispatchResult:
    provider: str
    status: str
    message: str


class BaseQueueService:
    def enqueue_scan_job(self, job_id: str) -> QueueDispatchResult:
        raise NotImplementedError

    def enqueue_assignment_analysis_job(self, job_id: str) -> QueueDispatchResult:
        raise NotImplementedError


class LocalQueueService(BaseQueueService):
    def enqueue_scan_job(self, job_id: str) -> QueueDispatchResult:
        return QueueDispatchResult(
            provider="local",
            status="queued",
            message=f"Job {job_id} queued for local processing.",
        )

    def enqueue_assignment_analysis_job(self, job_id: str) -> QueueDispatchResult:
        return QueueDispatchResult(
            provider="local",
            status="queued",
            message=f"Assignment analysis job {job_id} queued for local processing.",
        )


class RedisQueueService(BaseQueueService):
    def __init__(self, redis_url: str) -> None:
        self.redis_url = redis_url

    def enqueue_scan_job(self, job_id: str) -> QueueDispatchResult:
        try:
            from redis import Redis
            from rq import Queue

            from app.workers.tasks import process_scan_job_task

            connection = Redis.from_url(self.redis_url)
            queue = Queue("scan-jobs", connection=connection)
            queue.enqueue(process_scan_job_task, job_id)
            return QueueDispatchResult(
                provider="redis",
                status="queued",
                message=f"Job {job_id} enqueued in Redis.",
            )
        except Exception as exc:
            return QueueDispatchResult(
                provider="redis",
                status="failed",
                message=f"Redis enqueue failed: {exc}",
            )

    def enqueue_assignment_analysis_job(self, job_id: str) -> QueueDispatchResult:
        try:
            from redis import Redis
            from rq import Queue

            from app.workers.tasks import process_assignment_analysis_job_task

            connection = Redis.from_url(self.redis_url)
            queue = Queue("assignment-analysis", connection=connection)
            queue.enqueue(process_assignment_analysis_job_task, job_id)
            return QueueDispatchResult(
                provider="redis",
                status="queued",
                message=f"Assignment analysis job {job_id} enqueued in Redis.",
            )
        except Exception as exc:
            return QueueDispatchResult(
                provider="redis",
                status="failed",
                message=f"Redis enqueue failed: {exc}",
            )


def get_queue_service() -> BaseQueueService:
    if settings.queue_provider == "redis":
        return RedisQueueService(settings.redis_url)
    return LocalQueueService()
