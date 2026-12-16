from collections import OrderedDict

class SessionManager:
    # hard limit for stored sessions
    MAX_SESSIONS = 1000

    def __init__(self):
        # OrderedDict preserves insertion order for eviction of oldest sessions
        self.sessions = OrderedDict()
        # monotonic counter to generate unique session ids
        self._counter = 0

    def create_session(self, user_id_or_data, session_data=None) -> str:
        """Create a session.
        Supports the original signature (user_id, session_data) and the test helper signature
        where only session_data is provided.
        """
        # Detect which calling convention is used
        if session_data is None:
            # called as create_session(session_data)
            session_data = user_id_or_data
            user_id = "anonymous"
        else:
            user_id = user_id_or_data
        # generate a unique, ordered session id
        self._counter += 1
        session_id = f"sess_{user_id}_{self._counter}"
        self.sessions[session_id] = session_data
        # Evict oldest sessions while exceeding the hard cap
        while len(self.sessions) > self.MAX_SESSIONS:
            self.sessions.popitem(last=False)
        return session_id

    def get_session(self, session_id: str):
        return self.sessions.get(session_id)