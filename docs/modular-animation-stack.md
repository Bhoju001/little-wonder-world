# UNIBOBY KID modular animation stack

## Goal

Build a free-first, modular production pipeline for original 2D watercolor-anime adventure stories. The aim is to combine compatible open-source tools by role, not to force unrelated desktop editors and runtimes into one application.

## Selected integration strategy

- **Artwork:** Krita for painted character sheets, expressions, props and watercolor backgrounds.
- **Rigged animation:** OpenBone is the preferred first runtime because it provides skeletal rigs, weighted meshes, IK, lip-sync, audio and video export, plus multiple runtimes. Its MIT license and permissive dependency statement make it a practical integration candidate.
- **Alternative authoring tools:** Rigby2D and LibreToon are evaluated as separate authoring paths. Their outputs should enter the pipeline through supported formats such as layered PSD/SVG, PNG sequences, audio and rendered shot clips. Do not make both competing rig runtimes mandatory.
- **Traditional animation:** OpenToonz for shots that need hand-drawn frame-by-frame animation.
- **AI-assisted visuals:** ComfyUI is optional and local. It is not a free hosted video API; model weights have separate licenses and local hardware requirements.
- **Compositing and final edit:** Blender for optional 2.5D camera/parallax/effects; FFmpeg for deterministic shot assembly, sound mix, subtitles, encoding and technical checks.
- **Experimental tools:** Fanimate is public alpha and must remain optional until tested. Motion Studio and gpt-js-animations remain isolated adapters for their specific strengths.

## Why not install every editor into one runtime?

OpenBone, Rigby2D, LibreToon, OpenToonz and Fanimate overlap in authoring and animation. They use different project formats and runtime models. Running all of them as one mandatory dependency would increase failures and maintenance without automatically improving animation quality. The project therefore combines them at the **pipeline level**, with explicit interchange boundaries.

## First implementation milestones

1. Pin exact upstream commits/releases and record each license plus third-party notices.
2. Create a small original character pack: turnaround, expressions, mouth shapes, layered PSD/SVG and a painted background.
3. Build one OpenBone rig and render a short dialogue/walk/wave test.
4. Compare the same assets in LibreToon and Rigby2D using PNG-sequence/PSD/SVG interchange where supported.
5. Add an OpenToonz hand-drawn shot and a Blender parallax/compositing shot.
6. Assemble all shot clips with FFmpeg, dialogue, music and subtitles.
7. Review the 60–90 second proof scene before scaling to an 8–9 minute episode.

## Free and licensing safeguards

- No paid API, hosted inference credits, subscription, or cloud GPU billing without explicit owner approval.
- Code licenses do not automatically license model weights, fonts, music, sound effects or downloaded artwork. Track those separately.
- Fanimate is public alpha; verify its current license and stability before bundling.
- OpenToonz, Krita, Blender and FFmpeg are standalone applications/libraries, not drop-in libraries for a single Node process.
- AI-generated frames need consistency checks and manual review; generation alone is not a quality guarantee.

## Current status

This document and the registry define the proposed modular stack. They do **not** claim that every upstream application has been installed, compiled, connected, or validated in GitHub Actions. The next engineering work is to implement and test each adapter in isolation, beginning with OpenBone.
