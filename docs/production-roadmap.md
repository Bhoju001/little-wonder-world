# Uniboby Kid production roadmap

**First episode target:** 31 December 2026  
**Target length:** 30 minutes  
**Timezone:** Asia/Kolkata  
**After launch:** Tuesday and Friday, target 6:00 PM IST

This is a delivery plan, not a claim that the production pipeline is already complete. The current repository has a story-package generator, localization templates, an experimental optional AI-insert script, and a four-second Blender preview. It does not yet render a finished 30-minute episode.

## Milestones

| Target date | Deliverable |
|---|---|
| 10 Dec | Lock story, learning goal and 30-minute scene outline |
| 14 Dec | Reusable Unibob character and multi-scene animation templates |
| 18 Dec | English narration, dialogue timing and subtitle pipeline |
| 22 Dec | Music/SFX and FFmpeg assembly |
| 25 Dec | Test optional free AI inserts; retain offline fallback |
| 28 Dec | Full-duration render test and automated technical checks |
| 30 Dec | Final review, thumbnail, metadata and upload package |
| 31 Dec | Target first upload, only after approval |

## Twice-weekly release targets

After the first episode, target Tuesday and Friday releases at 6:00 PM India time. Initial target dates: 5 Jan, 8 Jan, 12 Jan and 15 Jan 2027. Keep the schedule flexible if a video fails quality checks.

## Free-only production policy

- Core workflow must not depend on paid APIs, subscriptions, or paid credits.
- Use Blender and FFmpeg for the main render and assembly.
- Treat hosted free video generators as optional short-shot sources only; quotas and availability can change.
- Use offline/open-source narration, translation and subtitle tools where practical.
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

**Important:** the current 4-second Blender render is only a technical preview. The episode planner creates a storyboard and localization templates; it does not yet create a finished 30-minute video. This roadmap does not guarantee the deadline.
