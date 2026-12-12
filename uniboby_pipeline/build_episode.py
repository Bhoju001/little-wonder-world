import json, os, math, subprocess, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"output"
ART=OUT/"art"
W,H=1280,720
ART.mkdir(parents=True,exist_ok=True)
data=json.loads((ROOT/"episodes/episode.json").read_text(encoding="utf-8"))
target_minutes=max(1,int(os.getenv("TARGET_MINUTES","30")))
target_seconds=target_minutes*60
word_count=sum(len(s.get("narration","").split()) for s in data["scenes"])
if target_minutes >= 30 and word_count < 3800:
    raise SystemExit(f"30-minute narration needs about 3,800-4,500 words; current script has {word_count}. Expand the episode script before rendering to avoid long silent gaps.")
base_seconds=sum(int(s.get("duration",15)) for s in data["scenes"])
scaled=[int(int(s.get("duration",15))*target_seconds/base_seconds) for s in data["scenes"]]
for j,s in enumerate(data["scenes"]): s["duration"]=scaled[j]
scaled[-1]+=target_seconds-sum(scaled)
def font(size,bold=False):
    candidates=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for p in candidates:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()
def wrap(draw,txt,f,maxw):
    words=txt.split(); lines=[]; line=""
    for word in words:
        test=(line+" "+word).strip()
        if draw.textbbox((0,0),test,font=f)[2] <= maxw: line=test
        else:
            if line: lines.append(line)
            line=word
    if line: lines.append(line)
    return lines
