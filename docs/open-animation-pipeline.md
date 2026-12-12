# Uniboby Kid: open animation pipeline

This is an independent workflow inspired by the stages of an animation studio (story → storyboard → shots → narration → edit → review). It is not a copy of Creative Claw's private code, models, account, or credit system.

## Honest cost model

There is no legitimate unlimited free hosted AI-video generation. Hosted generators have quotas, queues, rate limits, or paid usage. GitHub Actions also has usage limits. This pipeline avoids per-generation credits by prioritising local/open-source production:

- Blender: 2D Grease Pencil / 3D animation and rendering.
- Krita or Inkscape: hand-painted backgrounds and character artwork.
- FFmpeg: assembly, transitions, audio mix, subtitles and export.
- Piper (where a compatible voice model/license is available): local text-to-speech.
- Python: shot manifest validation, asset checks and assembly automation.
- Optional local image/video models: only on hardware with enough RAM/VRAM; model downloads and compute are not free in electricity or time.

A phone-only workflow cannot realistically render a polished 9-minute anime episode locally. For that, use a capable computer or a hosted service with a clearly stated free quota.

## Pipeline stages

1. Write an original story and shot list in episodes/<episode>/episode.json.
2. Create and approve character sheets, backgrounds and storyboard images.
3. Render each shot to episodes/<episode>/renders/scene-001.mp4, etc.
4. Add narration as episodes/<episode>/audio/narration.wav; optional music as episodes/<episode>/audio/music.wav.
5. Add subtitles as episodes/<episode>/subtitles.srt.
6. Run the manual Build open-source animatic workflow. It validates inputs and uses FFmpeg to assemble the video.
7. Review the exported video for story quality, continuity, audio, subtitles, age suitability, rights and technical issues.
8. Upload manually or use a separately configured YouTube integration only after explicit approval.

## What this workflow does not do

- It does not create finished anime artwork from text prompts.
- It does not provide unlimited GPU/AI generation.
- It does not run continuously after a chat is closed.
- It does not publish to YouTube automatically.
- It does not bypass provider quotas, paid plans, copyright, or access controls.

## Cost-conscious approach

For a 9-minute episode, first produce a low-resolution animatic from still images and narration. Review the complete story before investing time in detailed animation. Reuse original character rigs and backgrounds across episodes, but make each episode's story and shot composition original. Keep a local backup of all source assets.
