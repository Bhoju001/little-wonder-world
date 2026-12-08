# Multilingual publishing plan

## Channel model
Keep one channel: **Mr. Unibob Kid**. Produce one master animation with no dialogue baked into the picture, then prepare separate localized audio tracks and metadata. Do not create one channel per language for the launch.

## Launch language set
English (source), Hindi, Kannada, Telugu, Tamil, Malayalam, Japanese, Spanish, French, German, Brazilian Portuguese, Arabic and Simplified Chinese. The optional localization script currently generates drafts for the 12 non-English locales. Add languages only after translation and voice quality can be checked.

## Automated localization stage
`scripts/localize_episode.py` uses:
- Google Cloud Translation Basic (API key) to translate the title, description and scene narration from English.
- Google Cloud Text-to-Speech (service-account credentials) to create one MP3 per scene and language.
- Separate locale folders under `output/localized/<locale>/`, each containing audio files and a `localized-package.json` manifest.

The localization job is manual opt-in in GitHub Actions. It runs only when the workflow is manually dispatched with the `localize` input enabled. Scheduled story generation does not call the paid APIs. Google Cloud services are metered; check current pricing, quotas and billing before enabling.

## Configure GitHub secrets
Add these repository Actions secrets:
- `GOOGLE_TRANSLATE_API_KEY`: a restricted Cloud Translation API key.
- `GOOGLE_TTS_SERVICE_ACCOUNT_JSON`: the complete JSON key for a service account permitted to call Cloud Text-to-Speech.

Enable Cloud Translation API and Cloud Text-to-Speech API in the Google Cloud project. Apply least-privilege access, API restrictions, quotas and billing alerts. Never commit secrets or print them in logs.

## Review gate
The machine translations and generated voices are drafts, not approved children's content. A fluent speaker must review meaning, pronunciation, age suitability and cultural fit for every locale. Check timing and audio quality against the final animation, create captions, and confirm metadata before publishing. The workflow deliberately does not upload to YouTube.

## Automation boundary
The current GitHub Action creates storyboards and translation-ready templates by default. The optional paid stage translates and generates scene-level MP3 narration. It does **not** render animation, compose/mix audio, create subtitles, generate thumbnails, synchronize tracks to a finished video, or publish to YouTube. Those stages need further tools, licensing checks, credentials and a human review gate.
