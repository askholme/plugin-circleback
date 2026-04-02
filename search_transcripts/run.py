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

    query = (params.get("query") or "").strip()
    if not query:
        print("Missing required parameter: query", file=sys.stderr)
        sys.exit(1)

    try:
        result = circleback_api.call_tool(
            "SearchTranscripts",
            {"intent": query, "searchTerm": query},
        )
    except RuntimeError as exc:
        print(f"Error calling SearchTranscripts: {exc}", file=sys.stderr)
        sys.exit(1)

    json.dump({"result": result}, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
