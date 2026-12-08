import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from app import app, activities  # noqa: E402

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    # Arrange: snapshot participants so tests do not leak state
    snapshot = {name: list(details["participants"]) for name, details in activities.items()}
    yield
    for name, participants in snapshot.items():
        activities[name]["participants"] = participants


def test_get_activities():
    # Arrange
    expected_minimum = 9
    # Act
    response = client.get("/activities")
    # Assert
    assert response.status_code == 200
    assert len(response.json()) >= expected_minimum
    assert "Chess Club" in response.json()


def test_signup_for_activity():
    # Arrange
    email = "newstudent@mergington.edu"
    # Act
    response = client.post("/activities/Chess Club/signup", params={"email": email})
    # Assert
    assert response.status_code == 200
    assert email in activities["Chess Club"]["participants"]


def test_signup_duplicate_is_rejected():
    # Arrange
    email = activities["Chess Club"]["participants"][0]
    # Act
    response = client.post("/activities/Chess Club/signup", params={"email": email})
    # Assert
    assert response.status_code == 400


def test_signup_unknown_activity():
    # Arrange
    email = "newstudent@mergington.edu"
    # Act
    response = client.post("/activities/Unknown Club/signup", params={"email": email})
    # Assert
    assert response.status_code == 404


def test_unregister_from_activity():
    # Arrange
    email = "toremove@mergington.edu"
    activities["Chess Club"]["participants"].append(email)
    # Act
    response = client.delete("/activities/Chess Club/unregister", params={"email": email})
    # Assert
    assert response.status_code == 200
    assert email not in activities["Chess Club"]["participants"]


def test_unregister_not_signed_up():
    # Arrange
    email = "nobody@mergington.edu"
    # Act
    response = client.delete("/activities/Chess Club/unregister", params={"email": email})
    # Assert
    assert response.status_code == 404
