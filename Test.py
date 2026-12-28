from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app

TEST_DB_URL = "sqlite:///./test_jobs.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def get_auth_headers():
    client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "password123"},
    )
    res = client.post(
        "/auth/login",
        data={"username": "test@example.com", "password": "password123"},
    )
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_check():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_crud_and_filtering():
    headers = get_auth_headers()

    create_res = client.post(
        "/applications",
        json={
            "company": "Acme Corp",
            "role": "Python Developer",
            "status": "Applied",
            "applied_date": "2026-01-10",
            "follow_up_date": "2026-01-17",
            "notes": "Referred by friend",
        },
        headers=headers,
    )
    assert create_res.status_code == 201
    job_id = create_res.json()["id"]

    patch_res = client.patch(
        f"/applications/{job_id}",
        json={"status": "Interview"},
        headers=headers,
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "Interview"

    list_res = client.get(
        "/applications?status=Interview&follow_up_before=2026-01-20",
        headers=headers,
    )
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    del_res = client.delete(f"/applications/{job_id}", headers=headers)
    assert del_res.status_code == 204
    assert client.get(f"/applications/{job_id}", headers=headers).status_code == 404
