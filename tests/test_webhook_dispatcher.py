import pytest

from src.webhook import WebhookDispatcher
from src.session_manager import SessionManager


@pytest.fixture
def dispatcher():
    return WebhookDispatcher()


@pytest.fixture
def session_manager():
    return SessionManager()


def test_send_notification_handles_timeout_gracefully(dispatcher):
    """should fix the original bug
    When a payload triggers a simulated timeout, the method should return False
    instead of raising a TimeoutError.
    """
    endpoint = "https://example.com/webhook"
    payload = {"fail_simulation": True}
    result = dispatcher.send_notification(endpoint, payload)
    assert result is False


def test_send_notification_invalid_endpoint_raises_value_error(dispatcher):
    """should handle edge case X
    Insecure (non‑HTTPS) URLs must raise a ValueError.
    """
    endpoint = "http://insecure.com/webhook"
    payload = {}
    with pytest.raises(ValueError) as exc:
        dispatcher.send_notification(endpoint, payload)
    assert "Insecure webhook endpoint" in str(exc.value)


def test_send_notification_successful_call(dispatcher):
    """should not regress on Y
    A normal call (no failure simulation) should return True.
    """
    endpoint = "https://example.com/webhook"
    payload = {"data": "test"}
    assert dispatcher.send_notification(endpoint, payload) is True


def test_send_notification_retry_flag_bypasses_timeout(dispatcher):
    """should handle error case Z
    If the payload contains a "retry" key, the timeout simulation is ignored
    and the method returns True.
    """
    endpoint = "https://example.com/webhook"
    payload = {"fail_simulation": True, "retry": True}
    assert dispatcher.send_notification(endpoint, payload) is True


def test_session_manager_create_session_with_and_without_user_id(session_manager):
    """should not regress on Y (session manager)
    Verify that create_session works with an explicit user_id and with the
    default (no user_id) and that the generated session IDs follow the expected
    pattern.
    """
    # Without user_id
    sess_id1 = session_manager.create_session({"key": "value"})
    assert sess_id1.startswith("sess_") and "_" not in sess_id1[5:]
    # With user_id
    sess_id2 = session_manager.create_session({"key": "value2"}, user_id="alice")
    assert sess_id2.startswith("sess_alice_")
    # Ensure both sessions are stored
    assert sess_id1 in session_manager.sessions
    assert sess_id2 in session_manager.sessions
    assert session_manager.sessions[sess_id1]["key"] == "value"
    assert session_manager.sessions[sess_id2]["key"] == "value2"


def test_session_manager_eviction_when_exceeding_max(session_manager):
    """should handle edge case X (session eviction)
    Populate the manager with MAX_SESSIONS + 1 entries and verify the oldest
    session is evicted.
    """
    # Access the constant used in the implementation via a temporary instance
    max_sessions = 1000
    # Fill up to max_sessions
    for i in range(max_sessions):
        session_manager.create_session({"i": i})
    # Capture the first session id (oldest)
    oldest_id = next(iter(session_manager.sessions))
    # Add one more to trigger eviction
    session_manager.create_session({"i": max_sessions})
    assert len(session_manager.sessions) == max_sessions
    assert oldest_id not in session_manager.sessions
