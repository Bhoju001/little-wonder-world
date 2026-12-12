import json, os, sys
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request

video = Path("output/UNIBOBY_KID_episode.mp4")
if os.getenv("PUBLISH_TO_YOUTUBE", "false").lower() != "true":
    print("Publishing disabled for this run.")
    sys.exit(0)
raw = os.getenv("YOUTUBE_TOKEN_JSON", "").strip()
if not raw:
    print("ERROR: YOUTUBE_TOKEN_JSON is not configured; refusing to continue because YouTube upload did not happen.", file=sys.stderr)
    sys.exit(1)
info = json.loads(raw)
creds = Credentials.from_authorized_user_info(info, scopes=["https://www.googleapis.com/auth/youtube.upload"])
if creds.expired and creds.refresh_token:
    creds.refresh(Request())
youtube = build("youtube", "v3", credentials=creds)
meta = json.loads(Path("episodes/episode.json").read_text(encoding="utf-8"))
body = {
    "snippet": {
        "title": (meta["title"] + " | UNIBOBY KID")[:100],
        "description": "An original child-friendly story from UNIBOBY KID.\n\n" + meta.get("description", "A gentle story about friendship, sharing and kindness.") + "\n\n#UnibobyKid #KidsStories #Animation",
        "tags": ["UNIBOBY KID", "kids story", "children animation", "friendship", "bedtime story"],
        "categoryId": "1"
    },
    "status": {
        "privacyStatus": os.getenv("YOUTUBE_PRIVACY", "public"),
        "selfDeclaredMadeForKids": True
    }
}
if not video.exists():
    raise FileNotFoundError(video)
request = youtube.videos().insert(
    part="snippet,status", body=body,
    media_body=MediaFileUpload(str(video), chunksize=8 * 1024 * 1024, resumable=True)
)
response = None
while response is None:
    status, response = request.next_chunk()
    if status:
        print(f"Upload progress: {int(status.progress() * 100)}%")
print("Published video:", "https://www.youtube.com/watch?v=" + response["id"])
