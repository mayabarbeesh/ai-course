import os
from datetime import datetime, timezone

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from app import storage
from app.business_rules import validate_status_transition
from app.models import TaskCreate, TaskPriority, TaskResponse, TaskStatus, TaskUpdate

load_dotenv()

app = FastAPI(
    title="Task Tracker API",
    description="Module 1 skeleton for the Task Tracker learning project.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500"],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health_check() -> dict:
    """Liveness check for the API.

    Returns:
        dict: `{"status": "ok", "timestamp": <ISO 8601 UTC timestamp>}`.
            Always returns 200; used by local dev, CI, and the Docker
            HEALTHCHECK.
    """
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(payload: TaskCreate) -> TaskResponse:
    """Create a new task.

    Args:
        payload (TaskCreate): Task fields to create. `title` is required;
            `status` defaults to ToDo, `priority` to Medium. `due_date`
            and `tags` are optional and validated (see app/models.py).

    Returns:
        TaskResponse: The newly created task, including its generated
            `id`, `created_at`/`updated_at` timestamps, and computed
            `is_overdue`.

    Raises:
        HTTPException: 422, via FastAPI/Pydantic validation, if `title`
            is missing/blank, an enum field is invalid, a tag is blank
            or the tag list exceeds 10 tags / 30 chars per tag,
            `due_date` isn't a valid ISO date, or an unknown field is
            present (`extra="forbid"`). Note: a duplicate tag does NOT
            raise — it is silently de-duplicated (case-insensitively),
            not rejected.

    Response status code: 201 Created.
    """
    return storage.add_task(payload)


@app.get("/tasks", response_model=list[TaskResponse], tags=["tasks"])
def list_tasks(
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    overdue: bool | None = None,
    tag: str | None = None,
) -> list[TaskResponse]:
    """List tasks, optionally filtered.

    Args:
        status (TaskStatus | None): Only return tasks with this exact
            status.
        priority (TaskPriority | None): Only return tasks with this
            exact priority.
        overdue (bool | None): If True, only tasks whose computed
            `is_overdue` is True; if False, only non-overdue tasks.
        tag (str | None): Only return tasks that carry this tag
            (case-insensitive exact match).

    Returns:
        list[TaskResponse]: Tasks matching every filter that was
            supplied (filters combine with AND). With no filters,
            returns every task. Never raises for an empty result — an
            empty list with status 200 is normal.

    Response status code: 200 OK.
    """
    return storage.get_all_tasks(status=status, priority=priority, overdue=overdue, tag=tag)


@app.get("/tasks/{task_id}", response_model=TaskResponse, tags=["tasks"])
def get_task(task_id: str) -> TaskResponse:
    """Fetch a single task by id.

    Args:
        task_id (str): The task's UUID string, as returned by
            `create_task`.

    Returns:
        TaskResponse: The matching task.

    Raises:
        HTTPException: 404, with
            `detail="Task with id <task_id> not found"`, if no task
            with that id exists.

    Response status code: 200 OK.
    """
    task = storage.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task with id {task_id} not found")
    return task


@app.patch("/tasks/{task_id}", response_model=TaskResponse, tags=["tasks"])
def update_task(task_id: str, payload: TaskUpdate) -> TaskResponse:
    """Partially update a task.

    Only fields present in the request body are changed (Pydantic's
    `exclude_unset=True` semantics) — an empty body (`{}`) is valid and
    returns the task unchanged. If `status` is included, it must be a
    legal transition from the task's current status (see
    app/business_rules.py); sending the task's current status back
    unchanged is treated as an invalid "transition" and rejected.

    Args:
        task_id (str): The task's UUID string.
        payload (TaskUpdate): Any subset of the task's fields to
            change.

    Returns:
        TaskResponse: The task after applying the update, with
            `updated_at` refreshed.

    Raises:
        HTTPException: 404 if the task doesn't exist. HTTPException:
            422 if `status` is present and the (current, new) pair
            isn't in `VALID_TRANSITIONS`, or if any field fails
            Pydantic validation (e.g. a blank tag).

    Response status code: 200 OK.
    """
    if payload.status is not None:
        existing = storage.get_task_by_id(task_id)
        if existing is None:
            raise HTTPException(status_code=404, detail=f"Task with id {task_id} not found")
        validate_status_transition(existing.status, payload.status)

    updated = storage.update_task(task_id, payload)
    if updated is None:
        raise HTTPException(status_code=404, detail=f"Task with id {task_id} not found")
    return updated


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
def delete_task(task_id: str) -> None:
    """Delete a task.

    Args:
        task_id (str): The task's UUID string.

    Returns:
        None: No response body on success.

    Raises:
        HTTPException: 404, with
            `detail="Task with id <task_id> not found"`, if no task
            with that id exists.

    Response status code: 204 No Content (empty body).
    """
    deleted = storage.delete_task(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Task with id {task_id} not found")


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
