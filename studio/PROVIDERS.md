# Provider integrations

## Agnes AI — short-clip video generation

The repository includes `.github/workflows/ai-long-form-render.yml` and `scripts/render_ai_episode.py`.

- API base: `https://apihub.agnes-ai.com`
- Create: `POST /v1/videos`
- Model: `agnes-video-2.5-flash`
- Poll: `GET /agnesapi?video_id=<VIDEO_ID>&model_name=agnes-video-2.5-flash`
- Clip duration: 4–12 seconds; Flash output is 720P.
- Authentication: `Authorization: Bearer $AGNES_API_KEY`

Add `AGNES_API_KEY` as a GitHub Actions repository secret. Run **Actions → DR Unibob Kid - Agnes cloud video**. Always run **preview** first. The **full** option expands the story plan into many short clips and concatenates them into a silent MP4 artifact.

**Cost and availability:** Do not assume unlimited free video generation. Access, daily quota, queue capacity, rate limits and pricing can change and depend on the Agnes account. Check the current platform console before a full episode run. An 8:30 episode needs many clips and may be rejected or limited.

## fal.ai and ElevenLabs

The optional provider gateway uses fal.ai queued inference and ElevenLabs text-to-speech. Add `FAL_KEY` and `ELEVENLABS_API_KEY` as GitHub Actions secrets. Paid calls are blocked by default; enabling them requires `STUDIO_ALLOW_PAID_GENERATION=true`, a per-job ceiling, and the workflow approval input. A ceiling is not a guarantee of total monthly billing.

The provider gateway is a GitHub Actions integration, not a live browser backend. Never place provider API keys in browser code.
