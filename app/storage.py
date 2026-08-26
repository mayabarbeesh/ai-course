from datetime import datetime, timezone
from typing import Callable, Optional
from uuid import uuid4

from app.models import TaskCreate, TaskPriority, TaskResponse, TaskStatus, TaskUpdate

_tasks: dict[str, TaskResponse] = {}


def add_task(payload: TaskCreate) -> TaskResponse:
    """Create and store a new task.

    Args:
        payload (TaskCreate): Validated task-creation fields.

    Returns:
        TaskResponse: The stored task, with a generated UUID `id` and
            `created_at`/`updated_at` both set to the current UTC time.
    """
    now = datetime.now(timezone.utc)
    task = TaskResponse(
        id=str(uuid4()),
        title=payload.title,
        description=payload.description or "",
        status=payload.status,
        priority=payload.priority,
        assignee=payload.assignee,
        due_date=payload.due_date,
        tags=payload.tags,
        created_at=now,
        updated_at=now,
    )
    _tasks[task.id] = task
    return task


def get_all_tasks(
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    overdue: Optional[bool] = None,
    tag: Optional[str] = None,
) -> list[TaskResponse]:
    """Return stored tasks matching every supplied filter (AND logic).

    Args:
        status (TaskStatus | None): Exact status match.
        priority (TaskPriority | None): Exact priority match.
        overdue (bool | None): Match on the task's computed `is_overdue`.
        tag (str | None): Case-insensitive exact match against any tag
            in the task's tag list.

    Returns:
        list[TaskResponse]: Matching tasks in insertion order. With no
            filters, returns all stored tasks.
    """
    filters: list[Callable[[TaskResponse], bool]] = []
    if status is not None:
        filters.append(lambda task: task.status == status)
    if priority is not None:
        filters.append(lambda task: task.priority == priority)
    if overdue is not None:
        filters.append(lambda task: task.is_overdue == overdue)
    if tag is not None:
        needle = tag.strip().lower()
        filters.append(lambda task: needle in (t.lower() for t in task.tags))

    return [task for task in _tasks.values() if all(f(task) for f in filters)]


def get_task_by_id(task_id: str) -> Optional[TaskResponse]:
    """Look up one task by id.

    Args:
        task_id (str): The task's UUID string.

    Returns:
        TaskResponse | None: The task, or None if no task with that id
            exists (never raises).
    """
    return _tasks.get(task_id)


def update_task(task_id: str, payload: TaskUpdate) -> Optional[TaskResponse]:
    """Apply a partial update to a stored task.

    Only fields explicitly set on `payload` are applied
    (`exclude_unset=True`); anything left as the model default is left
    untouched on the stored task. Business-rule validation (status
    transitions) is the caller's responsibility (see app/main.py) — this
    function does not enforce it.

    Args:
        task_id (str): The task's UUID string.
        payload (TaskUpdate): Any subset of fields to change.

    Returns:
        TaskResponse | None: The updated task (with `updated_at`
            refreshed), the task unchanged if `payload` set no fields,
            or None if no task with that id exists.
    """
    existing = _tasks.get(task_id)
    if existing is None:
        return None

    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return existing

    updated = existing.model_copy(update=updates)
    updated.updated_at = datetime.now(timezone.utc)
    _tasks[task_id] = updated
    return updated


def delete_task(task_id: str) -> bool:
    """Delete a stored task.

    Args:
        task_id (str): The task's UUID string.

    Returns:
        bool: True if a task was found and deleted, False if no task
            with that id existed (never raises).
    """
    if task_id in _tasks:
        del _tasks[task_id]
        return True
    return False


def _reset() -> None:
    """Clear all stored tasks. Test-only helper (see tests/conftest.py)."""
    _tasks.clear()
