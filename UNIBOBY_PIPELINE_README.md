# UNIBOBY KID — episode build + YouTube upload

This GitHub Actions workflow builds an illustrated episode from `episodes/episode.json`. The default target is 30 minutes, rendered as six independently recoverable chapter MP4s, then joined with FFmpeg stream-copy. It also creates Edge-TTS narration, subtitles and a thumbnail, saves a downloadable artifact, and can upload the final MP4 to the linked YouTube channel.

## YouTube setup (one-time)

1. In Google Cloud Console, create/select a project and enable **YouTube Data API v3**.
2. Configure OAuth consent and create an OAuth client for a desktop app.
3. Authorize the YouTube channel owner account for the scope `https://www.googleapis.com/auth/youtube.upload` and obtain an authorized-user JSON containing `client_id`, `client_secret`, `refresh_token`, and `token_uri`.
4. In this GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
5. Name the secret exactly `YOUTUBE_TOKEN_JSON` and paste the authorized-user JSON as its value. Never commit this JSON to the repository or share it in chat.

The workflow uploads with **Public** visibility and marks the video as **Made for Kids**. Change `YOUTUBE_PRIVACY` in the workflow if you prefer unlisted/private. Scheduled Sunday builds automatically attempt upload. Manual runs have a Publish toggle.

## Run manually

Open **Actions → Build and publish UNIBOBY episode → Run workflow**, choose 30 minutes (the default), and keep Publish enabled after the secret is configured. Download the `uniboby-episode` artifact if you want to review the MP4.

## Important limitations

This is a zero-cost starter motion-comic pipeline using Pillow, FFmpeg and Edge-TTS. It produces illustrated still scenes with camera movement, captions and narration; it is **not** frame-by-frame anime and does not currently use Synctoon, PyToon or Ollama. Six chapter files are rendered separately and stitched with FFmpeg; `-c copy` is used only after each chapter is encoded with matching settings. A 30-minute build requires roughly 3,800–4,500 narration words; the build stops early if the current script is too short, rather than creating a long video with silent gaps. The current episode script still needs expansion to meet that requirement. GitHub Actions quotas apply, and the first successful build must be checked for quality. Upload is skipped until the YouTube OAuth secret is configured. No channel password is needed.
