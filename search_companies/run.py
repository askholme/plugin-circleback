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

    terms_str = params.get("terms", "").strip()
    if not terms_str:
        print("Missing required parameter: terms", file=sys.stderr)
        sys.exit(1)

    terms_list = [term.strip() for term in terms_str.split(",") if term.strip()]
    if not terms_list:
        print("terms must contain at least one term.", file=sys.stderr)
        sys.exit(1)

    try:
        result = circleback_api.call_tool(
            "FindDomains",
            {"searchTerms": terms_list},
        )
    except RuntimeError as exc:
        print(f"Error calling FindDomains: {exc}", file=sys.stderr)
        sys.exit(1)

    json.dump({"result": result}, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
