# UNIBOBY KID — Motion Studio integration

## What is integrated

UNIBOBY KID now has a pinned, reproducible integration check for [Motion Studio](https://github.com/taka-pro/motion-studio), a local browser-based 2D layered-character animator. The source is pinned to commit `7d842fd294157032988982dbcc17c4a88d58c748` so upstream changes cannot silently alter our build.

Motion Studio is useful for character idle/sway, blinking, hair movement, background compositing and short silent MP4 exports. It is a **manual creative workstation**, not a headless episode renderer: the app requires a WebGL browser and its export flow is operated in that browser. This integration therefore verifies that the pinned server and local API start correctly in GitHub Actions; it does not pretend to render a complete episode automatically.

## License and asset provenance

The upstream repository declares the MIT License for its code and bundled character/background images. Its `THIRD_PARTY_NOTICES.md` says the 17 character layers were generated with Higgsfield GPT Image 2.5 and the three background plates with ChatGPT, and that there are no separately licensed third-party assets. The upstream MIT copyright and permission notice must accompany any redistributed copy or substantial portion.

Upstream source: https://github.com/taka-pro/motion-studio  
Pinned commit: https://github.com/taka-pro/motion-studio/commit/7d842fd294157032988982dbcc17c4a88d58c748  
License: https://github.com/taka-pro/motion-studio/blob/main/LICENSE  
Asset notices: https://github.com/taka-pro/motion-studio/blob/main/THIRD_PARTY_NOTICES.md

## Run it locally

Requirements: Python 3.10+, FFmpeg on PATH, and a WebGL-capable desktop browser.

```bash
git clone https://github.com/taka-pro/motion-studio.git
cd motion-studio
git checkout 7d842fd294157032988982dbcc17c4a88d58c748
python server.py --open
```

Open `http://127.0.0.1:8877`. Load or create layered character artwork and a background, adjust motion, then export a short MP4. The upstream tool exports silent clips of up to 60 seconds; add narration, music and scene assembly with the existing UNIBOBY KID FFmpeg pipeline afterwards.

## Current limitation / next production step

The bundled upstream character is a demo asset, not the original UNIBOBY KID cast. Replace it with original, consistently designed character layers and painted backgrounds before publishing. A human visual review is still required. The smoke test proves server/API startup only; it is not proof of a finished anime episode or YouTube upload.
