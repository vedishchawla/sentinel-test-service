import pytest
from src.webhook import WebhookDispatcher
from src.session_manager import SessionManager

@pytest.fixture
def dispatcher():
    return WebhookDispatcher()

@pytest.fixture
def session_manager():
    return SessionManager()

def test_should_fix_the_original_bug(dispatcher):
    """When a payload contains ``fail_simulation`` without a ``retry`` flag,
    ``send_notification`` should return ``False`` instead of raising ``TimeoutError``.
    """
    payload = {"event": "order_created", "fail_simulation": True}
    # The method should handle the simulated timeout gracefully.
    result = dispatcher.send_notification(payload)
    assert result is False

def test_should_handle_edge_case_x(dispatcher):
    """If the payload includes a ``retry`` flag, even when ``fail_simulation`` is present,
    the dispatcher should treat it as a normal (successful) notification and return ``True``.
    """
    payload = {"event": "order_created", "fail_simulation": True, "retry": True}
    result = dispatcher.send_notification(payload)
    assert result is True

def test_should_not_regress_on_y(session_manager):
    """The updated ``create_session`` signature must accept ``session_data`` first and an
    optional ``user_id``. It should also generate deterministic session IDs and respect the
    maximum‑session eviction policy.
    """
    # Create a few sessions to trigger eviction logic.
    for i in range(1005):
        sid = session_manager.create_session({"data": i}, user_id=f"user{i}")
        # Verify the format of the session id.
        assert sid.startswith("sess_")
        parts = sid.split("_")
        assert parts[1] == f"user{i}" or parts[1] == "auto"
        assert parts[2].isdigit()
    # After inserting 1005 sessions, the oldest 5 should have been evicted (MAX_SESSIONS=1000).
    assert len(session_manager.sessions) == 1000
    # Ensure the first inserted session id is no longer present.
    first_sid = "sess_user0_1"
    assert first_sid not in session_manager.sessions

def test_should_handle_error_case_z(dispatcher):
    """Passing a non‑dict payload should raise a ``TypeError`` (or be handled gracefully).
    The test ensures the method does not silently succeed with invalid input.
    """
    with pytest.raises(TypeError):
        dispatcher.send_notification("not a dict")
