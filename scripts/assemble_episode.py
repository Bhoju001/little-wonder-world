#!/usr/bin/env python3
"""Assemble a reviewed long-form episode from rendered scene clips and audio.

Expected inputs:
  output/scenes/scene-01.mp4 ... scene-30.mp4 (or more)
  output/audio/narration.wav
Optional:
  output/audio/music.wav
  output/subtitles.srt

This does not generate animation, voices, translations or upload to YouTube.
"""
from pathlib import Path
import json
import shutil
import subprocess
import sys

ROOT = Path("output")
SCENES = ROOT / "scenes"
AUDIO = ROOT / "audio"
TARGET_SECONDS = int(__import__("os")..getenv("TARGET_DURATION_SECONDS", "1800"))
TOLERANCE_SECONDS = int(__import__("os").getenv("DURATION_TOLERANCE_SECONDS", "60"))
OUT = ROOT / "final" / "uniboby-kid-episode.mp4"


def run(args):
    subprocess.run(args, check=True)


def duration(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        check=True, capture_output=True, text=True)
    return float(result.stdout.strip())


def main():
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit("FFmpeg and ffprobe are required.")
    clips = sorted(SCENES.glob("scene-*.mp4"))
    if not clips:
        raise SystemExit("No scene clips found in output/scenes/.")
    narration = AUDIO / "narration.wav"
    if not narration.is_file():
        raise SystemExit("Missing output/audio/narration.wav.")
    durations = [duration(p) for p in clips]
    video_total = sum(durations)
    if abs(video_total - TARGET_SECONDS) > TOLERANCE_SECONDS:
        raise SystemExit(
            f"Scene footage totals {video_total:.1f}s; target is "
            f"{TARGET_SECONDS}s ± {TOLERANCE_SECONDS}s. Refusing to pad or loop clips.")
    if duration(narration) < TARGET_SECONDS - TOLERANCE_SECONDS:
        raise SystemExit("Narration is shorter than the episode; refusing to stretch or loop it.")
    ROOT.mkdir(exist_ok=True)
    work = ROOT / "final"
    work.mkdir(parents=True, exist_ok=True)
    concat_file = work / "scene-list.txt"
    concat_file.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in clips), encoding="utf-8")
    music = AUDIO / "music.wav"
    subtitles = ROOT / "subtitles.srt"
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
           "-i", str(narration)]
    has_music = music.is_file()
    has_subs = subtitles.is_file()
    if has_music:
        cmd += ["-i", str(music)]
    if has_subs:
        cmd += ["-i", str(subtitles)]
    cmd += ["-map", "0:v:0"]
    if has_music:
        cmd += ["-filter_complex",
                "[1:a]volume=1.0[narr];[2:a]volume=0.18[music];"
                "[narr][music]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                "-map", "[aout]"]
    else:
        cmd += ["-map", "1:a:0"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k"]
    if has_subs:
        subtitle_index = 3 if has_music else 2
        cmd += ["-map", f"{subtitle_index}:0", "-c:s", "mov_text"]
    cmd += ["-t", str(TARGET_SECONDS), "-movflags", "+faststart", str(OUT)]
    run(cmd)
    final_duration = duration(OUT)
    if abs(final_duration - TARGET_SECONDS) > TOLERANCE_SECONDS:
        raise SystemExit(f"Final MP4 duration check failed: {final_duration:.1f}s.")
    report = {
        "output": str(OUT), "scene_count": len(clips),
        "scene_durations_seconds": [round(x, 2) for x in durations],
        "video_duration_seconds": round(video_total, 2),
        "final_duration_seconds": round(final_duration, 2),
        "target_duration_seconds": TARGET_SECONDS,
        "narration_duration_seconds": round(duration(narration), 2),
        "music_included": has_music, "subtitles_included": has_subs,
        "publish_ready": False,
        "note": "Technical assembly passed; visual, audio, subtitle and child-safety human review still required."
    }
    (work / "quality-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print(f"FFmpeg command failed with exit code {exc.returncode}", file=sys.stderr)
        sys.exit(exc.returncode or 1)