def make_scene(i,scene,total):
    # Soft layered sky, paper grain and rolling watercolor hills.
    palettes=[((206,220,215),(112,151,128)),((214,222,215),(120,157,135)),((224,215,220),(145,151,166)),((246,224,172),(165,177,139)),((190,220,211),(100,167,153)),((245,211,178),(117,151,132))]
    top,ground=palettes[i%len(palettes)]
    im=Image.new("RGB",(W,H)); px=im.load()
    for y in range(H):
        t=y/H
        c=tuple(int(top[k]*(1-t)+ground[k]*t) for k in range(3))
        for x in range(W): px[x,y]=c
    d=ImageDraw.Draw(im,"RGBA")
    # cloud washes and distant hills
    for x,y,r in [(170,130,100),(390,95,80),(1000,140,120),(1130,90,65)]:
        d.ellipse((x-r,y-r//2,x+r,y+r//2),fill=(255,255,245,65))
    d.ellipse((-160,300,650,760),fill=(74,125,104,100))
    d.ellipse((430,330,1450,790),fill=(90,145,119,105))
    # river ribbon
    river=(128,143,143,210) if i<3 else (74,157,184,220)
    d.polygon([(0,560),(230,470),(480,520),(700,450),(950,510),(1280,430),(1280,720),(0,720)],fill=river)
    for j in range(9):
        x=80+j*145; y=560+(j%3)*35
        col=[(255,220,120,180),(150,215,240,160),(242,160,190,170),(160,220,170,160)][(j+i)%4] if i>=3 else (230,235,225,70)
        d.arc((x,y,x+105,y+30),0,180,fill=col,width=5)
    # willow trunk
    d.rounded_rectangle((1040,260,1070,560),radius=14,fill=(102,83,65,220))
    for x,y in [(980,260),(1080,240),(1130,300),(1010,330)]:
        d.ellipse((x-90,y-55,x+90,y+55),fill=(83,135,100,190))
    # Kiro fox: orange head, ears, body, teal scarf
    def fox(x,y,s=1):
        d.ellipse((x-45*s,y-5*s,x+45*s,y+95*s),fill=(204,119,67,255))
        d.polygon([(x-38*s,y+10*s),(x-34*s,y-45*s),(x-3*s,y+1*s)],fill=(204,119,67,255))
        d.polygon([(x+4*s,y+1*s),(x+37*s,y-45*s),(x+38*s,y+12*s)],fill=(204,119,67,255))
        d.ellipse((x-33*s,y+10*s,x+33*s,y+73*s),fill=(244,205,164,255))
        d.ellipse((x-17*s,y+30*s,x-9*s,y+39*s),fill=(48,48,48,255)); d.ellipse((x+9*s,y+30*s,x+17*s,y+39*s),fill=(48,48,48,255))
        d.arc((x-12*s,y+40*s,x+12*s,y+58*s),0,180,fill=(80,50,45,255),width=max(2,int(3*s)))
        d.rounded_rectangle((x-42*s,y+72*s,x+42*s,y+89*s),radius=8,fill=(52,151,151,255))
    def rabbit(x,y,s=1):
        d.ellipse((x-43*s,y+12*s,x+43*s,y+105*s),fill=(248,245,229,255))
        d.ellipse((x-36*s,y-8*s,x+36*s,y+65*s),fill=(250,248,235,255))
        d.ellipse((x-31*s,y-88*s,x-4*s,y+20*s),fill=(250,248,235,255))
        d.ellipse((x+4*s,y-88*s,x+31*s,y+20*s),fill=(250,248,235,255))
        d.ellipse((x-16*s,y+16*s,x-8*s,y+25*s),fill=(50,50,50,255)); d.ellipse((x+8*s,y+16*s,x+16*s,y+25*s),fill=(50,50,50,255))
        d.rounded_rectangle((x+17*s,y+66*s,x+57*s,y+105*s),radius=8,fill=(221,177,79,255))
    def mist(x,y):
        for dx,dy,r in [(-32,8,38),(0,-10,48),(34,8,36),(2,25,42)]:
            d.ellipse((x+dx-r,y+dy-r,x+dx+r,y+dy+r),fill=(180,154,207,225))
        d.ellipse((x-18,y+2,x-9,y+13),fill=(55,55,70,255)); d.ellipse((x+10,y+2,x+19,y+13),fill=(55,55,70,255))
        d.arc((x-10,y+8,x+10,y+24),0,180,fill=(75,60,85,255),width=3)
    fox(330,405,1.1); rabbit(500,410,1.0)
    if i>=1: mist(790,390)
    # small painted flowers
    for x,y,c in [(180,500,(247,193,118,240)),(650,480,(240,170,190,230)),(1170,500,(245,220,130,230))]:
        for a in range(5):
            ang=a*math.pi*2/5
            d.ellipse((x+math.cos(ang)*13-8,y+math.sin(ang)*13-8,x+math.cos(ang)*13+8,y+math.sin(ang)*13+8),fill=c)
        d.ellipse((x-5,y-5,x+5,y+5),fill=(255,239,180,255))
    # paper texture
    overlay=Image.new("RGBA",(W,H),(255,255,255,0)); od=ImageDraw.Draw(overlay)
    for k in range(450):
        x=(k*97)%W; y=(k*193)%H
        od.ellipse((x,y,x+2,y+2),fill=(255,255,255,18))
    im=Image.alpha_composite(im.convert("RGBA"),overlay).convert("RGB")
    d=ImageDraw.Draw(im,"RGBA")
    # lower translucent caption band
    d.rounded_rectangle((55,590,1225,690),radius=24,fill=(28,39,43,175))
    f=font(27,True)
    lines=wrap(d,scene["narration"],f,1080)[:2]
    yy=610
    for line in lines:
        box=d.textbbox((0,0),line,font=f); d.text(((W-(box[2]-box[0]))/2,yy),line,font=f,fill=(255,250,235,255),stroke_width=1,stroke_fill=(40,40,40,150)); yy+=37
    # chapter label
    d.text((62,35),data["channel"],font=font(22,True),fill=(255,255,245,230))
    d.text((62,68),scene["heading"],font=font(34,True),fill=(255,255,245,245),stroke_width=2,stroke_fill=(45,60,55,100))
    path=ART/f"scene_{i+1:02d}.png"; im.save(path); return path
def run(cmd):
    subprocess.run(cmd,check=True)
def main():
    scenes=data["scenes"]
    # Six independently rendered chapter files keep each render recoverable.
    chapter_count=6
    # Split by proportional scene indices so all six chapters are nearly equal in length.
    groups=[scenes[round(i*len(scenes)/chapter_count):round((i+1)*len(scenes)/chapter_count)] for i in range(chapter_count)]
    groups=[g for g in groups if g]
    scene_clips={}
    for i,s in enumerate(scenes):
        img=make_scene(i,s,len(scenes))
        clip=OUT/f"scene_{i+1:02d}.mp4"
        dur=int(s.get("duration",15))
        run(["ffmpeg","-y","-loop","1","-i",str(img),"-vf",f"zoompan=z='min(zoom+0.00035,1.055)':d={dur*24}:s={W}x{H}:fps=24,format=yuv420p","-t",str(dur),"-an","-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p",str(clip)])
        scene_clips[id(s)]=clip
    use_tts=os.getenv("USE_TTS","1")!="0"
    voice_files={}
    if use_tts:
        try:
            import asyncio, edge_tts
            async def make_voice():
                for n,s in enumerate(scenes,1):
                    p=OUT/f"voice_{n:02d}.mp3"
                    await edge_tts.Communicate(s["narration"],"en-US-AriaNeural",rate="-5%").save(str(p))
                    voice_files[id(s)]=p
            asyncio.run(make_voice())
        except Exception as e:
            print("Edge-TTS unavailable; chapters will be silent:",e)
            voice_files={}
    chapter_files=[]
    for ci,group in enumerate(groups,1):
        chapter=OUT/f"chapter_{ci:02d}.mp4"
        concat=OUT/f"chapter_{ci:02d}_video.txt"
        concat.write_text("".join(f"file '{scene_clips[id(s)].resolve()}'\n" for s in group),encoding="utf-8")
        silent=OUT/f"chapter_{ci:02d}_silent.mp4"
        run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)])
        if all(id(s) in voice_files for s in group):
            audio_list=OUT/f"chapter_{ci:02d}_audio.txt"
            audio_list.write_text("".join(f"file '{voice_files[id(s)].resolve()}'\n" for s in group),encoding="utf-8")
            chapter_audio=OUT/f"chapter_{ci:02d}.mp3"
            run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(audio_list),"-c","copy",str(chapter_audio)])
            run(["ffmpeg","-y","-i",str(silent),"-i",str(chapter_audio),"-map","0:v:0","-map","1:a:0","-c:v","copy","-af","apad","-t",str(sum(int(s.get("duration",15)) for s in group)),"-c:a","aac",str(chapter)])
        else:
            run(["ffmpeg","-y","-i",str(silent),"-c","copy",str(chapter)])
        chapter_files.append(chapter)
    chapter_list=OUT/"chapters.txt"
    chapter_list.write_text("".join(f"file '{p.resolve()}'\n" for p in chapter_files),encoding="utf-8")
    final=OUT/"UNIBOBY_KID_episode.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(chapter_list),"-c","copy",str(final)])
    (OUT/"narration.txt").write_text("\n\n".join(s["narration"] for s in scenes),encoding="utf-8")
    sec=0; entries=[]
    for n,s in enumerate(scenes,1):
        dur=int(s.get("duration",15)); start=sec; end=start+dur; sec=end
        def ts(v): return f"{v//3600:02d}:{(v%3600)//60:02d}:{v%60:02d},000"
        entries.append(f"{n}\n{ts(start)} --> {ts(end)}\n{s['narration']}\n")
    (OUT/"subtitles.srt").write_text("\n".join(entries),encoding="utf-8")
    Image.open(ART/"scene_01.png").save(OUT/"thumbnail.jpg",quality=92)
    print("Built six-chapter episode:",final)
if __name__=="__main__":
    main()
