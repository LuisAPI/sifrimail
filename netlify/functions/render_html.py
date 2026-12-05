from common import json_response, error_response, get_query_param
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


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
        logger.error("Render HTML endpoint failed: %s", str(e), exc_info=True)
        return error_response(str(e), exception=e)
