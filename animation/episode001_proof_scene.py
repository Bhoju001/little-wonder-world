#!/usr/bin/env python3
"""Episode 001: 60-second proof scene, hand-drawn Pillow animation.
Original watercolor-inspired artwork; no generated/copyrighted assets or paid APIs.
"""
from PIL import Image, ImageDraw, ImageFilter
import argparse, math, os, random

W,H=960,540
random.seed(41)
PAPER=Image.new("RGB",(W,H),(244,235,211))
pd=ImageDraw.Draw(PAPER,"RGBA")
for _ in range(15000):
    x=random.randrange(W); y=random.randrange(H); a=random.randrange(2,13)
    pd.ellipse((x,y,x+random.randrange(1,4),y+random.randrange(1,4)),fill=(94,77,55,a))
PAPER=PAPER.filter(ImageFilter.GaussianBlur(.25))

def draw_frame(t):
    im=Image.new("RGBA",(W,H),(211,226,221,255))
    d=ImageDraw.Draw(im,"RGBA")
    def ell(box,fill,outline=None,width=1):
        d.ellipse(tuple(map(int,box)),fill=fill,outline=outline,width=width)
    def poly(points,fill,outline=None):
        d.polygon([(int(x),int(y)) for x,y in points],fill=fill)
        if outline: d.line(points+[points[0]],fill=outline,width=2,joint="curve")
    def line(points,fill,width=3):
        d.line([(int(x),int(y)) for x,y in points],fill=fill,width=width,joint="curve")
    def cloud(cx,cy,s=1,alpha=230):
        col=(202,198,211,alpha); edge=(132,132,151,180)
        ell((cx-52*s,cy-13*s,cx+52*s,cy+25*s),col,edge,2)
        ell((cx-38*s,cy-36*s,cx+8*s,cy+25*s),col,edge,2)
        ell((cx-5*s,cy-48*s,cx+43*s,cy+23*s),col,edge,2)
        ell((cx+24*s,cy-23*s,cx+68*s,cy+25*s),col,edge,2)
    # Paper sky wash and distant hills
    d.rectangle((0,0,W,H),fill=(210,226,221,255))
    for i in range(7):
        y=80+i*19
        line([(0,y),(160,y-8),(330,y+3),(520,y-11),(760,y+5),(960,y-5)],(245,239,220,18),12)
    ell((755,52,856,153),(246,199,126,155))
    poly([(-20,340),(120,245),(245,310),(390,220),(555,324),(735,236),(990,330),(990,560),(-20,560)],(152,174,145,255))
    poly([(-20,405),(160,315),(330,390),(500,302),(680,394),(855,315),(990,390),(990,560),(-20,560)],(117,151,119,255))
    poly([(-20,455),(160,390),(360,442),(550,375),(760,446),(960,390),(990,420),(990,560),(-20,560)],(91,126,94,255))
    # dry stream and foreground bank
    poly([(0,478),(160,448),(330,470),(510,450),(700,468),(960,442),(960,540),(0,540)],(181,151,111,255))
    line([(0,492),(190,467),(380,488),(560,466),(770,484),(960,458)],(224,193,151,170),9)
    # painterly trees
    for x,y,s in [(92,310,1),(825,310,.9),(710,345,.65)]:
        line([(x,y+75),(x+8,y-30)],(105,78,59,255),15)
        for dx,dy,rx,ry in [(-30,-40,55,43),(18,-55,60,48),(55,-22,45,37),(-58,-10,40,35)]:
            ell((x+dx-rx,y+dy-ry,x+dx+rx,y+dy+ry),(93,139,103,190),(84,119,88,90),2)
    # tiny flowers and blades
    for i in range(28):
        x=(i*43+19)%W; y=470+(i%3)*12
        line([(x,y+12),(x-2,y-5)],(72,112,74,220),2)
        ell((x-5,y-10,x+5,y),(223,157,161,220))
        ell((x-2,y-7,x+2,y-3),(238,197,112,255))
    # dry seedling near stream
    sx,sy=730,438
    line([(sx,sy),(sx-4,sy-50)],(91,125,74,255),5)
    leaf_bend=math.sin(t*1.5)*2
    ell((sx-42+leaf_bend,sy-55,sx-4,sy-38),(112,151,91,255))
    ell((sx-3,sy-68,sx+32,sy-48),(112,151,91,255))
    ell((sx-11,sy-4,sx+11,sy+8),(130,96,69,255))
    # Nia, little red-brown squirrel watching the cloud
    nx,ny=835,410
    ell((nx-24,ny-48,nx+25,ny+5),(156,91,67,255),(104,64,54,255),2)
    ell((nx-23,ny-78,nx+22,ny-38),(177,111,78,255),(104,64,54,255),2)
    ell((nx-25,ny-94,nx-7,ny-68),(177,111,78,255))
    ell((nx+7,ny-94,nx+25,ny-68),(177,111,78,255))
    ell((nx-11,ny-65,nx-5,ny-57),(250,239,216,255))
    ell((nx+7,ny-65,nx+13,ny-57),(250,239,216,255))
    ell((nx-8,ny-63,nx-5,ny-58),(52,43,43,255))
    ell((nx+9,ny-63,nx+12,ny-58),(52,43,43,255))
    ell((nx-5,ny-51,nx+5,ny-45),(229,175,151,255))
    # Unibob enters from left; scarf and satchel are signature colors
    enter=min(1,max(0,(t-2)/5))
    ux=170+enter*100
    uy=390+math.sin(t*2.1)*3
    # shadow
    ell((ux-48,uy+37,ux+49,uy+51),(46,62,49,55))
    # legs
    line([(ux-17,uy+16),(ux-25,uy+43)],(88,81,69,255),11)
    line([(ux+17,uy+16),(ux+24,uy+43)],(88,81,69,255),11)
    ell((ux-42,uy+35,ux-12,uy+48),(86,75,66,255))
    ell((ux+10,uy+35,ux+40,uy+48),(86,75,66,255))
    # body
    ell((ux-43,uy-43,ux+43,uy+29),(229,183,118,255),(116,89,69,255),3)
    # head
    ell((ux-40,uy-105,ux+42,uy-25),(235,195,143,255),(116,89,69,255),3)
    # teal scarf
    poly([(ux-36,uy-35),(ux+35,uy-35),(ux+26,uy-17),(ux-25,uy-17)],(65,133,139,255))
    poly([(ux+22,uy-28),(ux+52,uy-13),(ux+35,uy+7)],(65,133,139,255))
    # satchel
    ell((ux+27,uy-5,ux+55,uy+27),(196,145,73,255),(121,88,51,255),2)
    # eyes, brows, smile
    ell((ux-19,uy-76,ux-5,uy-56),(250,244,224,255))
    ell((ux+8,uy-76,ux+22,uy-56),(250,244,224,255))
    ell((ux-14,uy-70,ux-7,uy-58),(53,51,49,255))
    ell((ux+12,uy-70,ux+19,uy-58),(53,51,49,255))
    d.arc((ux-10,uy-65,ux+12,uy-42),10,165,fill=(111,66,58,255),width=2)
    # Pip floating above stream
    pcx,pcy=555,190+math.sin(t*1.25)*8
    cloud(pcx,pcy,1.0)
    # worried eyes on Pip
    ell((pcx-17,pcy-4,pcx-8,pcy+9),(66,65,79,240))
    ell((pcx+12,pcy-4,pcx+21,pcy+9),(66,65,79,240))
    d.arc((pcx-9,pcy+7,pcx+12,pcy+22),190,345,fill=(95,79,91,230),width=2)
    # floating drops drift upward in first half; one falls at 44s
    for i in range(5):
        phase=(t*23+i*31)%120
        dx=pcx-20+i*10
        if t<43:
            dy=245-phase*1.35
        elif i==2:
            dy=255-(t-43)*9
        else:
            dy=245-phase*1.35
        ell((dx-4,dy-8,dx+4,dy+8),(112,167,190,205))
    # tiny drop lands, seedling lifts and greens
    if t>43:
        growth=min(1,(t-43)/10)
        line([(sx,sy),(sx-4-growth*4,sy-50-growth*15)],(83,133,77,255),5)
        ell((sx-48-growth*8,sy-70-growth*10,sx-3,sy-43),(119,169,91,255))
        ell((sx-3,sy-79-growth*10,sx+40,sy-48),(119,169,91,255))
        ell((sx-6,sy-16,sx+6,sy-4),(105,170,201,230))
    # subtle pigment granulation fixed across frames
    im=im.convert("RGB")
    im=Image.blend(im,PAPER,0.075)
    return im

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",default="output/episode001-proof")
    ap.add_argument("--seconds",type=int,default=60)
    ap.add_argument("--fps",type=int,default=12)
    a=ap.parse_args()
    os.makedirs(a.out,exist_ok=True)
    total=a.seconds*a.fps
    for f in range(total):
        draw_frame(f/a.fps).save(os.path.join(a.out,f"frame_{f:04d}.png"),optimize=True)
    print(f"Rendered {total} frames ({a.seconds}s at {a.fps}fps)")
if __name__=="__main__": main()
