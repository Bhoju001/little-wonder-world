#!/usr/bin/env python3
"""Generate one short video shot through Agnes AI Hub.

This is an optional paid-provider adapter. It requires a per-run workflow
approval, an owner-controlled repository variable, and AGNES_API_KEY.
Provider pricing and free quotas can change; review them before enabling.
"""
from __future__ import annotations
import json, os, time, urllib.request, urllib.error
from pathlib import Path

BASE = os.getenv("AGNES_BASE_URL", "https://apihub.agnes-ai.com/v1").rstrip("/")
KEY = os.getenv("AGNES_API_KEY", "")
MODEL = "agnes-video-2.5-flash"
PROMPT = os.getenv("STUDIO_PROMPT", "").strip()
DURATION = os.getenv("STUDIO_DURATION", "5")
RATIO = os.getenv("STUDIO_RATIO", "9:16")
OUT = Path("output/studio")
OUT.mkdir(parents=True, exist_ok=True)

if not KEY:
    raise SystemExit("Missing AGNES_API_KEY.")
if not PROMPT:
    raise SystemExit("Missing STUDIO_PROMPT.")
if DURATION not in {"5", "10"}:
    raise SystemExit("Duration must be 5 or 10 seconds.")
if RATIO not in {"9:16", "16:9", "1:1"}:
    raise SystemExit("Unsupported aspect ratio.")

def api(url: str, method: str = "GET", payload: dict | None = None):
    body = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=body, method=method, headers={
        "Authorization": f"Bearer {KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            raw = response.read()
            return json.loads(raw.decode()) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:1000]
        raise RuntimeError(f"Provider HTTP {exc.code}: {detail}") from None

def nested_dict(data):
    for candidate in (data, data.get("data", {}), data.get("result", {})):
        if isinstance(candidate, dict):
            yield candidate

def main():
    payload = {
        "model": MODEL,
        "prompt": PROMPT,
        "mode": "text",
        "seconds": DURATION,
        "size": "720P",
        "aspect_ratio": RATIO,
        "n": 1,
    }
    created = api(f"{BASE}/videos", "POST", payload)
    job_id = next((str(x.get("video_id") or x.get("id")) for x in nested_dict(created)
                   if x.get("video_id") or x.get("id")), None)
    if not job_id:
        raise RuntimeError("Provider did not return a video job ID.")
    print("Video job submitted; waiting for provider completion.")
    deadline = time.time() + 20 * 60
    video_url = None
    while time.time() < deadline:
        import urllib.parse
        query = urllib.parse.urlencode({"video_id": job_id, "model_name": MODEL})
        status_data = api(f"https://apihub.agnes-ai.com/agnesapi?{query}")
        for obj in nested_dict(status_data):
            state = str(obj.get("status") or obj.get("state") or "").lower()
            video_url = obj.get("url") or obj.get("video_url") or obj.get("download_url")
            if state in {"failed", "error", "cancelled", "canceled"}:
                raise RuntimeError(f"Provider job ended with status: {state}")
        if video_url:
            break
        time.sleep(15)
    if not video_url:
        raise TimeoutError("Timed out waiting for video. Check provider dashboard for job status.")
    req = urllib.request.Request(video_url, headers={"User-Agent": "UnibobStudio/1.0"})
    with urllib.request.urlopen(req, timeout=180) as response:
        video = response.read()
    if len(video) < 10000:
        raise RuntimeError("Provider output was unexpectedly small; refusing to save it as a video.")
    target = OUT / "studio-shot.mp4"
    target.write_bytes(video)
    (OUT / "request.json").write_text(json.dumps({
        "model": MODEL, "duration_seconds": int(DURATION),
        "aspect_ratio": RATIO, "prompt": PROMPT,
        "output_file": str(target), "bytes": len(video),
    }, indent=2), encoding="utf-8")
    print(f"Saved generated shot: {target} ({len(video)} bytes).")

if __name__ == "__main__":
    main()
