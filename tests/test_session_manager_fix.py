import pytest
from src.session_manager import SessionManager

@pytest.fixture
def manager():
    return SessionManager()

def test_create_session_single_argument(manager):
    """Verify that the original bug (missing user_id) is fixed.
    The method should accept a single session_data argument and use a default
    user identifier ("anon")."""
    session_data = {"key": "value"}
    session_id = manager.create_session(session_data)
    assert isinstance(session_id, str)
    assert session_id.startswith("sess_anon_")
    # The session should be stored correctly
    assert manager.sessions[session_id] == session_data

def test_create_session_two_arguments(manager):
    """Verify the alternate signature works and the user_id is reflected in the ID."""
    user_id = "user123"
    session_data = {"foo": "bar"}
    session_id = manager.create_session(user_id, session_data)
    assert isinstance(session_id, str)
    assert session_id.startswith(f"sess_{user_id}_")
    assert manager.sessions[session_id] == session_data

def test_create_session_invalid_argument_count(manager):
    """Ensure a TypeError is raised when the method receives an unsupported number of arguments."""
    with pytest.raises(TypeError):
        manager.create_session()
    with pytest.raises(TypeError):
        manager.create_session("a", {"b": 1}, "extra")

def test_max_sessions_eviction(manager):
    """Create more than the internal MAX_SESSIONS limit and verify the oldest session is evicted.
    The limit is 1000 inside the method; we create 1002 sessions and check that the first one
    is no longer present while the total count stays at 1000.
    """
    max_sessions = 1000
    # Create max_sessions + 2 sessions
    created_ids = []
    for i in range(max_sessions + 2):
        sid = manager.create_session({"index": i})
        created_ids.append(sid)
    # The manager should only keep max_sessions entries
    assert len(manager.sessions) == max_sessions
    # The first two created IDs should have been evicted (oldest first)
    assert created_ids[0] not in manager.sessions
    assert created_ids[1] not in manager.sessions
    # The last created ID must be present
    assert created_ids[-1] in manager.sessions
