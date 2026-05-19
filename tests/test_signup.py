"""
Tests for the POST /activities/{activity_name}/signup endpoint.

This module tests the student signup functionality, ensuring:
- Students can successfully sign up for activities
- Duplicate signups are prevented
- Capacity limits are enforced
- Proper validation and error handling
"""


def test_successful_signup(client, sample_activity, sample_email):
    """
    Test: Student can successfully sign up for an activity
    
    Arrange: Prepare activity name and new student email
    Act: Make a POST request to signup endpoint with email parameter
    Assert: Response is 200 and student email is in activity participants
    """
    # Arrange
    activity_name = sample_activity
    email = sample_email
    
    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")
    
    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for {activity_name}"
    
    # Verify participant was added
    activities_response = client.get("/activities")
    activities = activities_response.json()
    assert email in activities[activity_name]["participants"]


def test_duplicate_signup_rejected(client, sample_activity):
    """
    Test: Duplicate signup attempts are rejected
    
    Arrange: Select an activity with an existing participant
    Act: Try to sign up the same email twice
    Assert: Second signup returns 400 error with "already signed up" message
    """
    # Arrange
    activity_name = sample_activity
    email = "michael@mergington.edu"  # Already in Chess Club
    
    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")
    
    # Assert
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"].lower()


def test_signup_enforces_capacity_limit(client, full_activity, sample_email):
    """
    Test: Activity capacity limits are enforced
    
    Arrange: Use full_activity fixture (activity filled to capacity)
    Act: Try to sign up another student to the full activity
    Assert: Response is 400 with "Activity is full" message
    """
    # Arrange
    activity_name = full_activity
    email = sample_email
    
    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")
    
    # Assert
    assert response.status_code == 400
    assert "full" in response.json()["detail"].lower()


def test_signup_nonexistent_activity_returns_404(client, sample_email):
    """
    Test: Signing up for nonexistent activity returns 404
    
    Arrange: Use an activity name that doesn't exist
    Act: Try to signup to the nonexistent activity
    Assert: Response is 404 with "not found" message
    """
    # Arrange
    activity_name = "Nonexistent Activity Club"
    email = sample_email
    
    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")
    
    # Assert
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_signup_missing_email_parameter_returns_422(client, sample_activity):
    """
    Test: Missing email parameter returns 422 validation error
    
    Arrange: Prepare activity name but omit email query parameter
    Act: Make POST request without email parameter
    Assert: Response is 422 (validation error) from FastAPI
    """
    # Arrange
    activity_name = sample_activity
    
    # Act
    response = client.post(f"/activities/{activity_name}/signup")
    
    # Assert
    assert response.status_code == 422  # FastAPI validation error


def test_signup_with_multiple_activities(client, sample_email):
    """
    Test: Student can sign up for multiple different activities
    
    Arrange: Prepare a student email and two different activities
    Act: Sign up the same student to two different activities
    Assert: Both signups succeed and student appears in both activity participant lists
    """
    # Arrange
    email = sample_email
    activity1 = "Chess Club"
    activity2 = "Programming Class"
    
    # Act
    response1 = client.post(f"/activities/{activity1}/signup?email={email}")
    response2 = client.post(f"/activities/{activity2}/signup?email={email}")
    
    # Assert
    assert response1.status_code == 200
    assert response2.status_code == 200
    
    # Verify student is in both activities
    activities_response = client.get("/activities")
    activities = activities_response.json()
    assert email in activities[activity1]["participants"]
    assert email in activities[activity2]["participants"]


def test_signup_increases_participant_count(client, sample_activity, sample_email):
    """
    Test: Signup correctly increases activity participant count
    
    Arrange: Get initial participant count for an activity
    Act: Sign up a new student
    Assert: Participant count increases by exactly 1
    """
    # Arrange
    activity_name = sample_activity
    email = sample_email
    
    # Get initial count
    initial_response = client.get("/activities")
    initial_count = len(initial_response.json()[activity_name]["participants"])
    
    # Act
    client.post(f"/activities/{activity_name}/signup?email={email}")
    
    # Assert
    final_response = client.get("/activities")
    final_count = len(final_response.json()[activity_name]["participants"])
    assert final_count == initial_count + 1
