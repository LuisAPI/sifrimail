"""Netlify Function: POST /.netlify/functions/classify-emails

Classifies a list of email snippets into simple categories.

Request body (JSON):
- emails: array of objects, each with a "snippet" field

Response (JSON):
- predictions: array of classification strings

Requires environment variables: none
"""

from __init__ import cors_response, options_response


def classify_snippet(snippet):
    """Simple keyword-based email classification."""
    if not snippet:
        return "uncategorized"

    text = str(snippet).lower()

    # Work / business
    if any(word in text for word in ["invoice", "receipt", "payroll", "contract", "meeting", "project", "deadline"]):
        return "work"

    # Personal / social
    if any(word in text for word in ["birthday", "party", "dinner", "friend", "family", "wedding"]):
        return "personal"

    # Finance / shopping
    if any(word in text for word in ["payment", "order", "shipped", "delivery", "refund", "subscription"]):
        return "finance"

    # Travel
    if any(word in text for word in ["flight", "hotel", "reservation", "trip", "travel", "boarding"]):
        return "travel"

    return "other"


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

        emails = data.get("emails", []) if isinstance(data, dict) else []

        if not isinstance(emails, list):
            return cors_response({"error": "emails must be an array"}, status_code=400)

        predictions = [classify_snippet(email.get("snippet", "") if isinstance(email, dict) else str(email)) for email in emails]

        return cors_response({"predictions": predictions})

    except ValueError as e:
        return cors_response({"error": str(e)}, status_code=400)
    except Exception as e:
        return cors_response({"error": str(e)}, status_code=500)
