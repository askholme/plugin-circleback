import json
import os
import time

import requests

BASE_URL = "https://app.circleback.ai"
CONFIG_PATH = "../config.json"
MCP_ENDPOINT = f"{BASE_URL}/api/mcp"
TOKEN_ENDPOINT = f"{BASE_URL}/api/oauth/access-token"
_request_id = 0


def load_config() -> dict:
    """Load config.json from the plugin root (../config.json relative to cwd)."""
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH) as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def save_config(config: dict) -> None:
    """Save config.json to the plugin root (merges into existing config)."""
    existing = load_config()
    existing.update(config)
    with open(CONFIG_PATH, "w") as f:
        json.dump(existing, f, indent=2)
        f.write("\n")


def _refresh(config: dict) -> dict:
    """Refresh the access token, persist it, and return the updated config."""
    if not config.get("refresh_token") or not config.get("client_id"):
        raise RuntimeError(
            "Not authenticated. Ask the user to run circleback_login first."
        )
    try:
        resp = requests.post(
            TOKEN_ENDPOINT,
            data={
                "grant_type": "refresh_token",
                "refresh_token": config["refresh_token"],
                "client_id": config["client_id"],
            },
            timeout=30,
        )
        resp.raise_for_status()
        td = resp.json()
    except requests.RequestException as exc:
        raise RuntimeError(f"Token refresh failed: {exc}") from exc
    except (ValueError, KeyError) as exc:
        raise RuntimeError(f"Token refresh returned invalid response: {exc}") from exc
    if "access_token" not in td:
        raise RuntimeError("Token refresh response missing access_token.")
    updates = {
        "access_token": td["access_token"],
        "refresh_token": td.get("refresh_token", config["refresh_token"]),
        "expires_at": int(time.time()) + int(td.get("expires_in", 0)),
    }
    save_config(updates)
    config.update(updates)
    return config


def _post(tool_name: str, arguments: dict, access_token: str) -> requests.Response:
    global _request_id
    _request_id += 1
    return requests.post(
        MCP_ENDPOINT,
        json={
            "jsonrpc": "2.0",
            "id": _request_id,
            "method": "tools/call",
            "params": {"name": tool_name, "arguments": arguments},
        },
        headers={
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/json",
        },
        timeout=30,
    )


def call_tool(tool_name: str, arguments: dict) -> str:
    """
    Call a Circleback MCP tool. Returns the text content from the response.
    Handles token refresh on 401 automatically.
    Raises RuntimeError on failure.
    """
    config = load_config()
    if not config.get("access_token"):
        raise RuntimeError(
            "Not authenticated. Ask the user to run circleback_login first."
        )
    # Proactively refresh if token expires within 60 seconds
    if int(time.time()) >= config.get("expires_at", 0) - 60:
        config = _refresh(config)
    try:
        resp = _post(tool_name, arguments, config["access_token"])
    except requests.RequestException as exc:
        raise RuntimeError(f"API request failed: {exc}") from exc
    if resp.status_code == 401:
        config = _refresh(config)
        try:
            resp = _post(tool_name, arguments, config["access_token"])
        except requests.RequestException as exc:
            raise RuntimeError(f"API request failed: {exc}") from exc
    if not resp.ok:
        raise RuntimeError(f"API request failed: {resp.status_code} {resp.text}")
    try:
        data = resp.json()
    except ValueError as exc:
        raise RuntimeError(f"Invalid JSON response: {resp.text[:200]}") from exc
    if "error" in data:
        raise RuntimeError(f"API error: {data['error']}")
    try:
        for item in data["result"]["content"]:
            if item.get("type") == "text":
                return item["text"]
    except (KeyError, TypeError) as exc:
        raise RuntimeError(f"Unexpected response shape: {data}") from exc
    raise RuntimeError(f"No text content in response: {data}")
