from common import get_nylas_client, NYLAS_CONFIG, json_response, error_response, get_query_param, require_auth


def handler(event, context):
    """List recent email threads via Nylas."""
    if event.get("httpMethod") == "OPTIONS":
        return json_response({}, 200)

    # Authenticate and authorize the caller
    authorized, auth_error = require_auth(event)
    if not authorized:
        return auth_error

    try:
        nylas = get_nylas_client()
        folder_id = get_query_param(event, "folderID", "INBOX")
        page = get_query_param(event, "page", "")

        query_params = {
            "limit": 5,
            "in": folder_id,
            "page_token": page,
        }

        threads = nylas.threads.list(
            NYLAS_CONFIG["grant_id"],
            query_params,
        )

        return json_response(threads)

    except Exception as e:
        return error_response(str(e), exception=e)
