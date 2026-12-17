#!/usr/bin/env python3
"""Eight-second hand-authored seedling performance shot for Episode 001.
CairoSVG rasterizes the authored SVG plate; Pillow adds gentle leaf acting;
FFmpeg encodes the delivery preview. Deterministic, no AI inference.
"""
import argparse, io, math, os, subprocess, xml.etree.ElementTree as ET
from PIL import Image
import cairosvg

W,H,FPS,SECONDS = 1280,720,12,8
SVG = "assets/episode-001/scenes/shot15-seedling-wakes.svg"

def render_frame(path, t):
    tree=ET.parse(path); root=tree.getroot()
    ns="{http://www.w3.org/2000/svg}"
    # Tiny easing gesture: drooped leaves lift after the first drop lands.
    progress=max(0.0,min(1.0,(t-1.0)/4.2))
    eased=progress*progress*(3-2*progress)
    left=-7.0 + 10.0*eased + 1.2*math.sin(t*2.1)
    right=7.0 - 10.0*eased - 1.0*math.sin(t*1.8+.4)
    for ident,angle,cx,cy in [
        ("leaf-left",left,648,520),("leaf-right",right,648,485)]:
        node=root.find(".//*[@id='%s']"%ident)
        node.set("transform",f"rotate({angle:.3f} {cx} {cy})")
    # Bud opens subtly during the final third.
    bud=root.find(".//*[@id='new-bud']")
    bud.set("transform",f"scale({1+0.07*eased:.4f})")
    png=cairosvg.svg2png(bytestring=ET.tostring(root),output_width=W,output_height=H)
    return Image.open(io.BytesIO(png)).convert("RGB")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--svg",default=SVG)
    ap.add_argument("--out",default="output/episode001-seedling-wakes")
    args=ap.parse_args(); os.makedirs(args.out,exist_ok=True)
    for i in range(FPS*SECONDS):
        render_frame(args.svg,i/FPS).save(f"{args.out}/frame_{i:04d}.png")
    mp4=f"{args.out}/seedling-wakes.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),
        "-i",f"{args.out}/frame_%04d.png","-c:v","libx264","-crf","17",
        "-pix_fmt","yuv420p","-movflags","+faststart",mp4],check=True)
    meta=subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "format=duration:stream=width,height,r_frame_rate","-of","default=noprint_wrappers=1",mp4],text=True)
    print(f"frames={FPS*SECONDS}; {mp4}; {meta.replace(chr(10),'; ')}")
if __name__=="__main__": main()
