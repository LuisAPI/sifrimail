"""Netlify Function: POST /.netlify/functions/process

Processes text data (strips HTML tags) and returns the cleaned text.

Request body (JSON):
- text: text to process (optional, defaults to "")

Requires environment variables: none
"""

from __init__ import cors_response, options_response


def handler(event, context):
    if event.get("httpMethod") == "OPTIONS":
        return options_response()

    try:
        import json

        body = event.get("body") or "{}"
        if isinstance(body, str):
            data = json.loads(body)
        else:
            data = body

        input_text = data.get("text", "") if isinstance(data, dict) else ""

        # Strip HTML tags using a simple regex (no BeautifulSoup dependency needed)
        import re

        processed_text = re.sub(r"<[^>]*>", "", input_text)

        return cors_response({"processed_text": processed_text})

    except ValueError as e:
        return cors_response({"error": str(e)}, status_code=400)
    except Exception as e:
        return cors_response({"error": str(e)}, status_code=500)
