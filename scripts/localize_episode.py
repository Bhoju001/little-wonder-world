#!/usr/bin/env python3
"""Translate an episode and synthesize per-scene narration using Google Cloud APIs.

Required environment: GOOGLE_TRANSLATE_API_KEY and GOOGLE_APPLICATION_CREDENTIALS.
This creates drafts/audio only. It never publishes to YouTube.
"""
import base64
import html
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

VOICE_LANG = {
    "en": "en-IN", "hi": "hi-IN", "kn": "kn-IN", "te": "te-IN", "ta": "ta-IN",
    "ml": "ml-IN", "ja": "ja-JP", "es": "es-ES", "fr": "fr-FR",
    "de": "de-DE", "pt-BR": "pt-BR", "ar": "ar-XA", "zh-Hans": "cmn-CN"
}
TRANSLATE_LANG = {
    "hi": "hi", "kn": "kn", "te": "te", "ta": "ta", "ml": "ml",
    "ja": "ja", "es": "es", "fr": "fr", "de": "de", "pt-BR": "pt",
    "ar": "ar", "zh-Hans": "zh-CN"
}
VOICE_PREFERENCE = ("Chirp3-HD", "Neural2", "Wavenet", "Standard")


def request_json(url, data=None, headers=None):
    body = None if data is None else json.dumps(data, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers or {}, method="GET" if data is None else "POST")
    with urllib.request.urlopen(req, timeout=90) as response:
        return json.loads(response.read().decode("utf-8"))


def translate_many(texts, target, api_key):
    params = urllib.parse.urlencode({"key": api_key})
    payload = {"q": texts, "source": "en", "target": target, "format": "text"}
    result = request_json("https://translation.googleapis.com/language/translate/v2?" + params,
                          payload, {"Content-Type": "application/json; charset=utf-8"})
    return [html.unescape(item["translatedText"]) for item in result["data"]["translations"]]


def google_credentials():
    try:
        import google.auth
        from google.auth.transport.requests import Request
    except ImportError as exc:
        raise RuntimeError("Install requirements-localization.txt before running.") from exc
    credentials, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
    credentials.refresh(Request())
    return credentials.token


def choose_voice(language_code, token):
    url = "https://texttospeech.googleapis.com/v1/voices?" + urllib.parse.urlencode({"languageCode": language_code})
    data = request_json(url, headers={"Authorization": "Bearer " + token})
    voices = data.get("voices", [])
    if not voices:
        raise RuntimeError("Google Cloud TTS returned no voices for " + language_code)
    for family in VOICE_PREFERENCE:
        for voice in voices:
            if family in voice.get("name", ""):
                return voice["name"]
    return voices[0]["name"]


def synthesize(text, language_code, voice_name, token, destination):
    payload = {
        "input": {"text": text},
        "voice": {"languageCode": language_code, "name": voice_name},
        "audioConfig": {"audioEncoding": "MP3", "speakingRate": float(os.getenv("TTS_SPEAKING_RATE", "0.92"))}
    }
    data = request_json("https://texttospeech.googleapis.com/v1/text:synthesize", payload,
                        {"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    destination.write_bytes(base64.b64decode(data["audioContent"]))


def main():
    api_key = os.getenv("GOOGLE_TRANSLATE_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_TRANSLATE_API_KEY is not configured.")
    input_path = os.getenv("LOCALIZATION_INPUT")
    if input_path:
        episode_path = Path(input_path)
    else:
        candidates = sorted(p for p in Path("output").glob("*.json") if p.is_file())
        if not candidates:
            raise RuntimeError("No episode JSON found in output/. Generate an episode first.")
        episode_path = candidates[-1]
    episode = json.loads(episode_path.read_text(encoding="utf-8"))
    token = google_credentials()
    scenes = episode.get("scenes", [])
    if not scenes:
        raise RuntimeError("Episode has no scenes to localize.")
    source_title = episode["title"]
    source_description = episode.get("description", "")
    source_lines = [scene["visual_direction"] for scene in scenes]
    report = {"episode_id": episode_path.stem, "completed": [], "failed": {}}

    for locale, voice_language in VOICE_LANG.items():
        try:
            if locale == "en":
                title, description, narration = source_title, source_description, source_lines
            else:
                translated = translate_many([source_title, source_description] + source_lines,
                                            TRANSLATE_LANG[locale], api_key)
                title, description, *narration = translated
            voice_name = choose_voice(voice_language, token)
            folder = Path("output") / "localized" / locale
            folder.mkdir(parents=True, exist_ok=True)
            audio_files = []
            for index, text in enumerate(narration, start=1):
                audio_path = folder / f"scene-{index:02d}.mp3"
                synthesize(text, voice_language, voice_name, token, audio_path)
                audio_files.append(str(audio_path))
            language_name = next((x["name"] for x in episode.get("localization", {}).get("locales", [])
                                  if x["code"] == locale), locale)
            package = {
                "episode_id": episode_path.stem, "locale": locale, "language": language_name,
                "title": title, "description": description,
                "narration": [{"scene": i + 1, "text": text, "audio_file": audio_files[i]}
                              for i, text in enumerate(narration)],
                "tts_provider": "Google Cloud Text-to-Speech", "voice": voice_name,
                "translation_provider": "Google Cloud Translation" if locale != "en" else "source English",
                "review": {"native_speaker_checked": False, "child_safe": False, "timing_checked": False},
                "publish_ready": False
            }
            (folder / "localized-package.json").write_text(
                json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
            report["completed"].append(locale)
            print(f"Prepared {locale}: {len(audio_files)} MP3 scene tracks using {voice_name}")
        except Exception as error:
            report["failed"][locale] = str(error)
            print(f"Skipped {locale}: {error}", file=sys.stderr)

    report_path = Path("output") / "localized" / "localization-report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Localization finished: {len(report['completed'])} completed, {len(report['failed'])} failed.")
    print("Native-speaker review is required; nothing was published.")
    if not report["completed"]:
        raise RuntimeError("No language audio tracks could be generated.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"LOCALIZATION FAILED: {error}", file=sys.stderr)
        sys.exit(1)
