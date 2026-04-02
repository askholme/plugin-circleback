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

    meeting_ids_str = params.get("meeting_ids", "").strip()
    if not meeting_ids_str:
        print("Missing required parameter: meeting_ids", file=sys.stderr)
        sys.exit(1)

    try:
        ids_list = [
            int(id_.strip()) for id_ in meeting_ids_str.split(",") if id_.strip()
        ]
    except ValueError as exc:
        print(
            f"Invalid meeting_ids (must be comma-separated integers): {exc}",
            file=sys.stderr,
        )
        sys.exit(1)

    if not ids_list:
        print("meeting_ids must contain at least one ID.", file=sys.stderr)
        sys.exit(1)

    try:
        result = circleback_api.call_tool(
            "GetTranscriptsForMeetings",
            {
                "intent": f"Getting transcripts for meetings {ids_list}",
                "meetingIds": ids_list,
            },
        )
    except RuntimeError as exc:
        print(f"Error calling GetTranscriptsForMeetings: {exc}", file=sys.stderr)
        sys.exit(1)

    json.dump({"result": result}, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
