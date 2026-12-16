import pytest
from src.session_manager import SessionManager

@pytest.fixture
def manager():
    return SessionManager()


def test_eviction_maintains_max_sessions(manager):
    # Create more than MAX_SESSIONS sessions
    max_sessions = 1000
    total = max_sessions + 5
    created_ids = []
    for i in range(total):
        sid = manager.create_session(user_id="user", session_data={"index": i})
        created_ids.append(sid)
    # The manager should have exactly max_sessions entries
    assert len(manager.sessions) == max_sessions
    # The first 5 session ids should have been evicted (oldest)
    evicted_ids = created_ids[:5]
    for evicted in evicted_ids:
        assert evicted not in manager.sessions
    # The last created id must be present
    assert created_ids[-1] in manager.sessions


def test_create_session_single_argument_uses_anonymous_user(manager):
    data = {"foo": "bar"}
    sid = manager.create_session(data)
    # Session id should contain the anonymous placeholder
    assert sid.startswith("sess_anonymous_")
    # The session data should be stored correctly
    assert manager.sessions[sid] == data


def test_create_session_non_string_user_id_is_converted(manager):
    data = {"num": 42}
    sid = manager.create_session(user_id=12345, session_data=data)
    # user_id should be stringified in the session id
    assert sid.startswith("sess_12345_")
    # Verify storage
    assert manager.sessions[sid] == data


def test_create_session_missing_arguments_raises_error(manager):
    # Calling without any arguments should raise a TypeError because session_data ends up as None
    with pytest.raises(TypeError):
        manager.create_session()


def test_eviction_order_is_oldest_removed(manager):
    # Populate exactly MAX_SESSIONS sessions
    max_sessions = 1000
    ids = []
    for i in range(max_sessions):
        ids.append(manager.create_session(user_id="u", session_data={"i": i}))
    # Add one more to trigger eviction
    new_id = manager.create_session(user_id="u", session_data={"i": "new"})
    # Oldest (first) id should be gone
    assert ids[0] not in manager.sessions
    # New id must be present
    assert new_id in manager.sessions
    # Total count stays at max_sessions
    assert len(manager.sessions) == max_sessions
