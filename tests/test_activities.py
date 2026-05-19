"""
Tests for the GET /activities endpoint.

This module tests the activities listing functionality, ensuring:
- All 9 activities are returned
- Each activity has the required fields
- Activities contain participant information
"""


def test_get_activities_returns_all_activities(client):
    """
    Test: GET /activities returns all 9 activities
    
    Arrange: Create a TestClient (from fixture)
    Act: Make a GET request to /activities
    Assert: Response status is 200 and contains all 9 activities
    """
    # Arrange
    expected_activity_count = 9
    expected_activity_names = {
        "Chess Club",
        "Programming Class",
        "Gym Class",
        "Soccer Team",
        "Basketball Club",
        "Art Workshop",
        "School Band",
        "Debate Society",
        "Robotics Club"
    }
    
    # Act
    response = client.get("/activities")
    activities = response.json()
    
    # Assert
    assert response.status_code == 200
    assert len(activities) == expected_activity_count
    assert set(activities.keys()) == expected_activity_names


def test_get_activities_returns_activity_with_required_fields(client):
    """
    Test: Each activity contains all required fields
    
    Arrange: Create a TestClient
    Act: Make a GET request to /activities
    Assert: Each activity has description, schedule, max_participants, and participants
    """
    # Arrange
    required_fields = {"description", "schedule", "max_participants", "participants"}
    
    # Act
    response = client.get("/activities")
    activities = response.json()
    
    # Assert
    assert response.status_code == 200
    for activity_name, activity_data in activities.items():
        assert set(activity_data.keys()) == required_fields, \
            f"Activity '{activity_name}' missing required fields"


def test_get_activities_includes_participants(client):
    """
    Test: Activities include participant list
    
    Arrange: Create a TestClient
    Act: Make a GET request to /activities
    Assert: Each activity has a participants list (can be empty or populated)
    """
    # Arrange - Act
    response = client.get("/activities")
    activities = response.json()
    
    # Assert
    assert response.status_code == 200
    for activity_name, activity_data in activities.items():
        assert "participants" in activity_data
        assert isinstance(activity_data["participants"], list), \
            f"Activity '{activity_name}' participants should be a list"
        # Each participant should be a string (email address)
        for participant in activity_data["participants"]:
            assert isinstance(participant, str), \
                f"Participant '{participant}' should be a string email address"


def test_get_activities_contains_chess_club(client):
    """
    Test: Activities include Chess Club with correct details
    
    Arrange: Create a TestClient
    Act: Make a GET request to /activities
    Assert: Chess Club exists with expected properties
    """
    # Arrange
    expected_description = "Learn strategies and compete in chess tournaments"
    expected_schedule = "Fridays, 3:30 PM - 5:00 PM"
    expected_max = 12
    
    # Act
    response = client.get("/activities")
    activities = response.json()
    chess_club = activities["Chess Club"]
    
    # Assert
    assert response.status_code == 200
    assert chess_club["description"] == expected_description
    assert chess_club["schedule"] == expected_schedule
    assert chess_club["max_participants"] == expected_max
    assert len(chess_club["participants"]) == 2  # Starts with 2 participants


def test_activities_endpoint_accessible_from_root(client):
    """
    Test: Root endpoint redirects to static files, activities endpoint is separate
    
    Arrange: Create a TestClient
    Act: Make a GET request to / and verify activities are accessible at /activities
    Assert: Root redirects, /activities returns 200 with activity data
    """
    # Arrange - Act
    root_response = client.get("/", follow_redirects=False)
    activities_response = client.get("/activities")
    
    # Assert
    assert root_response.status_code == 307  # Redirect status
    assert activities_response.status_code == 200
    activities = activities_response.json()
    assert len(activities) == 9
