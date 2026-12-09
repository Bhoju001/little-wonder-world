# 2D watercolor animation prototype

## Direction
The current production direction supersedes the older 3D preschool-only plan:
- Audience: children and young teens, ages 2–15; individual stories must be age-appropriate and clearly labelled.
- Visual direction: original hand-painted watercolor-anime atmosphere, soft natural colors, expressive faces and gentle cinematic camera language. This is an original look, not a recreation of any studio or copyrighted film.
- Cadence target: two episodes per month.
- Budget: free/open-source tools only; no paid API or credits.

## What is implemented in this prototype
- `animation/render_2d_watercolor.py` draws a short original Unibob garden sequence with a layered landscape, drifting cloud, walking/bobbing motion, alternating feet, waving arm, blinking and a stable paper/pigment texture.
- `.github/workflows/render-2d-watercolor.yml` renders numbered frames, encodes an MP4 with FFmpeg, verifies that the file exists, and uploads the preview and frames as a GitHub Actions artifact.
- The renderer uses Pillow and FFmpeg; it does not require an AI video API, subscription, or external copyrighted assets.

## Run locally
Install Python 3.11+, Pillow and FFmpeg, then:

```bash
python -m pip install pillow
python animation/render_2d_watercolor.py --out output/2d-preview --seconds 12 --fps 12
ffmpeg -y -framerate 12 -i output/2d-preview/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -movflags +faststart output/uniboby-2d-preview.mp4
```

## Run in GitHub
Open Actions → **Uniboby Kid - 2D watercolor animation prototype** → Run workflow. The default render is 12 seconds at 12 fps. The workflow stores the MP4 and individual frames as an artifact for 14 days.

## Important limitations
This is a procedural 2D motion prototype, not a completed hand-drawn anime episode. It currently has one character and one garden setup. It does not yet provide a production-grade skeletal rig, phoneme lip-sync, dialogue, multilingual voice tracks, a complete storyboard, long-form scene library, music, subtitles, thumbnail, child-safety review or YouTube upload. The preview must be visually inspected before it is used as a quality reference. Do not describe this workflow as automatic publishing.
