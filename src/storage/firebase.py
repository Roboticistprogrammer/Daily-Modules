import json
import os
from datetime import timedelta
from pathlib import Path

import firebase_admin
from firebase_admin import credentials, storage


def _initialize_firebase() -> None:
    try:
        firebase_admin.get_app()
        return
    except ValueError:
        pass

    bucket_name = os.getenv("FIREBASE_STORAGE_BUCKET")
    if not bucket_name:
        raise RuntimeError("FIREBASE_STORAGE_BUCKET is required")

    service_account_json = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON")
    credential = None
    if service_account_json:
        try:
            credential = credentials.Certificate(json.loads(service_account_json))
        except json.JSONDecodeError as exc:
            raise RuntimeError("FIREBASE_SERVICE_ACCOUNT_JSON is not valid JSON") from exc

    firebase_admin.initialize_app(credential, {"storageBucket": bucket_name})


def upload_story(image_path: str | Path, object_name: str) -> str:
    _initialize_firebase()
    path = Path(image_path)
    blob = storage.bucket().blob(object_name)
    blob.upload_from_filename(path, content_type="image/jpeg")
    return blob.generate_signed_url(
        version="v4",
        expiration=timedelta(hours=2),
        method="GET",
    )
