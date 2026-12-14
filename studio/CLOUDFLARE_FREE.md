# Unibob Studio — free-first AI backend

This repository now includes a Cloudflare Worker backend for real AI text and image generation, alongside the Studio web app.

## Free plan behavior

Cloudflare Workers AI documents a free allocation of **10,000 Neurons per day** on Workers Free. On Workers Free, requests stop when the free allocation is exhausted; it does not automatically charge for overage. Do not upgrade to Workers Paid if the project must remain at ₹0. Model availability and quotas can change. Check the current official pricing page before use:
- https://developers.cloudflare.com/workers-ai/platform/pricing/
- https://developers.cloudflare.com/workers-ai/get-started/rest-api/

Included model endpoints:
- Story/script/production text: `@cf/zai-org/glm-4.7-flash`
- Keyframe/image generation: `@cf/black-forest-labs/flux-1-schnell`

These are AI text and image models, not a full video generator. The current backend does not generate video, music, speech, or sound effects.

## Deploy from GitHub Actions

1. Create a Cloudflare account and stay on the **Workers Free** plan.
2. In Cloudflare, create an API token with Workers Scripts edit and Workers AI permissions. Copy your Account ID.
3. In GitHub, open this repository → **Settings → Secrets and variables → Actions → New repository secret**.
4. Add:
   - `CLOUDFLARE_API_TOKEN`
   - `CLOUDFLARE_ACCOUNT_ID`
5. Open **Actions → Deploy Unibob Studio (Cloudflare Free) → Run workflow**.
6. After success, open the deployed `workers.dev` URL. The Studio UI and API are served from the same Worker.

Never put the token in the browser, source files, issues, or chat. Do not add a payment method or upgrade the Cloudflare account if you want the hard free-tier stop.

## API routes

- `GET /api/health`
- `POST /api/text` with JSON `{"prompt":"..." }`
- `POST /api/image` with JSON `{"prompt":"..." }`

The Worker limits prompt length and uses the Workers AI binding. AI requests are not made automatically; a user must press a generation button.

## Honest current limitations

- Video generation is not included; no reliable unlimited free video API is available here.
- Voice, music and sound effects are not connected in this free backend.
- Browser projects and character notes are still local to the device unless separately exported.
- GitHub can store source and workflows, but it is not itself a GPU video-generation service.
