#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = ["requests"]
# ///

import json
import sys

sys.path.insert(0, "..")
import circleback_api


def main() -> None:
    try:
        params = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError) as exc:
        print(f"Failed to parse input: {exc}", file=sys.stderr)
        sys.exit(1)

    names_str = params.get("names", "").strip()
    if not names_str:
        print("Missing required parameter: names", file=sys.stderr)
        sys.exit(1)

    names_list = [name.strip() for name in names_str.split(",") if name.strip()]
    if not names_list:
        print("names must contain at least one name.", file=sys.stderr)
        sys.exit(1)

    try:
        result = circleback_api.call_tool(
            "FindProfiles",
            {"searchTerms": names_list},
        )
    except RuntimeError as exc:
        print(f"Error calling FindProfiles: {exc}", file=sys.stderr)
        sys.exit(1)

    json.dump({"result": result}, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
