# Unibob Studio

Unibob Studio is the phone-friendly creative workspace for DR Unibob Kid. The web app is in `studio/index.html`; the free-first planning/image backend is a Cloudflare Worker in `studio/worker.js`.

## Agnes video generation

The Agnes renderer is available from **GitHub → Actions → DR Unibob Kid - Agnes cloud video → Run workflow**:
- Choose **preview** first. It requests one short 5-second clip to verify the API key, account access and current model queue.
- Only after preview succeeds, choose **full** to generate the planned 8:30 episode as multiple short clips and join them with FFmpeg.
- The output is a silent MP4 artifact named `dr-unibob-kid-agnes-video` in the completed workflow's Artifacts section.
- Add `AGNES_API_KEY` under repository **Settings → Secrets and variables → Actions → New repository secret**. Never put the key in HTML, commits or chat messages.

The renderer uses `POST https://apihub.agnes-ai.com/v1/videos` with `agnes-video-2.5-flash`, then polls `GET https://apihub.agnes-ai.com/agnesapi?video_id=...&model_name=agnes-video-2.5-flash`. Each shot is 4–12 seconds at 720P, 16:9. Provider queue availability, free access, quotas and prices can change; a free account is not a promise of unlimited episode generation. A full episode needs many clips and may be blocked by queue or account limits. Check the Agnes Platform console before a full run.

## Free AI backend setup

Read [CLOUDFLARE_FREE.md](CLOUDFLARE_FREE.md). The Worker uses `@cf/zai-org/glm-4.7-flash` for text and `@cf/black-forest-labs/flux-1-schnell` for images. Cloudflare Workers Free documents a daily Neurons allocation; inference stops when it is exhausted.

## Other providers

See [PROVIDERS.md](PROVIDERS.md) for optional fal.ai and ElevenLabs integrations. Paid calls remain blocked by default.

## Current limits

Agnes renders short clips, not one continuous 8:30 generation. The workflow joins clips into one silent MP4. Narration, music, captions, continuity correction, a timeline editor, persistent cloud project storage and YouTube publishing are not yet automated in this workflow. The browser dashboard is a workspace; Agnes generation currently runs through GitHub Actions rather than directly inside the dashboard.
