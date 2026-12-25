# MUSEA Gallery

MUSEA is a shared AI art gallery for friends. Each member creates vertical 9:16 phone wallpapers with their preferred AI, shares the image and prompt, and lets others explore or reuse the prompt as inspiration.

- Website: https://fung2222.github.io/hk-daily-prompt/
- Repository: https://github.com/fung2222/hk-daily-prompt
- Product direction: AI artwork sharing gallery. No daily challenges, points, leaderboard or game mechanics.
- Artwork data: data/gallery.json
- Images: media/
- Implementation plan: docs/MUSEA-2.0-UX-ARCHITECTURE-REVIEW.md
- Technical handover: HANDOVER.md

## Main areas

1. **All works** — browse the shared gallery, open an image, inspect its author and prompt, and copy the prompt.
2. **My works** — view and manage your own gallery.
3. **Help** — learn how to join, upload, write prompts and use the gallery.

## Upload methods

- **Ask AI to create and upload** — share the complete instructions with an AI that supports image generation and GitHub repository operations. If it cannot complete those actions, it must say so and provide the final prompt; it must never claim success falsely.
- **Upload an image from your phone** — choose an image, preview the automatic 9:16 crop, enter a required prompt and optional AI model, then upload. This method requires a fine-grained GitHub token with Contents read/write permission for this repository only. Tokens are stored in the current browser and can be cleared from My Profile.
- **Build a prompt first** — compose a prompt from style, subject, action, scene, light, tone and composition choices. This does not upload an image by itself.

Phone uploads write to the main repository and therefore require repository write access. A normal non-collaborator cannot push directly to the main repository with a personal token; ask the host to grant access or use the approved fork/PR route with an AI or GitHub workflow that supports it.

## Data and checks

- data/gallery.json is the source of truth for members and works.
- Each work has a unique id, owner, media path, prompt, optional model and timestamp.
- Images are stored under media/ and must be no larger than 2 MB.
- Run python3 tools/validate.py and python3 tools/guard.py before submitting code changes.

## Architecture

The site remains a static GitHub Pages project: HTML/CSS/vanilla JavaScript, JSON data, media files and GitHub Actions. There is no application server or database. data/auto.json describes user-configured AI automation; MUSEA itself does not run an AI scheduler or guarantee daily generation.

Chinese: index.html. English: en.html. Keep both language versions functionally aligned.
