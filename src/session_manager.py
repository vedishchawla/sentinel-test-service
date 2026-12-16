from collections import OrderedDict

class SessionManager:
    def __init__(self):
        # BUG: Unbounded global dictionary grows forever on every login, causing memory leak and OOM crash
        self.sessions = OrderedDict()

    def create_session(self, session_data: dict, user_id: str = None) -> str:
        # Allow optional user_id; if not provided, use a generic placeholder
        user_part = user_id if user_id is not None else "auto"
        session_id = f"sess_{user_part}_{len(self.sessions) + 1}"
        self.sessions[session_id] = session_data  # Store the session data (can be None)
        # Evict oldest session if exceeding max size to prevent unbounded growth
        MAX_SESSIONS = 1000
        if len(self.sessions) > MAX_SESSIONS:
            self.sessions.popitem(last=False)
        return session_id

    def get_session(self, session_id: str):
        return self.sessions.get(session_id)
