# Unibob Studio — provider setup

The Studio UI lives in `studio/index.html`. The first real generation adapter is a
GitHub Actions workflow for one short video shot.

## Important: paid-provider gate

The Agnes AI Hub adapter uses `agnes-video-2.5-flash`. Provider pricing, quotas,
and availability can change. **Do not assume this is free or unlimited.** The
workflow is deliberately blocked unless all three conditions are true:

1. The workflow run's `confirm_paid_generation` input is checked.
2. The repository Actions variable `STUDIO_ALLOW_PAID_GENERATION` is set to
   `true` by the repository owner.
3. The repository Actions secret `AGNES_API_KEY` is configured.

No key is stored in this repository or browser. No generation is started by a
push. The workflow produces a short MP4 artifact, not a finished episode.

## Run a shot

1. Review the current provider pricing and terms on the provider's official site.
2. If you choose to proceed, add `AGNES_API_KEY` under repository
   **Settings → Secrets and variables → Actions → Secrets**.
3. Only if you explicitly accept the provider's potential charges, add the
   Actions variable `STUDIO_ALLOW_PAID_GENERATION=true`.
4. Open **Actions → Unibob Studio - generate one video shot → Run workflow**.
5. Enter one scene prompt and select 5 or 10 seconds and an aspect ratio.
6. Check `confirm_paid_generation` only for that run.
7. Download the `unibob-studio-video-shot` artifact after success.

If you want to keep spending at ₹0, do not add the secret or the variable.
The current free-first episode pipeline remains separate and unchanged.

## Current scope

- Implemented: studio UI, local project/character notes, one short-shot provider
  adapter, per-run confirmation gate, owner-controlled paid-generation gate,
  artifact output.
- Not implemented: image/voice/music providers, timeline editing, cloud project
  database, lip-sync, multi-shot continuity automation, or direct YouTube upload.
- The provider adapter is a first integration, not a clone of proprietary
  Creative Claw models or a guarantee of Creative Claw-equivalent output.
