# Uniboby Kid

A free-first preschool animation project for children ages 2–5.

## Channel and content
- Brand: **Uniboby Kid**
- Main character: **Unibob**
- Story source language: English
- Planned language expansion: Hindi, Kannada, Telugu, Tamil, Malayalam, Japanese, Spanish, French, German, Brazilian Portuguese, Arabic and Simplified Chinese
- Content: original, gentle 3D stories and early-learning adventures
- First full episode target: **14 December 2026**
- After launch: **Tuesday and Friday**, target publication time **6:00 PM Asia/Kolkata**

The connected YouTube channel currently displays **Mr. Unibob Kid**. Changing the public channel name is a separate YouTube Studio action and has not been done by this repository.

## Scheduled story preparation

The GitHub Actions workflow **Uniboby Kid - episode planner** runs Tuesdays and Fridays at 10:45 AM India time. It creates an original story package and localization templates and stores them as the `mr-unibob-kid-episode-package` artifact.

This stage is a story-planning workflow only. It does not produce a finished episode, translations, voice tracks, or YouTube uploads.

## Long-form assembly gate

The manual workflow **Uniboby Kid - assemble and validate long-form episode** expects:
- Rendered scene clips in `output/scenes/scene-01.mp4`, etc.
- A complete narration track at `output/audio/narration.wav`
- Optional music at `output/audio/music.wav`
- Optional subtitles at `output/subtitles.srt`

It uses FFmpeg to assemble the scenes and checks that the footage and final export are approximately 30 minutes. It refuses to pad or loop short clips to fake the target duration. The quality report is a technical check, not a child-safety or creative approval.

## Optional video engines\n\nThree external generation options and their real constraints are tracked in [docs/VIDEO-ENGINES.md](docs/VIDEO-ENGINES.md) and [config/video-engines.json](config/video-engines.json). They are documented candidates, not yet integrated or end-to-end validated in this repository.\n\n## Free-only policy

- Core production must use free tools: Blender, FFmpeg and open-source/offline software.
- Hosted AI video services are optional experiments only when their free quota is confirmed. Free quotas, access and queues can change.
- The optional Agnes workflow needs an API key and has not been validated end-to-end; it is not a required dependency.
- Google Cloud Translation and Text-to-Speech are metered services and are deliberately excluded from the free-only scheduled workflow.
- Never add paid credits, subscriptions or billing without the channel owner's explicit approval.
- Never put credentials in source code, commits, logs or artifacts.

## Release schedule and milestones

See [the production roadmap](docs/production-roadmap.md) and [machine-readable release plan](config/release-plan.json). Dates are targets. A video is not scheduled or published automatically just because a date appears in the plan.

## Current limitations — read before expecting an upload

The repository currently has a procedural Unibob Blender preview (4 seconds), story-package generation, localization templates, an experimental short-clip API integration, and a long-form FFmpeg assembly gate.

The following still need to be built and tested: a detailed 30-minute screenplay, 30-minute scene animation/rendering, reliable narration and dialogue, lip-sync, original music and sound effects, subtitle timing, thumbnail generation, full end-to-end quality checks, and the YouTube upload/scheduling integration.

The first 30-minute episode is therefore a **target**, not a guaranteed delivery. Do not publish until the complete file has passed technical, creative, audio, language and child-safety review and the channel owner approves the exact upload.

## Manual actions

- Open **Actions → Uniboby Kid - episode planner → Run workflow** to create a story package immediately.
- Open **Actions → Uniboby Kid - assemble and validate long-form episode → Run workflow** only after the expected scene and audio files exist.
- Open **Actions → Unibob - optional free AI video inserts → Run workflow** only after confirming the provider's current free access and adding the secret safely.

Use original stories and assets that you own or are licensed to use.


## Provider-backed AI video renderer (new)

The manual workflow **DR Unibob Kid - AI long-form video render** now runs a real provider-backed shot-generation loop against the existing reference-locked episode package, downloads each generated shot, concatenates the shots with FFmpeg, and checks the final runtime. It does not loop a short clip to fake the episode.

### Required provider configuration

This is not unlimited or automatically free. Before running it, configure:
- Repository Actions secret `FAL_KEY`
- Repository Actions variable `FAL_VIDEO_MODEL` set to a FAL video model that accepts `prompt` and `duration` and returns `video.url`

Then run **Actions → DR Unibob Kid - AI long-form video render → Run workflow**. The default shot length is 10 seconds (allowed range 5–15). Provider charges/quotas apply. Do not run until the provider model's current input schema, free quota and estimated total cost are confirmed.

### Honest current status

This is the first executable AI video-rendering stage, not yet a complete Flow-equivalent production system. It produces a video-only cut. Narration, dialogue/lip-sync, music, sound effects, subtitles, thumbnail, detailed continuity QA and YouTube upload are not automated by this renderer yet. A successful GitHub workflow is not proof of creative quality or child-safety approval. The channel owner must review and approve the exact final file before publishing.
