#!/usr/bin/env python3
"""Pip close-up proof shot for Episode 001.
Hand-authored Pillow 2D animation; free tools only. Outputs numbered frames and MP4.
"""
from PIL import Image, ImageDraw, ImageFilter
import argparse, math, os, random, subprocess

W,H=1280,720
random.seed(23)

def lerp(a,b,t): return a+(b-a)*t
def ease(t): return t*t*(3-2*t)

def make_paper():
    im=Image.new("RGB",(W,H),(244,237,220))
    d=ImageDraw.Draw(im,"RGBA")
    for _ in range(22000):
        x=random.randrange(W); y=random.randrange(H)
        d.ellipse((x,y,x+random.randrange(1,4),y+random.randrange(1,4)),fill=(110,91,72,random.randrange(2,11)))
    return im.filter(ImageFilter.GaussianBlur(.35))

PAPER=make_paper()

def frame(t):
    # Gentle watercolor sky with distant soft hill silhouettes.
    im=Image.new("RGBA",(W,H),(218,230,222,255)); d=ImageDraw.Draw(im,"RGBA")
    for i in range(9):
        y=80+i*62
        d.line([(0,y),(300,y-16),(650,y+8),(960,y-12),(1280,y+4)],fill=(255,248,229,22),width=24)
    d.ellipse((980,65,1140,225),fill=(246,205,137,110))
    d.ellipse((-180,470,560,850),fill=(151,177,148,105))
    d.ellipse((720,485,1500,900),fill=(125,160,132,100))
    # Floating pollen and soft bokeh drift slowly.
    for i in range(24):
        x=(i*173 + t*7*(1 if i%2 else -1))%W
        y=90+(i*97)%520+math.sin(t*.5+i)*9
        d.ellipse((x,y,x+4,y+4),fill=(255,245,214,95))
    # Pip's cloud body: overlapping softly feathered watercolor masses.
    cx=650+math.sin(t*.72)*13
    cy=330+math.sin(t*1.1)*9
    scale=1.0+0.018*math.sin(t*.8)
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); q=ImageDraw.Draw(layer,"RGBA")
    blobs=[(-190,5,150,118),(-115,-95,145,140),(-10,-145,160,150),(115,-95,150,140),(190,5,145,112),(45,75,210,100),(-95,75,170,95)]
    for dx,dy,rx,ry in blobs:
        box=(cx+(dx-rx)*scale,cy+(dy-ry)*scale,cx+(dx+rx)*scale,cy+(dy+ry)*scale)
        q.ellipse(box,fill=(215,211,224,238),outline=(151,149,169,110),width=4)
    # Luminous wash on upper-left edge and lavender shadow underneath.
    q.arc((cx-245,cy-210,cx+230,cy+160),190,315,fill=(255,255,250,170),width=15)
    q.arc((cx-230,cy-110,cx+235,cy+190),20,155,fill=(145,141,166,85),width=13)
    layer=layer.filter(ImageFilter.GaussianBlur(2.2))
    im=Image.alpha_composite(im,layer); d=ImageDraw.Draw(im,"RGBA")
    # Expression changes from anxious to relieved as one tiny drop succeeds.
    worry=1-ease(max(0,min(1,(t-35)/12)))
    eye_y=cy-7
    # brows tilt up in the middle while worried, then soften.
    brow=(11*worry)
    d.line([(cx-86,eye_y-52+brow),(cx-42,eye_y-64)],fill=(83,78,96,220),width=9)
    d.line([(cx+42,eye_y-64),(cx+86,eye_y-52+brow)],fill=(83,78,96,220),width=9)
    for ex in (cx-64,cx+64):
        d.ellipse((ex-13,eye_y-27,ex+13,eye_y+18),fill=(75,72,88,245))
        d.ellipse((ex-5,eye_y-20,ex+2,eye_y-9),fill=(255,255,250,230))
    # mouth transitions from small worried curve to gentle smile.
    if t<38:
        d.arc((cx-25,cy+34,cx+25,cy+78),195,345,fill=(142,93,112,230),width=7)
    else:
        d.arc((cx-38,cy+25,cx+38,cy+88),15,165,fill=(142,93,112,240),width=8)
    # Soft cheek washes.
    for ex in (cx-120,cx+120):
        blush=Image.new("RGBA",(W,H),(0,0,0,0)); bd=ImageDraw.Draw(blush)
        bd.ellipse((ex-43,cy+5,ex+43,cy+53),fill=(221,157,171,90))
        blush=blush.filter(ImageFilter.GaussianBlur(19)); im=Image.alpha_composite(im,blush)
    d=ImageDraw.Draw(im,"RGBA")
    # Drops initially drift upward; after 38s a single drop descends toward the bottom.
    for i in range(5):
        x=cx-120+i*60
        if i==2 and t>=38: y=cy+130+(t-38)*19
        else: y=cy+130-((t*24+i*31)%150)
        d.ellipse((x-8,y-15,x+8,y+15),fill=(139,190,207,220),outline=(103,153,177,180),width=2)
        d.ellipse((x-3,y-9,x+1,y-3),fill=(255,255,255,190))
    # Camera push-in is simulated by a restrained frame vignette and scale cue.
    vignette=Image.new("RGBA",(W,H),(0,0,0,0)); vd=ImageDraw.Draw(vignette)
    vd.rectangle((0,0,W,H),outline=(88,94,86,35),width=34)
    im=Image.alpha_composite(im,vignette).convert("RGB")
    return Image.blend(im,PAPER,.065)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",default="output/episode001-pip-closeup")
    ap.add_argument("--seconds",type=int,default=60)
    ap.add_argument("--fps",type=int,default=12)
    a=ap.parse_args()
    os.makedirs(a.out,exist_ok=True)
    for i in range(a.seconds*a.fps):
        frame(i/a.fps).save(os.path.join(a.out,f"frame_{i:04d}.png"),optimize=True)
    mp4=os.path.join(a.out,"pip-closeup-proof.mp4")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(a.fps),"-i",os.path.join(a.out,"frame_%04d.png"),"-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",mp4],check=True)
    probe=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration:stream=width,height,r_frame_rate","-of","default=noprint_wrappers=1",mp4],text=True)
    print(f"Frames: {a.seconds*a.fps}; output: {mp4}; "+probe.replace("\n","; "))
if __name__=="__main__": main()
