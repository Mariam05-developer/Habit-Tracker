from datetime import date

import pytest

import database
from app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a temporary database so tests don't touch real data.
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()
    client = app.test_client()
    with client.session_transaction() as session:
        session["token"] = "test"
    return client


def add_habit(client, name="Read", frequency="daily"):
    client.post("/habits", data={"token": "test", "name": name, "frequency": frequency})


def toggle(client, day):
    return client.post("/habits/1/toggle", data={"token": "test", "date": day})


def test_add_habit(client):
    add_habit(client)
    assert b"Read" in client.get("/").data
    assert client.get("/habits/1").status_code == 200


def test_blank_name_is_rejected(client):
    add_habit(client, name="   ")
    assert database.get_habits() == []


def test_toggle_marks_and_unmarks(client):
    add_habit(client, frequency="weekly")
    toggle(client, date.today().isoformat())
    assert database.get_completions(1) == [date.today()]
    toggle(client, date.today().isoformat())
    assert database.get_completions(1) == []


def test_bad_date_is_rejected(client):
    add_habit(client)
    assert toggle(client, "9999-01-01").status_code == 400
    assert toggle(client, "hello").status_code == 400


def test_form_without_token_is_rejected(client):
    response = client.post("/habits", data={"name": "Read", "frequency": "daily"})
    assert response.status_code == 400


def test_delete_removes_history(client):
    add_habit(client)
    toggle(client, date.today().isoformat())
    client.post("/habits/1/delete", data={"token": "test"})
    assert client.get("/habits/1").status_code == 404
    assert database.get_completions(1) == []
