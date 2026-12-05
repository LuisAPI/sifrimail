import os
from common import json_response, error_response, get_query_param, NYLAS_CONFIG


def handler(event, context):
    """Nylas OAuth callback endpoint."""
    if event.get("httpMethod") == "OPTIONS":
        return json_response({}, 200)

    try:
        # Nylas redirects here after user authorization with a ?code= parameter
        code = get_query_param(event, "code")
        error = get_query_param(event, "error")

        if error:
            return error_response(f"OAuth error: {error}", 400)

        if not code:
            return error_response("Missing authorization code", 400)

        # Exchange the code for a grant using the Nylas client
        from nylas import Client

        client = Client(
            api_key=NYLAS_CONFIG["api_key"],
            api_uri=NYLAS_CONFIG["api_uri"],
        )

        token_response = client.auth.exchange_code_for_token(
            {
                "client_id": NYLAS_CONFIG["client_id"],
                "client_secret": os.getenv("NYLAS_API_SECRET", ""),
                "redirect_uri": NYLAS_CONFIG["callback_uri"],
                "code": code,
            }
        )

        return json_response({
            "message": "OAuth exchange successful",
            "token_response": token_response.to_dict() if hasattr(token_response, "to_dict") else str(token_response),
        })

    except Exception as e:
        return error_response(str(e))
