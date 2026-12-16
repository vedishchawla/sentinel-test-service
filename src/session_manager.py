from collections import OrderedDict

class SessionManager:
    def __init__(self):
        # BUG: Unbounded global dictionary grows forever on every login, causing memory leak and OOM crash
        self.sessions = OrderedDict()

    def create_session(self, *args) -> str:
        """Creates a session. Supports both signatures:
        - create_session(session_data)
        - create_session(user_id, session_data)
        """
        if len(args) == 1:
            user_id = "anon"
            session_data = args[0]
        elif len(args) == 2:
            user_id, session_data = args
        else:
            raise TypeError("create_session expects 1 or 2 arguments")
        session_id = f"sess_{user_id}_{len(self.sessions) + 1}"
        self.sessions[session_id] = session_data
        MAX_SESSIONS = 1000
        if len(self.sessions) > MAX_SESSIONS:
            self.sessions.popitem(last=False)
        return session_id

    def get_session(self, session_id: str):
        return self.sessions.get(session_id)
