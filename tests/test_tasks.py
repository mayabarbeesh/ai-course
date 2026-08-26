from datetime import date, timedelta

# POST /tasks


def test_create_task_valid_returns_201_with_full_body(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Write report",
            "description": "Quarterly report",
            "status": "InProgress",
            "priority": "High",
            "assignee": "Maya",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Write report"
    assert body["description"] == "Quarterly report"
    assert body["status"] == "InProgress"
    assert body["priority"] == "High"
    assert body["assignee"] == "Maya"
    assert "id" in body
    assert "created_at" in body
    assert "updated_at" in body


def test_create_task_missing_title_returns_422(client):
    response = client.post("/tasks", json={})
    assert response.status_code == 422


def test_create_task_blank_title_returns_422(client):
    response = client.post("/tasks", json={"title": "   "})
    assert response.status_code == 422


def test_create_task_invalid_priority_returns_422(client):
    response = client.post("/tasks", json={"title": "Task", "priority": "Urgent"})
    assert response.status_code == 422


def test_create_task_unknown_field_returns_422(client):
    response = client.post("/tasks", json={"title": "Task", "bogus": "value"})
    assert response.status_code == 422


# GET /tasks


def test_list_tasks_empty_returns_200_and_empty_list(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_filter_by_status_no_match_returns_200_and_empty_list(client, created_task):
    response = client.get("/tasks", params={"status": "Done"})
    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_filter_by_priority_returns_only_matches(client):
    client.post("/tasks", json={"title": "low one", "priority": "Low"})
    client.post("/tasks", json={"title": "high one", "priority": "High"})

    response = client.get("/tasks", params={"priority": "High"})
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["title"] == "high one"
    assert body[0]["priority"] == "High"


# GET /tasks/{id}


def test_get_task_by_id_returns_task(client, created_task):
    response = client.get(f"/tasks/{created_task['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created_task["id"]


def test_get_task_by_id_not_found_returns_404_with_detail(client):
    response = client.get("/tasks/does-not-exist")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task with id does-not-exist not found"


# PATCH /tasks/{id}


def test_patch_empty_body_returns_200_and_unchanged_task(client, created_task):
    response = client.patch(f"/tasks/{created_task['id']}", json={})
    assert response.status_code == 200
    body = response.json()
    assert body["title"] == created_task["title"]
    assert body["description"] == created_task["description"]
    assert body["status"] == created_task["status"]
    assert body["priority"] == created_task["priority"]
    assert body["assignee"] == created_task["assignee"]


def test_patch_partial_update_keeps_other_fields(client):
    created = client.post(
        "/tasks",
        json={
            "title": "Original",
            "description": "Original desc",
            "priority": "Low",
            "assignee": "Sam",
        },
    ).json()

    response = client.patch(f"/tasks/{created['id']}", json={"title": "Updated"})
    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Updated"
    assert body["description"] == "Original desc"
    assert body["priority"] == "Low"
    assert body["assignee"] == "Sam"
    assert body["status"] == "ToDo"


def test_patch_not_found_returns_404(client):
    response = client.patch("/tasks/does-not-exist", json={"title": "x"})
    assert response.status_code == 404


def test_patch_valid_transition_todo_to_inprogress_returns_200(client, created_task):
    response = client.patch(f"/tasks/{created_task['id']}", json={"status": "InProgress"})
    assert response.status_code == 200
    assert response.json()["status"] == "InProgress"


def test_patch_invalid_transition_todo_to_done_returns_422(client, created_task):
    response = client.patch(f"/tasks/{created_task['id']}", json={"status": "Done"})
    assert response.status_code == 422


def test_patch_same_status_returns_422(client, created_task):
    response = client.patch(f"/tasks/{created_task['id']}", json={"status": "ToDo"})
    assert response.status_code == 422


# DELETE /tasks/{id}


def test_delete_existing_returns_204_no_body(client, created_task):
    response = client.delete(f"/tasks/{created_task['id']}")
    assert response.status_code == 204
    assert response.content == b""


def test_delete_missing_returns_404(client):
    response = client.delete("/tasks/does-not-exist")
    assert response.status_code == 404


# Due dates + overdue filter


def test_create_task_with_valid_due_date_returns_201(client):
    due = (date.today() + timedelta(days=5)).isoformat()
    response = client.post("/tasks", json={"title": "Ship feature", "due_date": due})
    assert response.status_code == 201
    body = response.json()
    assert body["due_date"] == due
    assert body["is_overdue"] is False


def test_create_task_with_invalid_due_date_format_returns_422(client):
    response = client.post("/tasks", json={"title": "Bad date", "due_date": "26-08-2026"})
    assert response.status_code == 422


def test_task_with_past_due_date_and_not_done_is_marked_overdue(client):
    past = (date.today() - timedelta(days=2)).isoformat()
    response = client.post("/tasks", json={"title": "Late task", "due_date": past})
    assert response.status_code == 201
    assert response.json()["is_overdue"] is True


def test_task_with_past_due_date_but_done_is_not_overdue(client):
    past = (date.today() - timedelta(days=2)).isoformat()
    created = client.post(
        "/tasks", json={"title": "Late but progressing", "due_date": past, "status": "InProgress"}
    ).json()
    response = client.patch(f"/tasks/{created['id']}", json={"status": "Done"})
    assert response.status_code == 200
    assert response.json()["is_overdue"] is False


def test_patch_update_due_date_changes_it(client, created_task):
    new_due = (date.today() + timedelta(days=10)).isoformat()
    response = client.patch(f"/tasks/{created_task['id']}", json={"due_date": new_due})
    assert response.status_code == 200
    assert response.json()["due_date"] == new_due


def test_list_tasks_filter_overdue_true_returns_only_overdue(client):
    past = (date.today() - timedelta(days=1)).isoformat()
    future = (date.today() + timedelta(days=1)).isoformat()
    client.post("/tasks", json={"title": "overdue one", "due_date": past})
    client.post("/tasks", json={"title": "future one", "due_date": future})
    client.post("/tasks", json={"title": "no due date one"})

    response = client.get("/tasks", params={"overdue": "true"})
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["title"] == "overdue one"
    assert body[0]["is_overdue"] is True


# Tags / labels


def test_create_task_with_tags_returns_201_with_tags(client):
    response = client.post("/tasks", json={"title": "Tagged task", "tags": ["bug", "backend"]})
    assert response.status_code == 201
    assert response.json()["tags"] == ["bug", "backend"]


def test_create_task_with_blank_tag_returns_422(client):
    response = client.post("/tasks", json={"title": "Bad tags", "tags": ["ok", "   "]})
    assert response.status_code == 422


def test_patch_update_tags_replaces_tag_list(client, created_task):
    response = client.patch(f"/tasks/{created_task['id']}", json={"tags": ["urgent"]})
    assert response.status_code == 200
    assert response.json()["tags"] == ["urgent"]


def test_list_tasks_filter_by_tag_returns_only_matching(client):
    client.post("/tasks", json={"title": "front task", "tags": ["frontend"]})
    client.post("/tasks", json={"title": "back task", "tags": ["backend"]})

    response = client.get("/tasks", params={"tag": "backend"})
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["title"] == "back task"


def test_patch_unrelated_field_preserves_tags(client):
    created = client.post(
        "/tasks", json={"title": "Keep my tags", "tags": ["keep-me"]}
    ).json()

    response = client.patch(f"/tasks/{created['id']}", json={"priority": "High"})
    assert response.status_code == 200
    assert response.json()["tags"] == ["keep-me"]
