"""Netlify Function: GET/POST /.netlify/functions/get-email

Fetches a single email message by ID from Nylas.

Query parameters:
- id: message ID (required)

Requires environment variables:
- NYLAS_API_KEY
- NYLAS_API_URI
- NYLAS_GRANT_ID
"""

from __init__ import cors_response, options_response, get_nylas_client, get_grant_id


def handler(event, context):
    if event.get("httpMethod") == "OPTIONS":
        return options_response()

    try:
        client = get_nylas_client()
        grant_id = get_grant_id()

        query_params = event.get("queryStringParameters") or {}
        message_id = query_params.get("id", "")

        if not message_id:
            return cors_response({"error": "id parameter is required"}, status_code=400)

        message = client.messages.find(grant_id, message_id)

        return cors_response(message)

    except ValueError as e:
        return cors_response({"error": str(e)}, status_code=400)
    except Exception as e:
        return cors_response({"error": str(e)}, status_code=500)
