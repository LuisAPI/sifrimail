from common import get_nylas_client, NYLAS_CONFIG, json_response, error_response


def handler(event, context):
    """List folders via Nylas."""
    if event.get("httpMethod") == "OPTIONS":
        return json_response({}, 200)

    try:
        nylas = get_nylas_client()

        folders = nylas.folders.list(
            NYLAS_CONFIG["grant_id"],
        )

        return json_response(folders)

    except Exception as e:
        return error_response(str(e))
