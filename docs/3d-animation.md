# Mr Unibob Kid — 3D animation preview

This repository now contains a first procedural Blender scene for an original mascot called **Unibob**.

## What the first preview contains

- A rounded golden mascot with expressive eyes, a smile, a small orange tuft, blue overalls, arms and shoes.
- A simple colourful garden set with flowers, bushes and clouds.
- Soft area lighting, an orthographic camera and a short looping bob/wave animation.
- A 4-second, 24 fps H.264 MP4 preview plus an editable Blender `.blend` scene.

This is a **starter animation**, not yet a finished preschool episode. The mascot is built from procedural primitive shapes so the design can be revised without downloading external models.

## Render it from an Android phone

1. Open the repository in Chrome: https://github.com/Bhoju001/little-wonder-world
2. Open **Actions**.
3. Select **Mr Unibob Kid - 3D animation preview**.
4. Tap **Run workflow**, select 720p (or 480p for a lighter first test), and run it.
5. When the run finishes successfully, open the run's **Artifacts** section and download `mr-unibob-kid-3d-preview`.

The artifact contains the MP4 and editable `.blend` project.

## Cost and limitations

- This preview uses Blender and FFmpeg installed on a GitHub-hosted runner; it does not call a paid AI image or video API.
- GitHub Actions usage limits and availability still apply. The first render is intentionally short and modest in resolution.
- This is not yet the full production system: no lip-sync, dialogue-driven acting, detailed rig, music, sound effects, subtitles, multi-scene story assembly, or YouTube upload is included.
- Do not treat the generated preview as publish-ready. Check character consistency, motion, audio, and child-safety before publishing.

## Next production milestones

1. Replace primitive geometry with a polished, rigged, reusable Unibob character.
2. Add reusable sets and scene descriptions driven by episode JSON.
3. Add facial expressions, mouth shapes and dialogue timing for lip-sync.
4. Assemble multiple scenes, captions, music and sound effects into a complete episode.
5. Add human review gates before any publishing.
