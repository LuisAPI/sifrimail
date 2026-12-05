"""Netlify Function: GET /.netlify/functions/get-folders

Lists folders from Nylas for the configured grant ID.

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

        folders = client.folders.list(grant_id)

        return cors_response(folders)

    except ValueError as e:
        return cors_response({"error": str(e)}, status_code=400)
    except Exception as e:
        return cors_response({"error": str(e)}, status_code=500)
