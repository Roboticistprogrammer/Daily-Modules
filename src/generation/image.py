import base64
import json
import os
from pathlib import Path

import yaml
from google import genai


ROOT = Path(__file__).resolve().parents[2]
SETTINGS = yaml.safe_load((ROOT / "config/settings.yaml").read_text(encoding="utf-8"))


def build_prompt(lesson: dict) -> str:
    brand = SETTINGS["project"]["brand"]
    lesson_json = json.dumps(lesson, ensure_ascii=False, indent=2)
    return f"""Create one complete vertical Instagram Story educational infographic.

The audience is Persian-speaking beginners learning robotics, UAVs, and computer vision.
All visible educational text must be in Persian, right-to-left, large, and easy to read.
Copy the Persian title, three bullets, and analogy from the lesson data exactly. Do not
translate, paraphrase, misspell, or add educational claims. Do not add Latin text except
terms already present in the lesson. Keep all text inside a generous safe margin so the
Instagram interface will not cover it.

Use a clean futuristic technical illustration related to the lesson. Use dark navy
{brand['colors']['bg']} as the main background and blue {brand['colors']['accent']} as
the accent. Show the title at the top, the three short learning points in the middle,
the analogy near the bottom, and the footer \"{brand['handle']} | آموزش روزانه\".
Do not include logos, watermarks, hashtags, extra captions, or additional text.

Lesson data:
{lesson_json}
"""


def generate_story_image(lesson: dict, output_dir: str | Path = "/tmp") -> Path:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is required for image generation")

    generation = SETTINGS["generation"]
    model = os.getenv("GEMINI_IMAGE_MODEL", generation["model"])
    client = genai.Client(api_key=api_key)
    try:
        interaction = client.interactions.create(
            model=model,
            input=build_prompt(lesson),
            response_format={
                "type": "image",
                "mime_type": generation["mime_type"],
                "aspect_ratio": generation["aspect_ratio"],
                "image_size": generation["image_size"],
            },
        )
        output_image = interaction.output_image
        if output_image is None or not output_image.data:
            raise RuntimeError("Gemini returned no image")
        image_data = base64.b64decode(output_image.data)
    finally:
        client.close()

    output_path = Path(output_dir) / f"story_day_{lesson['day']}.jpg"
    output_path.write_bytes(image_data)
    return output_path
