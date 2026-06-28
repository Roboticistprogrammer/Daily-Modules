#!/usr/bin/env python3
"""Check pipeline configuration without displaying secret values."""

import argparse
import hashlib
import hmac
import json
import os
import sys
from pathlib import Path

import requests
import firebase_admin
from dotenv import load_dotenv
from firebase_admin import credentials, storage
from google import genai


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
load_dotenv(ROOT / ".env")
load_dotenv(ROOT / ".env.local")


def is_set(*names: str) -> bool:
    return any(bool(os.getenv(name, "").strip()) for name in names)


def offline_checks() -> bool:
    checks = [
        ("Gemini API key", is_set("GEMINI_API_KEY", "GOOGLE_API_KEY")),
        ("Firebase Storage bucket", is_set("FIREBASE_STORAGE_BUCKET")),
        (
            "Firebase credentials",
            is_set("FIREBASE_SERVICE_ACCOUNT_JSON", "GOOGLE_APPLICATION_CREDENTIALS"),
        ),
        ("Instagram user ID", is_set("IG_USER_ID")),
        ("Instagram System User token", is_set("ACCESS_TOKEN")),
    ]

    for label, passed in checks:
        print(f"[{'ok' if passed else 'missing'}] {label}")

    if is_set("FIRE_BASE_URL") and not is_set("FIREBASE_STORAGE_BUCKET"):
        print(
            "[hint] FIRE_BASE_URL is not a Storage bucket name; set "
            "FIREBASE_STORAGE_BUCKET (usually project-id.firebasestorage.app)."
        )

    token = os.getenv("ACCESS_TOKEN", "")
    if token and not token.startswith("EAA"):
        print(
            "[hint] ACCESS_TOKEN does not look like a Facebook System User token "
            "for the graph.facebook.com flow."
        )

    service_account = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON")
    if service_account:
        try:
            parsed = json.loads(service_account)
            if parsed.get("type") != "service_account":
                print("[invalid] Firebase JSON is not a service account credential")
                return False
        except json.JSONDecodeError:
            print("[invalid] FIREBASE_SERVICE_ACCOUNT_JSON is not valid JSON")
            return False

    credential_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if credential_path and not Path(credential_path).is_file():
        print("[invalid] GOOGLE_APPLICATION_CREDENTIALS does not point to a file")
        return False

    return all(passed for _, passed in checks)


def online_checks() -> bool:
    success = True

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    model = os.getenv("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-image")
    if api_key:
        client = genai.Client(api_key=api_key)
        try:
            client.models.get(model=model)
            print("[ok] Gemini API accepted the configured key and model")
        except Exception as exc:
            print(f"[failed] Gemini API check: {type(exc).__name__}")
            success = False
        finally:
            client.close()

    bucket_name = os.getenv("FIREBASE_STORAGE_BUCKET")
    service_account = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON")
    credential_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if bucket_name and (service_account or credential_path):
        try:
            credential = None
            if service_account:
                credential = credentials.Certificate(json.loads(service_account))
            try:
                firebase_admin.get_app()
            except ValueError:
                firebase_admin.initialize_app(credential, {"storageBucket": bucket_name})
            if not storage.bucket().exists():
                raise RuntimeError("bucket not found")
            print("[ok] Firebase Storage bucket is accessible")
        except Exception as exc:
            print(f"[failed] Firebase Storage check: {type(exc).__name__}")
            success = False

    ig_user_id = os.getenv("IG_USER_ID")
    token = os.getenv("ACCESS_TOKEN")
    app_secret = os.getenv("APP_SECRET")
    version = os.getenv("GRAPH_API_VERSION", "v22.0")
    if token:
        try:
            headers = {"Authorization": f"Bearer {token}"}
            params = {}
            if app_secret:
                params["appsecret_proof"] = hmac.new(
                    app_secret.encode("utf-8"),
                    token.encode("utf-8"),
                    hashlib.sha256,
                ).hexdigest()
            if ig_user_id:
                response = requests.get(
                    f"https://graph.facebook.com/{version}/{ig_user_id}",
                    headers=headers,
                    params={"fields": "id,username", **params},
                    timeout=20,
                )
            else:
                response = requests.get(
                    f"https://graph.facebook.com/{version}/me/accounts",
                    headers=headers,
                    params={
                        "fields": "id,name,instagram_business_account",
                        **params,
                    },
                    timeout=20,
                )
            response.raise_for_status()
            if ig_user_id:
                print("[ok] Instagram account and token are accessible")
            else:
                candidates = [
                    page["instagram_business_account"]["id"]
                    for page in response.json().get("data", [])
                    if page.get("instagram_business_account", {}).get("id")
                ]
                if candidates:
                    print(f"[found] IG_USER_ID candidate(s): {', '.join(candidates)}")
                else:
                    print("[failed] No connected Instagram Business account was found")
                    success = False
        except requests.RequestException as exc:
            response = getattr(exc, "response", None)
            if response is not None:
                try:
                    error = response.json().get("error", {})
                    message = error.get("message", type(exc).__name__)
                    code = error.get("code", "unknown")
                    print(f"[failed] Instagram API check: code={code}: {message}")
                except ValueError:
                    print(f"[failed] Instagram API check: {type(exc).__name__}")
            else:
                print(f"[failed] Instagram API check: {type(exc).__name__}")
            success = False

    return success


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--online",
        action="store_true",
        help="make read-only Gemini, Firebase, and Instagram API checks",
    )
    args = parser.parse_args()

    success = offline_checks()
    if args.online:
        success = online_checks() and success
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
