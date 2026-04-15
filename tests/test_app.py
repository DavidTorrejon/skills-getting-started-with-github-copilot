import pytest
from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app)

# GET /activities
def test_get_activities():
    # Arrange
    # (No setup needed, base state)
    # Act
    response = client.get("/activities")
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert "participants" in data["Chess Club"]

# GET /
def test_root_redirect():
    # Arrange
    # (No setup needed)
    # Act
    response = client.get("/")
    # Assert
    assert response.status_code in (200, 307, 302)
    # Puede ser redirección o entrega directa de index.html

# POST /activities/{activity_name}/signup (success)
def test_signup_success():
    # Arrange
    activity = "Chess Club"
    email = "testuser1@mergington.edu"
    # Act
    response = client.post(f"/activities/{activity}/signup?email={email}")
    # Assert
    assert response.status_code == 200
    assert f"Signed up {email}" in response.json()["message"]
    # Cleanup
    client.delete(f"/activities/{activity}/signup?email={email}")

# POST /activities/{activity_name}/signup (duplicate)
def test_signup_duplicate():
    # Arrange
    activity = "Chess Club"
    email = "testuser2@mergington.edu"
    client.post(f"/activities/{activity}/signup?email={email}")
    # Act
    response = client.post(f"/activities/{activity}/signup?email={email}")
    # Assert
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"]
    # Cleanup
    client.delete(f"/activities/{activity}/signup?email={email}")

# POST /activities/{activity_name}/signup (activity not found)
def test_signup_activity_not_found():
    # Arrange
    activity = "Nonexistent Club"
    email = "testuser3@mergington.edu"
    # Act
    response = client.post(f"/activities/{activity}/signup?email={email}")
    # Assert
    assert response.status_code == 404
    assert "Activity not found" in response.json()["detail"]

# DELETE /activities/{activity_name}/signup (success)
def test_unregister_success():
    # Arrange
    activity = "Chess Club"
    email = "testuser4@mergington.edu"
    client.post(f"/activities/{activity}/signup?email={email}")
    # Act
    response = client.delete(f"/activities/{activity}/signup?email={email}")
    # Assert
    assert response.status_code == 200
    assert f"Unregistered {email}" in response.json()["message"]

# DELETE /activities/{activity_name}/signup (not signed up)
def test_unregister_not_signed_up():
    # Arrange
    activity = "Chess Club"
    email = "testuser5@mergington.edu"
    # Act
    response = client.delete(f"/activities/{activity}/signup?email={email}")
    # Assert
    assert response.status_code == 400
    assert "not signed up" in response.json()["detail"]

# DELETE /activities/{activity_name}/signup (activity not found)
def test_unregister_activity_not_found():
    # Arrange
    activity = "Nonexistent Club"
    email = "testuser6@mergington.edu"
    # Act
    response = client.delete(f"/activities/{activity}/signup?email={email}")
    # Assert
    assert response.status_code == 404
    assert "Activity not found" in response.json()["detail"]

# Edge case: empty email
def test_signup_empty_email():
    # Arrange
    activity = "Chess Club"
    email = ""
    # Act
    response = client.post(f"/activities/{activity}/signup?email={email}")
    # Assert
    assert response.status_code == 200 or response.status_code == 400
    # Cleanup
    if response.status_code == 200:
        client.delete(f"/activities/{activity}/signup?email={email}")
