"""Consistent JSON exception formatting for API endpoints."""

from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Ensure API error responses consistently include a top-level 'detail' string."""
    response = exception_handler(exc, context)
    if response is None:
        return None

    data = response.data
    if isinstance(data, dict) and "detail" in data:
        return response

    if isinstance(data, dict):
        first_message = None
        for value in data.values():
            if isinstance(value, list) and value:
                first_message = str(value[0])
                break
            if isinstance(value, str):
                first_message = value
                break
        response.data = {
            "detail": first_message or "Validation failed.",
            "errors": data,
        }
    elif isinstance(data, list):
        response.data = {
            "detail": str(data[0]) if data else "Request failed.",
            "errors": {"non_field_errors": data},
        }
    else:
        response.data = {"detail": str(data)}

    return response
