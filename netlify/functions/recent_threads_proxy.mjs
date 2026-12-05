const headers = {
  "Access-Control-Allow-Origin":
    process.env.ALLOWED_CORS_ORIGIN || "*",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Content-Type": "application/json",
};

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), { status, headers });
}

export default async function handler(request) {
  if (request.method === "OPTIONS") {
    return jsonResponse({});
  }

  if (request.method !== "GET") {
    return jsonResponse({ error: "Method not allowed" }, 405);
  }

  const authorization = request.headers.get("Authorization");
  if (!authorization || !authorization.startsWith("Bearer ")) {
    return jsonResponse(
      { error: "Unauthorized: missing or invalid Authorization header" },
      401
    );
  }

  const expectedToken = process.env.API_ACCESS_TOKEN;
  if (expectedToken && authorization.slice(7).trim() !== expectedToken) {
    return jsonResponse({ error: "Unauthorized: invalid access token" }, 403);
  }

  const apiKey = process.env.NYLAS_API_KEY;
  const grantId = process.env.NYLAS_GRANT_ID;
  if (!apiKey || !grantId) {
    return jsonResponse(
      { error: "NYLAS_API_KEY and NYLAS_GRANT_ID must be configured" },
      500
    );
  }

  const requestUrl = new URL(request.url);
  const params = new URLSearchParams();
  const folderId = requestUrl.searchParams.get("folderID");
  if (folderId) {
    params.set("in", folderId);
  }
  const pageToken = requestUrl.searchParams.get("page");
  if (pageToken) {
    params.set("page_token", pageToken);
  }
  const apiUri = (
    process.env.NYLAS_API_URI || "https://api.us.nylas.com"
  ).replace(/\/+$/, "");
  const query = params.toString();
  const queryString = query ? `?${query}` : "";
  const url = `${apiUri}/v3/grants/${encodeURIComponent(
    grantId
  )}/threads${queryString}`;

  try {
    const response = await fetch(url, {
      headers: {
        Authorization: `Bearer ${apiKey}`,
        Accept: "application/json",
      },
    });
    const body = await response.text();

    return new Response(body, {
      status: response.status,
      headers: {
        ...headers,
        "Content-Type":
          response.headers.get("Content-Type") || "application/json",
      },
    });
  } catch (error) {
    console.error("Failed to fetch recent threads from Nylas", error);
    return jsonResponse({ error: "Unable to fetch recent threads" }, 502);
  }
}
