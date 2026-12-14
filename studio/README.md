# Unibob Studio

Unibob Studio is the creative workspace for DR Unibob Kid. The web app is in `studio/index.html`; the free-first AI backend is a Cloudflare Worker in `studio/worker.js`.

## Current working capabilities
- Episode brief and scene production-pack planning.
- Browser-local character and project notes.
- AI story/narration text drafting through Cloudflare Workers AI.
- AI image/keyframe generation through Cloudflare Workers AI.
- GitHub Actions deployment workflow for the Worker and static Studio app.
- Python production-pack and episode-assembly workflows.

## Free AI backend setup
Read [CLOUDFLARE_FREE.md](CLOUDFLARE_FREE.md). The Worker uses:
- `@cf/zai-org/glm-4.7-flash` for text.
- `@cf/black-forest-labs/flux-1-schnell` for images.

Cloudflare Workers Free currently documents 10,000 Neurons per day. On the Workers Free plan, inference stops when the free allocation is exhausted. Do not upgrade to Workers Paid if you want the system to stay at ₹0. The free allocation is limited, not unlimited.

## Deployment
Add `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` as repository Actions secrets, then run **Deploy Unibob Studio (Cloudflare Free)**. This is the only manual account setup required for the AI backend.

## Not yet available
This is not a complete Creative Claw replacement yet. The free backend does not generate full videos, music, voice audio or sound effects. Cloud project storage, multi-shot video generation, timeline rendering and direct YouTube publishing are not connected. No paid API is called by the new free backend.
