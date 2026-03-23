import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base, get_db
from main import app

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_register_user():
    response = client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "username": "testuser", "password": "testpass123"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["username"] == "testuser"
    assert "id" in data


def test_register_duplicate_email():
    user_data = {"email": "test@example.com", "username": "testuser", "password": "testpass123"}
    client.post("/api/auth/register", json=user_data)
    response = client.post("/api/auth/register", json=user_data)
    assert response.status_code == 400


def test_login():
    client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "username": "testuser", "password": "testpass123"}
    )
    response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "testpass123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password():
    client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "username": "testuser", "password": "testpass123"}
    )
    response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "wrongpass"}
    )
    assert response.status_code == 401


def test_create_snippet():
    client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "username": "testuser", "password": "testpass123"}
    )
    login_response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "testpass123"}
    )
    token = login_response.json()["access_token"]
    
    response = client.post(
        "/api/snippets/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Test Snippet",
            "code": "print('test')",
            "language": "python"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Snippet"
    assert data["language"] == "python"


def test_get_snippets():
    client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "username": "testuser", "password": "testpass123"}
    )
    login_response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "testpass123"}
    )
    token = login_response.json()["access_token"]
    
    client.post(
        "/api/snippets/",
        headers={"Authorization": f"Bearer {token}"},
        json={"title": "Test", "code": "test", "language": "python"}
    )
    
    response = client.get(
        "/api/snippets/",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


def test_update_snippet():
    client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "username": "testuser", "password": "testpass123"}
    )
    login_response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "testpass123"}
    )
    token = login_response.json()["access_token"]
    
    create_response = client.post(
        "/api/snippets/",
        headers={"Authorization": f"Bearer {token}"},
        json={"title": "Original", "code": "test", "language": "python"}
    )
    snippet_id = create_response.json()["id"]
    
    response = client.put(
        f"/api/snippets/{snippet_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"title": "Updated"}
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Updated"


def test_delete_snippet():
    client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "username": "testuser", "password": "testpass123"}
    )
    login_response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "testpass123"}
    )
    token = login_response.json()["access_token"]
    
    create_response = client.post(
        "/api/snippets/",
        headers={"Authorization": f"Bearer {token}"},
        json={"title": "Test", "code": "test", "language": "python"}
    )
    snippet_id = create_response.json()["id"]
    
    response = client.delete(
        f"/api/snippets/{snippet_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 204


def test_unauthorized_access():
    response = client.get("/api/snippets/")
    assert response.status_code == 401


def test_refresh_token():
    client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "username": "testuser", "password": "testpass123"}
    )
    login_response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "testpass123"}
    )
    refresh_token = login_response.json()["refresh_token"]
    
    response = client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
