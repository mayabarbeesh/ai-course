from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, computed_field, field_validator


class TaskStatus(str, Enum):
    TODO = "ToDo"
    IN_PROGRESS = "InProgress"
    DONE = "Done"


class TaskPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


MAX_TAGS = 10
MAX_TAG_LENGTH = 30


def _normalize_tags(value: list[str]) -> list[str]:
    """Trim whitespace, drop blanks, de-dupe case-insensitively, enforce limits."""
    cleaned: list[str] = []
    seen: set[str] = set()
    for raw in value:
        stripped = raw.strip()
        if not stripped:
            raise ValueError("tags must not be blank")
        if len(stripped) > MAX_TAG_LENGTH:
            raise ValueError(f"each tag must be {MAX_TAG_LENGTH} characters or fewer")
        key = stripped.lower()
        if key not in seen:
            seen.add(key)
            cleaned.append(stripped)
    if len(cleaned) > MAX_TAGS:
        raise ValueError(f"a task may have at most {MAX_TAGS} tags")
    return cleaned


class TaskCreate(BaseModel):
    """Request body for POST /tasks.

    Unknown fields are rejected (422) rather than silently ignored,
    since `model_config` sets `extra="forbid"`.
    """

    model_config = ConfigDict(extra="forbid")

    title: str
    description: Optional[str] = ""
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    assignee: Optional[str] = None
    due_date: Optional[date] = None
    tags: list[str] = []

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("title must not be blank")
        if len(stripped) > 200:
            raise ValueError("title must be 200 characters or fewer")
        return stripped

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: list[str]) -> list[str]:
        return _normalize_tags(value)


class TaskUpdate(BaseModel):
    """Request body for PATCH /tasks/{id}.

    All fields default to None and are excluded from the update unless
    explicitly set (`exclude_unset=True` is applied where this model is
    consumed in app/storage.py) — sending `{}` changes nothing.
    """

    model_config = ConfigDict(extra="forbid")

    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    assignee: Optional[str] = None
    due_date: Optional[date] = None
    tags: Optional[list[str]] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        stripped = value.strip()
        if not stripped:
            raise ValueError("title must not be blank")
        if len(stripped) > 200:
            raise ValueError("title must be 200 characters or fewer")
        return stripped

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: Optional[list[str]]) -> Optional[list[str]]:
        if value is None:
            return None
        return _normalize_tags(value)


class TaskResponse(BaseModel):
    """Serialized task as returned by every /tasks endpoint.

    `is_overdue` is a computed field, not stored data — it is
    recalculated from `due_date`/`status` on every serialization, so it
    can never go stale.
    """

    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    assignee: Optional[str]
    due_date: Optional[date] = None
    tags: list[str] = []
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def is_overdue(self) -> bool:
        """True when due_date is in the past and the task isn't Done yet."""
        if self.due_date is None:
            return False
        if self.status == TaskStatus.DONE:
            return False
        return self.due_date < date.today()
