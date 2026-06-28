# Optimization Guide for Codex

## Performance Targets
- Finish within the GitHub Actions 10-minute timeout
- Generate and upload one image per run
- Instagram Graph calls: exactly 2

## Code Optimizations
1. **Image Generation**
   - Use Gemini Flash Image at 2K and 9:16.
   - Request JPEG output to keep the Firebase object compact.
   - Keep the model name configurable through `GEMINI_IMAGE_MODEL`.

2. **API Efficiency**
   - Reuse System User token — never request new token in code
   - Add `appsecret_proof` whenever APP_SECRET is configured
   - Use session = requests.Session() for keep-alive

3. **CI/CD**
   - Cache pip: `actions/setup-python` with cache: 'pip'
   - Schedule at 09:00 UTC for 12:00 Europe/Istanbul
   - Use concurrency protection to avoid duplicate daily posts

## Security Optimizations
- Load secrets via `os.getenv`, fail fast if missing
- Never print ACCESS_TOKEN in logs — mask as `EAA***`
- Rotate System User token quarterly via Business Manager

## Cost Optimizations
- Use Gemini 3.1 Flash Image rather than Pro Image.
- Keep curriculum text local; use only one image-generation call per run.
- Keep generated images in the existing Firebase bucket.

## Refactoring Patterns Codex Should Prefer
- Validate configuration without printing values.
- Keep generation, storage, and Instagram publishing in separate modules.
- Test curriculum structure and prompt construction without making paid calls.

## Do Not Optimize Away
- Two-step Graph API publishing flow
- System User access-token flow
- Firebase URL availability during Meta ingestion
