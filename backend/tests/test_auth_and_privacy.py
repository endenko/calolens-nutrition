"""Auth isolation, Guest->Registered idempotent migration, export, and account deletion tests."""

from fastapi.testclient import TestClient

from app.main import create_app
from app.repositories.sqlite_store import reset_store_for_tests

USER_A = {"X-Test-User-Id": "11111111-1111-1111-1111-111111111111"}
USER_B = {"X-Test-User-Id": "22222222-2222-2222-2222-222222222222"}


def _setup() -> TestClient:
    reset_store_for_tests(":memory:")
    return TestClient(create_app())


def test_user_isolation_and_profile_lifecycle() -> None:
    client = _setup()
    # Update User A profile with consent
    r = client.patch(
        "/api/v1/auth/me",
        headers=USER_A,
        json={
            "display_name": "Nguyên",
            "timezone": "Asia/Ho_Chi_Minh",
            "neutral_diary_mode": True,
            "consents": [{"consent_type": "personal_memory", "granted": True}],
        },
    )
    assert r.status_code == 200
    assert r.json()["display_name"] == "Nguyên"
    assert r.json()["neutral_diary_mode"] is True

    # User A creates a meal
    meal_resp = client.post(
        "/api/v1/meals",
        headers=USER_A,
        json={
            "meal_type": "lunch",
            "title": "Cơm gà",
            "items": [
                {
                    "item_name": "Cơm trắng",
                    "edible_weight_g": "180",
                    "snapshot_nutrients": {"calories_kcal": "234", "protein_g": "4.86"},
                }
            ],
        },
    )
    assert meal_resp.status_code == 201
    meal_id = meal_resp.json()["id"]

    # User B MUST NOT see or delete User A's meal
    assert client.get(f"/api/v1/meals/{meal_id}", headers=USER_B).status_code == 404
    assert client.delete(f"/api/v1/meals/{meal_id}", headers=USER_B).status_code == 404
    assert client.get("/api/v1/meals", headers=USER_B).json()["items"] == []

    # Export contains User A's meal
    export = client.get("/api/v1/account/export", headers=USER_A)
    assert export.status_code == 200
    assert len(export.json()["meals"]) == 1

    # Delete account cascades
    assert client.delete("/api/v1/account", headers=USER_A).status_code == 204
    assert client.get("/api/v1/meals", headers=USER_A).json()["items"] == []


def test_guest_migration_prevents_duplicates() -> None:
    client = _setup()
    payload = {
        "meals": [
            {
                "id": "guest-meal-001",
                "meal_type": "breakfast",
                "title": "Bánh mì trứng",
                "items": [],
            }
        ]
    }
    first = client.post("/api/v1/auth/migrate-guest", headers=USER_A, json=payload)
    assert first.status_code == 200
    assert first.json() == {"migrated_count": 1, "skipped_duplicates": 0}

    replay = client.post("/api/v1/auth/migrate-guest", headers=USER_A, json=payload)
    assert replay.status_code == 200
    assert replay.json() == {"migrated_count": 0, "skipped_duplicates": 1}
    assert len(client.get("/api/v1/meals", headers=USER_A).json()["items"]) == 1
