# Multilingual publishing plan

## Channel model
Keep one channel: **Mr. Unibob Kid**. Produce one master animation with no dialogue baked into the picture, then attach separate language audio tracks where the channel's YouTube Studio account supports multi-language audio. Do not create one channel per language for the launch.

## Launch language set
English (source), Hindi, Kannada, Telugu, Tamil, Malayalam, Japanese, Spanish, French, German, Brazilian Portuguese, Arabic and Simplified Chinese. This is a practical first localization set, not a claim to support every language on day one. Add languages after translation and voice quality can be checked.

## Per-episode localization
The generator creates one JSON template per locale under `output/localization/`. Each template contains title, description and narration fields. Empty translation fields are intentional: a fluent speaker must translate and review them. Machine translation alone is not approved for child-directed narration.

For each language:
1. Translate naturally for preschool children; preserve the lesson and character names.
2. Have a fluent reviewer check grammar, age suitability and cultural references.
3. Record or synthesize a distinct narration track using a voice licensed for commercial use.
4. Time the track to the master animation and check pronunciation, volume and pacing.
5. Prepare localized subtitles/captions, title, description and tags.
6. Upload the language audio track and metadata in YouTube Studio/API only after checking current account and API support.

## Automation boundary
The current GitHub Action creates storyboards and translation-ready JSON templates. It does **not** translate text, create voices, render animation, make subtitles, or publish to YouTube. Those stages need selected providers, credentials, licensing checks and a review gate. Never commit API keys or OAuth tokens to the repository.

## Quality gate
Do not publish a locale until its translation, narration, captions and timing have passed human review. Keep the same character design, story events and learning objective in every language.
