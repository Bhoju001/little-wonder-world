#!/usr/bin/env python3
"""Build a free 15-minute low-poly-style episode MP4 on GitHub Actions.
Uses Pillow for original polygon art, espeak for narration, and FFmpeg for motion/editing.
This is a procedural game-inspired animation, not a neural video render.
"""
from pathlib import Path
import subprocess, textwrap, math
from PIL import Image, ImageDraw, ImageFont

OUT=Path("output/game-style"); OUT.mkdir(parents=True,exist_ok=True)
W,H=720,1280
SCENES=[
("THE STRANGE SIGNAL","The desert yard was quiet. Arin was exploring when a heavy metal cover began to shake. A warm orange light flashed beneath it. Something was moving underground."),
("TINY FOOTPRINTS","Arin noticed tiny paw prints in the yellow sand. They led from the manhole to a concrete barrier. He followed them carefully, wondering what could be hiding below."),
("A FOX NEEDS HELP","A faint cry came from a small drainage opening. Arin knelt down and listened. A little fox was trapped behind a metal grate. It looked frightened, but it was not hurt."),
("THE HIDDEN MECHANISM","Arin searched the yard and found an old control box. He brushed away the sand and discovered a lever. A simple symbol showed that the lever controlled a second exit."),
("THE STORM APPROACHES","Dark clouds gathered far away. The wind pushed sand across the yard. Arin knew he had to act quickly, but he also knew the fox needed a safe way out."),
("UNDER THE DESERT","Arin opened the maintenance hatch and climbed down carefully. In the tunnel, he found the stuck grate. He used the release lever to move the obstruction little by little."),
("THE RESCUE","The grate finally opened. Arin stayed calm and gave the fox room to move. The little animal stepped out. Together they climbed back toward the daylight as the storm rumbled above."),
("A NEW MYSTERY","Outside, the storm passed. The fox was safe and soon reunited with its family. Then the orange tag blinked again. A second signal appeared near the distant ridge. Arin smiled. Another adventure was waiting.")
]
def font(size,bold=False):
    paths=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for p in paths:
        try:return ImageFont.truetype(p,size)
        except:pass
    return ImageFont.load_default()
def draw_scene(i,title,body):
    im=Image.new("RGB",(W,H),(92,177,226)); d=ImageDraw.Draw(im)
    # chunky clouds
    for x,y in [(70,130),(430,190),(260,80)]:
        d.ellipse((x,y,x+170,y+65),fill=(247,249,245))
        d.ellipse((x+35,y-25,x+115,y+65),fill=(247,249,245))
    # distant ridge
    d.polygon([(0,600),(170,470),(330,590),(520,455),(720,570),(720,850),(0,850)],fill=(184,143,83))
    # sand
    d.rectangle((0,650,W,H),fill=(224,185,104))
    # fence
    for x in range(15,W,75):
        d.line((x,550,x,820),fill=(90,94,91),width=5)
    for y in [575,650,725,800]: d.line((0,y,W,y),fill=(100,104,100),width=3)
    # cacti
    for x in [70,620]:
        d.rectangle((x,570,x+28,690),fill=(47,135,74))
        d.rectangle((x-20,610,x+2,632),fill=(47,135,74))
        d.rectangle((x-20,590,x-2,632),fill=(47,135,74))
    # barriers
    for x in [170,500]:
        d.polygon([(x,730),(x+135,730),(x+150,790),(x-10,790)],fill=(190,194,190))
        d.line((x,735,x+130,735),fill=(225,228,221),width=5)
    # manhole
    d.ellipse((275,800,465,880),fill=(74,78,78),outline=(42,45,46),width=8)
    d.ellipse((295,813,445,867),outline=(132,137,135),width=4)
    # Arin: consistent avatar with glasses and radiation shirt
    ax=345+(i%3-1)*65
    d.ellipse((ax-42,650,ax+42,735),fill=(205,151,111),outline=(55,48,42),width=4)
    d.pieslice((ax-45,640,ax+45,715),180,360,fill=(43,37,34))
    d.rectangle((ax-43,680,ax-5,705),outline=(20,24,29),width=7)
    d.rectangle((ax+5,680,ax+43,705),outline=(20,24,29),width=7)
    d.line((ax-5,692,ax+5,692),fill=(20,24,29),width=6)
    d.polygon([(ax-48,740),(ax+48,740),(ax+62,875),(ax-62,875)],fill=(238,238,225))
    d.ellipse((ax-25,780,ax+25,830),fill=(244,192,39),outline=(25,25,25),width=5)
    d.text((ax-17,789),"☢",font=font(34,True),fill=(20,20,20))
    d.polygon([(ax-55,870),(ax-5,870),(ax-15,1020),(ax-65,1020)],fill=(35,62,103))
    d.polygon([(ax+5,870),(ax+55,870),(ax+65,1020),(ax+15,1020)],fill=(35,62,103))
    d.ellipse((ax-80,1000,ax-10,1035),fill=(35,35,38)); d.ellipse((ax+10,1000,ax+80,1035),fill=(35,35,38))
    # fox appears later
    if i>=2:
        fx=520
        d.ellipse((fx-42,850,fx+42,900),fill=(205,105,42))
        d.polygon([(fx-34,860),(fx-28,825),(fx-5,855)],fill=(205,105,42))
        d.polygon([(fx+8,855),(fx+32,825),(fx+35,866)],fill=(205,105,42))
        d.ellipse((fx-18,866,fx-8,878),fill=(250,225,190))
        d.ellipse((fx+8,866,fx+18,878),fill=(250,225,190))
    # title panel
    d.rounded_rectangle((35,55,685,205),radius=28,fill=(20,31,42))
    d.text((60,85),title,font=font(34,True),fill=(255,213,70))
    # lower caption panel
    d.rounded_rectangle((35,1070,685,1235),radius=24,fill=(20,31,42))
    lines=textwrap.wrap(body,48)[:4]
    for j,line in enumerate(lines): d.text((58,1090+j*34),line,font=font(22),fill=(255,255,255))
    return im

concat=[]
for i,(title,body) in enumerate(SCENES):
    img=OUT/f"scene_{i+1:02}.png"; draw_scene(i,title,body).save(img)
    wav=OUT/f"voice_{i+1:02}.wav"
    subprocess.run(["espeak","-s","145","-v","en-us","-w",str(wav),body],check=True)
    # Each segment has a 112.5s visual duration; slow pan/zoom keeps movement subtle.
    seg=OUT/f"segment_{i+1:02}.mp4"
    vf="scale=792:1408,zoompan=z='min(zoom+0.00035,1.12)':d=3375:s=720x1280:fps=30,setsar=1"
    subprocess.run(["ffmpeg","-y","-loop","1","-i",str(img),"-i",str(wav),"-t","112.5","-vf",vf,"-r","30","-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p","-c:a","aac","-b:a","96k","-af","apad=pad_dur=112.5","-shortest",str(seg)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    concat.append(seg)
lst=OUT/"concat.txt"
lst.write_text("\n".join(f"file '{p.resolve()}'" for p in concat))
final=OUT/"DR_Unibob_Kid_15min_The_Secret_Beneath_the_Desert.mp4"
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(lst),"-c","copy","-movflags","+faststart",str(final)],check=True)
print(f"Created {final} ({final.stat().st_size} bytes)")
