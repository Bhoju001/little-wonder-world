#!/usr/bin/env python3
"""Seven-second Pip reaction insert using the original Episode 001 expression-sheet artwork.

The shot begins with the original worried expression, then dissolves to the
original relieved hero pose. CairoSVG extracts both authored SVG groups;
Pillow animates the pose change, camera push, breathing bob and seedling.
"""
from pathlib import Path
import argparse, io, json, math, random, struct, subprocess, wave, xml.etree.ElementTree as ET
import cairosvg
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS, SECONDS = 1280, 720, 12, 7
ART = Path("assets/episode-001/characters/pip-character-expression-sheet.svg")
NS = "{http://www.w3.org/2000/svg}"

def extract_group(path: Path, group_id: str, view_box: str, width=760, height=560) -> Image.Image:
    root = ET.parse(path).getroot()
    defs = root.find(NS + "defs")
    group = next((n for n in root if n.tag == NS + "g" and n.attrib.get("id") == group_id), None)
    if group is None:
        raise RuntimeError(f"Original Pip artwork is missing the {group_id} group")
    wrapper = ET.Element("{http://www.w3.org/2000/svg}svg", {
        "xmlns": "http://www.w3.org/2000/svg",
        "width": str(width), "height": str(height), "viewBox": view_box
    })
    if defs is not None:
        wrapper.append(ET.fromstring(ET.tostring(defs)))
    wrapper.append(ET.fromstring(ET.tostring(group)))
    png = cairosvg.svg2png(bytestring=ET.tostring(wrapper), output_width=width, output_height=height)
    return Image.open(io.BytesIO(png)).convert("RGBA")

def load_poses(path: Path):
    # Hero artwork occupies local coordinates 120..880 x 170..730.
    relieved = extract_group(path, "pip-hero", "120 170 760 560")
    # The worried study is translated to global SVG coordinates around 900,220.
    # Cropping its label leaves only the authored cloud and worried face.
    worried = extract_group(path, "expression-worried", "900 250 420 330")
    return worried, relieved

def make_background():
    im = Image.new("RGB", (W, H), (222, 233, 220))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(12):
        y = 40 + i * 48
        d.line((0, y, W, y - 8), fill=(255, 249, 229, 18), width=28)
    d.ellipse((780, 70, 1320, 610), fill=(249, 216, 157, 48))
    d.ellipse((-180, 360, 650, 850), fill=(150, 183, 148, 105))
    d.ellipse((540, 390, 1450, 850), fill=(128, 169, 139, 112))
    d.polygon([(0, 590), (240, 550), (470, 590), (760, 535), (1010, 580), (1280, 535), (1280, 720), (0, 720)],
              fill=(133, 166, 121, 130))
    d.ellipse((900, 630, 1135, 665), fill=(104, 151, 153, 65))
    d.line((1015, 645, 1010, 520), fill=(83, 126, 76, 255), width=8)
    return im

def frame(t, worried, relieved, background, grain):
    im = background.convert("RGBA")
    reveal = max(0.0, min(1.0, (t - 1.65) / 0.85))
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse((175, 65, 840, 690), fill=(255, 239, 196, int(22 + 32 * reveal)))
    im = Image.alpha_composite(im, halo.filter(ImageFilter.GaussianBlur(38)))
    scale = 0.735 + 0.025 * (t / SECONDS)
    sw, sh = int(760 * scale), int(560 * scale)
    worried_sprite = worried.resize((sw, sh), Image.Resampling.LANCZOS)
    relieved_sprite = relieved.resize((sw, sh), Image.Resampling.LANCZOS)
    sprite = Image.blend(worried_sprite, relieved_sprite, reveal)
    x = 90 + (W - sw) // 2 - 45
    y = 112 + int(math.sin(t * 1.6) * 5)
    im.alpha_composite(sprite, (x, y))
    d = ImageDraw.Draw(im, "RGBA")
    sway = math.sin(t * 1.7) * 5
    d.ellipse((970 - sway, 500, 1018, 550), fill=(115, 159, 91, 245), outline=(77, 120, 75, 210), width=3)
    d.ellipse((1008, 475 + sway, 1070, 526), fill=(139, 177, 104, 245), outline=(77, 120, 75, 210), width=3)
    d.line((1010, 642, 1012, 520), fill=(88, 130, 75, 230), width=5)
    if t > 3.6:
        alpha = int(180 * min(1, (t - 3.6) / 1.0))
        d.ellipse((1050, 470, 1062, 482), fill=(245, 251, 224, alpha))
        d.line((1056, 463, 1056, 489), fill=(255, 252, 225, alpha), width=2)
        d.line((1043, 476, 1069, 476), fill=(255, 252, 225, alpha), width=2)
    for i in range(6):
        px = int((180 + i * 191 + t * (8 + i)) % W)
        py = int(160 + (i * 71) % 410 + math.sin(t + i) * 7)
        d.ellipse((px, py, px + 4, py + 4), fill=(255, 247, 218, 105))
    im = Image.alpha_composite(im, grain)
    return im.convert("RGB")

