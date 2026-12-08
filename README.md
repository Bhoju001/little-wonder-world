# Mr. Unibob Kid

An automated preschool entertainment project for children ages 2–5.

## Channel identity
- Channel: **Mr. Unibob Kid**
- Character brand: **Unibob**
- Language: English
- Content: original gentle 3D animated stories, early learning and adventures
- Target cadence: one episode package every two days

## Current automation
GitHub Actions generates an original story and storyboard package on alternate UTC calendar days. Packages are saved as workflow artifacts for review.

## What is not automated yet
This starter workflow does not render finished 3D videos, generate voice/music, create thumbnails, or publish to YouTube. Those steps require a rendering/animation pipeline and service credentials. YouTube publishing also requires YouTube Data API OAuth authorization and repository secrets. Never put API keys or tokens in source files.

## Run manually
Open **Actions**, select **Mr Unibob Kid - episode planner**, then choose **Run workflow**. Download the artifact named `mr-unibob-kid-episode-package`.

## Next stages
1. Approve a consistent Unibob character design and visual style.
2. Connect a working video-rendering pipeline.
3. Add licensed/original narration, music and sound effects.
4. Add thumbnail generation and quality checks.
5. Configure YouTube OAuth and upload privately for review before enabling public scheduling.
6. Add analytics-based topic selection without copying other creators.

Use only original stories and assets you own or are licensed to use.
