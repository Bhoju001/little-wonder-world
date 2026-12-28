#!/usr/bin/env python3
"""Render and assemble the 72s Episode 001 opening proof cut from authored shots.

This is a real multi-shot cut, not a loop or padded animatic. Each shot is rendered
from its committed source; FFmpeg applies 0.6s dissolves and a deterministic
original ambient bed. The final seedling shot retains its authored foley.
"""
from pathlib import Path
import math, random, struct, subprocess, wave, json

ROOT=Path("output/episode001-opening-proof")
FPS=12
SHOTS=[
 ("parallax",12,"animation/episode001_shot14_parallax.py","output/episode001-shot14-parallax/shot14-parallax.mp4"),
 ("listen",15,"animation/episode001_listen_forest.py","output/episode001-listen-forest/listen-to-forest.mp4"),
 ("macro",18,"animation/episode001_natural_foley_macro.py","output/episode001-natural-foley-macro/natural-foley-macro.mp4"),
 ("first_drop",15,"animation/episode001_first_drop.py","output/episode001-first-drop/first-drop-shot.mp4"),
 ("seedling",8,"animation/episode001_shot15_seedling_wakes.py","output/episode001-seedling-wakes/seedling-wakes-with-foley.mp4"),
 ("pip_reaction",7,"animation/episode001_pip_reaction.py","output/episode001-pip-reaction/pip-reaction.mp4"),
]
DISSOLVE=0.6
EXPECTED_DURATION=sum(shot[1] for shot in SHOTS)-DISSOLVE*(len(SHOTS)-1)

def run(args):
    subprocess.run(args,check=True)

def render_shots():
    for name,seconds,script,expected in SHOTS:
        if name=="parallax":
            run(["python",script,"--out",f"output/episode001-shot14-parallax"])
        elif name=="seedling":
            run(["python",script,"--out","output/episode001-seedling-wakes"])
        elif name=="pip_reaction":
            run(["python",script,"--out","output/episode001-pip-reaction","--seconds",str(seconds),"--fps",str(FPS)])
        elif name=="first_drop":
            run(["python",script,"--out","output/episode001-first-drop","--seconds",str(seconds),"--fps",str(FPS)])
        elif name=="listen":
            run(["python",script,"--out","output/episode001-listen-forest","--seconds",str(seconds),"--fps",str(FPS)])
        else:
            run(["python",script,"--out","output/episode001-natural-foley-macro","--seconds",str(seconds),"--fps",str(FPS)])
        if not Path(expected).is_file():
            raise SystemExit(f"Renderer did not create expected clip: {expected}")

def make_ambience(path):
    rate=44100
    duration=EXPECTED_DURATION
    total=int(rate*duration)
    rng=random.Random(20261221)
    chirps=[(4.0,660),(7.5,880),(19.0,740),(31.0,990),(48.0,820),(62.0,1040)]
    with wave.open(str(path),"wb") as out:
        out.setnchannels(1); out.setsampwidth(2); out.setframerate(rate)
        chunk=bytearray()
        for i in range(total):
            t=i/rate
            # Quiet filtered-feeling stream/wind bed plus short, soft bird notes.
            noise=(rng.random()*2-1)*0.012
            sample=noise + 0.008*math.sin(2*math.pi*73*t) + 0.004*math.sin(2*math.pi*117*t)
            for start,freq in chirps:
                age=t-start
                if 0<=age<0.22:
                    env=math.sin(math.pi*age/0.22)**2
                    sample += 0.045*env*math.sin(2*math.pi*(freq+220*age)*age)
            value=max(-1,min(1,sample))
            chunk.extend(struct.pack("<h",int(value*32767)))
            if len(chunk)>=131072:
                out.writeframesraw(chunk); chunk.clear()
        if chunk: out.writeframesraw(chunk)

