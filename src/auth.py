class AuthService:
    def parse_auth_header(self, auth_header: str) -> dict:
        # Validate the Authorization header format
        if not auth_header or not isinstance(auth_header, str):
            raise ValueError("Authorization header missing")
        parts = auth_header.split()
        if len(parts) != 2:
            raise ValueError("Invalid Authorization header format")
        token_type, token = parts
        if token_type.lower() != "bearer":
            raise ValueError("Only Bearer tokens are supported")
        return {"token": token, "valid": True}
