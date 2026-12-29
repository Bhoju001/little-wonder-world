#!/usr/bin/env python3
"""Episode 001 / Shot 14: quiet macro details that teach the forest rhythm.
18-second deterministic 2D insert, Pillow + FFmpeg only; no inference services.
"""
from PIL import Image, ImageDraw, ImageFilter
import argparse, math, os, random, subprocess, struct, wave
W,H=1280,720
random.seed(1401)

def _make_paper_texture():
    """Build one fixed paper/grain plate so texture does not flicker per frame."""
    im=Image.new("RGB",(W,H),(225,229,204))
    d=ImageDraw.Draw(im,"RGBA")
    d.ellipse((-180,120,720,900),fill=(153,184,139,120))
    d.ellipse((560,-120,1500,700),fill=(180,197,151,95))
    grain=Image.new("RGBA",(W,H),(0,0,0,0)); g=ImageDraw.Draw(grain)
    for _ in range(2600):
        x=random.randrange(W); y=random.randrange(H)
        g.point((x,y),fill=(78,86,64,random.randrange(3,13)))
    return Image.alpha_composite(im.convert("RGBA"),grain)

_PAPER_TEXTURE = _make_paper_texture()

def paper():
    """Return a fresh canvas over the same paper grain on every frame."""
    return _PAPER_TEXTURE.copy()

def grass(t):
    im=paper(); d=ImageDraw.Draw(im,"RGBA")
    d.ellipse((-120,480,1420,900),fill=(113,153,100,180))
    for i in range(22):
        x=35+i*59
        sway=math.sin(t*1.3+i*.7)*18
        d.line((x,660,x-18+sway,390-(i%5)*23),fill=(65,117,75,205),width=5)
        d.ellipse((x-35+sway,390-(i%5)*23,x+3+sway,424-(i%5)*23),fill=(131,174,103,180))
    d.ellipse((560,300,730,470),fill=(205,218,171,80))
    return im

def leaf(t):
    im=paper(); d=ImageDraw.Draw(im,"RGBA")
    # Close leaf crossing the frame; vein and soft translucent wash.
    sway=math.sin(t*1.1)*22
    d.polygon([(80,620),(340+sway,390),(760+sway,245),(1120,300),(820+sway,500),(390+sway,650)],fill=(105,151,91,205))
    d.line((110,610,1090,310),fill=(220,225,171,185),width=8)
    for k in range(7):
        x=250+k*105+sway*.4; y=568-k*35
        d.line((x,y,x-60,y-100),fill=(190,207,147,145),width=4)
    # A second soft leaf shadow drifts over the surface.
    shade=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(shade)
    sd.ellipse((760+int(sway),60,1260+int(sway),270),fill=(60,91,65,35))
    return Image.alpha_composite(im,shade).filter(ImageFilter.GaussianBlur(.35))

def groove(t):
    im=paper(); d=ImageDraw.Draw(im,"RGBA")
    d.polygon([(0,340),(1280,210),(1280,720),(0,720)],fill=(127,157,143,120))
    d.line((0,510,1280,370),fill=(108,118,91,180),width=28)
    d.line((0,535,1280,395),fill=(85,130,139,180),width=18)
    x=int((t*82)%1450)-80
    d.ellipse((x,395-int(t*3)%22,x+100,425-int(t*3)%22),fill=(210,235,224,180))
    d.arc((x-28,370,x+145,450),5,170,fill=(239,248,221,180),width=5)
    for i in range(9):
        xx=(i*153+int(t*19))%W
        d.ellipse((xx,190+(i%3)*35,xx+14,196+(i%3)*35),fill=(238,235,197,125))
    return im.filter(ImageFilter.GaussianBlur(.4))

def make_frame(t):
    local=t%6
    if t<6: im=grass(local)
    elif t<12: im=leaf(local)
    else: im=groove(local)
    # Gentle dissolving edge vignette, no text or graphic overlays.
    veil=Image.new("RGBA",(W,H),(0,0,0,0)); vd=ImageDraw.Draw(veil)
    vd.rectangle((0,0,W,H),outline=(66,88,71,24),width=42)
    return Image.alpha_composite(im,veil).convert("RGB")

def write_original_foley(path, seconds=18, rate=44100):
    """Create deterministic, quiet grass/leaf/stream ambience without external audio."""
    rng = random.Random(1414)
    frames = int(seconds * rate)
    low = 0.0
    with wave.open(path, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        chunk = bytearray()
        for n in range(frames):
            t = n / rate
            section = min(2, int(t // 6))
            noise = rng.uniform(-1.0, 1.0)
            low = low * 0.985 + noise * 0.015
            stream = 0.035 * low + 0.012 * math.sin(2 * math.pi * 173 * t)
            if section == 0:
                detail = 0.018 * noise * (0.35 + 0.65 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.22 * t)))
            elif section == 1:
                env = max(0.0, math.sin(math.pi * (t - 6) / 6)) ** 2
                detail = 0.045 * noise * env
            else:
                ripple = 0.5 + 0.5 * math.sin(2 * math.pi * 1.1 * t)
                detail = 0.018 * low + 0.012 * noise * ripple
            sample = max(-0.12, min(0.12, stream + detail))
            chunk.extend(struct.pack("<h", int(sample * 32767)))
            if len(chunk) >= 32768:
                wav.writeframesraw(chunk)
                chunk.clear()
        if chunk:
            wav.writeframesraw(chunk)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",default="output/episode001-natural-foley-macro")
    p.add_argument("--seconds",type=int,default=18)
    p.add_argument("--fps",type=int,default=12)
    a=p.parse_args()
    if not 18<=a.seconds<=18 or a.fps!=12:
        raise SystemExit("Shot 14 is fixed at 18 seconds and 12 fps.")
    os.makedirs(a.out,exist_ok=True)
    for i in range(a.seconds*a.fps):
        make_frame(i/a.fps).save(f"{a.out}/frame_{i:04d}.png",optimize=True)
    mp4=f"{a.out}/natural-foley-macro.mp4"
    wav_path=f"{a.out}/natural-foley-macro-foley.wav"
    write_original_foley(wav_path, a.seconds)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(a.fps),"-i",f"{a.out}/frame_%04d.png","-i",wav_path,"-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-b:a","96k","-ar","44100","-ac","1","-shortest","-movflags","+faststart",mp4],check=True)
    meta=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,width,height,r_frame_rate,sample_rate,channels","-of","json",mp4],text=True)
    import json
    probe=json.loads(meta)
    video=next(x for x in probe["streams"] if x["codec_type"]=="video")
    audio=next(x for x in probe["streams"] if x["codec_type"]=="audio")
    assert (video["width"],video["height"],video["r_frame_rate"]) == (1280,720,"12/1")
    assert (audio["sample_rate"],audio["channels"]) == ("44100",1)
    assert abs(float(probe["format"]["duration"])-a.seconds) <= 0.25
    print(f"frames={a.seconds*a.fps}; video={mp4}; foley={wav_path}; {meta}")
if __name__=="__main__": main()
