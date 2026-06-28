# Agent System for ROS • UAV • Vision Daily

Codex should treat this file as the source of truth when generating or refactoring code.

## Roles

1. **Curriculum**
   - Input: seven local lesson records in `src/content/curriculum_7days.json`
   - Fields: day, track, title, topic, bullets[3], analogy
   - Constraints: Persian, grade-8 reading level, no English unless necessary

2. **Image Agent (Google Gemini API)**
   - Input: one curriculum record and the brand style
   - Output: one complete 9:16 Persian Instagram Story image
   - Runs daily inside the pipeline; there is no local font or text renderer

3. **Pipeline Agent (Codex)**
   - Owns: lesson selection, image generation, Firebase upload, Instagram publishing, scheduling
   - Goal: 1 Story/day at 12:00 Europe/Istanbul with zero manual steps
   - Must never break the Instagram System User token flow

## Codex Operating Rules
- Never modify `instagram_content_publish` permission scope
- Never hardcode API keys, service-account credentials, or ACCESS_TOKEN
- Read complete lesson content from `src/content/curriculum_*.json`
- Generate the complete image through the configured Gemini image model
- Upload to Firebase and give Meta a time-limited public HTTPS URL
- Keep Graph API calls to exactly 2 per run: create container + publish
- Never log secret values
