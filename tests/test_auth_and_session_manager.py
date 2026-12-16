import pytest
from src.auth import AuthService
from src.session_manager import SessionManager


class TestAuthService:
    @pytest.fixture
    def auth_service(self):
        return AuthService()

    def test_should_fix_the_original_bug(self, auth_service):
        """Valid Bearer header should be parsed correctly."""
        header = "Bearer abcdef12345"
        result = auth_service.parse_auth_header(header)
        assert result == {"token": "abcdef12345", "valid": True}

    @pytest.mark.parametrize(
        "header,expected_message",
        [
            (None, "Authorization header missing"),
            ("", "Authorization header missing"),
            ("Bearer", "Invalid Authorization header format"),
            ("Bearerabc", "Invalid Authorization header format"),
            ("Basic abcdef", "Only Bearer tokens are supported"),
        ],
    )
    def test_should_handle_edge_case_X(self, auth_service, header, expected_message):
        """Missing, malformed or wrong‑type headers raise ValueError with proper message."""
        with pytest.raises(ValueError) as exc:
            auth_service.parse_auth_header(header)
        assert str(exc.value) == expected_message

    def test_should_not_regress_on_Y(self):
        """Ensures that AuthService still raises for non‑Bearer token types.
        This also indirectly checks that the method signature hasn't changed.
        """
        auth_service = AuthService()
        with pytest.raises(ValueError) as exc:
            auth_service.parse_auth_header("Digest some-token")
        assert "Only Bearer tokens are supported" in str(exc.value)


class TestSessionManager:
    @pytest.fixture
    def manager(self):
        return SessionManager()

    def test_should_handle_error_case_Z(self, manager):
        """Creating a session without a user_id should generate an anonymous session id.
        Also verifies that the session is stored correctly.
        """
        data = {"key": "value"}
        session_id = manager.create_session(data)
        assert session_id.startswith("sess_anon_")
        assert manager.sessions[session_id] == data

    def test_should_handle_user_id_and_eviction(self, manager):
        """Create sessions with explicit user_id and ensure eviction after exceeding limit.
        The first created session should be removed when the limit (1000) is passed.
        """
        # Create a few sessions with user_id to check id format
        sid1 = manager.create_session({"a": 1}, user_id="user1")
        assert sid1.startswith("sess_user1_")
        sid2 = manager.create_session({"b": 2}, user_id="user2")
        assert sid2.startswith("sess_user2_")

        # Fill up to the max limit
        max_sessions = 1000
        for i in range(max_sessions - 2):
            manager.create_session({"i": i})
        assert len(manager.sessions) == max_sessions
        # Add one more to trigger eviction
        manager.create_session({"extra": True})
        assert len(manager.sessions) == max_sessions
        # The oldest session (sid1) should have been evicted
        assert sid1 not in manager.sessions
        # The second session should still be present
        assert sid2 in manager.sessions
