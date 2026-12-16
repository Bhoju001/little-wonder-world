#!/usr/bin/env python3
"""Shot 14 parallax pass: composite the committed layered SVG plate as moving artwork.
Uses CairoSVG for vector rasterization, Pillow for deterministic 2D compositing,
and FFmpeg for H.264 output. No AI inference or paid service.
"""
from PIL import Image, ImageDraw, ImageFilter
import argparse, io, math, os, subprocess, xml.etree.ElementTree as ET
import cairosvg

W,H,FPS,SECONDS = 1280,720,12,12
SVG = "assets/episode-001/backgrounds/shot14-meadow-stream-plate.svg"
GROUPS = ["sky-background","distant-hills","far-tree-line","midground-meadow",
          "stream-ribbon","foreground-grasses","paper-wash"]

def load_layers(path):
    root=ET.parse(path).getroot()
    ns="{http://www.w3.org/2000/svg}"
    defs=root.find(ns+"defs")
    layers={}
    for wanted in GROUPS:
        clone=ET.Element(root.tag,root.attrib)
        if defs is not None: clone.append(ET.fromstring(ET.tostring(defs)))
        for node in root:
            if node.tag==ns+"g" and node.attrib.get("id")==wanted:
                clone.append(ET.fromstring(ET.tostring(node)))
        png=cairosvg.svg2png(bytestring=ET.tostring(clone),output_width=W,output_height=H)
        layers[wanted]=Image.open(io.BytesIO(png)).convert("RGBA")
    return layers

def shifted(layer,dx,dy):
    out=Image.new("RGBA",(W,H),(0,0,0,0))
    out.alpha_composite(layer,(int(dx),int(dy)))
    return out

def frame(layers,t):
    # Gentle camera drift with depth-separated layer motion.
    im=Image.new("RGBA",(W,H),(232,237,220,255))
    drift=math.sin(t*.42)*5 + t*.35
    depth={"sky-background":.08,"distant-hills":.18,"far-tree-line":.30,
           "midground-meadow":.48,"stream-ribbon":.62,"foreground-grasses":.86,
           "paper-wash":0}
    for name in GROUPS:
        dx=-drift*depth[name]
        dy=math.sin(t*.31+depth[name])*2*depth[name]
        im.alpha_composite(shifted(layers[name],dx,dy))
    # Three restrained moving stream glints reinforce the water's direction.
    glint=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(glint)
    for i in range(3):
        x=int((170+i*390+t*(26+i*5))%(W+150))-75
        y=600-i*22+math.sin(t*.8+i)*4
        d.ellipse((x,y,x+64,y+5),fill=(248,250,224,90))
    im=Image.alpha_composite(im,glint.filter(ImageFilter.GaussianBlur(2.2)))
    return im.convert("RGB")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--svg",default=SVG)
    p.add_argument("--out",default="output/episode001-shot14-parallax")
    a=p.parse_args()
    os.makedirs(a.out,exist_ok=True)
    layers=load_layers(a.svg)
    for i in range(SECONDS*FPS):
        frame(layers,i/FPS).save(f"{a.out}/frame_{i:04d}.png",quality=94)
    mp4=f"{a.out}/shot14-parallax.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),
        "-i",f"{a.out}/frame_%04d.png","-c:v","libx264","-crf","18",
        "-pix_fmt","yuv420p","-movflags","+faststart",mp4],check=True)
    meta=subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "format=duration:stream=width,height,r_frame_rate","-of","default=noprint_wrappers=1",mp4],text=True)
    print(f"frames={SECONDS*FPS}; {mp4}; {meta.replace(chr(10),'; ')}")
if __name__=="__main__": main()
