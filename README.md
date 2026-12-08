# Mr. Unibob Kid

A multilingual preschool entertainment project for children ages 2–5.

## Channel identity
- Channel: **Mr. Unibob Kid**
- Character brand: **Unibob**
- Channel model: one YouTube channel with localized language audio tracks
- Source language: English
- Initial localization set: Hindi, Kannada, Telugu, Tamil, Malayalam, Japanese, Spanish, French, German, Brazilian Portuguese, Arabic and Simplified Chinese
- Content: original gentle 3D animated stories, early learning and adventures
- Target cadence: one episode package every two days

## Current automation
GitHub Actions generates an original story, storyboard and translation-ready JSON templates on alternate UTC calendar days. The optional localization job can translate the episode and synthesize separate MP3 narration tracks for the 12 non-English launch languages. Download artifacts from the workflow run:
- `mr-unibob-kid-episode-package`
- `mr-unibob-kid-localized-audio-drafts` (only when localization is manually enabled)

## Enable translation and voice generation
This optional stage uses Google Cloud Translation Basic and Google Cloud Text-to-Speech. These are metered cloud services and may incur charges; check current pricing and quotas before enabling them.

1. Create a Google Cloud project and enable **Cloud Translation API** and **Cloud Text-to-Speech API**. Set billing and quotas/alerts deliberately.
2. Create a restricted API key for Cloud Translation and a service account with permission to use Cloud Text-to-Speech. Restrict credentials to the required APIs and protect them.
3. In this GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Add `GOOGLE_TRANSLATE_API_KEY` with the Translation API key.
5. Add `GOOGLE_TTS_SERVICE_ACCOUNT_JSON` with the full service-account JSON key contents.
6. Open **Actions → Mr Unibob Kid - episode planner → Run workflow** and set **localize** to true.

Never put credentials in source files, commit history, logs or artifacts. Do not enable the localization checkbox until both secrets are configured and cloud billing/limits are understood.


## Optional AI-generated scene inserts (experimental)

The manual workflow **Unibob - optional free AI video inserts** can create short 720p scene clips with the Agnes Video 2.5 Flash API and save them as a GitHub Actions artifact. This is an optional visual-assist stage alongside the procedural Blender character animation; it does not create a complete 30-minute episode by itself.

One-time setup:
1. Register at https://platform.agnes-ai.com/ and check that the **Agnes Video 2.5 Flash** model is available on your account.
2. Create an API key.
3. In this repository, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Name the secret `AGNES_API_KEY` and paste the key value. Never put the key in source code, issues, chat, or logs.
5. Open **Actions → Unibob - optional free AI video inserts → Run workflow**.

The Flash model is advertised as a limited/free 720p option, but availability, free access, rate limits and shared queue capacity can change. The workflow uses conservative retries and may still be delayed or fail when the provider queue is full. It currently creates short scene inserts from the storyboard; the final long-form episode editor, audio mix and 30-minute timing are separate unfinished stages. Do not switch to a paid model or add billing for this project without checking with the channel owner first.

Google Flow also offers a limited daily free credit allowance in its browser app, but it is not wired into unattended GitHub automation. Hugging Face ZeroGPU is useful for occasional experiments, but its free daily GPU quota is too small to render a full long episode. Use those only for selected manual test shots, not as the main 30-minute renderer.

## Review before use
The generated translations and voices are drafts. A fluent speaker must review every language for meaning, pronunciation, age suitability and cultural fit. The audio is generated one scene at a time; final timing, mixing, subtitles and synchronization with the animation still need review. The workflow does not publish anything to YouTube.

## What is not automated yet
This project does **not** render finished 3D videos, create thumbnails, generate music/sound effects, synchronize the narration to final animation, or publish to YouTube. YouTube publishing requires OAuth authorization and a separate upload workflow. Multi-language audio-track availability and upload options depend on current YouTube account/API support.

## Run manually
Open **Actions**, select **Mr Unibob Kid - episode planner**, then choose **Run workflow**. Leave **localize** off for story templates only; turn it on only after configuring the paid-service secrets above.

## Next stages
1. Approve a consistent Unibob character design and visual style.
2. Connect a working video-rendering pipeline.
3. Review localized scripts and narration with fluent speakers.
4. Add licensed/original music, sound effects, captions and thumbnails.
5. Configure YouTube OAuth and upload privately for review before enabling public scheduling.
6. Add analytics-based topic selection without copying other creators.

Use only original stories and assets you own or are licensed to use.
