#!/usr/bin/env python3
"""Provider-backed long-form episode renderer.

Requires FAL_KEY and FAL_VIDEO_MODEL. The model is configurable because video
provider input schemas and clip limits differ. Each scene is expanded into
short, independently generated shots; no clip is looped to fake runtime.
"""
from __future__ import annotations
import json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "output/game-style/episode.json"
OUT = ROOT / "output/render"
SHOTS = OUT / "shots"
OUT.mkdir(parents=True, exist_ok=True)
SHOTS.mkdir(parents=True, exist_ok=True)

def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    raise SystemExit(2)

def run(cmd):
    subprocess.run(cmd, check=True)

def main():
    if not SPEC.exists():
        fail("Missing output/game-style/episode.json. Run the story-package workflow first.")
    key = os.getenv("FAL_KEY")
    model = os.getenv("FAL_VIDEO_MODEL")
    if not key or not model:
        fail("Set repository Actions secrets FAL_KEY and FAL_VIDEO_MODEL. No paid provider is called without these.")
    try:
        import fal_client
    except ImportError:
        fail("fal-client is missing; install requirements-pipeline.txt.")
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    style = spec["visual_style"]["continuity"]
    # Hard spending gate: estimate the entire episode before the first provider call.
    approved = os.getenv("APPROVE_PAID_GENERATION", "false").lower() == "true"
    enabled = os.getenv("STUDIO_ALLOW_PAID_GENERATION", "false").lower() == "true"
    try:
        ceiling_usd = float(os.getenv("STUDIO_MAX_JOB_USD", "0.50"))
        rate_usd_per_second = float(os.getenv("FAL_ESTIMATED_USD_PER_SECOND", "0.10"))
    except ValueError:
        fail("Budget variables must be valid numbers.")
    total_seconds = int(spec.get("target_duration_seconds", sum(int(s.get("seconds", 0)) for s in spec["scenes"])))
    estimate_usd = total_seconds * rate_usd_per_second
    if not approved or not enabled:
        fail("Paid generation blocked. Enable STUDIO_ALLOW_PAID_GENERATION and explicitly approve this workflow run.")
    if ceiling_usd <= 0 or rate_usd_per_second <= 0:
        fail("A positive job budget and per-second model estimate are required.")
    if estimate_usd > ceiling_usd:
        fail(f"Budget check stopped before any provider call: estimated ${estimate_usd:.2f} exceeds the per-job cap of ${ceiling_usd:.2f}.")
    print(f"Preflight passed: estimated provider cost ${estimate_usd:.2f}; cap ${ceiling_usd:.2f}.")
    max_seconds = int(os.getenv("SHOT_SECONDS", "5"))
    if not 5 <= max_seconds <= 15:
        fail("SHOT_SECONDS must be 5–15 seconds for this pipeline.")
    manifest = []
    for scene in spec["scenes"]:
        remaining = int(scene["seconds"])
        index = 1
        while remaining > 0:
            duration = min(max_seconds, remaining)
            prompt = (
                f"{style} Keep the exact same character, clothes, proportions, "
                f"materials, lighting and location. Scene: {scene['name']}. "
                f"Action: {scene['action']} Cinematic third-person game camera, "
                f"continuous natural movement, no text, no logos. Shot {index} "
                f"of this scene; vary camera framing while preserving continuity."
            )
            print(f"Generating scene {scene['id']} shot {index} ({duration}s) with {model}")
            result = fal_client.subscribe(model, arguments={"prompt": prompt, "duration": str(duration), "resolution": "720p"})
            video = result.get("video", {}) if isinstance(result, dict) else {}
            url = video.get("url") or result.get("video_url")
            if not url:
                fail(f"Provider response for scene {scene['id']} did not contain video.url: {result}")
            target = SHOTS / f"scene-{scene['id']}-shot-{index:02d}.mp4"
            run(["ffmpeg", "-y", "-i", url, "-c", "copy", str(target)])
            manifest.append({"scene": scene["id"], "shot": index, "seconds": duration, "file": str(target.relative_to(ROOT))})
            remaining -= duration
            index += 1
    manifest_path = OUT / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    concat = OUT / "concat.txt"
    concat.write_text("".join(f"file '{Path(x['file']).resolve()}'\\n" for x in manifest), encoding="utf-8")
    final = OUT / "episode-video-only.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(final)])
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(final)], text=True)
    actual = float(probe.strip())
    expected = int(spec["target_duration_seconds"])
    if abs(actual - expected) > max(5, expected * 0.02):
        fail(f"Duration check failed: got {actual:.1f}s, expected {expected}s")
    print(f"Rendered {final} ({actual:.1f}s). This is video-only; narration, music, captions and creative review remain separate gates.")

if __name__ == "__main__":
    main()
