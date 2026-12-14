#!/usr/bin/env python3
"""Unibob Studio provider gateway. Secrets are read only from environment."""
import argparse,json,os,re,sys
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError

def call(url,method="GET",headers=None,payload=None,timeout=120):
 body=None if payload is None else json.dumps(payload).encode()
 try:
  with urlopen(Request(url,data=body,headers=headers or {},method=method),timeout=timeout) as r:
   raw=r.read(); return json.loads(raw) if raw else {}
 except HTTPError as e: raise RuntimeError("HTTP "+str(e.code)+": "+e.read().decode("utf-8","replace")[:1200]) from e
 except URLError as e: raise RuntimeError("Connection failed: "+str(e)) from e

def gate(approved,estimate):
 enabled=os.getenv("STUDIO_ALLOW_PAID_GENERATION","false").lower()=="true"
 ceiling=float(os.getenv("STUDIO_MAX_JOB_USD","0"))
 if not enabled or not approved: raise SystemExit("Paid generation blocked: enable repository variable and approve this run.")
 if estimate<=0 or ceiling<=0 or estimate>ceiling: raise SystemExit("Estimate must be positive and within configured per-job ceiling.")

def fal_result(url,output):
 if not url.startswith("https://queue.fal.run/"): raise SystemExit("Only fal queue result URLs are accepted.")
 key=os.getenv("FAL_KEY")
 if not key: raise SystemExit("Missing FAL_KEY secret.")
 result=call(url,headers={"Authorization":"Key "+key})
 dest=Path(output); dest.parent.mkdir(parents=True,exist_ok=True)
 # Download media links returned by common fal response fields; keep the JSON result too.
 def find_media(obj):
  if isinstance(obj,dict):
   for k,v in obj.items():
    if k in ("url","video_url","audio_url") and isinstance(v,str) and v.startswith("https://"): yield v
    else: yield from find_media(v)
  elif isinstance(obj,list):
   for v in obj: yield from find_media(v)
 urls=list(dict.fromkeys(find_media(result)))
 saved=[]
 for i,media_url in enumerate(urls[:10],1):
  try:
   with urlopen(media_url,timeout=180) as response: blob=response.read()
   suffix=Path(media_url.split("?")[0]).suffix or ".bin"
   path=dest.with_name(dest.stem+"-"+str(i)+suffix); path.write_bytes(blob); saved.append(str(path))
  except Exception as e:
   print("Media download warning:",str(e),file=sys.stderr)
 (dest.with_suffix(".json")).write_text(json.dumps(result,indent=2),encoding="utf-8")
 print(json.dumps({"provider":"fal","result_json":str(dest.with_suffix(".json")),"downloaded_media":saved},indent=2))

def main():
 p=argparse.ArgumentParser(); sp=p.add_subparsers(dest="op",required=True)
 f=sp.add_parser("fal-submit"); f.add_argument("--model",required=True); f.add_argument("--payload",required=True); f.add_argument("--estimated-cost-usd",type=float,required=True); f.add_argument("--approve-paid",action="store_true")
 s=sp.add_parser("fal-status"); s.add_argument("--url",required=True)
 r=sp.add_parser("fal-result"); r.add_argument("--url",required=True); r.add_argument("--output",default="studio/output/fal-result")
 t=sp.add_parser("eleven-tts"); t.add_argument("--text",required=True); t.add_argument("--voice-id",required=True); t.add_argument("--estimated-cost-usd",type=float,required=True); t.add_argument("--approve-paid",action="store_true"); t.add_argument("--output",default="studio/output/narration.mp3")
 a=p.parse_args()
 if a.op=="fal-submit":
  gate(a.approve_paid,a.estimated_cost_usd); key=os.getenv("FAL_KEY")
  if not key: raise SystemExit("Missing FAL_KEY secret.")
  if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*",a.model): raise SystemExit("Invalid fal model ID.")
  try: payload=json.loads(Path(a.payload).read_text() if Path(a.payload).is_file() else a.payload)
  except Exception as e: raise SystemExit("Invalid JSON payload: "+str(e))
  if not isinstance(payload,dict): raise SystemExit("Payload must be a JSON object.")
  result=call("https://queue.fal.run/"+a.model,"POST",{"Authorization":"Key "+key,"Content-Type":"application/json","X-Fal-No-Retry":"1"},payload)
  print(json.dumps({"provider":"fal","model":a.model,"estimate_usd":a.estimated_cost_usd,"submission":result},indent=2))
 elif a.op=="fal-status":
  if not a.url.startswith("https://queue.fal.run/"): raise SystemExit("Only fal queue status URLs are accepted.")
  key=os.getenv("FAL_KEY")
  if not key: raise SystemExit("Missing FAL_KEY secret.")
  print(json.dumps(call(a.url,headers={"Authorization":"Key "+key}),indent=2))
 elif a.op=="fal-result": fal_result(a.url,a.output)
 else:
  gate(a.approve_paid,a.estimated_cost_usd); key=os.getenv("ELEVENLABS_API_KEY")
  if not key: raise SystemExit("Missing ELEVENLABS_API_KEY secret.")
  if not re.fullmatch(r"[A-Za-z0-9_-]+",a.voice_id): raise SystemExit("Invalid voice ID.")
  url="https://api.elevenlabs.io/v1/text-to-speech/"+a.voice_id+"?output_format=mp3_44100_128"
  req=Request(url,data=json.dumps({"text":a.text,"model_id":"eleven_multilingual_v2"}).encode(),headers={"xi-api-key":key,"Content-Type":"application/json","Accept":"audio/mpeg"},method="POST")
  try:
   with urlopen(req,timeout=180) as r: audio=r.read()
  except HTTPError as e: raise RuntimeError("ElevenLabs HTTP "+str(e.code)+": "+e.read().decode("utf-8","replace")[:1000]) from e
  dest=Path(a.output); dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(audio)
  print(json.dumps({"provider":"elevenlabs","output":str(dest),"bytes":len(audio),"estimate_usd":a.estimated_cost_usd},indent=2))
if __name__=="__main__":
 try: main()
 except (RuntimeError,ValueError) as e: print("ERROR:",e,file=sys.stderr); sys.exit(1)
