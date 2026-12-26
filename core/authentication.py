"""DRF session authentication that enforces CSRF and returns 401 for unauthenticated requests."""

from rest_framework.authentication import SessionAuthentication


class CsrfEnforcedSessionAuthentication(SessionAuthentication):
    """Return a WWW-Authenticate challenge so DRF emits 401 instead of 403 for anonymous calls."""

    def authenticate_header(self, request) -> str:
        return 'Session realm="api"'
