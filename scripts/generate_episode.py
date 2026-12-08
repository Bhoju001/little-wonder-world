#!/usr/bin/env python3
"""Generate a zero-cost original story + storyboard package (not a finished video)."""
from datetime import datetime, timezone
from pathlib import Path
import json

IDEAS = [
 ("Unibob and the Missing Rainbow","Colours and helping friends",[
  ("Opening","Unibob notices that the garden looks grey because the rainbow has disappeared."),
  ("Discovery","A tiny cloud explains that the rainbow's colours are hiding in the flowers."),
  ("Learning","Unibob names red, yellow, blue and green while collecting the colours with friends."),
  ("Resolution","The colours return to the sky and everyone celebrates by naming a favourite colour.")]),
 ("Unibob Learns to Share","Sharing and kindness",[
  ("Opening","Unibob finds a big box of building blocks and wants to use every block."),
  ("Challenge","Two friends arrive and look sad because there are no blocks left for them."),
  ("Learning","Unibob learns that taking turns lets everyone build something wonderful."),
  ("Resolution","Together they build a colourful little town. Sharing makes playtime better!")]),
 ("Unibob Counts the Starry Steps","Counting from one to five",[
  ("Opening","Unibob sees five glowing stepping stones on the way home."),
  ("Discovery","A friendly firefly asks Unibob to count each stone slowly."),
  ("Learning","Unibob counts one, two, three, four, five with the audience."),
  ("Resolution","The stones light a safe path home. Unibob invites everyone to count again.")]),
 ("Unibob and the Little Seed","Patience and how plants grow",[
  ("Opening","Unibob plants a tiny seed and wishes it would become a flower right away."),
  ("Discovery","A gentle gardener explains that plants need soil, water, sunlight and time."),
  ("Learning","Unibob waters the seed and checks on it over several sunny days."),
  ("Resolution","A bright flower blooms. Unibob learns that good things take time.")])
]
now=datetime.now(timezone.utc)
if now.timetuple().tm_yday % 2:
 print("Off-day: package generation is scheduled for alternate UTC calendar days.")
 raise SystemExit(0)
title,lesson,scenes=IDEAS[((now.timetuple().tm_yday//2)-1)%len(IDEAS)]
out=Path("output"); out.mkdir(exist_ok=True)
date=now.strftime("%Y-%m-%d")
slug=title.lower().replace(" ","-")
data={"channel":"Mr. Unibob Kid","audience":"children ages 2-5","language":"English","created_utc":now.isoformat(),"title":title,"learning_goal":lesson,"description":f"An original preschool story about {lesson.lower()}.","tags":["preschool","kids stories","toddler learning","Mr Unibob Kid"],"scenes":[{"scene":s,"visual_direction":v,"duration_seconds":20} for s,v in scenes],"status":"storyboard only; video rendering and YouTube publishing are not configured"}
(out/f"{date}-{slug}.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
lines=[f"# {title}","","**Channel:** Mr. Unibob Kid  ", "**Audience:** Ages 2–5  ",f"**Learning goal:** {lesson}",""]
for i,(scene,direction) in enumerate(scenes,1):
 lines += [f"## Scene {i}: {scene}",direction,"**Narrator:** "+direction,""]
lines += ["## Production checklist","- [ ] Confirm consistent Unibob character design","- [ ] Render original animation and backgrounds","- [ ] Add licensed/original English narration","- [ ] Add licensed/original music and sound effects","- [ ] Review child safety, captions, pacing and audio","- [ ] Export video and thumbnail","- [ ] Upload privately for human review","","> This workflow creates a story package only. It does not render or upload a video."]
(out/f"{date}-{slug}.md").write_text("\n".join(lines),encoding="utf-8")
print(f"Created episode package: {title}")
