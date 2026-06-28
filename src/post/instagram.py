import hashlib
import hmac
import os

import requests
from dotenv import load_dotenv

load_dotenv()

GRAPH_API_VERSION = os.getenv("GRAPH_API_VERSION", "v22.0")


def _raise_for_graph_error(response: requests.Response, action: str) -> None:
    try:
        response.raise_for_status()
        return
    except requests.HTTPError as exc:
        try:
            payload = response.json()
        except ValueError:
            payload = {"error": {"message": response.text[:500]}}
        error = payload.get("error", payload)
        message = error.get("message", "Unknown Graph API error")
        code = error.get("code")
        subcode = error.get("error_subcode")
        details = f"code={code}" if code is not None else "code=unknown"
        if subcode is not None:
            details = f"{details}, subcode={subcode}"
        raise RuntimeError(f"Instagram {action} failed ({details}): {message}") from exc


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
        _raise_for_graph_error(container_response, "container creation")
        creation_id = container_response.json()["id"]

        publish_response = session.post(
            f"https://graph.facebook.com/{GRAPH_API_VERSION}/{ig_user_id}/media_publish",
            data={**common, "creation_id": creation_id},
            timeout=30,
        )
        _raise_for_graph_error(publish_response, "publish")
        return publish_response.json()
