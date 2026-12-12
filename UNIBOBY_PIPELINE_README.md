# UNIBOBY KID — episode build + YouTube upload

This GitHub Actions workflow builds an illustrated episode from `episodes/episode.json`. The default target is 30 minutes, rendered as six independently recoverable chapter MP4s, then joined with FFmpeg stream-copy. It creates Edge-TTS narration, subtitles and a thumbnail, and saves a downloadable artifact. YouTube publishing is an explicit manual option and is off by default.

## Run / review

1. Open **Actions → Build and publish UNIBOBY episode → Run workflow**.
2. Keep the default **30** minutes for the current episode.
3. Keep **Publish** turned off for the first build.
4. Open the completed run and download the `uniboby-episode` artifact.
5. Review the full video, narration, captions, thumbnail and child-safety before deciding whether to publish.

A push that changes the workflow, pipeline or episode JSON also starts a build automatically. Push-triggered builds never publish to YouTube.

## YouTube setup (only if you later choose to publish)

1. In Google Cloud Console, enable **YouTube Data API v3** and configure OAuth consent.
2. Authorize the channel owner for `https://www.googleapis.com/auth/youtube.upload`.
3. Store the authorized-user JSON as the repository secret `YOUTUBE_TOKEN_JSON` under **Settings → Secrets and variables → Actions**.
4. Only enable **Publish** on a manual run after reviewing that episode. Publishing is set to **Unlisted** by default in this workflow.

Never commit OAuth JSON or share it in chat. No channel password is needed.

## Current limits

- This is a zero-cost starter motion-comic pipeline using Pillow, FFmpeg and Edge-TTS. It creates illustrated still scenes with camera movement, captions and narration. It is **not** frame-by-frame anime and does not currently use Synctoon, PyToon or Ollama.
- The current script contains about 4,188 narration words, enough for roughly 30 minutes at a natural storytelling pace. A genuine 60-minute narrated episode needs roughly 7,500–9,000 words, plus more scene variety.
- The workflow timeout is 360 minutes, but GitHub Actions usage quotas, runner availability, TTS service availability and artifact limits still apply. A longer timeout does not guarantee a successful one-hour render.
- The first successful artifact must be watched and checked. Do not auto-publish unreviewed child-directed content.
