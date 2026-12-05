import os
import json
from nylas import Client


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


def json_response(data, status_code=200):
    """Helper to return a JSON response from a Netlify Function."""
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type, Authorization",
            "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        },
        "body": json.dumps(data),
    }


def error_response(message, status_code=500):
    """Helper to return an error JSON response."""
    return json_response({"error": message}, status_code)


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
