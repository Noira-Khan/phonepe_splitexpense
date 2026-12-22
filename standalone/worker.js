// Cloudflare Worker: serves /public and proxies one endpoint to the Anthropic API.
// With no ANTHROPIC_API_KEY secret it falls back to Cloudflare Workers AI.
// The API key lives only in the Worker secret ANTHROPIC_API_KEY. Nothing is stored.
const MODEL = "claude-sonnet-5-5";
const MAX_PROMPT = 14000;
const WINDOW_MS = 60_000;
const MAX_PER_WINDOW = 12;
const hits = new Map();

function limited(ip) {
  const now = Date.now();
  const arr = (hits.get(ip) || []).filter((t) => now - t < WINDOW_MS);
  arr.push(now);
  hits.set(ip, arr);
  return arr.length > MAX_PER_WINDOW;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/api/llm") return env.ASSETS.fetch(request);
    if (request.method !== "POST") return new Response("Method not allowed", { status: 405 });
    const origin = request.headers.get("origin");
    if (origin && new URL(origin).host !== url.host) return new Response("Forbidden", { status: 403 });
    const ip = request.headers.get("cf-connecting-ip") || "unknown";
    if (limited(ip)) return new Response("Too many requests", { status: 429 });
    let body;
    try { body = await request.json(); } catch { return new Response("Bad request", { status: 400 }); }
    const prompt = String(body.prompt || "");
    if (prompt.length < 20 || prompt.length > MAX_PROMPT) return new Response("Bad prompt size", { status: 400 });
    if (!env.ANTHROPIC_API_KEY) {
      // No Anthropic key: use Cloudflare Workers AI (free daily allowance, no card needed).
      try {
        const out = await env.AI.run("@cf/meta/llama-3.3-70b-instruct-fp8-fast", {
          messages: [{ role: "user", content: prompt }], max_tokens: 3500, temperature: 0,
        });
        const text = typeof out.response === "string" ? out.response : JSON.stringify(out.response || "");
        return new Response(JSON.stringify({ text }), { headers: { "content-type": "application/json", "cache-control": "no-store" } });
      } catch { return new Response("Upstream error", { status: 502 }); }
    }
    const r = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: {
        "content-type": "application/json",
        "x-api-key": env.ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
      },
      body: JSON.stringify({ model: MODEL, max_tokens: 3500, temperature: 0, messages: [{ role: "user", content: prompt }] }),
    });
    if (!r.ok) return new Response("Upstream error", { status: 502 });
    const j = await r.json();
    const text = (j.content || []).filter((c) => c.type === "text").map((c) => c.text).join("");
    return new Response(JSON.stringify({ text }), { headers: { "content-type": "application/json", "cache-control": "no-store" } });
  },
};
