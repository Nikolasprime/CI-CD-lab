import os

os.environ.setdefault("DB_ADDR", "localhost")
os.environ.setdefault("DB_USER", "postgres")
os.environ.setdefault("DB_PASSWORD", "postgres")
os.environ.setdefault("DB_NAME", "test")
os.environ.setdefault("DB_PORT", "5432")
os.environ.setdefault("SERVER_ADDR", "0.0.0.0")
os.environ.setdefault("SERVER_PORT", "8080")

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import user_backend.db.session as session_module
from user_backend.models.base import Base

test_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
test_session_local = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

session_module.engine = test_engine
session_module._session = test_session_local

from user_backend.__main__ import app

Base.metadata.create_all(test_engine)

client = TestClient(app)
PREFIX = "/api/v1/users"


def test_get_users_empty():
    response = client.get(f"{PREFIX}/")
    assert response.status_code == 200
    assert response.json() == []


def test_create_user():
    response = client.post(f"{PREFIX}/", json={"name": "Ivan Ivanov", "age": 25, "male": True})
    assert response.status_code == 201
    user_id = response.json()
    assert isinstance(user_id, int)

    check = client.get(f"{PREFIX}/{user_id}")
    assert check.status_code == 200
    data = check.json()
    assert data["name"] == "Ivan Ivanov"
    assert data["age"] == 25
    assert data["male"] is True


def test_get_unexisting_user():
    response = client.get(f"{PREFIX}/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_update_user():
    create = client.post(f"{PREFIX}/", json={"name": "Petr Petrov", "age": 30, "male": True})
    user_id = create.json()

    response = client.put(f"{PREFIX}/{user_id}", json={"name": "Petr Ivanovich", "age": 31, "male": False})
    assert response.status_code == 204

    check = client.get(f"{PREFIX}/{user_id}")
    assert check.status_code == 200
    data = check.json()
    assert data["name"] == "Petr Ivanovich"
    assert data["age"] == 31
    assert data["male"] is False


def test_delete_user():
    create = client.post(f"{PREFIX}/", json={"name": "Temp User", "age": 20, "male": True})
    user_id = create.json()

    response = client.delete(PREFIX, params={"user_id": user_id})
    assert response.status_code == 204

    check = client.get(f"{PREFIX}/{user_id}")
    assert check.status_code == 404