def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    render_shots()
    # Normalize every authored shot to one common video contract before dissolves.
    inputs=[]
    for name,seconds,_,clip in SHOTS:
        normalized=ROOT/f"{name}-normalized.mp4"
        run(["ffmpeg","-y","-loglevel","error","-i",clip,"-an","-vf",
             "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=12,setsar=1",
             "-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",str(normalized)])
        inputs.append(normalized)
    ambience=ROOT/"opening-forest-ambience.wav"
    make_ambience(ambience)
    cmd=["ffmpeg","-y","-loglevel","error"]
    for p in inputs: cmd += ["-i",str(p)]
    # Keep the seedling foley as a separate audio input: normalized video clips
    # intentionally use -an, so the foley cannot be read from normalized input [4].
    seedling_foley=Path("output/episode001-seedling-wakes/seedling-wakes-foley.wav")
    if not seedling_foley.is_file() or seedling_foley.stat().st_size == 0:
        raise SystemExit(f"Missing authored seedling foley: {seedling_foley}")
    pip_shimmer=Path("output/episode001-pip-reaction/pip-reaction-shimmer.wav")
    if not pip_shimmer.is_file() or pip_shimmer.stat().st_size == 0:
        raise SystemExit(f"Missing Pip reaction shimmer WAV: {pip_shimmer}")
    cmd += ["-i",str(ambience),"-i",str(seedling_foley),"-i",str(pip_shimmer)]
    # Input indexes: six normalized videos (0-5), ambience (6), seedling foley (7), Pip shimmer (8).
    if len(inputs) != 6 or not seedling_foley.is_file() or seedling_foley.stat().st_size == 0 or not pip_shimmer.is_file() or pip_shimmer.stat().st_size == 0:
        raise SystemExit("Opening cut preflight failed: expected 6 video clips and non-empty seedling/Pip audio WAVs")
    # Chain five dissolves. Offsets account for the duration already consumed.
    filters=[
      "[0:v]settb=AVTB,setpts=PTS-STARTPTS[v0]",
      "[1:v]settb=AVTB,setpts=PTS-STARTPTS[v1]",
      "[2:v]settb=AVTB,setpts=PTS-STARTPTS[v2]",
      "[3:v]settb=AVTB,setpts=PTS-STARTPTS[v3]",
      "[4:v]settb=AVTB,setpts=PTS-STARTPTS[v4]",
      "[5:v]settb=AVTB,setpts=PTS-STARTPTS[v5]",
      f"[v0][v1]xfade=transition=fade:duration={DISSOLVE}:offset=11.4[x1]",
      f"[x1][v2]xfade=transition=fade:duration={DISSOLVE}:offset=25.8[x2]",
      f"[x2][v3]xfade=transition=fade:duration={DISSOLVE}:offset=43.2[x3]",
      f"[x3][v4]xfade=transition=fade:duration={DISSOLVE}:offset=57.6[x4]",
      f"[x4][v5]xfade=transition=fade:duration={DISSOLVE}:offset=65.0[vout]",
      "[6:a]volume=0.55[amb]",
      # Seedling foley is input 7 and starts at the seedling shot's 57.6s timeline offset.
      "[7:a]adelay=57600|57600,volume=0.85[foley]",
      # Pip's authored shimmer begins with the final 7-second reaction shot at 65.0s.
      "[8:a]adelay=65000|65000,volume=0.65[pip]",
      "[amb][foley][pip]amix=inputs=3:duration=longest:dropout_transition=0,afade=t=in:st=0:d=0.8,afade=t=out:st=70.2:d=1.8,alimiter=limit=0.95[aout]"
    ]
    cmd += ["-filter_complex",";".join(filters),"-map","[vout]","-map","[aout]",
            "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",
            "-r","12","-c:a","aac","-b:a","160k","-ar","44100","-ac","1",
            "-t",str(EXPECTED_DURATION),"-movflags","+faststart",str(ROOT/"uniboby-episode001-opening-proof-72s.mp4")]
    run(cmd)
    out=ROOT/"uniboby-episode001-opening-proof-72s.mp4"
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(out)],text=True))
    video=next(s for s in probe["streams"] if s["codec_type"]=="video")
    audio=next(s for s in probe["streams"] if s["codec_type"]=="audio")
    duration=float(probe["format"]["duration"])
    assert video["width"]==1280 and video["height"]==720
    assert video["avg_frame_rate"]=="12/1"
    assert audio["codec_name"]=="aac" and audio["sample_rate"]=="44100" and audio["channels"]==1
    assert abs(duration-EXPECTED_DURATION)<0.3, (duration, EXPECTED_DURATION)
    report={
      "artifact":str(out),"duration_seconds":round(duration,3),
      "resolution":"1280x720","fps":"12/1","video_codec":video["codec_name"],
      "audio_codec":audio["codec_name"],"audio_sample_rate":audio["sample_rate"],
      "audio_channels":audio["channels"],"shots":[{"id":x[0],"seconds":x[1]} for x in SHOTS],
      "transitions":f"{len(SHOTS)-1} x {DISSOLVE}s cross-dissolves","audio":"original low-level forest ambience; seedling foley at 57.6s; Pip shimmer at 65.0s; 0.8s fade-in, 1.8s fade-out and 0.95 peak limiter",
      "dialogue_or_narration":False,"episode_status":"proof cut only; requires visual, story, sound and child-safety review"
    }
    (ROOT/"quality-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    # Contact sheet from all source clips at representative timestamps.
    thumbs=[]
    for name,seconds,_,clip in SHOTS:
        png=ROOT/f"{name}-keyframe.png"
        run(["ffmpeg","-y","-loglevel","error","-ss",str(max(.5,seconds/2)),"-i",clip,"-frames:v","1",str(png)])
        thumbs.append(png)
    # Build one labeled contact sheet so reviewers can inspect shot continuity
    # without opening five separate image files.
    from PIL import Image, ImageDraw, ImageFont
    tile_w, tile_h, label_h = 320, 180, 30
    sheet = Image.new("RGB", (tile_w * len(thumbs), tile_h + label_h), (247, 244, 235))
    draw = ImageDraw.Draw(sheet)
    for index, (thumb, shot) in enumerate(zip(thumbs, SHOTS)):
        frame = Image.open(thumb).convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        x = index * tile_w
        sheet.paste(frame, (x, 0))
        draw.text((x + 10, tile_h + 8), f"{index + 1}. {shot[0]} - {shot[1]}s", fill=(48, 55, 52))
    sheet.save(ROOT / "opening-proof-contact-sheet.jpg", quality=92, optimize=True)
    print(json.dumps(report,indent=2))

if __name__=="__main__": main()
