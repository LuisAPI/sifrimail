import os
import json
import logging
from nylas import Client

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def get_nylas_client():
    """Create a Nylas Client from environment variables (set in Netlify UI)."""
    return Client(
        api_key=os.getenv("NYLAS_API_KEY"),
        api_uri=os.getenv("NYLAS_API_URI", "https://api.us.nylas.com"),
    )


NYLAS_CONFIG = {
    "client_id": os.getenv("NYLAS_CLIENT_ID"),
    "callback_uri": os.getenv("OAUTH_CALLBACK_URI"),
    "api_key": os.getenv("NYLAS_API_KEY"),
    "api_uri": os.getenv("NYLAS_API_URI", "https://api.us.nylas.com"),
    "grant_id": os.getenv("NYLAS_GRANT_ID"),
}


def json_response(data, status_code=200, cors_origin=None):
    """Helper to return a JSON response from a Netlify Function."""
    allowed_origin = cors_origin or os.getenv("ALLOWED_CORS_ORIGIN", "*")
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": allowed_origin,
            "Access-Control-Allow-Headers": "Content-Type, Authorization",
            "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        },
        "body": json.dumps(data),
    }


def error_response(message, status_code=500, cors_origin=None, exception=None):
    """Helper to return an error JSON response with diagnostic logging."""
    if exception:
        logger.error("Function error: %s | Exception: %s", message, str(exception), exc_info=True)
    else:
        logger.error("Function error: %s", message)
    return json_response({"error": message}, status_code, cors_origin=cors_origin)


def get_query_param(event, name, default=""):
    """Safely read a query string parameter from the event."""
    params = event.get("queryStringParameters") or {}
    return params.get(name, default)


def get_json_body(event):
    """Parse the JSON body from the event."""
    body = event.get("body") or "{}"
    if isinstance(body, str):
        try:
            return json.loads(body)
        except json.JSONDecodeError:
            return {}
    return body or {}


def require_auth(event):
    """Authenticate and authorize the caller before allowing access to mailbox data.

    Checks for a Bearer token in the Authorization header. Returns (True, None) if
    authenticated, or (False, error_response) if not.
    """
    headers = event.get("headers") or {}
    auth_header = headers.get("Authorization") or headers.get("authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return False, error_response(
            "Unauthorized: missing or invalid Authorization header",
            401,
            exception=Exception("missing Authorization header"),
        )
    token = auth_header[7:].strip()
    expected_token = os.getenv("API_ACCESS_TOKEN")
    if expected_token and token != expected_token:
        return False, error_response(
            "Unauthorized: invalid access token",
            403,
            exception=Exception("invalid access token"),
        )
    return True, None
