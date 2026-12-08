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
GitHub Actions generates an original story, storyboard and translation-ready JSON templates for the initial language set on alternate UTC calendar days. Download the workflow artifact named `mr-unibob-kid-episode-package`. Language templates are saved under `output/localization/`.

## Multilingual production model
Create one master animation, then prepare a separate reviewed narration/audio track and localized metadata for each language. The templates intentionally contain blank translation fields; they are not completed translations. See [docs/multilingual-publishing.md](docs/multilingual-publishing.md) and [config/locales.json](config/locales.json).

## What is not automated yet
This starter workflow does **not** translate the scripts, generate voices/music, render finished 3D videos, create thumbnails, or publish to YouTube. Those steps require selected providers, licensed assets, credentials and quality checks. YouTube publishing requires OAuth authorization and appropriate repository secrets. Multi-language audio availability and upload options depend on current YouTube account/API support. Never put API keys or tokens in source files.

## Run manually
Open **Actions**, select **Mr Unibob Kid - episode planner**, then choose **Run workflow**. Download the generated artifact.

## Next stages
1. Approve a consistent Unibob character design and visual style.
2. Connect a working video-rendering pipeline.
3. Complete and review translations with fluent speakers.
4. Add licensed/original narration, music and sound effects for each language.
5. Add thumbnail generation, subtitles and child-safety quality checks.
6. Configure YouTube OAuth and upload privately for review before enabling public scheduling.
7. Add analytics-based topic selection without copying other creators.

Use only original stories and assets you own or are licensed to use.
