#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = ["requests"]
# ///

import base64
import hashlib
import json
import os
import secrets
import sys

import requests

BASE_URL = "https://app.circleback.ai"
REDIRECT_URI = "http://127.0.0.1:19876"
CONFIG_PATH = "../config.json"


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def generate_pkce() -> tuple[str, str]:
    verifier = b64url(secrets.token_bytes(32))
    challenge = b64url(hashlib.sha256(verifier.encode()).digest())
    return verifier, challenge


def load_config() -> dict:
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH) as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def save_config(data: dict) -> None:
    config = load_config()
    config.update(data)
    with open(CONFIG_PATH, "w") as f:
        json.dump(config, f, indent=2)
        f.write("\n")


def register_client() -> str:
    resp = requests.post(
        f"{BASE_URL}/api/oauth/register",
        json={
            "client_name": "Stavrobot Circleback Plugin",
            "client_type": "CLI",
            "redirect_uris": [REDIRECT_URI],
            "token_endpoint_auth_method": "none",
            "grant_types": ["authorization_code", "refresh_token"],
            "response_types": ["code"],
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["client_id"]


def build_authorize_url(client_id: str, state: str, code_challenge: str) -> str:
    from urllib.parse import urlencode

    params = {
        "client_id": client_id,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": "user",
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
    }
    return f"{BASE_URL}/api/oauth/authorize?{urlencode(params)}"


def main() -> None:
    # Consume stdin (no parameters expected, but convention requires reading it)
    try:
        json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        pass

    try:
        client_id = register_client()
    except requests.RequestException as exc:
        print(f"Error registering OAuth client: {exc}", file=sys.stderr)
        sys.exit(1)

    code_verifier, code_challenge = generate_pkce()
    state = secrets.token_urlsafe(16)

    save_config(
        {
            "client_id": client_id,
            "code_verifier": code_verifier,
            "state": state,
        }
    )

    authorize_url = build_authorize_url(client_id, state, code_challenge)

    json.dump(
        {
            "authorize_url": authorize_url,
            "instructions": (
                "Visit this URL in your browser, authenticate, then paste the full "
                "callback URL (from your browser's address bar) back here."
            ),
        },
        sys.stdout,
        indent=2,
    )
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
