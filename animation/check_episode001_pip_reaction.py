#!/usr/bin/env python3
"""Strict artifact gate for the standalone Episode 001 Pip reaction insert.

Checks the actual rendered MP4, source WAV, full frame sequence and selected
keyframe. Uses only Python's standard library plus the FFprobe executable
already installed by the GitHub Actions render workflow.
"""
from pathlib import Path
import json
import subprocess
import wave

ROOT = Path("output/episode001-pip-reaction")
VIDEO = ROOT / "pip-reaction.mp4"
WAV = ROOT / "pip-reaction-shimmer.wav"
KEYFRAME = ROOT / "reaction-keyframe.png"
EXPECTED_FRAMES = 84
EXPECTED_SECONDS = 7.0
TOLERANCE = 0.25


def fail(message):
    raise SystemExit(f"Pip reaction QC FAILED: {message}")


def main():
    for path in (VIDEO, WAV, KEYFRAME):
        if not path.is_file() or path.stat().st_size == 0:
            fail(f"missing or empty artifact: {path}")

    frames = sorted(ROOT.glob("frame_*.png"))
    if len(frames) != EXPECTED_FRAMES:
        fail(f"expected {EXPECTED_FRAMES} PNG frames, found {len(frames)}")
    if frames[0].name != "frame_0000.png" or frames[-1].name != "frame_0083.png":
        fail("frame sequence does not cover frame_0000 through frame_0083")
    if KEYFRAME.read_bytes() != (ROOT / "frame_0042.png").read_bytes():
        fail("reaction-keyframe.png is not the exact authored frame_0042")

    with wave.open(str(WAV), "rb") as audio:
        if audio.getnchannels() != 1 or audio.getframerate() != 44100:
            fail(f"WAV must be mono/44100 Hz; got {audio.getnchannels()}ch/{audio.getframerate()}Hz")
        wav_duration = audio.getnframes() / audio.getframerate()
        if abs(wav_duration - EXPECTED_SECONDS) > 0.01:
            fail(f"WAV duration is {wav_duration:.3f}s, expected 7.000s")

    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate,sample_rate,channels,duration",
        "-of", "json", str(VIDEO)
    ], text=True)
    data = json.loads(raw)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if video is None or audio is None:
        fail("MP4 must contain both video and audio streams")
    if (video.get("codec_name") != "h264" or video.get("width") != 1280
            or video.get("height") != 720 or video.get("avg_frame_rate") != "12/1"):
        fail(f"unexpected video stream metadata: {video}")
    if (audio.get("codec_name") != "aac" or audio.get("sample_rate") != "44100"
            or audio.get("channels") != 1):
        fail(f"unexpected audio stream metadata: {audio}")
    video_duration = float(data.get("format", {}).get("duration", 0))
    audio_duration = float(audio.get("duration", 0))
    if abs(video_duration - EXPECTED_SECONDS) > TOLERANCE:
        fail(f"MP4 duration is {video_duration:.3f}s, expected 7.000s")
    if abs(audio_duration - wav_duration) > TOLERANCE:
        fail(f"muxed audio duration {audio_duration:.3f}s differs from WAV {wav_duration:.3f}s")
    print(
        "Pip reaction QC PASSED: 84 frames; H.264 1280x720 at 12fps; "
        f"AAC mono 44.1kHz; video={video_duration:.3f}s; audio={audio_duration:.3f}s; "
        "keyframe and WAV verified."
    )


if __name__ == "__main__":
    main()
