#!/usr/bin/env python3
"""Episode 001 Scene 5 insert: friends listen for the forest's quiet rhythm.
Hand-authored 2D Pillow animation; deterministic and free of inference services.
"""
from PIL import Image, ImageDraw, ImageFilter
import math, random, os, subprocess, argparse
W,H=1280,720
random.seed(51)

def make_frame(t):
    im=Image.new("RGB",(W,H),(224,232,213))
    d=ImageDraw.Draw(im,"RGBA")
    # Soft layered distance, valley floor and stream.
    d.ellipse((-220,170,650,760),fill=(166,190,157,210))
    d.ellipse((500,150,1510,760),fill=(143,177,145,215))
    d.rectangle((0,500,W,H),fill=(180,178,139,255))
    d.polygon([(0,540),(250,500),(480,555),(770,510),(1000,550),(1280,505),(1280,720),(0,720)],fill=(129,164,127,255))
    # Distant trees with soft crowns and fine trunks.
    for x,y,s in [(120,420,.9),(270,445,.7),(1010,430,.85),(1150,455,.65),(850,440,.55)]:
        d.line((x,y+80*s,x,y-35*s),fill=(105,112,82,180),width=max(3,int(7*s)))
        for ox,oy,r in [(-25,-30,34),(8,-52,39),(34,-22,32),(-2,-5,35)]:
            d.ellipse((x+(ox-r)*s,y+(oy-r)*s,x+(ox+r)*s,y+(oy+r)*s),fill=(105,151,108,125))
    # Water ribbon; highlights shimmer gently.
    d.polygon([(0,610),(210,580),(430,615),(680,590),(900,625),(1280,590),(1280,690),(900,680),(650,650),(390,685),(160,650),(0,675)],fill=(105,162,172,185))
    for j in range(7):
        x=(j*193+int(t*35))%W
        d.arc((x,615+(j%3)*12,x+90,640+(j%3)*12),180,350,fill=(222,241,221,150),width=3)
    # Unibob silhouette, scarf and satchel, listening pose at left.
    bob=(430,500+int(2*math.sin(t*1.2)))
    d.ellipse((bob[0]-42,bob[1]-125,bob[0]+42,bob[1]-38),fill=(237,190,137,255),outline=(104,91,77,230),width=4)
    d.rounded_rectangle((bob[0]-49,bob[1]-43,bob[0]+49,bob[1]+88),radius=28,fill=(75,135,133,255),outline=(83,93,81,230),width=4)
    d.polygon([(bob[0]-42,bob[1]-35),(bob[0]+42,bob[1]-35),(bob[0]+70,bob[1]+8),(bob[0]+20,bob[1]+2)],fill=(45,137,153,255))
    d.rounded_rectangle((bob[0]+40,bob[1]+3,bob[0]+82,bob[1]+62),radius=9,fill=(202,155,82,255),outline=(105,91,67,220),width=3)
    # closed eyes: listening rather than speaking
    d.arc((bob[0]-25,bob[1]-90,bob[0]-3,bob[1]-75),190,345,fill=(71,65,62,255),width=3)
    d.arc((bob[0]+3,bob[1]-90,bob[0]+25,bob[1]-75),190,345,fill=(71,65,62,255),width=3)
    # Nia, small squirrel companion, facing the sound of the stream.
    nx,ny=760,535
    d.ellipse((nx-35,ny-82,nx+35,ny-12),fill=(169,104,75,255),outline=(102,74,61,255),width=4)
    d.ellipse((nx-21,ny-54,nx+21,ny-25),fill=(235,208,174,255))
    d.ellipse((nx-24,ny-100,nx-2,ny-65),fill=(169,104,75,255))
    d.ellipse((nx+2,ny-100,nx+24,ny-65),fill=(169,104,75,255))
    d.ellipse((nx-14,ny-58,nx-8,ny-52),fill=(55,51,47,255))
    d.ellipse((nx+8,ny-58,nx+14,ny-52),fill=(55,51,47,255))
    d.rounded_rectangle((nx-38,ny-12,nx+38,ny+66),radius=24,fill=(166,105,75,255),outline=(102,74,61,255),width=4)
    d.arc((nx+12,ny-5,nx+110,ny+92),190,350,fill=(156,95,69,255),width=15)
    d.polygon([(nx-27,ny-8),(nx+27,ny-8),(nx+39,ny+8),(nx-35,ny+8)],fill=(111,151,99,255))
    # Sound rings pulse outward on the three beats: tok... shh... tap-tap.
    beat=[1.4,5.5,9.0,10.0]
    for k,bt in enumerate(beat):
        age=t-bt
        if 0<=age<2.0:
            r=18+age*82
            cx,cy=640,600
            alpha=int(145*(1-age/2))
            d.arc((cx-r,cy-r*.42,cx+r,cy+r*.42),190,350,fill=(241,248,216,alpha),width=5)
    # Small drifting leaves give the rhythm a visible, gentle pulse.
    for i in range(5):
        x=(170+i*230+int(t*(14+i*2)))%W
        y=350+int(18*math.sin(t*1.4+i))
        d.ellipse((x-10,y-4,x+10,y+4),fill=(115,151,94,190))
    # Watercolor paper texture, deterministic and very subtle.
    grain=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(grain)
    for _ in range(1800):
        x=random.randrange(W); y=random.randrange(H)
        gd.point((x,y),fill=(78,88,70,random.randrange(3,13)))
    im=Image.alpha_composite(im.convert("RGBA"),grain).convert("RGB")
    return im.filter(ImageFilter.GaussianBlur(.22))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",default="output/episode001-listen-forest")
    p.add_argument("--seconds",type=int,default=15)
    p.add_argument("--fps",type=int,default=12)
    a=p.parse_args()
    os.makedirs(a.out,exist_ok=True)
    for i in range(a.seconds*a.fps):
        make_frame(i/a.fps).save(f"{a.out}/frame_{i:04d}.png",optimize=True)
    mp4=f"{a.out}/listen-to-forest.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(a.fps),"-i",f"{a.out}/frame_%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",mp4],check=True)
    info=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration:stream=width,height,r_frame_rate","-of","default=noprint_wrappers=1",mp4],text=True)
    print(f"frames={a.seconds*a.fps}; {mp4}; {info.replace(chr(10),'; ')}")
if __name__=="__main__": main()
