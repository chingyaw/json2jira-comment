from __future__ import annotations
import argparse
import json
import sys
from typing import Any
from .generators import to_jira_details_html

def _load_json_from_args(args: argparse.Namespace) -> Any:
    if args.string is not None:
        return json.loads(args.string)
    if args.file is not None:
        with open(args.file, "r", encoding="utf-8") as f:
            return json.load(f)
    data = sys.stdin.read()
    if not data.strip():
        raise SystemExit("No input provided. Use --string, --file, or pipe JSON via stdin.")
    return json.loads(data)

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="json2jcm",
        description="Convert JSON into Jira-safe expandable HTML snippet (details/summary) using fullwidth indentation and box-drawing lines."
    )
    parser.add_argument("--format", choices=["jira-details"], default="jira-details",
                        help="Output format. 'jira-details' prints an HTML snippet safe for Jira comments.")
    parser.add_argument("--string", help="Input JSON as a string.")
    parser.add_argument("--file", help="Path to input JSON file.")
    parser.add_argument("--sort-keys", action="store_true", help="Sort object keys for stable output.")
    args = parser.parse_args()

    try:
        obj = _load_json_from_args(args)
    except json.JSONDecodeError as e:
        raise SystemExit(f"Invalid JSON input: {e}")

    if args.format == "jira-details":
        out = to_jira_details_html(obj, sort_keys=args.sort_keys)
        # Always end with a newline for CLI ergonomics
        if not out.endswith("\n"):
            out += "\n"
        sys.stdout.write(out)
    else:
        raise SystemExit("Unsupported format.")

if __name__ == "__main__":
    # When invoked as: python -m json2jcm.cli
    main()
