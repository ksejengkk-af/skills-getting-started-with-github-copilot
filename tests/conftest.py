"""
Shared pytest fixtures and configuration for FastAPI tests.

This module provides:
- TestClient fixture for making HTTP requests to the FastAPI app
- Sample activity and participant data fixtures
- Utility fixtures for common test scenarios
"""

import pytest
import copy
from fastapi.testclient import TestClient
from src import app as app_module
from src.app import app


# Original activities data - used to reset between tests
ORIGINAL_ACTIVITIES = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    },
    "Soccer Team": {
        "description": "Team training, drills, and friendly school matches",
        "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
        "max_participants": 24,
        "participants": ["liam@mergington.edu", "noah@mergington.edu"]
    },
    "Basketball Club": {
        "description": "Basketball fundamentals, scrimmages, and tournaments",
        "schedule": "Tuesdays and Fridays, 3:45 PM - 5:15 PM",
        "max_participants": 18,
        "participants": ["ava@mergington.edu", "isabella@mergington.edu"]
    },
    "Art Workshop": {
        "description": "Explore painting, sketching, and mixed media projects",
        "schedule": "Wednesdays, 3:30 PM - 5:00 PM",
        "max_participants": 16,
        "participants": ["mia@mergington.edu", "charlotte@mergington.edu"]
    },
    "School Band": {
        "description": "Practice ensemble music and perform at school events",
        "schedule": "Thursdays, 4:00 PM - 5:30 PM",
        "max_participants": 22,
        "participants": ["amelia@mergington.edu", "harper@mergington.edu"]
    },
    "Debate Society": {
        "description": "Build argumentation skills through structured debates",
        "schedule": "Mondays, 3:30 PM - 5:00 PM",
        "max_participants": 14,
        "participants": ["elijah@mergington.edu", "james@mergington.edu"]
    },
    "Robotics Club": {
        "description": "Design, build, and program robots for competitions",
        "schedule": "Fridays, 3:30 PM - 5:30 PM",
        "max_participants": 15,
        "participants": ["benjamin@mergington.edu", "lucas@mergington.edu"]
    }
}


@pytest.fixture(autouse=True)
def reset_activities():
    """
    Fixture: Reset app activities to original state before each test.
    
    Arrange: Restore the in-memory activities database to known state
    This ensures each test starts fresh with no cross-test pollution.
    Runs automatically (autouse=True) before each test function.
    """
    # Reset the module-level activities variable to its original state
    # Use deepcopy to ensure participant lists are not shared across tests
    app_module.activities.clear()
    app_module.activities.update(copy.deepcopy(ORIGINAL_ACTIVITIES))
    yield
    # Cleanup after test (optional, but good practice)
    app_module.activities.clear()


@pytest.fixture
def client():
    """
    Fixture: TestClient for the FastAPI application.
    
    Provides a client for making HTTP requests to the app in test mode.
    Works with reset_activities fixture to ensure clean state for each test.
    """
    return TestClient(app)


@pytest.fixture
def sample_activity():
    """
    Fixture: Sample activity name for testing.
    
    Returns a valid activity name that exists in the app's activities database.
    Useful for tests that need a guaranteed valid activity to work with.
    """
    return "Chess Club"


@pytest.fixture
def sample_email():
    """
    Fixture: Sample student email for testing.
    
    Returns a unique email address not already in any activity's participant list.
    Useful for testing signup functionality without conflicts.
    """
    return "new_student@mergington.edu"


@pytest.fixture
def full_activity(client):
    """
    Fixture: Activity at maximum capacity.
    
    Returns the name of an activity that has been filled to its max_participants limit.
    First gets the activities to find one with available space, then signs up
    additional participants to fill it completely.
    
    Arrange: Get all activities and select one with capacity
    Act: Sign up new participants until full
    Assert: Activity is at max capacity
    """
    # Arrange: Select an activity with manageable capacity
    test_activity_name = "Chess Club"  # max_participants: 12, starts with 2
    
    # Act: Get current participant count and fill to capacity
    activities_data = client.get("/activities").json()
    activity = activities_data[test_activity_name]
    max_capacity = activity["max_participants"]
    current_count = len(activity["participants"])
    
    # Sign up new participants until at max capacity
    for i in range(current_count, max_capacity):
        email = f"filler_{i}@mergington.edu"
        client.post(f"/activities/{test_activity_name}/signup?email={email}")
    
    return test_activity_name
