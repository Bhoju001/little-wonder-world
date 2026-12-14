#!/usr/bin/env python3
"""Turn a Unibob Studio episode JSON export into a reproducible production pack."""
from __future__ import annotations
import argparse, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True)
    p.add_argument("--output",default="output/production-pack")
    a=p.parse_args()
    data=json.loads(Path(a.input).read_text(encoding="utf-8"))
    project=data.get("project",{}); scenes=data.get("scenes",[])
    if not isinstance(project,dict) or not isinstance(scenes,list) or not scenes:
        raise SystemExit("Project JSON needs project metadata and a non-empty scenes array.")
    title=str(project.get("title","Unibob episode")).strip()
    minutes=int(project.get("target_minutes",8))
    if not 1<=minutes<=60: raise SystemExit("target_minutes must be between 1 and 60.")
    ids=set(); filenames=[]
    for scene in scenes:
        if not isinstance(scene,dict) or not scene.get("id") or not scene.get("title"):
            raise SystemExit("Every scene needs an id and title.")
        sid=str(scene["id"])
        if sid in ids or not re.fullmatch(r"[A-Za-z0-9_-]+",sid):
            raise SystemExit("Scene id is duplicate or unsafe: "+sid)
        ids.add(sid); filenames.append(sid+".mp4")
    out=(ROOT/a.output).resolve(); out.mkdir(parents=True,exist_ok=True)
    (out/"scenes").mkdir(exist_ok=True); (out/"audio").mkdir(exist_ok=True)
    manifest={"title":title,"target_minutes":minutes,"scenes":filenames,
              "note":"Planning manifest only. Add real rendered MP4 scene files before assembly."}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    prompts=["# "+title,"",f"Target: {minutes} minutes",
      f"Audience: {project.get('audience','Family audience')}",
      f"Language: {project.get('language','English')}","","## Character continuity",
      str(data.get("continuity","Not specified.")),"","## Scene prompts"]
    narration=["# Narration draft — "+title,"","Replace placeholders with reviewed narration and dialogue.",""]
    for i,s in enumerate(scenes,1):
        prompts += [f"### {i:02d}. {s['title']}","",f"Scene ID: {s['id']}","",
          str(s.get("visual_prompt","")), "",
          f"Target seconds: {int(s.get('estimated_seconds',round(minutes*60/len(scenes))))}",""]
        narration += [f"## {i:02d}. {s['title']}","",
          str(s.get("narration_draft") or "[Write narration and dialogue for this scene.]"),""]
    (out/"scene-prompts.md").write_text("\n".join(prompts),encoding="utf-8")
    (out/"narration-draft.md").write_text("\n".join(narration),encoding="utf-8")
    (out/"subtitles-draft.srt").write_text("",encoding="utf-8")
    readme=("""# Production pack

This is a planning pack, not a finished episode.

- manifest.json: scene filenames expected by the FFmpeg assembler.
- scene-prompts.md: prompts and continuity notes.
- narration-draft.md: narration placeholders to review and record.
- subtitles-draft.srt: empty until captions are timed.
- scenes/: add one real MP4 per manifest entry.
- audio/narration.wav: required narration track.
- audio/music.wav: optional music track.

Create real scene clips, record complete narration, add correctly timed subtitles,
then run the assemble workflow. No looping or silent padding is used. Human
creative and child-safety review is required. Publishing is not enabled here.
""")
    (out/"README.md").write_text(readme,encoding="utf-8")
    print(json.dumps({"title":title,"scene_count":len(scenes),"target_minutes":minutes,
      "output":str(out),"media_generated":False,"publish_ready":False},indent=2))
if __name__=="__main__": main()
