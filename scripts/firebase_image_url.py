#!/usr/bin/env python3
"""Create a Meta-friendly HTTPS URL for a Firebase Storage image."""

import argparse
import json
import mimetypes
import os
from datetime import timedelta
from pathlib import Path
from urllib.parse import quote_plus

import firebase_admin
from dotenv import load_dotenv
from firebase_admin import credentials, storage


ROOT = Path(__file__).resolve().parents[1]


def initialize_firebase() -> None:
    load_dotenv(ROOT / ".env")
    load_dotenv(ROOT / ".env.local")

    bucket_name = os.getenv("FIREBASE_STORAGE_BUCKET")
    if not bucket_name:
        raise RuntimeError("FIREBASE_STORAGE_BUCKET is required")

    try:
        firebase_admin.get_app()
        return
    except ValueError:
        pass

    service_account_json = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON")
    credential = None
    if service_account_json:
        credential = credentials.Certificate(json.loads(service_account_json))

    firebase_admin.initialize_app(credential, {"storageBucket": bucket_name})


def infer_content_type(path: Path | None, explicit: str | None) -> str:
    if explicit:
        return explicit
    if path:
        guessed, _ = mimetypes.guess_type(path.name)
        if guessed in {"image/jpeg", "image/png"}:
            return guessed
    return "image/jpeg"


def detect_image_type(path: Path) -> str | None:
    signature = path.read_bytes()[:12]
    if signature.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if signature.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Upload or inspect a Firebase Storage image object and print a "
            "short-lived signed HTTPS URL."
        )
    )
    parser.add_argument(
        "object_name",
        help="Firebase Storage object name, for example ros-intro.jpeg or stories/test.jpeg",
    )
    parser.add_argument(
        "--file",
        type=Path,
        help="Optional local image file to upload before generating the URL",
    )
    parser.add_argument(
        "--content-type",
        choices=("image/jpeg", "image/png"),
        help="Image MIME type to set on the Firebase object",
    )
    parser.add_argument(
        "--expires-hours",
        type=int,
        default=2,
        help="Signed URL lifetime in hours, default: 2",
    )
    parser.add_argument(
        "--skip-metadata-update",
        action="store_true",
        help="Do not patch content-type metadata for an existing object",
    )
    args = parser.parse_args()

    if args.file and not args.file.is_file():
        raise RuntimeError(f"Local image file does not exist: {args.file}")

    content_type = infer_content_type(args.file, args.content_type)
    if args.file:
        detected = detect_image_type(args.file)
        if detected and detected != content_type:
            raise RuntimeError(
                f"{args.file} contains {detected} bytes, but content-type is {content_type}"
            )

    initialize_firebase()
    blob = storage.bucket().blob(args.object_name)

    if args.file:
        blob.upload_from_filename(args.file, content_type=content_type)
        print(f"uploaded: gs://{storage.bucket().name}/{args.object_name}")
    elif not args.skip_metadata_update:
        if not blob.exists():
            raise RuntimeError(f"Firebase object does not exist: {args.object_name}")
        blob.content_type = content_type
        blob.patch()
        print(f"metadata content-type set: {content_type}")

    url = blob.generate_signed_url(
        version="v4",
        expiration=timedelta(hours=args.expires_hours),
        method="GET",
    )

    print("\nraw_url_for_post_story:")
    print(url)
    print("\nurl_encoded_for_manual_query_or_form:")
    print(quote_plus(url))
    print(f"\nexpires_hours: {args.expires_hours}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
