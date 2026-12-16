import pytest
from src.session_manager import SessionManager


def test_fix_original_bug_eviction():
    """Create more sessions than MAX_SESSIONS and verify eviction works and no OOM risk."""
    manager = SessionManager()
    max_sessions = manager.MAX_SESSIONS
    total = max_sessions + 500
    created_ids = []
    for i in range(total):
        sid = manager.create_session(f'user{i % 10}', {'index': i})
        created_ids.append(sid)
    # The manager should never hold more than MAX_SESSIONS entries
    assert len(manager.sessions) == max_sessions
    # The earliest created session should have been evicted
    first_created = created_ids[0]
    assert first_created not in manager.sessions
    # The most recent session should be present
    assert created_ids[-1] in manager.sessions


def test_session_id_uniqueness_and_monotonic_counter():
    """Session IDs must be unique and follow the monotonic counter even for same user_id."""
    manager = SessionManager()
    sid1 = manager.create_session('alice', {'data': 1})
    sid2 = manager.create_session('alice', {'data': 2})
    sid3 = manager.create_session('bob', {'data': 3})
    # IDs should be distinct
    assert sid1 != sid2 != sid3
    # Counter part should increase
    counter1 = int(sid1.split('_')[-1])
    counter2 = int(sid2.split('_')[-1])
    counter3 = int(sid3.split('_')[-1])
    assert counter2 == counter1 + 1
    assert counter3 == counter2 + 1


def test_original_signature_behaviour():
    """The original (user_id, session_data) signature must still work and retrieve data correctly."""
    manager = SessionManager()
    user_id = 'charlie'
    data = {'role': 'admin'}
    sid = manager.create_session(user_id, data)
    retrieved = manager.get_session(sid)
    assert retrieved == data
    # Ensure the session id contains the provided user_id
    assert sid.startswith(f'sess_{user_id}_')


def test_helper_signature_anonymous_user():
    """Calling create_session with only session_data should default to an anonymous user id."""
    manager = SessionManager()
    data = {'temp': True}
    sid = manager.create_session(data)  # using the helper signature
    retrieved = manager.get_session(sid)
    assert retrieved == data
    # The session id should contain the placeholder "anonymous"
    assert sid.startswith('sess_anonymous_')

