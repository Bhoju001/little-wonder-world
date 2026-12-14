#!/usr/bin/env python3
"""Assemble a reviewed Unibob Studio episode from supplied scene clips.

Input layout:
  studio/assets/<project>/manifest.json
  studio/assets/<project>/scenes/scene-01.mp4 ...
  studio/assets/<project>/audio/narration.wav
Optional:
  studio/assets/<project>/audio/music.wav
  studio/assets/<project>/subtitles.srt

No clip looping, speed stretching, or silent padding is allowed.
"""
from __future__ import annotations
import argparse, json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run(args):
    subprocess.run(args, check=True)

def duration(path: Path) -> float:
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        check=True, capture_output=True, text=True)
    return float(p.stdout.strip())

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True, help="Project folder name under studio/assets")
    parser.add_argument("--target-minutes", type=int, default=8)
    parser.add_argument("--tolerance-seconds", type=int, default=20)
    args = parser.parse_args()
    if args.target_minutes < 1 or args.target_minutes > 60:
        raise SystemExit("target-minutes must be between 1 and 60.")
    project = (ROOT / "studio" / "assets" / args.project).resolve()
    assets_root = (ROOT / "studio" / "assets").resolve()
    if assets_root not in project.parents:
        raise SystemExit("Invalid project path.")
    manifest_path = project / "manifest.json"
    if not manifest_path.is_file():
        raise SystemExit(f"Missing {manifest_path.relative_to(ROOT)}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    scene_names = manifest.get("scenes", [])
    if not isinstance(scene_names, list) or not scene_names:
        raise SystemExit("manifest.json must contain a non-empty scenes array.")
    clips = []
    for name in scene_names:
        p = (project / "scenes" / str(name)).resolve()
        if project not in p.parents or not p.is_file() or p.suffix.lower() != ".mp4":
            raise SystemExit(f"Missing or invalid scene clip: {name}")
        clips.append(p)
    narration = project / "audio" / "narration.wav"
    if not narration.is_file():
        raise SystemExit("Missing audio/narration.wav. Episode assembly requires narration.")
    target = args.target_minutes * 60
    video_lengths = [duration(p) for p in clips]
    video_total = sum(video_lengths)
    narration_length = duration(narration)
    if abs(video_total - target) > args.tolerance_seconds:
        raise SystemExit(
            f"Scene footage totals {video_total:.1f}s; expected {target}s ± "
            f"{args.tolerance_seconds}s. Add/replace real scenes; clips will not be looped or padded.")
    if narration_length < target - args.tolerance_seconds:
        raise SystemExit(f"Narration is only {narration_length:.1f}s; expected approximately {target}s.")
    out_dir = ROOT / "output" / "studio" / args.project
    out_dir.mkdir(parents=True, exist_ok=True)
    concat = out_dir / "scene-list.txt"
    # ffmpeg concat demuxer supports quoted paths; reject single quotes for safety.
    if any("'" in str(p) for p in clips):
        raise SystemExit("Scene file paths cannot contain single quote characters.")
    concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8")
    music = project / "audio" / "music.wav"
    subtitles = project / "subtitles.srt"
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-i", str(narration)]
    if music.is_file(): cmd += ["-i", str(music)]
    if subtitles.is_file(): cmd += ["-i", str(subtitles)]
    cmd += ["-map", "0:v:0"]
    if music.is_file():
        cmd += ["-filter_complex",
                "[1:a]volume=1.0[narr];[2:a]volume=0.16[music];"
                "[narr][music]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                "-map", "[aout]"]
    else:
        cmd += ["-map", "1:a:0"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k"]
    if subtitles.is_file():
        # Subtitle input was already appended above; map that existing input.
        sub_index = 3 if music.is_file() else 2
        cmd += ["-map", f"{sub_index}:0", "-c:s", "mov_text"]
    cmd += ["-t", str(target), "-movflags", "+faststart", str(out_dir / "episode.mp4")]
    run(cmd)
    final = out_dir / "episode.mp4"
    final_length = duration(final)
    if abs(final_length - target) > args.tolerance_seconds:
        raise SystemExit(f"Final render duration mismatch: {final_length:.1f}s.")
    report = {
        "project": args.project, "title": manifest.get("title", args.project),
        "scene_count": len(clips), "target_seconds": target,
        "video_seconds": round(video_total, 2),
        "narration_seconds": round(narration_length, 2),
        "final_seconds": round(final_length, 2),
        "music_included": music.is_file(), "subtitles_included": subtitles.is_file(),
        "technical_assembly_passed": True, "publish_ready": False,
        "review_required": ["watch full episode", "check narration and music levels",
                            "check subtitle timing", "review child safety and visual consistency"]
    }
    (out_dir / "quality-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    try: main()
    except subprocess.CalledProcessError as exc:
        print(f"Media processing failed with exit code {exc.returncode}", file=sys.stderr)
        sys.exit(exc.returncode or 1)
