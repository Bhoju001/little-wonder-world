#!/usr/bin/env python3
"""Generate short optional AI video inserts for the latest Unibob storyboard.

Uses Agnes Video 2.5 Flash when AGNES_API_KEY is configured. This is an
experimental shot generator, not a 30-minute episode renderer. The provider
currently offers short clips; free access, limits, and queue availability can
change. Never send paid model IDs from this script.
"""
from __future__ import annotations
import json, os, sys, time, urllib.request, urllib.error
from pathlib import Path
from urllib.parse import urlencode

BASE = os.getenv("AGNES_BASE_URL", "https://apihub.agnes-ai.com/v1").rstrip("/")
KEY = os.getenv("AGNES_API_KEY", "")
MODEL = "agnes-video-2.5-flash"
OUT = Path("output/ai_clips")
OUT.mkdir(parents=True, exist_ok=True)

if not KEY:
    raise SystemExit("Missing AGNES_API_KEY. Add it as a GitHub Actions repository secret.")

def request(url: str, method: str = "GET", payload: dict | None = None, timeout: int = 90):
    body = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=body, method=method, headers={
        "Authorization": f"Bearer {KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            raw = res.read()
            return json.loads(raw.decode("utf-8")) if raw else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:1200]
        # Do not print request headers or secrets.
        raise RuntimeError(f"Agnes API HTTP {e.code}: {detail}") from None

def latest_episode() -> dict:
    candidates = sorted(Path("output").glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    candidates = [p for p in candidates if p.parent == Path("output")]
    if not candidates:
        raise SystemExit("No episode JSON found. Run scripts/generate_episode.py first.")
    return json.loads(candidates[0].read_text(encoding="utf-8"))

def extract_video_id(data: dict) -> str | None:
    for obj in (data, data.get("data", {}), data.get("result", {})):
        if isinstance(obj, dict):
            value = obj.get("video_id") or obj.get("id")
            if value:
                return str(value)
    return None

def extract_status(data: dict):
    obj = data.get("data") if isinstance(data.get("data"), dict) else data
    if not isinstance(obj, dict):
        return "", None
    status = str(obj.get("status") or obj.get("state") or "").lower()
    url = obj.get("url") or obj.get("video_url") or obj.get("download_url")
    return status, url

def generate_one(index: int, title: str, scene: dict):
    scene_name = str(scene.get("scene", f"Scene {index}"))
    direction = str(scene.get("visual_direction", scene.get("description", "")))
    prompt = (
        "Preschool 3D cartoon animation for ages 2 to 5. Original friendly "
        "golden-yellow round mascot Unibob with big kind eyes and blue overalls. "
        "Keep the same character design, cheerful soft colours, gentle safe action, "
        "clear readable staging, smooth simple motion, no text, no logos. "
        f"Episode: {title}. Scene: {scene_name}. Action: {direction}"
    )
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "mode": "text",
        "seconds": "5",
        "size": "720P",
        "aspect_ratio": "16:9",
        "n": 1,
    }
    # Bounded retries for transient queue/server responses only.
    created = None
    for attempt in range(4):
        try:
            created = request(f"{BASE}/videos", "POST", payload)
            break
        except RuntimeError as exc:
            if not any(code in str(exc) for code in ("HTTP 408", "HTTP 429", "HTTP 500", "HTTP 502", "HTTP 503", "HTTP 504")) or attempt == 3:
                raise
            wait = min(90, 15 * (2 ** attempt))
            print(f"Temporary provider issue for {scene_name}; retrying in {wait}s.")
            time.sleep(wait)
    video_id = extract_video_id(created or {})
    if not video_id:
        raise RuntimeError(f"No video_id returned for {scene_name}; provider response did not create a pollable job.")
    print(f"Submitted {scene_name}; job id received.")
    deadline = time.time() + 20 * 60
    result_url = None
    while time.time() < deadline:
        query = urlencode({"video_id": video_id, "model_name": MODEL})
        status_data = request(f"https://apihub.agnes-ai.com/agnesapi?{query}")
        status, result_url = extract_status(status_data)
        if result_url and (status in ("completed", "complete", "succeeded", "success", "finished") or not status):
            break
        if status in ("failed", "error", "cancelled", "canceled"):
            raise RuntimeError(f"Provider marked {scene_name} as {status}.")
        time.sleep(15)
    if not result_url:
        raise RuntimeError(f"Timed out waiting for {scene_name}; job id {video_id} may still be processing.")
    req = urllib.request.Request(result_url, headers={"User-Agent": "UnibobyKid-episode-builder/1.0"})
    with urllib.request.urlopen(req, timeout=180) as res:
        video_bytes = res.read()
    if len(video_bytes) < 10_000:
        raise RuntimeError(f"Downloaded file for {scene_name} is unexpectedly small.")
    target = OUT / f"scene-{index:02d}.mp4"
    target.write_bytes(video_bytes)
    print(f"Saved {target} ({len(video_bytes)} bytes).")

def main():
    episode = latest_episode()
    scenes = episode.get("scenes", [])
    if not scenes:
        raise SystemExit("Episode storyboard has no scenes.")
    print(f"Generating up to {len(scenes)} short AI insert clips for: {episode.get('title','Unibob episode')}")
    for index, scene in enumerate(scenes, 1):
        generate_one(index, episode.get("title", "Unibob"), scene)
        # Stay conservative with the shared free provider queue.
        time.sleep(60)
    print("AI insert generation finished. These short clips still need editing into the full episode.")

if __name__ == "__main__":
    main()
