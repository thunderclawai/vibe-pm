#!/usr/bin/env python3
"""Format a factory-ready GitHub Issue from structured input.

Usage:
    echo '{"title":"…","problem":"…","solution":"…","criteria":["…"],"out_of_scope":["…"],"notes":"…","labels":["enhancement"]}' | python3 write_issue.py [--repo owner/repo] [--dry-run]

Outputs the formatted markdown body to stdout.
With --repo, also creates the issue via gh CLI (unless --dry-run).
"""

import argparse
import json
import subprocess
import sys


def format_body(data: dict) -> str:
    """Build the issue markdown body from structured data."""
    sections = []

    if data.get("problem"):
        sections.append(f"## Problem\n\n{data['problem']}")

    if data.get("solution"):
        sections.append(f"## Proposed Solution\n\n{data['solution']}")

    if data.get("criteria"):
        items = "\n".join(f"- [ ] {c}" for c in data["criteria"])
        sections.append(f"## Acceptance Criteria\n\n{items}")

    if data.get("out_of_scope"):
        items = "\n".join(f"- {s}" for s in data["out_of_scope"])
        sections.append(f"## Out of Scope\n\n{items}")

    if data.get("notes"):
        sections.append(f"## Notes\n\n{data['notes']}")

    return "\n\n".join(sections)


def create_issue(repo: str, title: str, body: str, labels: list[str]) -> str:
    """Create a GitHub issue via gh CLI. Returns the issue URL."""
    cmd = ["gh", "issue", "create", "--repo", repo, "--title", title, "--body", body]
    for label in labels:
        cmd.extend(["--label", label])

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error creating issue: {result.stderr.strip()}", file=sys.stderr)
        sys.exit(1)
    return result.stdout.strip()


def main():
    parser = argparse.ArgumentParser(description="Format and create GitHub Issues")
    parser.add_argument("--repo", help="Target repo (owner/repo). If set, creates the issue.")
    parser.add_argument("--dry-run", action="store_true", help="Format only, don't create.")
    args = parser.parse_args()

    raw = sys.stdin.read().strip()
    if not raw:
        print("Error: no input on stdin", file=sys.stderr)
        sys.exit(1)

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"Error: invalid JSON: {e}", file=sys.stderr)
        sys.exit(1)

    title = data.get("title", "").strip()
    if not title:
        print("Error: 'title' is required and must be non-empty", file=sys.stderr)
        sys.exit(1)

    if not data.get("problem") and not data.get("criteria"):
        print("Error: issue needs at least 'problem' or 'criteria'", file=sys.stderr)
        sys.exit(1)

    labels = data.get("labels", [])
    body = format_body(data)

    print(body)

    if args.repo and not args.dry_run:
        url = create_issue(args.repo, title, body, labels)
        print(f"\nCreated: {url}", file=sys.stderr)


if __name__ == "__main__":
    main()
