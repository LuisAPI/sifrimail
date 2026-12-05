import os
import json
import logging
from common import json_response, error_response, get_query_param, NYLAS_CONFIG

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# In-memory store for OAuth exchange results keyed by authorization code.
# In production, consider replacing with a durable store (KV, DynamoDB, etc.)
_oauth_exchange_results = {}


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

        # Replay-safe: if we already exchanged this code, return the cached result
        if code in _oauth_exchange_results:
            logger.info("Returning cached OAuth exchange result for code: %s", code[:8])
            return json_response({
                "message": "OAuth exchange already completed",
                "success": True,
            })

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

        # Cache the result keyed by the authorization code for replay safety
        result = token_response.to_dict() if hasattr(token_response, "to_dict") else str(token_response)
        _oauth_exchange_results[code] = result

        # Return only a non-sensitive success result; keep tokens server-side
        return json_response({
            "message": "OAuth exchange successful",
            "success": True,
        })

    except Exception as e:
        logger.error("OAuth exchange failed: %s", str(e), exc_info=True)
        return error_response("OAuth exchange failed", 500, exception=e)
