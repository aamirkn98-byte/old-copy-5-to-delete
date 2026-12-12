// Ghar Saathi AI proxy (Cloudflare Worker) for the Gemini API.
// Lets testers use the AI agent without their own key. The key lives only in
// the Worker secret GEMINI_API_KEY and never reaches the browser.
// Limits: allowed origins, one model, capped output, per-IP and daily caps.
const ALLOWED_ORIGINS = ["https://aamirkn98-byte.github.io"]; // more can be added with the EXTRA_ORIGINS secret (comma-separated)
const DEFAULT_MODEL = "gemini-3.5-flash-lite"; // override with the GEMINI_MODEL variable
const MAX_OUTPUT_TOKENS = 2048;
const PER_IP_PER_HOUR = 30;
const PER_DAY_TOTAL = 600; // hard daily ceiling across all testers
const ALLOWED_FIELDS = ["contents", "systemInstruction", "tools", "generationConfig"];

function cors(origin, reqHeaders) {
  return {
    "Access-Control-Allow-Origin": origin,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": reqHeaders || "content-type",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin",
  };
}
const json = (status, obj, headers) => new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json", ...headers } });

async function bump(kv, key, ttl) {
  const n = parseInt((await kv.get(key)) || "0", 10) + 1;
  await kv.put(key, String(n), { expirationTtl: ttl });
  return n;
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    const allowed = ALLOWED_ORIGINS.concat((env.EXTRA_ORIGINS || "").split(",").map((x) => x.trim()).filter(Boolean));
    if (!allowed.includes(origin)) return json(403, { error: { message: "Origin not allowed" } });
    const ch = cors(origin, request.headers.get("Access-Control-Request-Headers"));
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: ch });
    const url = new URL(request.url);
    if (request.method !== "POST" || url.pathname !== "/v1/generate") return json(404, { error: { message: "Not found" } }, ch);

    // Rate limits (KV binding LIMITS).
    const ip = request.headers.get("CF-Connecting-IP") || "unknown";
    const now = new Date().toISOString(), day = now.slice(0, 10), hour = now.slice(0, 13);
    if ((await bump(env.LIMITS, `ip:${ip}:${hour}`, 3700)) > PER_IP_PER_HOUR) return json(429, { error: { message: "Too many requests. Try again in an hour." } }, ch);
    if ((await bump(env.LIMITS, `day:${day}`, 90000)) > PER_DAY_TOTAL) return json(429, { error: { message: "Daily demo limit reached. The built-in guide still works." } }, ch);

    let incoming;
    try { incoming = await request.json(); } catch { return json(400, { error: { message: "Invalid JSON" } }, ch); }
    const body = {};
    for (const k of ALLOWED_FIELDS) if (incoming[k] !== undefined) body[k] = incoming[k];
    if (!Array.isArray(body.contents)) return json(400, { error: { message: "contents is required" } }, ch);
    body.generationConfig = { ...(body.generationConfig || {}) };
    body.generationConfig.maxOutputTokens = Math.min(body.generationConfig.maxOutputTokens || MAX_OUTPUT_TOKENS, MAX_OUTPUT_TOKENS);
    if (JSON.stringify(body).length > 60000) return json(413, { error: { message: "Request too large" } }, ch);

    const model = env.GEMINI_MODEL || DEFAULT_MODEL; // testers cannot pick the model
    const upstream = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${encodeURIComponent(env.GEMINI_API_KEY)}`,
      { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
    return new Response(upstream.body, { status: upstream.status, headers: { "content-type": upstream.headers.get("content-type") || "application/json", ...ch } });
  },
};
