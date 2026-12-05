"""Netlify Function: GET/POST /.netlify/functions/recent-threads

Lists recent email threads from Nylas for the configured grant ID.

Query parameters:
- folderID: mailbox folder (default: "INBOX")
- page: pagination token (optional)

Requires environment variables:
- NYLAS_API_KEY
- NYLAS_API_URI
- NYLAS_GRANT_ID
"""

from __init__ import cors_response, options_response, get_nylas_client, get_grant_id


def handler(event, context):
    # Handle CORS preflight
    if event.get("httpMethod") == "OPTIONS":
        return options_response()

    try:
        client = get_nylas_client()
        grant_id = get_grant_id()

        query_params = event.get("queryStringParameters") or {}
        folder_id = query_params.get("folderID", "INBOX")
        page_token = query_params.get("page", "")

        nylas_query = {
            "limit": 5,
            "in": folder_id,
            "page_token": page_token,
        }

        threads = client.threads.list(grant_id, nylas_query)

        return cors_response(threads)

    except ValueError as e:
        return cors_response({"error": str(e)}, status_code=400)
    except Exception as e:
        return cors_response({"error": str(e)}, status_code=500)
