from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from fastapi import Response


class State(StrEnum):
    SUCCESS = "success"
    FAILED = "failed"


@dataclass
class CustomResponse:
    content: Any = None
    status_code: int = 200
    status: State = State.SUCCESS
    extra: Any = None

    def __post_init__(self):
        if not str(self.status_code).startswith(("3", "2", "1")):
            self.status = State.FAILED


def with_status(result: CustomResponse, response: Response) -> CustomResponse:
    """Mirror the result's status code onto the actual HTTP response."""
    response.status_code = result.status_code
    return result
