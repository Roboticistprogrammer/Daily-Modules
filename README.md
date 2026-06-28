# ROS • UAV • Vision Daily Stories

Daily Persian learning modules for Instagram Stories:

1. Select today's lesson in the Istanbul timezone.
2. Generate one complete 9:16 Story image with Gemini.
3. Upload the image to Firebase Storage.
4. Publish it using exactly two Instagram Graph API calls.

## Quick start

```bash
cp .env.example .env
python3 -m venv .venv
.venv/bin/python -m ensurepip --upgrade
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/check_setup.py
```

After filling `.env`, run read-only API checks:

```bash
.venv/bin/python scripts/check_setup.py --online
```

Machine-specific paths, such as `GOOGLE_APPLICATION_CREDENTIALS`, may be placed in
the ignored `.env.local` file.

Generate an image without uploading or publishing (this still incurs Gemini API cost):

```bash
.venv/bin/python src/main.py --dry-run
```

The GitHub Actions workflow runs daily at 12:00 Europe/Istanbul.
