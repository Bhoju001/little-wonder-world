export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/health") {
      return json({ ok: true, service: "Unibob Studio", provider: "Cloudflare Workers AI", free_daily_limit: "10,000 Neurons on Workers Free; requests stop at quota" });
    }
    if (url.pathname.startsWith("/api/")) {
      if (request.method !== "POST") return json({ error: "Use POST for AI requests." }, 405);
      let body;
      try { body = await request.json(); } catch { return json({ error: "Invalid JSON body." }, 400); }
      const prompt = typeof body.prompt === "string" ? body.prompt.trim() : "";
      if (!prompt) return json({ error: "Prompt is required." }, 400);
      if (prompt.length > 5000) return json({ error: "Prompt is too long (maximum 5,000 characters)." }, 413);
      try {
        if (url.pathname === "/api/text") {
          const result = await env.AI.run("@cf/zai-org/glm-4.7-flash", {
            messages: [
              { role: "system", content: "You are Unibob Studio, an expert creative producer. Create original, child-safe stories and production materials. Never copy existing videos, characters, scripts, or copyrighted franchises. Return clear useful content." },
              { role: "user", content: prompt }
            ],
            max_tokens: 1800
          });
          const text = result?.response || result?.choices?.[0]?.message?.content || "";
          if (!text) return json({ error: "The text model returned no text.", details: result }, 502);
          return json({ ok: true, text, model: "@cf/zai-org/glm-4.7-flash" });
        }
        if (url.pathname === "/api/image") {
          if (prompt.length > 2048) return json({ error: "Image prompts must be 2,048 characters or fewer." }, 413);
          const result = await env.AI.run("@cf/black-forest-labs/flux-1-schnell", { prompt, steps: 4 });
          if (!result?.image) return json({ error: "The image model returned no image." }, 502);
          return json({ ok: true, image: "data:image/jpeg;base64," + result.image, model: "@cf/black-forest-labs/flux-1-schnell" });
        }
        return json({ error: "Unknown API route." }, 404);
      } catch (error) {
        return json({ error: "AI request failed or the free daily allowance is exhausted.", detail: String(error?.message || error).slice(0, 500) }, 429);
      }
    }
    return env.ASSETS.fetch(request);
  }
};
function json(data, status = 200) {
  return new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });
}
