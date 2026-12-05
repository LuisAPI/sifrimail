from common import json_response, error_response, get_query_param
from bs4 import BeautifulSoup


def handler(event, context):
    """Render HTML content (sanitized)."""
    if event.get("httpMethod") == "OPTIONS":
        return json_response({}, 200)

    try:
        body = get_query_param(event, "body", "")

        # Sanitize: extract plain text from HTML
        plain_text = BeautifulSoup(body, "html.parser").get_text()

        return json_response({"rendered": plain_text})

    except Exception as e:
        return error_response(str(e))
