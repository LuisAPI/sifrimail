const headers = {
  "Access-Control-Allow-Origin":
    process.env.ALLOWED_CORS_ORIGIN || "*",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Content-Type": "application/json",
};

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), { status, headers });
}

function classifySnippet(snippet) {
  if (!snippet) {
    return "uncategorized";
  }

  const text = String(snippet).toLowerCase();
  if (
    [
      "invoice",
      "receipt",
      "payroll",
      "contract",
      "meeting",
      "project",
      "deadline",
    ].some((word) => text.includes(word))
  ) {
    return "work";
  }
  if (
    ["birthday", "party", "dinner", "friend", "family", "wedding"].some((word) =>
      text.includes(word)
    )
  ) {
    return "personal";
  }
  if (
    [
      "payment",
      "order",
      "shipped",
      "delivery",
      "refund",
      "subscription",
    ].some((word) => text.includes(word))
  ) {
    return "finance";
  }
  if (
    ["flight", "hotel", "reservation", "trip", "travel", "boarding"].some((word) =>
      text.includes(word)
    )
  ) {
    return "travel";
  }

  return "other";
}

export default async function handler(request) {
  if (request.method === "OPTIONS") {
    return jsonResponse({});
  }

  if (request.method !== "POST") {
    return jsonResponse({ error: "Method not allowed" }, 405);
  }

  let body;
  try {
    body = await request.json();
  } catch {
    return jsonResponse({ error: "Invalid JSON request body" }, 400);
  }

  if (!Array.isArray(body?.emails)) {
    return jsonResponse({ error: "emails must be an array" }, 400);
  }

  const predictions = body.emails.map((email) => {
    const snippet =
      email !== null && typeof email === "object"
        ? email.snippet || ""
        : String(email);
    return classifySnippet(snippet);
  });

  return jsonResponse({ predictions });
}
