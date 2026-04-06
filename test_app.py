import pytest
import json
import os
from app import app, DATA_FILE, load_tasks, save_tasks


@pytest.fixture
def client():
    """Создаём тестовый клиент Flask."""
    app.config["TESTING"] = True
    # Используем отдельный файл для тестов
    global DATA_FILE
    import app as app_module
    app_module.DATA_FILE = "test_tasks.json"

    with app.test_client() as client:
        yield client

    # Очистка после тестов
    if os.path.exists("test_tasks.json"):
        os.remove("test_tasks.json")


def test_index_empty(client):
    """Главная страница загружается при пустом списке задач."""
    response = client.get("/")
    assert response.status_code == 200
    assert "Трекер задач".encode("utf-8") in response.data


def test_add_task(client):
    """Задача успешно добавляется."""
    response = client.post("/add", data={"title": "Тестовая задача"}, follow_redirects=True)
    assert response.status_code == 200
    assert "Тестовая задача".encode("utf-8") in response.data


def test_add_empty_task(client):
    """Пустая задача не добавляется."""
    client.post("/add", data={"title": ""}, follow_redirects=True)
    import app as app_module
    tasks = []
    if os.path.exists(app_module.DATA_FILE):
        with open(app_module.DATA_FILE, "r") as f:
            tasks = json.load(f)
    assert len(tasks) == 0


def test_toggle_task(client):
    """Задача отмечается как выполненная."""
    client.post("/add", data={"title": "Задача для toggle"}, follow_redirects=True)
    client.get("/toggle/1", follow_redirects=True)
    import app as app_module
    with open(app_module.DATA_FILE, "r") as f:
        tasks = json.load(f)
    assert tasks[0]["done"] is True


def test_delete_task(client):
    """Задача удаляется."""
    client.post("/add", data={"title": "Задача для удаления"}, follow_redirects=True)
    client.get("/delete/1", follow_redirects=True)
    import app as app_module
    with open(app_module.DATA_FILE, "r") as f:
        tasks = json.load(f)
    assert len(tasks) == 0
