#!/usr/bin/env python3
"""Create a production-ready low-poly 3D game-style episode package.

This writes a story, scene plan and shot prompts. It does not itself render video.
"""
from pathlib import Path
import json

OUT = Path("output/game-style")
OUT.mkdir(parents=True, exist_ok=True)

episode = {
  "channel": "DR Unibob Kid",
  "title": "The Secret Beneath the Desert",
  "format": "vertical_game_style_3d",
  "aspect_ratio": "16:9",
  "target_duration_seconds": 510,
  "audience": "general family audience; child-safe",
  "visual_style": {
    "render": "match the uploaded reference exactly: stylized low-poly 3D mobile physics-sandbox gameplay, simple game-engine geometry, slightly exaggerated character proportions, clean flat materials and soft shadows",
    "environment": "same sunlit sandy desert test yard as reference, yellow sand, blue sky with chunky white clouds, chain-link fence, green blocky cacti, pale grey concrete road barriers and a circular steel manhole cover",
    "camera": "vertical 9:16 mobile gameplay framing; third-person game camera with matching perspective and occasional close-ups that retain the same game-rendered look",
    "lighting": "bright midday sunlight, readable shadows, saturated but natural colours",
    "continuity": "MATCH THE USER\u2019S REFERENCE VIDEO: same stylized low-poly 3D male game avatar with short dark hair, oversized black rectangular glasses, white T-shirt with a large yellow-and-black radiation symbol, dark blue trousers/shorts as shown in the reference, dark shoes and black gloves; same bright sandy desert test yard, blue sky with blocky clouds, chain-link fence, green cacti, pale concrete road barriers and round metal manhole cover. Keep face, hair, body proportions, clothing, materials, scale and environment identical across every shot.",
    "avoid": ["photorealism", "anime", "preschool mascot style", "different outfit", "grey shirt", "blue shorts if not matching reference framing", "different avatar face or hairstyle", "different environment or art direction", "UI overlays", "watermarks", "unlicensed game characters"]
  },
  "logline": "A curious explorer discovers a strange signal beneath a desert test yard and must solve a chain of physical puzzles before a sandstorm arrives.",
  "story_arc": [
    "Hook: the manhole cover vibrates and an orange glow flashes beneath it.",
    "Setup: Arin investigates the abandoned test yard and finds a trail of unusual marks.",
    "Discovery: a small desert fox is trapped in a maintenance tunnel.",
    "Escalation: three funny but logical rescue attempts fail.",
    "Stakes: a distant sandstorm approaches and the tunnel begins filling with sand.",
    "Climax: Arin uses a loose lever and a secondary release wheel to open a safe exit.",
    "Resolution: the fox reunites with its mother; the orange signal reveals a new mystery."
  ],
  "scenes": [
    {"id":"01","name":"The vibrating cover","seconds":55,"purpose":"Immediate visual hook","action":"The avatar approaches a round steel manhole cover. It rattles, lifts a few centimetres, then slams down. A brief orange glow leaks through the rim.","voiceover":"Something underneath this old desert cover is still working. And whatever it is... it just noticed me.","sfx":["metal rattle","low mechanical thump","short rising whoosh"]},
    {"id":"02","name":"A strange trail","seconds":65,"purpose":"Establish the world and clue","action":"Third-person follow shot as Arin finds tiny paw prints and orange dust leading from the cover to a fenced maintenance hatch.","voiceover":"These tiny footprints are fresh. But why would an animal go near a sealed underground tunnel?","sfx":["sand footsteps","wind","soft clue chime"]},
    {"id":"03","name":"The voice below","seconds":65,"purpose":"Reveal the problem","action":"Arin kneels beside a vent. A frightened fox yips from below. He shines a small torch through the grate and sees the fox behind fallen rocks.","voiceover":"There you are! A little fox is trapped down there. I need to find another way in.","sfx":["fox whimper","vent resonance","torch click"]},
    {"id":"04","name":"Rescue attempt one","seconds":65,"purpose":"Comedy and failure","action":"Arin tries to lift the heavy cover, slips on loose sand and lands safely on a soft sand mound. The cover barely moves.","voiceover":"Okay. Plan one: lift it. Result: absolutely nothing. Except a very embarrassing landing.","sfx":["strained effort","shoe skid","soft cartoon thump"]},
    {"id":"05","name":"The hidden control","seconds":65,"purpose":"Give the hero a clue","action":"Arin spots a rusty control box behind a concrete barrier. A lever is jammed; he clears sand and discovers a wheel diagram showing a second exit.","voiceover":"Wait. This is not just a manhole. It is part of an old service tunnel. There has to be another exit.","sfx":["sand brush","switch click","mechanical hum"]},
    {"id":"06","name":"The storm arrives","seconds":65,"purpose":"Raise urgency","action":"A wall of dust appears on the horizon. Wind pushes loose objects across the yard. Arin braces himself and sees sand slipping through the tunnel vent.","voiceover":"That storm is moving fast. If the tunnel fills with sand, the little fox could be trapped for good.","sfx":["wind builds","distant rumble","warning beep"]},
    {"id":"07","name":"The release mechanism","seconds":65,"purpose":"Climax","action":"Arin uses the lever as a brace, turns the release wheel with both hands, and the secondary hatch opens. A controlled burst of dust escapes.","voiceover":"Come on... one more turn! Yes! The side hatch is opening!","sfx":["metal strain","gear clank","hatch slide"]},
    {"id":"08","name":"Home before the storm","seconds":65,"purpose":"Emotional payoff and sequel hook","action":"Arin guides the fox out. Its mother appears beyond the fence; they reunite. As the storm passes, the cover flashes orange once more.","voiceover":"Safe at last. Sometimes the biggest adventure is helping someone smaller than you. But that orange light... it is still down there.","sfx":["fox happy chirp","gentle warm music","mysterious final pulse"]}
  ],
  "production_rules": {
    "narration_language": "English",
    "music": "original instrumental underscore only; no copyrighted songs",
    "captions": "large high-contrast yellow captions with dark outline; burn in only after timing review",
    "editing": "cut on action; vary wide, medium and close framing; do not reuse one 5-second clip to fake duration",
    "safety": "no gore, weapons, dangerous imitation instructions, frightening injury or real-world hazardous stunts",
    "review": "check character continuity, scene logic, intelligible narration, captions, audio levels and child-safety before upload"
  },
  "status": "story_package_only_not_a_rendered_video"
}
(OUT / "episode.json").write_text(json.dumps(episode, indent=2, ensure_ascii=False), encoding="utf-8")
md = [
"# The Secret Beneath the Desert",
"",
"## Reference-locked visual bible",
"Reproduce the uploaded reference look: vertical low-poly 3D gameplay; short-dark-haired male avatar with oversized black rectangular glasses, white T-shirt bearing a large yellow-and-black radiation symbol, dark blue bottoms, dark shoes and black gloves; bright yellow sandy yard, blue sky with blocky white clouds, chain-link fence, green cacti, pale concrete barriers and round steel manhole cover. Do not switch to anime, photorealism, preschool-cartoon styling or a new character design.",
"",
"**Format:** 16:9 landscape low-poly 3D game-style story",
"**Target:** 8 minutes 30 seconds",
"**Lead:** Arin — same short dark hair, oversized black glasses, white T-shirt with yellow-and-black radiation emblem, dark blue bottoms, dark shoes and black gloves in every shot",
"",
"## Story and scene plan",
]
for s in episode["scenes"]:
    md += [f"### {s['id']} — {s['name']} ({s['seconds']}s)", f"**Purpose:** {s['purpose']}", f"**Visual action:** {s['action']}", f"**Voiceover:** {s['voiceover']}", f"**Sound:** {', '.join(s['sfx'])}", ""]
md += ["## Important production note", "This is a production package, not an MP4. Each listed scene still needs multiple generated or rendered shots, narration recording, editing and review. Do not loop the eight scene descriptions or eight short AI clips to claim an 8:30 episode."]
(OUT / "storyboard.md").write_text("\n".join(md), encoding="utf-8")
print(f"Created {OUT/'episode.json'} and {OUT/'storyboard.md'}")
