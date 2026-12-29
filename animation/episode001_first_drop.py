#!/usr/bin/env python3
"""Episode 001 / Scene 6: Pip's first successful raindrop.
Uses the committed, editable watercolor prop SVG as the source of the falling drop
and ripple. Pillow + CairoSVG + FFmpeg; deterministic, free/open-source rendering.
"""
from PIL import Image, ImageDraw, ImageFilter
import cairosvg, io, math, os, random, subprocess, argparse
W,H=1280,720
random.seed(17)

def load_props(path):
    png=cairosvg.svg2png(url=path, output_width=1200, output_height=900)
    sheet=Image.open(io.BytesIO(png)).convert("RGBA")
    drop=sheet.crop((90,65,210,235)).resize((76,120),Image.Resampling.LANCZOS)
    ripple=sheet.crop((95,535,425,650)).resize((420,146),Image.Resampling.LANCZOS)
    return drop,ripple

def background():
    im=Image.new("RGB",(W,H),(221,232,216)); d=ImageDraw.Draw(im,"RGBA")
    # Layered distant hills and a quiet stream bank.
    d.ellipse((-220,180,650,720),fill=(151,180,150,180))
    d.ellipse((490,210,1450,760),fill=(130,166,139,190))
    d.rectangle((0,530,W,H),fill=(188,177,139,255))
    d.polygon([(0,555),(250,520),(500,570),(760,525),(1040,558),(1280,520),(1280,720),(0,720)],fill=(154,177,143,255))
    d.ellipse((180,570,1110,760),fill=(113,166,177,175))
    # Soft paper-grain flecks.
    for _ in range(4200):
        x=random.randrange(W); y=random.randrange(H)
        d.point((x,y),fill=(91,99,79,random.randrange(4,17)))
    return im.filter(ImageFilter.GaussianBlur(.5))

def seedling(im, lift):
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer,"RGBA")
    base=(650,574)
    d.ellipse((585,568,715,603),fill=(113,92,69,160))
    d.line([(650,574),(650,500-lift)],fill=(69,124,81,255),width=13)
    d.ellipse((570,475-lift,652,518-lift),fill=(104,158,99,255))
    d.ellipse((649,445-lift,735,491-lift),fill=(119,169,105,255))
    d.line([(607,498-lift),(634,490-lift)],fill=(190,210,157,180),width=4)
    d.line([(672,472-lift),(710,463-lift)],fill=(194,216,160,180),width=4)
    im.alpha_composite(layer)

def frame(t,drop,ripple):
    im=background().convert("RGBA")
    # slow parallax-like sunlight haze
    haze=Image.new("RGBA",(W,H),(0,0,0,0)); hd=ImageDraw.Draw(haze)
    hd.ellipse((820,40,1170,390),fill=(255,235,183,54))
    haze=haze.filter(ImageFilter.GaussianBlur(55)); im=Image.alpha_composite(im,haze)
    # seedling droops until water lands, then slowly lifts.
    lift=0 if t<8 else 24*(1-math.exp(-(t-8)*.65))
    seedling(im,lift)
    d=ImageDraw.Draw(im,"RGBA")
    # Pip is a soft distant silhouette watching from upper left.
    d.ellipse((155,100,360,255),fill=(214,210,225,185))
    d.ellipse((205,55,315,210),fill=(220,216,230,205))
    d.ellipse((285,95,415,235),fill=(213,210,225,185))
    d.ellipse((250,164,264,184),fill=(85,78,99,220))
    d.ellipse((302,164,316,184),fill=(85,78,99,220))
    # one carefully staged drop: hesitation, descent, contact, ripple.
    if t<2.0: y=330-28*math.sin(t*math.pi/2)
    elif t<8.0: y=330+(t-2)*27
    else: y=492
    x=650
    if t<8.0:
        im.alpha_composite(drop,(x-38,int(y-60)))
    else:
        # tiny contact glint
        d=ImageDraw.Draw(im,"RGBA")
        d.ellipse((x-12,485,x+12,495),fill=(239,252,244,210))
    if t>8.0:
        age=t-8
        scale=min(1.0,0.25+age*.42)
        rw,rh=int(420*scale),int(146*scale)
        rp=ripple.resize((rw,rh),Image.Resampling.LANCZOS)
        alpha=int(220*max(.12,1-age/8))
        rp.putalpha(rp.getchannel("A").point(lambda p:int(p*alpha/255)))
        im.alpha_composite(rp,(x-rw//2,548-rh//2))
    # subtle paper overlay keeps the shot visually cohesive.
    return im.convert("RGB")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--assets",default="assets/episode-001/props/watercolor-rain-drop-sheet.svg")
    ap.add_argument("--out",default="output/episode001-first-drop")
    ap.add_argument("--seconds",type=int,default=15)
    ap.add_argument("--fps",type=int,default=12)
    a=ap.parse_args()
    drop,ripple=load_props(a.assets); os.makedirs(a.out,exist_ok=True)
    for i in range(a.seconds*a.fps):
        frame(i/a.fps,drop,ripple).save(os.path.join(a.out,f"frame_{i:04d}.png"),optimize=True)
    mp4=os.path.join(a.out,"first-drop-shot.mp4")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(a.fps),"-i",os.path.join(a.out,"frame_%04d.png"),"-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",mp4],check=True)
    meta=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration:stream=width,height,r_frame_rate","-of","default=noprint_wrappers=1",mp4],text=True)
    print(f"frames={a.seconds*a.fps}; {mp4}; {meta.replace(chr(10), '; ')}")
if __name__=="__main__": main()
