"""
Tests for the DELETE /activities/{activity_name}/participants endpoint.

This module tests the student unregister functionality, ensuring:
- Students can be removed from activities
- Proper error handling for invalid requests
- Participant count decreases correctly
"""


def test_successful_unregister(client, sample_activity):
    """
    Test: Student can be successfully removed from an activity
    
    Arrange: Select an activity with existing participants
    Act: Make a DELETE request to remove a participant
    Assert: Response is 200 and participant is removed from activity
    """
    # Arrange
    activity_name = sample_activity
    email = "michael@mergington.edu"  # Existing participant in Chess Club
    
    # Act
    response = client.delete(f"/activities/{activity_name}/participants?email={email}")
    
    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Removed {email} from {activity_name}"
    
    # Verify participant was removed
    activities_response = client.get("/activities")
    activities = activities_response.json()
    assert email not in activities[activity_name]["participants"]


def test_unregister_nonexistent_participant_returns_404(client, sample_activity):
    """
    Test: Removing a nonexistent participant returns 404
    
    Arrange: Use an email that is NOT in the activity's participant list
    Act: Try to delete that participant from the activity
    Assert: Response is 404 with "Participant not found" message
    """
    # Arrange
    activity_name = sample_activity
    email = "not_in_activity@mergington.edu"
    
    # Act
    response = client.delete(f"/activities/{activity_name}/participants?email={email}")
    
    # Assert
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_unregister_from_nonexistent_activity_returns_404(client, sample_email):
    """
    Test: Removing from nonexistent activity returns 404
    
    Arrange: Use an activity name that doesn't exist
    Act: Try to delete a participant from that nonexistent activity
    Assert: Response is 404 with "Activity not found" message
    """
    # Arrange
    activity_name = "Nonexistent Activity Club"
    email = sample_email
    
    # Act
    response = client.delete(f"/activities/{activity_name}/participants?email={email}")
    
    # Assert
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_unregister_missing_email_parameter_returns_422(client, sample_activity):
    """
    Test: Missing email parameter returns 422 validation error
    
    Arrange: Prepare activity name but omit email query parameter
    Act: Make DELETE request without email parameter
    Assert: Response is 422 (validation error) from FastAPI
    """
    # Arrange
    activity_name = sample_activity
    
    # Act
    response = client.delete(f"/activities/{activity_name}/participants")
    
    # Assert
    assert response.status_code == 422  # FastAPI validation error


def test_unregister_decreases_participant_count(client, sample_activity):
    """
    Test: Unregister correctly decreases activity participant count
    
    Arrange: Select an activity with existing participants
    Act: Remove a participant and get the updated count
    Assert: Participant count decreases by exactly 1
    """
    # Arrange
    activity_name = sample_activity
    email = "michael@mergington.edu"  # Existing participant in Chess Club
    
    # Get initial count
    initial_response = client.get("/activities")
    initial_count = len(initial_response.json()[activity_name]["participants"])
    
    # Act
    client.delete(f"/activities/{activity_name}/participants?email={email}")
    
    # Assert
    final_response = client.get("/activities")
    final_count = len(final_response.json()[activity_name]["participants"])
    assert final_count == initial_count - 1


def test_signup_then_unregister_flow(client, sample_activity, sample_email):
    """
    Test: Complete signup and unregister flow works correctly
    
    Arrange: Prepare activity and new student email
    Act: 1) Sign up the student, 2) Unregister the student
    Assert: Signup succeeds, unregister succeeds, student not in participants
    """
    # Arrange
    activity_name = sample_activity
    email = sample_email
    
    # Act - Sign up
    signup_response = client.post(f"/activities/{activity_name}/signup?email={email}")
    
    # Assert signup
    assert signup_response.status_code == 200
    activities = client.get("/activities").json()
    assert email in activities[activity_name]["participants"]
    
    # Act - Unregister
    unregister_response = client.delete(f"/activities/{activity_name}/participants?email={email}")
    
    # Assert unregister
    assert unregister_response.status_code == 200
    activities = client.get("/activities").json()
    assert email not in activities[activity_name]["participants"]


def test_reregister_after_unregister(client, sample_activity, sample_email):
    """
    Test: Student can re-register after being unregistered
    
    Arrange: Prepare activity and new student email
    Act: 1) Sign up, 2) Unregister, 3) Sign up again
    Assert: All three operations succeed
    """
    # Arrange
    activity_name = sample_activity
    email = sample_email
    
    # Act & Assert - First signup
    signup1 = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert signup1.status_code == 200
    
    # Act & Assert - Unregister
    unregister = client.delete(f"/activities/{activity_name}/participants?email={email}")
    assert unregister.status_code == 200
    
    # Act & Assert - Second signup (should succeed since participant was removed)
    signup2 = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert signup2.status_code == 200
    
    # Final check: participant is in activity
    activities = client.get("/activities").json()
    assert email in activities[activity_name]["participants"]


def test_unregister_one_participant_does_not_affect_others(client, sample_activity):
    """
    Test: Removing one participant doesn't affect other participants
    
    Arrange: Select an activity with multiple participants
    Act: Remove one participant
    Assert: That participant is gone, but other participants remain
    """
    # Arrange
    activity_name = sample_activity
    email_to_remove = "michael@mergington.edu"
    email_to_keep = "daniel@mergington.edu"
    # Chess Club has both of these participants initially
    
    # Act
    response = client.delete(f"/activities/{activity_name}/participants?email={email_to_remove}")
    
    # Assert
    assert response.status_code == 200
    activities = client.get("/activities").json()
    assert email_to_remove not in activities[activity_name]["participants"]
    assert email_to_keep in activities[activity_name]["participants"]
