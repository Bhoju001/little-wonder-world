# GPT-powered animation workflow

This project now includes a pinned integration of [gpt-js-animations](https://github.com/justifyman/gpt-js-animations), an MIT-licensed JavaScript/Canvas animation engine and Codex skill. It turns authored scene code into deterministic, frame-exact MP4 files using Chromium and FFmpeg.

**Important model distinction:** GPT-6 Astra is the model used by a compatible coding agent to write and revise animation code. It is not a downloadable model stored in this GitHub repository, and GitHub Actions does not receive free GPT-6 Astra inference just by cloning this project. The animation engine itself is model-independent and does not call an LLM or require an OpenAI API key. Use the ChatGPT/Codex model available in the user's account to direct the code; the GitHub workflow only verifies and renders the already-authored scene.

## Why this helps

- Canvas 2D is the default, so 2D scenes can be built faster than full 3D scenes.
- Deterministic `seek(t)` enables frame-exact rendering with no dropped frames.
- Includes scripts for validation, still/contact-sheet inspection, and MP4 rendering.
- Core rendering needs Node 22+, Chromium and FFmpeg; no npm package install is needed.

## UNIBOBY KID demo

`animation/gpt-js-demo/index.html` is a 12-second original watercolor-inspired meadow animation test. It is a pipeline smoke demo, not a finished episode or the final recurring character design.

Run locally after cloning the upstream engine at the pinned commit:

```bash
node /tmp/gpt-js-animations/scripts/verify.mjs animation/gpt-js-demo/index.html
node /tmp/gpt-js-animations/scripts/render.mjs animation/gpt-js-demo/index.html --fps 24 --workers 2 --out uniboby-demo.mp4
```

GitHub Actions runs the same checks and uploads a short-lived MP4 artifact. The upstream skill's README and SKILL.md explain how a coding agent can create and inspect longer scenes. The workflow does not generate new model output by itself.

Upstream: https://github.com/justifyman/gpt-js-animations  
Pinned revision: `a94847b4eb2919f43898261d53292a89029d0e6b`  
License: MIT, copyright notice retained in upstream checkout.
