from common import json_response, error_response, get_json_body
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event, context):
    """Process text by stripping HTML (example endpoint)."""
    if event.get("httpMethod") == "OPTIONS":
        return json_response({}, 200)

    try:
        data = get_json_body(event)
        input_text = data.get("text", "")

        processed_text = BeautifulSoup(input_text, "html.parser").get_text()

        return json_response({"processed_text": processed_text})

    except Exception as e:
        logger.error("Process endpoint failed: %s", str(e), exc_info=True)
        return error_response(str(e), exception=e)
