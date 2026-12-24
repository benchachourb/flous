import re

import pytest
from app import create_app


@pytest.fixture
def client(tmp_path):
    return create_app(tmp_path / "test.db").test_client()


def token(client):
    return re.search(r'name="token" value="(\w+)"', client.get("/").get_data(as_text=True))[1]


def add(client, **extra):
    data = {"token": token(client), "amount": "250,50", "category": "نقل",
            "day": "2026-01-05", "note": "=1+1", **extra}
    return client.post("/add", data=data)


def test_add_total_export_delete(client):
    assert add(client).status_code == 302
    assert "250.50" in client.get("/").get_data(as_text=True)
    assert "'=1+1" in client.get("/export.csv").get_data(as_text=True)
    client.post("/delete/1", data={"token": token(client)})
    assert "ما كاين حتى مصروف" in client.get("/").get_data(as_text=True)


@pytest.mark.parametrize("bad", [{"amount": "-5"}, {"amount": "nan"}, {"category": "x"}, {"day": "hier"}])
def test_rejects_bad_input(client, bad):
    assert add(client, **bad).status_code == 400


def test_rejects_missing_token(client):
    assert client.post("/add", data={"amount": "5"}).status_code == 400
