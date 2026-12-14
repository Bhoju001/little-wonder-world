#!/usr/bin/env python3
"""Render an original 15-second vertical Pip story Short with Pillow + FFmpeg."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, os, shutil, subprocess
from pathlib import Path

W, H, FPS, SECONDS = 720, 1280, 24, 15
ROOT = Path("build/pip-short")
FRAMES = ROOT / "frames"
ROOT.mkdir(parents=True, exist_ok=True)
FRAMES.mkdir(parents=True, exist_ok=True)

def run(cmd):
    subprocess.run(cmd, check=True)

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def lerp(a,b,t): return a+(b-a)*max(0,min(1,t))
def smooth(t):
    t=max(0,min(1,t)); return t*t*(3-2*t)

def draw_star(draw, x, y, r, color, rotation=0):
    pts=[]
    for i in range(10):
        a=rotation-math.pi/2+i*math.pi/5
        rr=r if i%2==0 else r*.43
        pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
    draw.polygon(pts, fill=color)

def frame(t):
    im=Image.new("RGB",(W,H))
    px=im.load()
    # Twilight-to-warm sunrise background.
    glow=smooth((t-7.0)/5.5)
    for y in range(H):
        q=y/H
        top=(24,35,75); bottom=(72,69,105)
        warm_top=(93,75,111); warm_bottom=(238,151,112)
        c1=tuple(int(lerp(top[i],warm_top[i],glow)) for i in range(3))
        c2=tuple(int(lerp(bottom[i],warm_bottom[i],glow)) for i in range(3))
        c=tuple(int(lerp(c1[i],c2[i],q)) for i in range(3))
        for x in range(W): px[x,y]=c
    d=ImageDraw.Draw(im,"RGBA")

    # Soft moon and distant layered hills.
    d.ellipse((505,105,625,225), fill=(255,231,190,65))
    d.ellipse((-130,670,430,1040), fill=(54,83,105,210))
    d.ellipse((250,620,850,1040), fill=(43,78,88,230))
    d.ellipse((-120,770,480,1180), fill=(28,66,69,255))
    d.ellipse((330,745,900,1190), fill=(31,73,66,255))

    # Forest silhouettes and firefly specks.
    for x in range(-20, W+80, 105):
        h=170+int(55*math.sin(x*.031))
        base=870+int(25*math.sin(x*.02))
        d.rectangle((x-9,base-h//3,x+9,base), fill=(28,54,66,255))
        d.ellipse((x-53,base-h,x+53,base-h//3), fill=(26,60,70,245))
        d.ellipse((x-37,base-h-30,x+37,base-h//2), fill=(34,73,76,230))
    for i in range(22):
        x=(i*137+53)%W; y=300+(i*83)%560
        pulse=.5+.5*math.sin(t*3+i)
        d.ellipse((x-2-pulse*2,y-2-pulse*2,x+2+pulse*2,y+2+pulse*2), fill=(255,224,146,int(90+120*pulse)))

    # Puddle with reflected glow.
    d.ellipse((125,880,600,1045), fill=(34,65,88,220), outline=(130,177,185,120), width=4)
    d.arc((165,905,555,1010), 5, 175, fill=(177,204,204,100), width=4)

    # Golden star moves from puddle to Pip's paws and rises.
    lift=smooth((t-5.3)/4.7)
    star_x=480-80*lift
    star_y=905-400*lift
    fade=1.0 if t<3.0 else max(.28,1-(t-3)*.12)
    bright=smooth((t-5.1)/2.2)
    halo=30+bright*65
    # Glow layer.
    glow_layer=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow_layer)
    gd.ellipse((star_x-halo,star_y-halo,star_x+halo,star_y+halo), fill=(255,206,92,int(24+70*bright)))
    glow_layer=glow_layer.filter(ImageFilter.GaussianBlur(28))
    im=Image.alpha_composite(im.convert("RGBA"),glow_layer).convert("RGB")
    d=ImageDraw.Draw(im,"RGBA")
    draw_star(d,star_x,star_y,24+bright*8,(255,224,126,int(150+105*bright)), t*.4)

    # Pip, a small red panda cub with a teal scarf.
    bob=math.sin(t*4)*5
    cx,cy=345,820+bob
    # tail behind body
    d.arc((cx-110,cy-15,cx+85,cy+155),190,345,fill=(184,92,53,255),width=38)
    d.arc((cx-105,cy-8,cx+80,cy+150),190,345,fill=(241,187,132,255),width=10)
    # body and head
    d.ellipse((cx-90,cy-20,cx+82,cy+175), fill=(178,83,53,255), outline=(99,54,48,255), width=5)
    d.ellipse((cx-103,cy-155,cx+105,cy+58), fill=(194,96,60,255), outline=(99,54,48,255), width=5)
    # ears
    d.polygon([(cx-85,cy-112),(cx-105,cy-205),(cx-32,cy-154)], fill=(194,96,60,255), outline=(99,54,48,255))
    d.polygon([(cx+38,cy-154),(cx+111,cy-207),(cx+88,cy-105)], fill=(194,96,60,255), outline=(99,54,48,255))
    d.polygon([(cx-83,cy-140),(cx-94,cy-183),(cx-54,cy-153)], fill=(247,185,151,255))
    d.polygon([(cx+62,cy-154),(cx+96,cy-183),(cx+83,cy-137)], fill=(247,185,151,255))
    # cream face mask and muzzle
    d.ellipse((cx-78,cy-112,cx+78,cy+32), fill=(246,218,181,255))
    d.ellipse((cx-53,cy-60,cx+54,cy+20), fill=(255,238,210,255))
    # eyes
    d.ellipse((cx-43,cy-66,cx-20,cy-36), fill=(43,37,42,255))
    d.ellipse((cx+20,cy-66,cx+43,cy-36), fill=(43,37,42,255))
    d.ellipse((cx-37,cy-62,cx-30,cy-54), fill=(255,255,255,255))
    d.ellipse((cx+26,cy-62,cx+33,cy-54), fill=(255,255,255,255))
    d.ellipse((cx-9,cy-23,cx+10,cy-8), fill=(72,45,43,255))
    d.arc((cx-18,cy-8,cx+18,cy+12),5,175,fill=(115,62,57,255),width=3)
    # scarf
    d.rounded_rectangle((cx-72,cy+20,cx+73,cy+57), radius=16, fill=(53,157,157,255))
    d.polygon([(cx+35,cy+42),(cx+104,cy+118),(cx+54,cy+92)], fill=(53,157,157,255))
    # paws reach toward star after 4s
    reach=smooth((t-3.8)/1.6)
    d.ellipse((cx-65-18*reach,cy+85-24*reach,cx-15,cy+130-24*reach),fill=(198,111,77,255))
    d.ellipse((cx+18,cy+85-24*reach,cx+69+24*reach,cy+130-24*reach),fill=(198,111,77,255))

    # Flowers gradually light up.
    bloom=smooth((t-8.2)/3.5)
    for i,x in enumerate([105,185,555,635]):
        y=1050-(i%2)*28
        d.line((x,y+30,x,y-24),fill=(79,139,91,255),width=6)
        col=(255,203,122,int(70+185*bloom))
        for a in range(5):
            ang=a*math.tau/5
            xx=x+math.cos(ang)*13; yy=y-28+math.sin(ang)*13
            d.ellipse((xx-10,yy-10,xx+10,yy+10),fill=col)
        d.ellipse((x-7,y-35,x+7,y-21),fill=(255,239,170,255))

    # A small closing line, only in the final beat.
    if t>11.4:
        alpha=int(255*smooth((t-11.4)/1.0))
        txt="A LITTLE KINDNESS"
        f=font(34,True)
        box=d.textbbox((0,0),txt,font=f)
        d.rounded_rectangle((W//2-(box[2]-box[0])//2-28,1110,W//2+(box[2]-box[0])//2+28,1178),
                            radius=28,fill=(17,39,55,int(alpha*.72)),outline=(255,225,170,int(alpha*.8)),width=2)
        d.text((W//2-(box[2]-box[0])//2,1125),txt,font=f,fill=(255,239,204,alpha))
    return im

print("Rendering frames...")
for i in range(FPS*SECONDS):
    frame(i/FPS).save(FRAMES/f"frame_{i:04d}.jpg", quality=91)

silent=ROOT/"silent.mp4"
run(["ffmpeg","-y","-framerate",str(FPS),"-i",str(FRAMES/"frame_%04d.jpg"),
     "-c:v","libx264","-pix_fmt","yuv420p","-r",str(FPS),"-movflags","+faststart",str(silent)])

audio=ROOT/"narration.wav"
narration="The little star was fading. Pip held it close... and shared his light. Sometimes, a little kindness can make the whole world shine."
if shutil.which("espeak-ng"):
    run(["espeak-ng","-v","en-us+f3","-s","158","-p","48","-a","155","-w",str(audio),narration])
elif shutil.which("espeak"):
    run(["espeak","-v","en-us+f3","-s","158","-p","48","-a","155","-w",str(audio),narration])
else:
    raise RuntimeError("Neither espeak-ng nor espeak is installed; narration is required.")

# Gentle original synthesized music bed, mixed quietly under narration.
final=Path("output/pip-shares-light-short.mp4")
final.parent.mkdir(parents=True,exist_ok=True)
run(["ffmpeg","-y","-i",str(silent),"-i",str(audio),
     "-f","lavfi","-i","sine=frequency=196:sample_rate=44100:duration=15",
     "-f","lavfi","-i","sine=frequency=293.66:sample_rate=44100:duration=15",
     "-filter_complex",
     "[2:a]volume=0.025,afade=t=in:st=0:d=2,afade=t=out:st=12:d=3[a2];"
     "[3:a]volume=0.014,afade=t=in:st=1:d=3,afade=t=out:st=12:d=3[a3];"
     "[1:a]volume=1.0[voice];[voice][a2][a3]amix=inputs=3:duration=longest:normalize=0[a]",
     "-map","0:v:0","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k",
     "-t",str(SECONDS),"-shortest","-movflags","+faststart",str(final)])
print(f"Created {final} ({final.stat().st_size} bytes)")

# Renderer committed and ready for the Actions build.
