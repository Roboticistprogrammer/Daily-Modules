# Agent Instructions — Daily Story Builder

## Project Context
- Brand: @seyyed.jasemi — robotics, UAVs, computer vision education in Persian
- Output: one 9:16 generated image per Instagram Story
- Pipeline: curriculum JSON → Gemini image → Firebase Storage → Graph API STORIES

## Image Agent Rules
- Use the model, aspect ratio, resolution, and colors in `config/settings.yaml`.
- Copy the curriculum title, bullets, and analogy exactly into the prompt.
- Ask for a complete Persian right-to-left educational infographic.
- Do not use a local font renderer or modify the generated image.

## Poster Agent Rules
- Required env: GEMINI_API_KEY, FIREBASE_STORAGE_BUCKET, Firebase credentials,
  IG_USER_ID, ACCESS_TOKEN
- Flow:
  1. Generate an image through Gemini.
  2. Upload it to Firebase and create a two-hour signed URL.
  3. POST /{IG_USER_ID}/media {image_url, media_type:'STORIES', access_token, appsecret_proof}
  4. POST /{IG_USER_ID}/media_publish {creation_id}
- Do not retry Graph calls automatically; exactly two calls are allowed per run.

## Testing Checklist for Codex
- [ ] `scripts/check_setup.py` reports all required configuration
- [ ] `python src/main.py --dry-run` returns one 9:16 image
- [ ] The generated Persian text matches the curriculum
- [ ] The Firebase signed URL is accessible by Meta
- [ ] Exactly two Instagram Graph API calls are made
