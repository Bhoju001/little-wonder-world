# Unibob Studio — production pack

The Episode Builder in `index.html` creates a local JSON blueprint with story brief, audience, target runtime, character continuity and scene prompts. Use **Export project JSON** to save it.

To build the production files:

1. Add the export to the repository, for example `studio/projects/episode-01/project.json`.
2. Open **Actions → Unibob Studio - build production pack → Run workflow**.
3. Enter that JSON path.
4. Download the `unibob-production-pack` artifact.

The pack includes `manifest.json`, `scene-prompts.md`, `narration-draft.md`, an empty `subtitles-draft.srt`, and folders for real scene clips and audio. This does not generate media or upload to YouTube. The FFmpeg assembler still requires real scene MP4s totaling the target runtime and a complete narration WAV. Human review is mandatory.
