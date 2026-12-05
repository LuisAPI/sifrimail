import assert from "node:assert/strict";
import { after, test } from "node:test";
import recentThreads from "../netlify/functions/recent_threads_proxy.mjs";
import classifyEmails from "../netlify/functions/classify_emails_proxy.mjs";

const originalEnv = {
  API_ACCESS_TOKEN: process.env.API_ACCESS_TOKEN,
  NYLAS_API_KEY: process.env.NYLAS_API_KEY,
  NYLAS_API_URI: process.env.NYLAS_API_URI,
  NYLAS_GRANT_ID: process.env.NYLAS_GRANT_ID,
};
const originalFetch = globalThis.fetch;

after(() => {
  for (const [name, value] of Object.entries(originalEnv)) {
    if (value === undefined) {
      delete process.env[name];
    } else {
      process.env[name] = value;
    }
  }
  globalThis.fetch = originalFetch;
});

test("recent threads rejects requests without a bearer token", async () => {
  const response = await recentThreads(
    new Request("https://example.test/api/nylas/recent-threads")
  );

  assert.equal(response.status, 401);
});

test("recent threads proxies query parameters and authenticates with Nylas", async () => {
  process.env.NYLAS_API_KEY = "test-api-key";
  process.env.NYLAS_API_URI = "https://api.example.test/";
  process.env.NYLAS_GRANT_ID = "grant id";
  delete process.env.API_ACCESS_TOKEN;

  let upstreamUrl;
  let upstreamUrlText;
  let upstreamHeaders;
  globalThis.fetch = async (url, options) => {
    upstreamUrlText = url;
    upstreamUrl = new URL(url);
    upstreamHeaders = options.headers;
    return new Response('{"data":[]}', {
      status: 200,
      headers: { "Content-Type": "application/json" },
    });
  };

  const response = await recentThreads(
    new Request(
      "https://example.test/api/nylas/recent-threads?page=next&folderID=INBOX",
      { headers: { Authorization: "Bearer caller-token" } }
    )
  );

  assert.equal(response.status, 200);
  assert.equal(upstreamUrl.pathname, "/v3/grants/grant%20id/threads");
  assert.equal(upstreamUrl.searchParams.get("page_token"), "next");
  assert.equal(upstreamUrl.searchParams.get("in"), "INBOX");
  assert.equal(upstreamHeaders.Authorization, "Bearer test-api-key");

  await recentThreads(
    new Request("https://example.test/api/nylas/recent-threads", {
      headers: { Authorization: "Bearer caller-token" },
    })
  );
  assert.equal(upstreamUrl.searchParams.has("page_token"), false);
  assert.equal(upstreamUrl.searchParams.has("in"), false);
  assert.equal(upstreamUrl.searchParams.has("limit"), false);
  assert.ok(upstreamUrlText.endsWith("/threads"));
});

test("classify emails preserves categories and rejects malformed input", async () => {
  const response = await classifyEmails(
    new Request("https://example.test/api/classify-emails", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        emails: ["invoice from vendor", "birthday dinner", "", "hello"],
      }),
    })
  );

  assert.deepEqual((await response.json()).predictions, [
    "work",
    "personal",
    "uncategorized",
    "other",
  ]);

  const invalidResponse = await classifyEmails(
    new Request("https://example.test/api/classify-emails", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: "{invalid",
    })
  );

  assert.equal(invalidResponse.status, 400);
});
