#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = ["requests"]
# ///

import json
import os
import sys
import time
from urllib.parse import parse_qs, urlparse

import requests

BASE_URL = "https://app.circleback.ai"
REDIRECT_URI = "http://127.0.0.1:19876"
CONFIG_PATH = "../config.json"


def load_config() -> dict:
    if not os.path.exists(CONFIG_PATH):
        print("config.json not found. Run circleback_login first.", file=sys.stderr)
        sys.exit(1)
    try:
        with open(CONFIG_PATH) as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        print(f"Failed to read config.json: {exc}", file=sys.stderr)
        sys.exit(1)


def save_config(data: dict) -> None:
    # Load existing config, merge updates, remove temporary keys
    config = {}
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH) as f:
                config = json.load(f)
        except (json.JSONDecodeError, OSError):
            config = {}

    config.update(data)
    # Remove temporary PKCE / state keys now that auth is complete
    config.pop("code_verifier", None)
    config.pop("state", None)

    with open(CONFIG_PATH, "w") as f:
        json.dump(config, f, indent=2)
        f.write("\n")


def exchange_code(client_id: str, code: str, code_verifier: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/oauth/access-token",
        data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI,
            "client_id": client_id,
            "code_verifier": code_verifier,
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def main() -> None:
    try:
        params = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError) as exc:
        print(f"Failed to parse input: {exc}", file=sys.stderr)
        sys.exit(1)

    callback_url = params.get("callback_url", "").strip()
    if not callback_url:
        print("Missing required parameter: callback_url", file=sys.stderr)
        sys.exit(1)

    # Parse the callback URL
    try:
        parsed = urlparse(callback_url)
        qs = parse_qs(parsed.query)
    except Exception as exc:
        print(f"Failed to parse callback_url: {exc}", file=sys.stderr)
        sys.exit(1)

    code_list = qs.get("code")
    state_list = qs.get("state")

    if not code_list:
        print(
            "callback_url does not contain a 'code' query parameter.", file=sys.stderr
        )
        sys.exit(1)
    if not state_list:
        print(
            "callback_url does not contain a 'state' query parameter.", file=sys.stderr
        )
        sys.exit(1)

    code = code_list[0]
    returned_state = state_list[0]

    # Load saved PKCE state from config
    config = load_config()

    client_id = config.get("client_id")
    code_verifier = config.get("code_verifier")
    expected_state = config.get("state")

    if not client_id:
        print(
            "client_id not found in config.json. Run circleback_login first.",
            file=sys.stderr,
        )
        sys.exit(1)
    if not code_verifier:
        print(
            "code_verifier not found in config.json. Run circleback_login first.",
            file=sys.stderr,
        )
        sys.exit(1)
    if not expected_state:
        print(
            "state not found in config.json. Run circleback_login first.",
            file=sys.stderr,
        )
        sys.exit(1)

    # Validate callback URL target matches expected redirect URI
    callback_origin = f"{parsed.scheme}://{parsed.netloc}"
    expected_origin = "http://127.0.0.1:19876"
    if callback_origin != expected_origin:
        print(
            f"Unexpected callback URL origin. Expected {expected_origin}, got {callback_origin}.",
            file=sys.stderr,
        )
        sys.exit(1)

    # Validate state to prevent CSRF
    if returned_state != expected_state:
        print(
            "State mismatch. Possible CSRF attack or stale login session.",
            file=sys.stderr,
        )
        sys.exit(1)

    # Exchange code for tokens
    try:
        token_data = exchange_code(client_id, code, code_verifier)
    except requests.RequestException as exc:
        print(f"Token exchange failed: {exc}", file=sys.stderr)
        sys.exit(1)

    access_token = token_data.get("access_token")
    refresh_token = token_data.get("refresh_token")
    expires_in = token_data.get("expires_in", 0)

    if not access_token:
        print("Token response did not include access_token.", file=sys.stderr)
        sys.exit(1)

    expires_at = int(time.time()) + int(expires_in)

    save_config(
        {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "expires_at": expires_at,
            "client_id": client_id,
        }
    )

    json.dump({"result": "Authentication successful."}, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