def make_reaction_foley(path: Path, seconds: int, rate: int = 44100):
    """Create an original, quiet cloud shimmer with a soft airy swell."""
    total = seconds * rate
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        chunk = bytearray()
        for i in range(total):
            t = i / rate
            swell = math.sin(math.pi * min(1.0, max(0.0, t / seconds))) ** 2
            fade = min(1.0, t / 0.45, (seconds - t) / 0.8)
            env = max(0.0, swell * fade)
            tone = (0.010 * math.sin(2 * math.pi * 523.25 * t)
                    + 0.006 * math.sin(2 * math.pi * 783.99 * t)
                    + 0.003 * math.sin(2 * math.pi * (1046.5 + 18 * math.sin(t * 1.4)) * t))
            chunk.extend(struct.pack("<h", int(max(-1.0, min(1.0, tone * env)) * 32767)))
            if len(chunk) >= 131072:
                wav.writeframesraw(chunk)
                chunk.clear()
        if chunk:
            wav.writeframesraw(chunk)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="output/episode001-pip-reaction")
    ap.add_argument("--seconds", type=int, default=SECONDS)
    ap.add_argument("--fps", type=int, default=FPS)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    worried, relieved = load_poses(ART)
    background = make_background()
    rng = random.Random(2401)
    grain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grain)
    for _ in range(4200):
        px, py = rng.randrange(W), rng.randrange(H)
        gd.point((px, py), fill=(95, 84, 72, rng.randrange(2, 9)))
    grain = grain.filter(ImageFilter.GaussianBlur(.25))
    total = a.seconds * a.fps
    for i in range(total):
        frame(i / a.fps, worried, relieved, background, grain).save(out / f"frame_{i:04d}.png", optimize=True)
    mp4 = out / "pip-reaction.mp4"
    foley = out / "pip-reaction-shimmer.wav"
    make_reaction_foley(foley, a.seconds)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps),
                    "-i", str(out / "frame_%04d.png"), "-i", str(foley),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
                    "-ar", "44100", "-ac", "1", "-shortest", "-movflags", "+faststart", str(mp4)], check=True)
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate,sample_rate,channels", "-of", "json", str(mp4)], text=True)
    metadata = json.loads(probe)
    video = next(stream for stream in metadata["streams"] if stream["codec_type"] == "video")
    audio = next(stream for stream in metadata["streams"] if stream["codec_type"] == "audio")
    duration = float(metadata["format"]["duration"])
    assert video["width"] == W and video["height"] == H, video
    assert video["avg_frame_rate"] == f"{a.fps}/1", video
    assert audio["codec_type"] == "audio" and audio["sample_rate"] == "44100" and audio["channels"] == 1, audio
    assert abs(duration - a.seconds) < 0.25, duration
    assert total == len(list(out.glob("frame_*.png"))), "Frame sequence is incomplete"
    print(f"Rendered {total} frames to {mp4}; duration={duration:.3f}s; resolution={video['width']}x{video['height']}; fps={video['avg_frame_rate']}")
    (out / "reaction-keyframe.png").write_bytes((out / "frame_0042.png").read_bytes())

if __name__ == "__main__":
    main()
