# UNIBOBY KID — episode build + YouTube upload

This GitHub Actions workflow builds an 8- or 9-minute illustrated motion-comic episode from `episodes/episode.json`, creates narration/subtitles/thumbnail, saves a downloadable artifact, and can upload the MP4 to the linked YouTube channel.

## YouTube setup (one-time)

1. In Google Cloud Console, create/select a project and enable **YouTube Data API v3**.
2. Configure OAuth consent and create an OAuth client for a desktop app.
3. Authorize the YouTube channel owner account for the scope `https://www.googleapis.com/auth/youtube.upload` and obtain an authorized-user JSON containing `client_id`, `client_secret`, `refresh_token`, and `token_uri`.
4. In this GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
5. Name the secret exactly `YOUTUBE_TOKEN_JSON` and paste the authorized-user JSON as its value. Never commit this JSON to the repository or share it in chat.

The workflow uploads with **Public** visibility and marks the video as **Made for Kids**. Change `YOUTUBE_PRIVACY` in the workflow if you prefer unlisted/private. Scheduled Sunday builds automatically attempt upload. Manual runs have a Publish toggle.

## Run manually

Open **Actions → Build and publish UNIBOBY episode → Run workflow**, choose 8 or 9 minutes, and keep Publish enabled after the secret is configured. Download the `uniboby-episode` artifact if you want to review the MP4.

## Important limitations

This is a zero-cost starter motion-comic pipeline using Pillow, FFmpeg and optional Edge TTS. It produces illustrated still scenes with camera movement, captions and narration; it is **not** frame-by-frame AI anime or studio-quality animation. Scene pacing is stretched to the selected runtime. GitHub Actions quotas apply, and the first build must be checked for quality. Upload is skipped until the YouTube OAuth secret is configured. No channel password is needed.
