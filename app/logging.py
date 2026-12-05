import os

from loguru import logger as log

from app.config import settings


def setup_logging() -> None:
    settings.storage_path.mkdir(parents=True, exist_ok=True)
    logpath = os.path.join(settings.storage_path, "logs.log")

    if settings.DEBUG and os.path.exists(logpath):
        os.remove(logpath)

    log.add(
        logpath,
        enqueue=True,
        level="DEBUG" if settings.DEBUG else settings.LOG_LEVEL,
        retention=settings.LOG_RETENTION,
    )
