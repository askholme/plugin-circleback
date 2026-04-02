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
    start_date = params.get("start_date")
    end_date = params.get("end_date")
    page = params.get("page")

    arguments: dict = {
        "intent": query if query else "Listing recent meetings.",
    }
    if query:
        arguments["searchTerm"] = query
    if start_date:
        arguments["startDate"] = start_date
    if end_date:
        arguments["endDate"] = end_date
    if page is not None:
        arguments["pageIndex"] = page

    try:
        result = circleback_api.call_tool("SearchMeetings", arguments)
    except RuntimeError as exc:
        print(f"Error calling SearchMeetings: {exc}", file=sys.stderr)
        sys.exit(1)

    json.dump({"result": result}, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
