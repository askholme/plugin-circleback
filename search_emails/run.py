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

    query = params.get("query")
    page = params.get("page")

    arguments: dict = {
        "intent": query if query else "Listing recent emails.",
        "searchTerm": query if query else "",
    }
    if page is not None:
        arguments["pageIndex"] = page

    try:
        result = circleback_api.call_tool("SearchEmails", arguments)
    except RuntimeError as exc:
        print(f"Error calling SearchEmails: {exc}", file=sys.stderr)
        sys.exit(1)

    json.dump({"result": result}, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
