#!/usr/bin/env python3
"""Eight-second seedling performance with animated dew overlay and original foley.

Primary route: authored SVG -> CairoSVG -> Pillow compositing -> FFmpeg.
No model inference, external image service, or paid generation.
"""
import argparse, io, math, os, random, struct, subprocess, wave, xml.etree.ElementTree as ET
from PIL import Image
import cairosvg

W,H,FPS,SECONDS = 1280,720,12,8
SVG = "assets/episode-001/scenes/shot15-seedling-wakes.svg"
OVERLAY = "assets/episode-001/scenes/shot15-dew-sparkle-overlay.svg"

def render_frame(path, overlay, t):
    tree=ET.parse(path); root=tree.getroot()
    progress=max(0.0,min(1.0,(t-1.0)/4.2))
    eased=progress*progress*(3-2*progress)
    left=-7.0 + 10.0*eased + 1.2*math.sin(t*2.1)
    right=7.0 - 10.0*eased - 1.0*math.sin(t*1.8+.4)
    for ident,angle,cx,cy in [("leaf-left",left,648,520),("leaf-right",right,648,485)]:
        node=root.find(".//*[@id='%s']"%ident)
        node.set("transform",f"rotate({angle:.3f} {cx} {cy})")
    bud=root.find(".//*[@id='new-bud']")
    bud.set("transform",f"scale({1+0.07*eased:.4f})")
    base=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=ET.tostring(root),output_width=W,output_height=H))).convert("RGBA")
    # Dew is a separate transparent authored plate. Fade it in after the leaf recovery.
    glow=max(0.0,min(1.0,(t-1.4)/1.8))
    pulse=0.88+0.12*math.sin(t*2.4)
    layer=overlay.copy()
    alpha=layer.getchannel("A").point(lambda p:int(p*glow*pulse))
    layer.putalpha(alpha)
    base.alpha_composite(layer)
    return base.convert("RGB")

def make_foley(path):
    rate=44100; total=rate*SECONDS
    samples=[0.0]*total
    def tone(start,length,freq,gain,decay=5.0):
        first=int(start*rate); count=int(length*rate)
        for j in range(count):
            k=first+j
            if k>=total: break
            samples[k]+=gain*math.exp(-decay*j/(rate*length))*math.sin(2*math.pi*freq*j/rate)
    def noise(start,length,gain,seed,decay=3.0):
        rng=random.Random(seed); first=int(start*rate); count=int(length*rate); prev=0.0
        for j in range(count):
            k=first+j
            if k>=total: break
            prev += .12*(rng.uniform(-1,1)-prev)
            samples[k]+=gain*math.exp(-decay*j/(rate*length))*prev
    tone(1.02,.42,880,.16,4.5); tone(1.05,.55,1320,.07,5.0)
    noise(3.0,1.45,.11,15,2.4)
    tone(6.15,.8,1568,.055,3.8); tone(6.3,.9,1976,.035,3.6)
    peak=max(1.0,max(abs(v) for v in samples)/.72)
    with wave.open(path,"wb") as out:
        out.setnchannels(1); out.setsampwidth(2); out.setframerate(rate)
        out.writeframes(b"".join(struct.pack("<h",int(max(-1,min(1,v/peak))*32767)) for v in samples))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--svg",default=SVG); ap.add_argument("--overlay",default=OVERLAY)
    ap.add_argument("--out",default="output/episode001-seedling-wakes")
    args=ap.parse_args(); os.makedirs(args.out,exist_ok=True)
    overlay=Image.open(io.BytesIO(cairosvg.svg2png(url=args.overlay,output_width=W,output_height=H))).convert("RGBA")
    for i in range(FPS*SECONDS):
        render_frame(args.svg,overlay,i/FPS).save(f"{args.out}/frame_{i:04d}.png")
    silent=f"{args.out}/seedling-wakes.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i",
        f"{args.out}/frame_%04d.png","-c:v","libx264","-crf","17","-pix_fmt","yuv420p",
        "-movflags","+faststart",silent],check=True)
    wav=f"{args.out}/seedling-wakes-foley.wav"; make_foley(wav)
    muxed=f"{args.out}/seedling-wakes-with-foley.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",silent,"-i",wav,"-map","0:v:0",
        "-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","128k","-shortest",
        "-movflags","+faststart",muxed],check=True)
    meta=subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "format=duration:stream=codec_type,width,height,r_frame_rate,codec_name,sample_rate,channels",
        "-of","default=noprint_wrappers=1",muxed],text=True)
    print(f"frames={FPS*SECONDS}; {muxed}; {meta.replace(chr(10),'; ')}")
if __name__=="__main__": main()
