#!/usr/bin/env python3
"""Agnes cloud-video renderer for the DR Unibob Kid episode package.

The preview mode generates one short clip. Full mode expands each planned scene
into 4–12 second clips, polls Agnes asynchronously, downloads outputs, and joins
them with FFmpeg. Access, quotas, queue availability and pricing depend on the Agnes account.
"""
from __future__ import annotations
import json
import os
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import requests

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "output/game-style/episode.json"
OUT = ROOT / "output/render-agnes"
SHOTS = OUT / "shots"
BASE = "https://apihub.agnes-ai.com"
MODEL = "agnes-video-2.5-flash"
HEADERS = {"Authorization": f"Bearer {os.getenv('AGNES_API_KEY', '')}"}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)

def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(2)

def balanced_durations(total: int, preferred: int) -> list[int]:
    count = (total + preferred - 1) // preferred
    while count > 1 and total // count < 4:
        count -= 1
    base, extra = divmod(total, count)
    values = [base + (1 if i < extra else 0) for i in range(count)]
    if any(v < 4 or v > 12 for v in values):
        fail(f"Cannot split {total}s into Agnes 4–12s clips.")
    return values

def submit(prompt: str, seconds: int) -> str:
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "mode": "text",
        "seconds": str(seconds),
        "size": "720P",
        "aspect_ratio": "16:9",
    }
    for attempt in range(20):
        response = SESSION.post(f"{BASE}/v1/videos", json=payload, timeout=90)
        if response.status_code == 503 and "video_queue_full" in response.text:
            wait = min(90, 15 + attempt * 5)
            print(f"Agnes shared queue is full; retrying in {wait}s ({attempt + 1}/20).")
            time.sleep(wait)
            continue
        if response.status_code in (429, 500, 502, 503, 504):
            wait = min(90, 15 + attempt * 5)
            print(f"Temporary Agnes error {response.status_code}; retrying in {wait}s.")
            time.sleep(wait)
            continue
        response.raise_for_status()
        data = response.json()
        task_id = data.get("video_id") or data.get("task_id") or data.get("id")
        if not task_id:
            fail(f"Agnes did not return a task id: {data}")
        return str(task_id)
    fail("Agnes queue remained unavailable after repeated free retries.")

def wait_for_video(task_id: str) -> str:
    deadline = time.time() + 15 * 60
    while time.time() < deadline:
        response = SESSION.get(
            f"{BASE}/agnesapi",
            params={"video_id": task_id, "model_name": MODEL},
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        status = str(data.get("status", "")).lower()
        if status in ("completed", "succeeded", "success"):
            url = data.get("url") or data.get("video_url")
            if not url:
                fail(f"Agnes marked task completed without video_url: {data}")
            return url
        if status in ("failed", "error", "cancelled", "canceled"):
            fail(f"Agnes task {task_id} failed: {data.get('error') or data}")
        print(f"Agnes task {task_id}: {status or 'waiting'} ({data.get('progress', '...')})")
        time.sleep(25)
    fail(f"Agnes task {task_id} exceeded the 15-minute upstream task window.")

def download(url: str, target: Path) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https":
        fail("Agnes returned a non-HTTPS video URL; refusing download.")
    with requests.get(url, stream=True, timeout=(30, 180)) as response:
        response.raise_for_status()
        with target.open("wb") as output:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    output.write(chunk)
    if not target.exists() or target.stat().st_size < 1024:
        fail(f"Downloaded clip is empty or too small: {target}")

def main() -> None:
    if not os.getenv("AGNES_API_KEY"):
        fail("Add AGNES_API_KEY as a GitHub Actions repository secret. Do not paste it into source code.")
    if not SPEC.exists():
        fail("Episode plan is missing; run scripts/create_game_story.py first.")
    import subprocess
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    continuity = spec["visual_style"]["continuity"]
    visual_style = spec["visual_style"]["render"]
    preview = os.getenv("GENERATION_MODE", "preview") != "full"
    preferred = int(os.getenv("SHOT_SECONDS", "12"))
    if not 4 <= preferred <= 12:
        fail("SHOT_SECONDS must be between 4 and 12.")
    scenes = spec["scenes"][:1] if preview else spec["scenes"]
    SHOTS.mkdir(parents=True, exist_ok=True)
    manifest = []
    shot_number = 0
    for scene in scenes:
        durations = [5] if preview else balanced_durations(int(scene["seconds"]), preferred)
        for local_index, duration in enumerate(durations, 1):
            shot_number += 1
            prompt = (
                f"{visual_style}. CHARACTER AND WORLD CONTINUITY: {continuity}. "
                f"Scene: {scene['name']}. Action: {scene['action']} "
                f"Purpose: {scene.get('purpose', 'story progression')}. "
                f"Shot {local_index} of this scene. Keep the same avatar identity, "
                f"clothing, proportions, materials, environment and lighting. "
                "Natural readable movement, stable geometry, cinematic game camera, "
                "no captions, no logos, no watermark, no scene transition."
            )
            target = SHOTS / f"shot-{shot_number:03d}.mp4"
            print(f"Submitting Agnes clip {shot_number}: {scene['name']} ({duration}s)")
            task_id = submit(prompt, duration)
            video_url = wait_for_video(task_id)
            download(video_url, target)
            manifest.append({
                "task_id": task_id,
                "scene_id": scene["id"],
                "scene": scene["name"],
                "seconds_requested": duration,
                "file": str(target.relative_to(ROOT)),
            })
            (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    if not manifest:
        fail("No clips were generated.")
    concat = OUT / "concat.txt"
    concat.write_text(
        "".join(f"file '{(ROOT / item['file']).resolve()}'\n" for item in manifest),
        encoding="utf-8",
    )
    final = OUT / ("preview.mp4" if preview else "episode-video-only.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-an", "-movflags", "+faststart", str(final)
    ], check=True)
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(final)
    ], text=True)
    print(f"Created {final} ({float(probe.strip()):.1f}s).")
    if not preview:
        print("This is a silent video assembly. Narration, subtitles, music, continuity review and YouTube publishing are separate steps.")

if __name__ == "__main__":
    main()
