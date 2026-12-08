#!/usr/bin/env python3
"""Generate an original preschool story plus translation-ready localization files.

This creates production briefs and localization templates, not finished videos,
translated audio, or YouTube uploads.
"""
from datetime import datetime, timezone
from pathlib import Path
import json
import os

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

# Launch localization set. Add further locales in config/locales.json as coverage expands.
LOCALES = [
 {"code":"en","name":"English"},{"code":"hi","name":"Hindi"},{"code":"kn","name":"Kannada"},
 {"code":"te","name":"Telugu"},{"code":"ta","name":"Tamil"},{"code":"ml","name":"Malayalam"},
 {"code":"ja","name":"Japanese"},{"code":"es","name":"Spanish"},{"code":"fr","name":"French"},
 {"code":"de","name":"German"},{"code":"pt-BR","name":"Portuguese (Brazil)"},
 {"code":"ar","name":"Arabic"},{"code":"zh-Hans","name":"Chinese (Simplified)"}
]

now=datetime.now(timezone.utc)
if now.timetuple().tm_yday % 2 and os.getenv("FORCE_GENERATE") != "true":
 print("Off-day: package generation is scheduled for alternate UTC calendar days.")
 raise SystemExit(0)
title,lesson,scenes=IDEAS[((now.timetuple().tm_yday//2)-1)%len(IDEAS)]
out=Path("output"); out.mkdir(exist_ok=True)
date=now.strftime("%Y-%m-%d")
slug=title.lower().replace(" ","-")
narration=[{"id":f"scene-{i}","scene":scene,"source_text":direction,"translation":""}
           for i,(scene,direction) in enumerate(scenes,1)]
data={
 "channel":"Mr. Unibob Kid","character":"Unibob","audience":"children ages 2-5",
 "source_language":"en","created_utc":now.isoformat(),"title":title,
 "learning_goal":lesson,
 "description":f"An original preschool story about {lesson.lower()}.",
 "tags":["preschool","kids stories","toddler learning","Mr Unibob Kid"],
 "scenes":[{"scene":s,"visual_direction":v,"duration_seconds":20} for s,v in scenes],
 "localization":{"strategy":"one master animation with localized audio tracks and metadata",
                 "locales":LOCALES,"status":"translation templates only"},
 "status":"storyboard and localization templates only; video rendering, voice generation and YouTube publishing are not configured"
}
(out/f"{date}-{slug}.json").write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")
lines=[f"# {title}","","**Channel:** Mr. Unibob Kid  ","**Character:** Unibob  ",
       "**Audience:** Ages 2–5  ",f"**Learning goal:** {lesson}",""]
for i,(scene,direction) in enumerate(scenes,1):
 lines += [f"## Scene {i}: {scene}",direction,"**Narrator (English source):** "+direction,""]
lines += ["## Production checklist","- [ ] Confirm consistent Unibob character design",
 "- [ ] Render one master animation without baked-in dialogue",
 "- [ ] Create and review each localized narration with a fluent speaker",
 "- [ ] Record/generate separate language audio tracks and check timing",
 "- [ ] Add localized titles, descriptions, captions and subtitles",
 "- [ ] Review child safety, cultural suitability, pacing and audio",
 "- [ ] Export master video and localized audio assets",
 "- [ ] Upload privately and verify language/audio-track settings",
 "","> This workflow creates a story and localization package only. It does not render, translate, synthesize voices or upload videos."]
(out/f"{date}-{slug}.md").write_text("\n".join(lines),encoding="utf-8")

locdir=out/"localization"; locdir.mkdir(exist_ok=True)
for locale in LOCALES:
 code=locale["code"]
 template={"episode_id":f"{date}-{slug}","locale":code,"language":locale["name"],
           "status":"needs_human_translation_and_review",
           "title":{"source":title,"translation":""},
           "description":{"source":data["description"],"translation":""},
           "narration":narration,
           "review":{"native_speaker_checked":False,"child_safe":False,"timing_checked":False}}
 (locdir/f"{code}.json").write_text(json.dumps(template,indent=2,ensure_ascii=False),encoding="utf-8")
manifest={"channel":"Mr. Unibob Kid","strategy":"single channel; one master animation; separate language audio tracks",
          "source_language":"en","target_locales":LOCALES,
          "note":"Templates are not translations. Complete and review every translation before recording or publishing."}
(locdir/"manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
print(f"Created episode and {len(LOCALES)} localization templates: {title}")
