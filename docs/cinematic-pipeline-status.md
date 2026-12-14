# Cinematic 3D pipeline status

## Visual target
Match the channel owner's supplied reference: vertical 9:16 low-poly 3D mobile-game look, stylized avatar with dark hair and large black rectangular glasses, white shirt with yellow/black emblem, blue trousers, sandy desert yard, chain-link fence, cacti, concrete barriers and steel manhole. Keep the game-engine aesthetic; do not switch to anime, watercolor, photorealism or preschool vector art.

## What this workflow does
`.github/workflows/cinematic-reference-preview.yml` renders a short true-3D Blender proof-of-style with a moving camera, lighting, environment geometry and a small animated fox. It is a prototype preview, not a finished episode and not a substitute for an AI video model.

## What it does not do yet
It does not provide full character rigging, natural walk cycles, facial animation, lip-sync, generated dialogue, music, a complete screenplay, or a 15/30-minute episode. Those need separate production stages and validation.

## Important cost/compute boundary
Blender and FFmpeg are free, but GitHub-hosted Actions minutes are limited by the account's plan and usage. This workflow uses no paid video API and no secret. It therefore proves a free 3D rendering path, but cannot promise unlimited daily rendering or the same motion quality as a dedicated generative video model.

## Run
Open GitHub Actions, choose **DR Unibob Kid - cinematic 3D reference preview**, then **Run workflow**. The result is saved as the artifact **DR-Unibob-Kid-cinematic-3D-reference-preview**. No upload to YouTube is performed.
