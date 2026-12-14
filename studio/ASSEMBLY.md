# Unibob Studio — episode assembly

The assembly workflow combines real scene clips and narration supplied in the
repository. It does not create missing footage, extend clips, or publish to
YouTube.

## Required project folder

Create a folder under `studio/assets/`, for example `studio/assets/episode-01/`:

```text
studio/assets/episode-01/
  manifest.json
  scenes/
    scene-01.mp4
    scene-02.mp4
  audio/
    narration.wav
    music.wav       (optional)
  subtitles.srt    (optional)
```

Example `manifest.json`:

```json
{
  "title": "The Fox and the Hidden Signal",
  "scenes": ["scene-01.mp4", "scene-02.mp4"]
}
```

The scene clips must already total the selected episode duration (within a
20-second tolerance). Narration must cover approximately the full episode.
This workflow deliberately refuses to loop or pad short media.

## Run it

1. Commit the project folder and its media files to the repository.
2. Open **Actions → Unibob Studio - assemble episode → Run workflow**.
3. Enter the project folder name (for example, `episode-01`).
4. Choose the expected duration.
5. Download the generated MP4 and quality report from the workflow artifact.
6. Watch and review the complete episode. Technical assembly is not approval
   for child-directed publishing.

GitHub repository file uploads may be inconvenient for large MP4s on a phone.
This workflow currently reads assets committed to the repository; it does not
yet have cloud upload/storage integration.

## Scope and safety

- No paid AI calls are made by this assembly workflow.
- No YouTube upload or publication is performed.
- Music is mixed at a conservative 16% volume relative to narration.
- Subtitles are muxed as a selectable MP4 text track when supplied.
- The quality report always marks `publish_ready: false`.
