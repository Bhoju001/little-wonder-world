# Uniboby Kid

An original, free-first animated-story project.

## Current creative direction
- Brand: **Uniboby Kid**
- Main character: **Unibob**
- Audience: children and young teens, ages **2–15** (each episode must be age-appropriate and labelled)
- Visual direction: original **2D watercolor-anime** atmosphere, expressive characters, soft painted landscapes and gentle cinematic movement
- Story language: English first; localization is a later stage
- Release target: **two episodes per month**
- Budget: free/open-source tools only; no paid credits or subscriptions without explicit owner approval

This direction supersedes the earlier 3D preschool-only / twice-weekly plan.

## 2D animation prototype
The new prototype is documented in [2D watercolor animation](docs/2d-watercolor-animation.md).

- animation/render_2d_watercolor.py creates a short original animated garden scene with character bobbing, walking steps, waving, blinking, drifting clouds and stable paper texture.
- .github/workflows/render-2d-watercolor.yml renders PNG frames, encodes an MP4 with FFmpeg, checks the export and uploads a GitHub Actions artifact.
- To render it: Actions → **Uniboby Kid - 2D watercolor animation prototype** → Run workflow.

This is a first motion prototype, not a complete episode or a production-grade character rig.

## Existing project components
- animation/create_unibob_scene.py: earlier procedural 3D mascot preview.
- scripts/generate_episode.py: story-package generation.
- scripts/localize_episode.py: localization templates/workflow.
- scripts/assemble_episode.py: FFmpeg long-form assembly gate. It requires actual scene clips and narration; it does not create animation or voices.
- .github/workflows/episode-planner.yml: story planning only.
- .github/workflows/assemble-episode.yml: manual assembly/validation only.

## Next production milestones
1. Review the 2D prototype visually and refine Unibob's model sheet.
2. Build reusable character poses, expression sheets, backgrounds and scene templates.
3. Add dialogue, lip-sync, narration and sound design.
4. Create a complete storyboard and short pilot story.
5. Add subtitles, thumbnail, technical checks and child-safety/creative review.
6. Publish only after the owner approves the exact final video.

## Publishing and safety
No workflow in this repository should be treated as proof that a finished episode has been uploaded or scheduled. YouTube publishing is not implemented here. Every release needs full technical, creative, audio, language and age-appropriateness review and explicit owner approval.

Use original stories and assets you own or are licensed to use. Do not imitate a specific copyrighted character, film, studio or soundtrack.
