# Optional video engines for Uniboby Kid

This repository keeps its own story, asset, review and FFmpeg assembly stages. These three external projects are **optional engines**, not three services that can be combined into one render. Select one engine per scene/episode and feed reviewed outputs into `output/scenes/` before running the existing assembly gate.

## 1. Free AI Video Generator — cloud-first long-form fallback

Repository: https://github.com/sabaghanbarlo-hash/free-ai-video-generator

- Best fit when the goal is a longer narrated MP4 from GitHub Actions without a local GPU.
- Uses Edge TTS, Pollinations image generation, captions, Ken Burns motion and FFmpeg.
- README describes a roughly 5-minute video taking 5–15 minutes in GitHub Actions (not a guarantee).
- **Important:** each scene is a still image with pan/zoom, not true character animation. Pollinations is a public service and can be slow or rate-limited.
- Adaptation status in this repository: documented as a candidate; source has not been copied or end-to-end tested here.

## 2. Agnes Video Generator — short animated shots

Repository: https://github.com/lcy362/agnes-video-generator

- Generates individual 4–12 second, 720p clips and supports multi-shot story workflows.
- Uses Agnes AI hosted models; the upstream README says a free API key is required. Queue availability and limits can change.
- Useful for selected action shots or scene inserts, but an 8–9 minute episode requires many clips and stitching, and is not guaranteed to render quickly.
- Adaptation status in this repository: optional experiment only; requires a user-provided secret and a real quota/queue test. No key is committed.

## 3. AI Video Studio — local high-quality animation

Repository: https://github.com/06pratyush/ai-video-pipeline

- Local Wan2.2 + FLUX + ComfyUI workflow with narration, music, subtitles and FFmpeg.
- README lists NVIDIA GPU with at least 8 GB VRAM, 16 GB RAM and substantial disk/model downloads.
- The published 5–15 minute render estimate is for a typical 30–60 second video on a capable GPU, not an 8–9 minute episode.
- Not suitable for GitHub-hosted free runners or a phone-only workflow. Use only on a compatible PC with adequate GPU/storage.
- Adaptation status in this repository: documented as a local option; not installed or tested here.

## Recommended routing

1. Try the Free AI Video Generator for a fast cloud-rendered **narrated illustrated story** proof.
2. Use Agnes only for a small number of motion shots if its free queue is available.
3. Use AI Video Studio only if a compatible NVIDIA workstation is available.
4. In every case, verify the actual MP4 duration, resolution, audio, scene count and playback. A successful workflow run is not proof of an 8–9 minute finished episode.

No paid credits, subscriptions, API keys or billing are enabled by this documentation. Do not add a paid provider or upload to YouTube without the channel owner's explicit approval.
