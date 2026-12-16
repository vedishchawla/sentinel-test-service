from collections import OrderedDict

class SessionManager:
    def __init__(self):
        # BUG: Unbounded global dictionary grows forever on every login, causing memory leak and OOM crash
        self.sessions = OrderedDict()

    def create_session(self, user_id: str | None = None, session_data: dict | None = None) -> str:
        # Support both signatures: (session_data) or (user_id, session_data)
        if session_data is None:
            # Called with a single argument (session_data)
            session_data = user_id  # type: ignore[assignment]
            user_id = "anonymous"
        # Ensure user_id is a string for session_id generation
        user_id = user_id if isinstance(user_id, str) else str(user_id)
        session_id = f"sess_{user_id}_{len(self.sessions) + 1}"
        self.sessions[session_id] = session_data  # Store the session data
        # Evict oldest session if exceeding max size to prevent unbounded growth
        MAX_SESSIONS = 1000
        if len(self.sessions) > MAX_SESSIONS:
            self.sessions.popitem(last=False)
        return session_id

    def get_session(self, session_id: str):
        return self.sessions.get(session_id)
