from common import get_nylas_client, NYLAS_CONFIG, json_response, error_response, get_query_param, require_auth


def handler(event, context):
    """Get a specific email message by ID via Nylas."""
    if event.get("httpMethod") == "OPTIONS":
        return json_response({}, 200)

    # Authenticate and authorize the caller
    authorized, auth_error = require_auth(event)
    if not authorized:
        return auth_error

    try:
        nylas = get_nylas_client()
        message_id = get_query_param(event, "id", "")

        message = nylas.messages.find(
            NYLAS_CONFIG["grant_id"],
            message_id,
        )

        return json_response(message)

    except Exception as e:
        return error_response(str(e), exception=e)
