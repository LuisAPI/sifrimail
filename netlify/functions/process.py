from common import json_response, error_response, get_json_body
from bs4 import BeautifulSoup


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
        return error_response(str(e))
