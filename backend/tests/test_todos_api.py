import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", tmp_path / "test.db")
    main.init_db()
    return TestClient(main.app)


def create(client, **body):
    body.setdefault("title", "Task")
    r = client.post("/api/todos", json=body)
    assert r.status_code == 201
    return r.json()


def test_list_is_empty_at_start(client):
    r = client.get("/api/todos")
    assert r.status_code == 200
    assert r.json() == []


def test_create_uses_defaults(client):
    todo = create(client, title="  Buy milk  ")
    assert todo["title"] == "Buy milk"
    assert todo["text"] == ""
    assert todo["priority"] == "medium"
    assert todo["isCompleted"] is False
    assert todo["dateCompleted"] is None
    assert todo["dateAdded"]
    assert client.get("/api/todos").json() == [todo]


def test_new_todos_go_to_the_bottom(client):
    first = create(client, title="first")
    second = create(client, title="second")
    assert second["sortOrder"] > first["sortOrder"]
    assert [t["title"] for t in client.get("/api/todos").json()] == ["first", "second"]


def test_patch_title_text_and_priority(client):
    todo = create(client)
    r = client.patch(
        f"/api/todos/{todo['id']}",
        json={"title": "New title", "text": "Details", "priority": "high"},
    )
    assert r.status_code == 200
    body = r.json()
    assert (body["title"], body["text"], body["priority"]) == ("New title", "Details", "high")


def test_completing_sets_and_clearing_removes_date_completed(client):
    todo = create(client)
    url = f"/api/todos/{todo['id']}"
    done = client.patch(url, json={"isCompleted": True}).json()
    assert done["isCompleted"] is True
    assert done["dateCompleted"]
    undone = client.patch(url, json={"isCompleted": False}).json()
    assert undone["isCompleted"] is False
    assert undone["dateCompleted"] is None


def test_delete_removes_the_todo(client):
    todo = create(client)
    assert client.delete(f"/api/todos/{todo['id']}").status_code == 204
    assert client.get("/api/todos").json() == []


def test_invalid_priority_is_refused(client):
    assert client.post("/api/todos", json={"title": "x", "priority": "urgent"}).status_code == 422
    todo = create(client)
    r = client.patch(f"/api/todos/{todo['id']}", json={"priority": "urgent"})
    assert r.status_code == 422


def test_blank_title_is_refused(client):
    assert client.post("/api/todos", json={"title": "   "}).status_code == 422


def test_patch_and_delete_of_missing_id_return_404(client):
    assert client.patch("/api/todos/999", json={"title": "x"}).status_code == 404
    assert client.delete("/api/todos/999").status_code == 404
