import hashlib
import hmac
import os

import requests
from dotenv import load_dotenv

load_dotenv()

GRAPH_API_VERSION = os.getenv("GRAPH_API_VERSION", "v22.0")


def _credentials() -> tuple[str, str, str | None]:
    ig_user_id = os.getenv("IG_USER_ID")
    token = os.getenv("ACCESS_TOKEN")
    if not ig_user_id or not token:
        raise RuntimeError("IG_USER_ID and ACCESS_TOKEN are required")

    app_secret = os.getenv("APP_SECRET")
    proof = None
    if app_secret:
        proof = hmac.new(
            app_secret.encode("utf-8"),
            token.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
    return ig_user_id, token, proof


def post_story(image_url: str) -> dict:
    ig_user_id, token, proof = _credentials()
    common = {"access_token": token}
    if proof:
        common["appsecret_proof"] = proof

    with requests.Session() as session:
        container_response = session.post(
            f"https://graph.facebook.com/{GRAPH_API_VERSION}/{ig_user_id}/media",
            data={
                **common,
                "image_url": image_url,
                "media_type": "STORIES",
            },
            timeout=30,
        )
        container_response.raise_for_status()
        creation_id = container_response.json()["id"]

        publish_response = session.post(
            f"https://graph.facebook.com/{GRAPH_API_VERSION}/{ig_user_id}/media_publish",
            data={**common, "creation_id": creation_id},
            timeout=30,
        )
        publish_response.raise_for_status()
        return publish_response.json()
