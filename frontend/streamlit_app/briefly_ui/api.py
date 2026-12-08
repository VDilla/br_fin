"""HTTP-shaped API client for both embedded and test transports."""
class ApiError(Exception):
    def __init__(self, status_code, message):
        self.status_code = status_code
        self.message = message
        super().__init__(message)

class ApiClient:
    def __init__(self, transport, token=None):
        self.transport = transport
        self.token = token

    def request(self, method, path, **kwargs):
        headers = dict(kwargs.pop("headers", {}) or {})
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        response = self.transport.request(method, path, headers=headers, timeout=30, **kwargs)
        try:
            payload = response.json()
        except Exception:
            payload = {}
        if response.status_code >= 400:
            detail = payload.get("detail", "The request could not be completed.")
            raise ApiError(response.status_code, str(detail))
        return payload

def url_problem(url):
    if url == "embedded":
        from .embedded import database_problem
        return database_problem()
    if url and not url.startswith("https://"):
        return "The backend address must use HTTPS."
    return None
