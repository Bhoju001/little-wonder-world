#!/usr/bin/env python3
"""Fail-fast quality gate for Episode 001 proof MP4s (FFmpeg/ffprobe only)."""
import argparse, json, subprocess, sys
from pathlib import Path

def probe(path):
    result = subprocess.run(["ffprobe","-v","error","-show_entries",
        "format=duration:stream=codec_type,width,height,avg_frame_rate",
        "-of","json",str(path)], check=True, capture_output=True, text=True)
    return json.loads(result.stdout)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("video",type=Path)
    p.add_argument("--seconds",type=float,default=60.0)
    p.add_argument("--fps",type=int,default=12)
    p.add_argument("--width",type=int,default=1280)
    p.add_argument("--height",type=int,default=720)
    p.add_argument("--sample",type=Path,action="append",default=[])
    a=p.parse_args()
    if not a.video.is_file() or a.video.stat().st_size==0:
        raise SystemExit(f"FAIL: missing or empty video: {a.video}")
    data=probe(a.video)
    streams=[s for s in data.get("streams",[]) if s.get("codec_type")=="video"]
    if len(streams)!=1: raise SystemExit(f"FAIL: expected one video stream, got {len(streams)}")
    s=streams[0]; duration=float(data.get("format",{}).get("duration",0))
    n,d=map(int,s.get("avg_frame_rate","0/1").split("/")); fps=n/d if d else 0
    checks={"duration":abs(duration-a.seconds)<=0.25,
            "width":s.get("width")==a.width,"height":s.get("height")==a.height,
            "frame rate":abs(fps-a.fps)<0.01}
    for name,ok in checks.items(): print(f"{'PASS' if ok else 'FAIL'} {name}")
    for sample in a.sample:
        ok=sample.is_file() and sample.stat().st_size>0
        print(f"{'PASS' if ok else 'FAIL'} sample {sample}"); checks[str(sample)]=ok
    if not all(checks.values()): return 1
    print(f"QC PASS: {duration:.2f}s, {s['width']}x{s['height']} at {fps:g} fps")
    return 0

if __name__=="__main__": sys.exit(main())
