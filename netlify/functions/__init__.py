# Shared Nylas client helper for Netlify Functions
import os
from nylas import Client


def get_nylas_client():
    """Initialize and return a Nylas client from environment variables."""
    api_key = os.getenv("NYLAS_API_KEY")
    api_uri = os.getenv("NYLAS_API_URI")
    if not api_key or not api_uri:
        raise ValueError("NYLAS_API_KEY and NYLAS_API_URI must be set")
    return Client(api_key=api_key, api_uri=api_uri)


def get_grant_id():
    """Return the Nylas grant ID from environment variables."""
    grant_id = os.getenv("NYLAS_GRANT_ID")
    if not grant_id:
        raise ValueError("NYLAS_GRANT_ID must be set")
    return grant_id


def cors_response(body, status_code=200, method="GET"):
    """Build a JSON response with CORS headers."""
    import json

    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type, Authorization",
            "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        },
        "body": json.dumps(body),
    }


def options_response():
    """Handle CORS preflight requests."""
    return {
        "statusCode": 200,
        "headers": {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type, Authorization",
            "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        },
        "body": "",
    }
