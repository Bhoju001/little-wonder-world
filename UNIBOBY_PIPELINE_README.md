# UNIBOBY KID — zero-budget episode pipeline

A GitHub Actions workflow that builds an original 2D watercolor-inspired motion-comic animatic from an editable JSON episode script. It produces an MP4, scene art, narration text, subtitles and thumbnail, then uploads them as a downloadable workflow artifact.

## Run
1. Open **Actions** in this repository and enable workflows if asked.
2. Choose **Build UNIBOBY episode** → **Run workflow**.
3. Download the `uniboby-episode` artifact from the completed run.

A weekly scheduled run is configured for Sundays at 03:00 UTC. GitHub-hosted runners are temporary; this is not a continuously running server.

## Free-tier limitations
This uses Pillow, FFmpeg and optional Edge TTS. It is an animatic/motion-comic, not full frame-by-frame AI animation. GitHub Actions minutes and free-tier limits apply. It does not auto-publish to YouTube; that needs YouTube API credentials stored as repository secrets and a separate explicit publishing setup.

Edit `episodes/episode.json` to create a new original child-safe story. Do not copy copyrighted characters, dialogue, music or footage.
