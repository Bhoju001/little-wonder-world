#!/usr/bin/env python3
"""Render a short original 2D watercolor-style Unibob animation using Pillow.

This is a lightweight, reproducible prototype (no paid APIs or external assets).
Run: python animation/render_2d_watercolor.py --out output/2d-preview --seconds 12 --fps 12
Then encode the numbered PNGs with FFmpeg.
"""
from PIL import Image, ImageDraw, ImageFilter
import argparse, math, os, random

W, H = 960, 540
SCALE = 2
random.seed(27)
PAPER = None


def paper_texture():
    im = Image.new("RGB", (W*SCALE, H*SCALE), (246, 239, 216))
    px = im.load()
    for _ in range(21000):
        x, y = random.randrange(im.width), random.randrange(im.height)
        r, g, b = px[x, y]
        d = random.choice([-8, -5, 4, 6, 9])
        px[x, y] = (max(0,min(255,r+d)), max(0,min(255,g+d)), max(0,min(255,b+d)))
    return im


def draw_scene(frame, total):
    global PAPER
    t = frame / 12.0
    pigment_rng = random.Random(808)
    im = Image.new("RGB", (W*SCALE, H*SCALE), (220, 235, 224))
    d = ImageDraw.Draw(im, "RGBA")
    def xy(v): return int(v*SCALE)
    def ellipse(box, fill, outline=None, width=1):
        d.ellipse(tuple(xy(v) for v in box), fill=fill, outline=outline, width=xy(width))
    def poly(points, fill):
        d.polygon([(xy(x),xy(y)) for x,y in points], fill=fill)
    def line(points, fill, width):
        d.line([(xy(x),xy(y)) for x,y in points], fill=fill, width=xy(width), joint="curve")

    # Soft sky, distant watercolor hills and a warm morning sun.
    d.rectangle((0,0,W*SCALE,H*SCALE), fill=(215,232,222,255))
    ellipse((730,45,840,155),(255,218,139,180))
    poly([(-30,330),(120,240),(270,320),(430,225),(610,325),(790,235),(1000,330),(1000,600),(-30,600)],(157,190,153,180))
    poly([(-20,390),(170,305),(350,390),(520,300),(720,390),(900,315),(1000,370),(1000,600),(-20,600)],(116,164,122,210))
    poly([(-20,445),(180,390),(360,435),(560,370),(770,445),(950,385),(1000,420),(1000,600),(-20,600)],(91,143,104,235))
    # Large friendly tree on the left.
    poly([(90,385),(112,205),(145,205),(160,385)],(126,91,66,255))
    for bx,by,rx,ry in [(105,195,78,60),(55,220,62,50),(160,225,65,52),(115,155,58,48)]:
        ellipse((bx-rx,by-ry,bx+rx,by+ry),(101,151,105,220))
    # Clouds drift gently.
    cx = (90 + (t*9)%1000)
    for ox,oy,rx in [(-25,0,30),(0,-12,38),(32,0,28)]:
        ellipse((cx+ox-rx,90+oy-22,cx+ox+rx,90+oy+22),(255,255,244,210))
    # Tiny flowers and grass strokes.
    for i in range(18):
        x = (i*61+18)%W
        y = 440 + (i%4)*18
        line([(x,y+15),(x+2,y-5)],(63,117,75,190),2)
        for a in range(5):
            ang = a*math.tau/5
            ex,ey=x+7*math.cos(ang),y-5+7*math.sin(ang)
            ellipse((ex-4,ey-4,ex+4,ey+4),(242,174,175,220))
        ellipse((x-3,y-8,x+3,y-2),(246,204,105,255))

    # Character motion: a small walk-in, squash/stretch bounce and waving arm.
    bob = math.sin(t*math.tau*1.25)*5
    walk = min(1.0, t/2.0)
    cx = 470 + 25*math.sin(t*0.65)
    cy = 345 + bob
    # Ground shadow.
    ellipse((cx-92,452,cx+92,474),(45,75,52,55))
    # Feet alternate for a gentle walking cycle.
    stride = math.sin(t*math.tau*1.25)*10*walk
    ellipse((cx-48+stride,418+ bob,cx-4+stride,446+bob),(190,111,68,255))
    ellipse((cx+8-stride,418+bob,cx+54-stride,446+bob),(190,111,68,255))
    # Body silhouette with warm watercolor edge.
    ellipse((cx-79,220+bob,cx+79,420+bob),(245,190,92,255),(181,128,65,220),3)
    # Overalls.
    ellipse((cx-58,330+bob,cx+58,420+bob),(91,137,177,255),(62,96,132,255),3)
    poly([(cx-40,322+bob),(cx-31,275+bob),(cx+31,275+bob),(cx+40,322+bob)],(91,137,177,255))
    line([(cx-32,293+bob),(cx-48,270+bob)],(69,105,143,255),8)
    line([(cx+32,293+bob),(cx+48,270+bob)],(69,105,143,255),8)
    ellipse((cx-43,267+bob,cx-34,276+bob),(255,225,160,255))
    ellipse((cx+34,267+bob,cx+43,276+bob),(255,225,160,255))
    # Face, blink every few seconds.
    blink = (int(t*12)%48 in (0,1))
    if blink:
        line([(cx-35,278+bob),(cx-18,278+bob)],(66,54,49,255),4)
        line([(cx+18,278+bob),(cx+35,278+bob)],(66,54,49,255),4)
    else:
        ellipse((cx-39,258+bob,cx-15,291+bob),(255,250,230,255))
        ellipse((cx+15,258+bob,cx+39,291+bob),(255,250,230,255))
        ellipse((cx-30,269+bob,cx-20,285+bob),(48,47,55,255))
        ellipse((cx+20,269+bob,cx+30,285+bob),(48,47,55,255))
        ellipse((cx-29,268+bob,cx-25,274+bob),(255,255,255,255))
        ellipse((cx+21,268+bob,cx+25,274+bob),(255,255,255,255))
    # Smile.
    d.arc((xy(cx-20),xy(282+bob),xy(cx+20),xy(310+bob)),10,170,fill=(92,53,47,255),width=xy(3))
    # Tuft.
    poly([(cx-10,224+bob),(cx+2,195+bob),(cx+13,222+bob),(cx+27,205+bob),(cx+28,235+bob)],(207,111,67,255))
    # One arm swings; the other waves with eased oscillation.
    line([(cx-66,315+bob),(cx-98,350+bob+stride*.3)],(245,190,92,255),17)
    wave = math.sin(t*math.tau*1.6)
    hand_x, hand_y = cx+96+wave*9, 245+math.sin(t*math.tau*1.6+0.8)*11+bob
    line([(cx+65,315+bob),(cx+85,280+bob),(hand_x,hand_y)],(245,190,92,255),17)
    ellipse((hand_x-13,hand_y-13,hand_x+13,hand_y+13),(245,190,92,255),(181,128,65,220),2)
    # A few translucent pigment blooms make the frame feel painted, not flat vector art.
    overlay = Image.new("RGBA", im.size, (0,0,0,0))
    od = ImageDraw.Draw(overlay, "RGBA")
    for i in range(28):
        x = pigment_rng.randrange(W*SCALE); y = pigment_rng.randrange(H*SCALE)
        r = pigment_rng.randrange(5,20)*SCALE
        od.ellipse((x-r,y-r,x+r,y+r), fill=(255,255,255,pigment_rng.randrange(3,10)))
    im = Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")
    im = im.resize((W,H), Image.Resampling.LANCZOS)
    # Stable paper grain and pigment marks avoid distracting frame-to-frame flicker.
    if PAPER is None:
        PAPER = paper_texture().resize((W,H), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))
    im = Image.blend(im, PAPER, 0.10)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="output/2d-preview")
    ap.add_argument("--seconds", type=int, default=12)
    ap.add_argument("--fps", type=int, default=12)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    total = args.seconds * args.fps
    for frame in range(total):
        draw_scene(frame, total).save(os.path.join(args.out, f"frame_{frame:04d}.png"), optimize=True)
    print(f"Rendered {total} frames at {args.fps} fps into {args.out}")

if __name__ == "__main__":
    main()
