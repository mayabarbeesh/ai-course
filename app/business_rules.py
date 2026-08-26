from fastapi import HTTPException, status

from app.models import TaskStatus

VALID_TRANSITIONS: frozenset[tuple[TaskStatus, TaskStatus]] = frozenset({
    (TaskStatus.TODO, TaskStatus.IN_PROGRESS),
    (TaskStatus.IN_PROGRESS, TaskStatus.DONE),
    (TaskStatus.DONE, TaskStatus.IN_PROGRESS),
})


def validate_status_transition(current: TaskStatus, new: TaskStatus) -> None:
    """Enforce the task status state machine.

    Allowed transitions are exactly: ToDo->InProgress, InProgress->Done,
    Done->InProgress. A same-status "transition" (current == new) is
    always invalid, and there is no direct ToDo->Done shortcut.

    Args:
        current (TaskStatus): The task's status before the update.
        new (TaskStatus): The requested new status.

    Raises:
        HTTPException: 422 if (current, new) is not one of the allowed
            pairs above. Does nothing (returns None) if the transition
            is allowed.
    """
    # Same -> same is invalid. Anything not in VALID_TRANSITIONS is invalid.
    if (current, new) not in VALID_TRANSITIONS:
        allowed = sorted(f"{f.value}->{t.value}" for f, t in VALID_TRANSITIONS)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid status transition from {current.value} to {new.value}. Allowed transitions: {allowed}",
        )
