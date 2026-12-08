# Uniboby Kid production roadmap

**Pipeline prototype deadline:** 15 December 2026  
**First full episode target:** 31 December 2026  
**Target length:** 30 minutes  
**Timezone:** Asia/Kolkata  
**After launch:** Tuesday and Friday, target 6:00 PM IST

## What must be ready by 15 December

A reproducible, tested pipeline prototype—not a claim that the finished 30-minute episode is already complete:
- 30-minute story and scene breakdown generator
- Reusable Unibob character and scene templates
- Multi-scene rendering with varied camera angles and character actions
- Free/offline narration, dialogue timing and subtitle path where practical
- FFmpeg assembly with music/SFX slots
- Technical checks for duration, decoding, audio presence and synchronization
- One short end-to-end multi-scene test render and clear run instructions

## Daily build targets

| Date | Deliverable |
|---|---|
| 9 Dec | Lock story, learning objective and 30-minute scene outline |
| 10 Dec | Reusable Unibob character/scene templates and scene configuration |
| 11 Dec | Multi-scene rendering, camera/action variation and short render tests |
| 12 Dec | Free/offline narration, dialogue timing and subtitles |
| 13 Dec | FFmpeg assembly, music/SFX slots and technical checks |
| 14 Dec | End-to-end short test, fix blockers and document run steps |
| **15 Dec** | **Pipeline prototype handoff and tested run instructions** |

## After the prototype

| Target date | Deliverable |
|---|---|
| 28 Dec | Full-duration 30-minute render test and technical quality checks |
| 30 Dec | Final review, thumbnail, metadata and upload package |
| 31 Dec | Target first 30-minute episode upload, only after approval |

## Twice-weekly release targets

After launch, target Tuesday and Friday releases at 6:00 PM India time. Initial target dates: 5 Jan, 8 Jan, 12 Jan and 15 Jan 2027. Dates are targets, not automatic public uploads.

## Free-only policy

- Core workflow must not depend on paid APIs, subscriptions or paid credits.
- Use Blender, FFmpeg and open-source/offline tools for the main production path.
- Hosted free generators are optional short-shot sources only; free quotas, access and queues can change.
- Never expose API keys in source code, logs or artifacts.
- Do not publish unreviewed translations or synthetic narration.

## Release gate

A release candidate must pass all of these checks:
- Video is approximately 30 minutes and decodes successfully.
- Audio is present, audible and synchronized.
- No missing scenes, black gaps, broken frames or unintended silence.
- Subtitles match the selected language and spoken content.
- Content is age-appropriate for children ages 2–5.
- Thumbnail, title, description and language metadata are ready.
- The channel owner explicitly approves the exact final video and publication time.

**Current state:** the repository has story-package generation, localization templates, an experimental optional AI-insert script, a 4-second Blender preview and a long-form assembly gate. It does not yet render a finished 30-minute episode. The 15 December commitment is for a tested pipeline prototype; the 31 December full episode remains a separate target.
