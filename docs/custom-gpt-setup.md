# Set up DRUnibobKid Video Studio as a Custom GPT

This repository contains the instruction prompt for the GPT. A custom GPT can provide the conversational studio interface, but actual video rendering requires a separately deployed backend and a configured GPT Action.

## 1. Create the GPT
1. Open ChatGPT's GPT builder: https://chatgpt.com/gpts/editor
2. Choose **Create**.
3. Name it **DRUnibobKid Video Studio**.
4. Copy the complete contents of `gpt/DRUnibobKid-instructions.md` into the GPT's Instructions field.
5. Add conversation starters such as:
   - Create a 3D animated story.
   - Turn my story into a scene-by-scene video plan.
   - Check whether the free rendering pipeline is available.
6. Save the GPT and choose the sharing setting you want.

## 2. Connect real video rendering
The GPT does not render 3D video on its own. To trigger jobs from the GPT, deploy a small authenticated HTTPS API that can safely start and check jobs in this repository. Then add that API as a GPT Action using its OpenAPI schema.

The API must:
- Authenticate requests and keep GitHub/provider credentials server-side.
- Trigger only approved workflows in `Bhoju001/little-wonder-world`.
- Expose job status and verified artifact links.
- Enforce a free-only default and reject paid provider calls unless separately approved.
- Never expose secrets in responses or logs.

## 3. Current status and limitations
- Existing repository has GitHub Actions workflows and a Blender-based 3D demo renderer.
- The 3D demo render is a GitHub Actions job; check the Actions page for its current status.
- No public, authenticated GPT Action API endpoint is configured by these files.
- Therefore, do not tell users that the GPT can yet start rendering directly from chat. The backend/API deployment and Action configuration are still required.
- A custom GPT cannot be created or published by a repository commit; the owner must complete the GPT Builder save/publish step.

## Cost policy
Keep rendering free-first. Blender and FFmpeg can run in GitHub Actions, subject to GitHub's usage limits. Hosted video-generation providers may charge; never call them without explicit approval.
