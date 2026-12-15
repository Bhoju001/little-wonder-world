#!/usr/bin/env python3
"""Free offline episode renderer: illustrated 2D scenes + local espeak narration + FFmpeg."""
from __future__ import annotations
import argparse, json, math, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
W, H = 1280, 720
PALETTES = [
    ("#f6d9a8","#9cc9b2","#477c72"),("#f4c9a1","#9ec8d4","#4f8580"),
    ("#f6df9c","#a8c6a0","#47745f"),("#d6c8ef","#8299bd","#354e72"),
    ("#f4d5a6","#8eb8b1","#3f746c"),("#f8dca8","#b1c9a0","#5b8063"),
]
def run(args): subprocess.run(args, check=True)
def font(size):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()
def draw_scene(path, title, idx):
    sky, hill, ground = PALETTES[idx % len(PALETTES)]
    im=Image.new("RGB",(W,H),sky); d=ImageDraw.Draw(im)
    d.ellipse((930,70,1080,220),fill="#fff1b8")
    d.ellipse((-180,390,700,900),fill=hill); d.ellipse((450,420,1450,950),fill=ground)
    # storybook trees
    for x,y,s in [(130,360,1),(1080,370,.9),(850,440,.65)]:
        d.rectangle((int(x-13*s),int(y),int(x+13*s),int(y+100*s)),fill="#75533e")
        d.ellipse((int(x-75*s),int(y-95*s),int(x+75*s),int(y+45*s)),fill="#5c9270")
        d.ellipse((int(x-45*s),int(y-130*s),int(x+45*s),int(y-35*s)),fill="#79a982")
    # friendly original fox mascot
    cx,cy=640,470
    d.ellipse((cx-115,cy-80,cx+120,cy+95),fill="#e98245",outline="#8d4b32",width=5)
    d.ellipse((cx-80,cy-160,cx+80,cy-10),fill="#f08b4b",outline="#8d4b32",width=5)
    d.polygon([(cx-73,cy-110),(cx-83,cy-220),(cx-15,cy-158)],fill="#e98245",outline="#8d4b32")
    d.polygon([(cx+15,cy-158),(cx+83,cy-220),(cx+73,cy-110)],fill="#e98245",outline="#8d4b32")
    d.ellipse((cx-48,cy-105,cx-22,cy-75),fill="#fff7e8"); d.ellipse((cx+22,cy-105,cx+48,cy-75),fill="#fff7e8")
    d.ellipse((cx-38,cy-98,cx-27,cy-82),fill="#273448"); d.ellipse((cx+27,cy-98,cx+38,cy-82),fill="#273448")
    d.ellipse((cx-17,cy-61,cx+17,cy-39),fill="#fff0d9"); d.ellipse((cx-7,cy-57,cx+7,cy-47),fill="#47352f")
    d.ellipse((cx+60,cy-10,cx+185,cy+115),fill="#fff0d9",outline="#8d4b32",width=4)
    d.rounded_rectangle((35,30,1245,112),radius=22,fill="#fff8e8")
    d.text((65,48),title[:62],font=font( thirty:=34),fill="#354b46")
    d.text((55,655),f"UNIBOB STORY  •  SCENE {idx+1:02d}",font=font(20),fill="#fff8e8")
    im.save(path,quality=92)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--project",required=True)
    p.add_argument("--output",default="output/free-episode")
    a=p.parse_args()
    src=Path(a.project); data=json.loads(src.read_text(encoding="utf-8"))
    scenes=data.get("scenes",[])
    if not scenes: raise SystemExit("Project needs a non-empty scenes array.")
    if shutil.which("espeak-ng") is None or shutil.which("ffmpeg") is None: raise SystemExit("Install espeak-ng and ffmpeg first.")
    out=(ROOT/a.output).resolve(); frames=out/"frames"; audio=out/"audio"; clips=out/"clips"
    for d in (frames,audio,clips): d.mkdir(parents=True,exist_ok=True)
    segments=[]; subtitles=[]; elapsed=0.0
    voice=data.get("voice","en-us")
    for i,s in enumerate(scenes):
        narration=str(s.get("narration","")).strip()
        if not narration: raise SystemExit(f"Scene {i+1} has no narration.")
        wav=audio/f"{i+1:02d}.wav"; png=frames/f"{i+1:02d}.jpg"; mp4=clips/f"{i+1:02d}.mp4"
        run(["espeak-ng","-v",voice,"-s","138","-w",str(wav),narration])
        probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(wav)],check=True,capture_output=True,text=True)
        secs=float(probe.stdout.strip())
        draw_scene(png,str(s.get("title","A new adventure")),i)
        run(["ffmpeg","-y","-loop","1","-i",str(png),"-i",str(wav),"-vf","scale=1280:720,zoompan=z='min(zoom+0.0005,1.08)':d=1:s=1280x720:fps=24,format=yuv420p","-t",f"{secs:.3f}","-c:v","libx264","-preset","ultrafast","-crf","25","-c:a","aac","-b:a","128k","-shortest",str(mp4)])
        segments.append(mp4)
        subtitles.append(f"{i+1}\n{stamp(elapsed)} --> {stamp(elapsed+secs)}\n{s.get('title','Scene')}\n")
        elapsed += secs
    listing=out/"concat.txt"
    listing.write_text("".join(f"file '{x.as_posix()}'\n" for x in segments),encoding="utf-8")
    final=out/"episode.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy","-movflags","+faststart",str(final)])
    (out/"captions.srt").write_text("\n".join(subtitles),encoding="utf-8")
    report={"title":data.get("title","Unibob episode"),"scenes":len(scenes),"duration_seconds":round(elapsed,1),"video":str(final.relative_to(ROOT)),"audio":"Local espeak-ng narration","render":"2D illustrated still scenes with gentle camera motion","provider_calls":0,"paid_services_used":False,"review_required":["watch the full video","check pronunciation and narration","review child safety and image consistency"]}
    (out/"quality-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))
def stamp(t):
    ms=int(round(t*1000)); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); sec,ms=divmod(ms,1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"
if __name__=="__main__":
    try: main()
    except subprocess.CalledProcessError as e: print(f"Render command failed: {e}",file=sys.stderr); sys.exit(e.returncode or 1)
