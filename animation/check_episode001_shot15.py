#!/usr/bin/env python3
"""Strict FFprobe quality gate for the Episode 001 Shot 15 deliverable."""
import json
import subprocess
import sys

EXPECTED_WIDTH = 1280
EXPECTED_HEIGHT = 720
EXPECTED_FPS = "12/1"
EXPECTED_DURATION = 8.0
TOLERANCE_SECONDS = 0.25


def probe(path):
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", path
    ], text=True)
    return json.loads(raw)


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: check_episode001_shot15.py OUTPUT.mp4")
    path = sys.argv[1]
    data = probe(path)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    assert video is not None, "missing video stream"
    assert audio is not None, "missing audio stream"
    assert video.get("width") == EXPECTED_WIDTH, f"width must be {EXPECTED_WIDTH}"
    assert video.get("height") == EXPECTED_HEIGHT, f"height must be {EXPECTED_HEIGHT}"
    assert video.get("avg_frame_rate") == EXPECTED_FPS, f"frame rate must be {EXPECTED_FPS}"
    duration = float(data["format"]["duration"])
    assert abs(duration - EXPECTED_DURATION) <= TOLERANCE_SECONDS, (
        f"duration {duration:.3f}s outside {EXPECTED_DURATION}±{TOLERANCE_SECONDS}s"
    )
    assert audio.get("codec_name") == "aac", "audio must be AAC"
    assert int(audio.get("sample_rate", 0)) == 44100, "audio sample rate must be 44100 Hz"
    assert int(audio.get("channels", 0)) == 1, "audio must be mono"
    video_duration = float(video.get("duration", duration))
    audio_duration = float(audio.get("duration", duration))
    assert video_duration > 0, "video stream duration must be positive"
    assert audio_duration > 0, "audio stream duration must be positive"
    av_delta = abs(video_duration - audio_duration)
    assert av_delta <= 0.10, f"audio/video duration mismatch: {av_delta:.3f}s"
    print(
        f"PASS: {path}: {duration:.3f}s, "
        f"{video['width']}x{video['height']} @ {video['avg_frame_rate']}, "
        f"AAC {audio['sample_rate']}Hz mono"
    )


if __name__ == "__main__":
    main()
