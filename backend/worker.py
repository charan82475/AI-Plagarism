from redis import Redis
from rq import Worker

from app.core.config import settings


def main() -> None:
    connection = Redis.from_url(settings.redis_url)
    worker = Worker(["scan-jobs", "assignment-analysis"], connection=connection)
    worker.work()


if __name__ == "__main__":
    main()
