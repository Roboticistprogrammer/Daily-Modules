import argparse
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

from content.generator import get_today_lesson
from generation.image import generate_story_image
from post.instagram import post_story
from storage.firebase import upload_story


load_dotenv()
load_dotenv(".env.local")


def main(dry_run: bool = False) -> None:
    lesson = get_today_lesson()
    image_path = generate_story_image(lesson)
    print(f"Generated: {image_path}")
    if dry_run:
        return

    prefix = os.getenv("FIREBASE_STORAGE_PREFIX", "stories").strip("/")
    timezone = ZoneInfo(os.getenv("TIMEZONE", "Europe/Istanbul"))
    date = datetime.now(timezone).strftime("%Y-%m-%d")
    object_name = f"{prefix}/{date}/{Path(image_path).name}"
    image_url = upload_story(image_path, object_name)
    result = post_story(image_url)
    print(f"Published Instagram media: {result.get('id', 'unknown')}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="generate the paid AI image but skip Firebase and Instagram",
    )
    args = parser.parse_args()
    main(args.dry_run)
