#!/usr/bin/env python3
"""
Apply triage labels from triage_decisions.json

Usage:
  python3 apply_triage.py --dry-run     # Show commands without running
  python3 apply_triage.py --apply       # Actually apply labels
  python3 apply_triage.py --issue 172693  # Apply to single issue
"""

import json
import subprocess
import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

DEFAULT_REPO = "pytorch/pytorch"


@dataclass(frozen=True)
class TriageItem:
    number: str
    kind: str  # issue|pr
    decision: dict


def load_decisions(decisions_path: Path) -> dict:
    return json.loads(decisions_path.read_text())


def iter_items(decisions: dict) -> list[TriageItem]:
    items: list[TriageItem] = []

    for number, decision in decisions.get("issues", {}).items():
        items.append(TriageItem(number=str(number), kind="issue", decision=decision))

    for number, decision in decisions.get("prs", {}).items():
        items.append(TriageItem(number=str(number), kind="pr", decision=decision))

    for number, decision in decisions.get("items", {}).items():
        kind = decision.get("kind", "issue")
        items.append(TriageItem(number=str(number), kind=kind, decision=decision))

    items.sort(key=lambda i: (i.kind, int(i.number) if i.number.isdigit() else i.number))
    return items

def heredoc_command(*, body: str, delimiter_prefix: str = "PT_TRIAGE_EOF") -> tuple[str, str]:
    delimiter = delimiter_prefix
    suffix = 0
    while f"\n{delimiter}\n" in f"\n{body}\n":
        suffix += 1
        delimiter = f"{delimiter_prefix}_{suffix}"

    return delimiter, f"$(cat <<'{delimiter}'\n{body}\n{delimiter}\n)"


def generate_commands(item: TriageItem, decision: dict, repo: str) -> list[str]:
    cmds = []

    if decision.get("add_labels"):
        labels = ",".join(decision["add_labels"])
        match item.kind:
            case "pr":
                cmds.append(f'gh pr edit {item.number} --repo {repo} --add-label "{labels}"')
            case _:
                cmds.append(f'gh issue edit {item.number} --repo {repo} --add-label "{labels}"')

    if decision.get("remove_labels"):
        match item.kind:
            case "pr":
                for label in decision["remove_labels"]:
                    cmds.append(f'gh pr edit {item.number} --repo {repo} --remove-label "{label}"')
            case _:
                for label in decision["remove_labels"]:
                    cmds.append(f'gh issue edit {item.number} --repo {repo} --remove-label "{label}"')

    if decision.get("add_reviewers"):
        for reviewer in decision["add_reviewers"]:
            cmds.append(f'gh pr edit {item.number} --repo {repo} --add-reviewer "{reviewer}"')

    if decision.get("comment"):
        delimiter, body_expr = heredoc_command(body=decision["comment"])
        match item.kind:
            case "pr":
                cmds.append(f"gh pr comment {item.number} --repo {repo} --body {body_expr}")
            case _:
                cmds.append(f"gh issue comment {item.number} --repo {repo} --body {body_expr}")

    action = decision.get("action", "")
    match (item.kind, action):
        case (_, "transfer"):
            destination = decision.get("transfer_to_repo")
            if destination:
                cmds.append(f"gh issue transfer {item.number} {destination} --repo {repo}")
        case (_, "close"):
            match item.kind:
                case "pr":
                    cmds.append(f"gh pr close {item.number} --repo {repo}")
                case _:
                    cmds.append(f"gh issue close {item.number} --repo {repo}")
        case (_, "triaged"):
            match item.kind:
                case "pr":
                    cmds.append(f'gh pr edit {item.number} --repo {repo} --add-label "triaged"')
                case _:
                    cmds.append(f'gh issue edit {item.number} --repo {repo} --add-label "triaged"')
        case (_, "triage review"):
            match item.kind:
                case "pr":
                    cmds.append(f'gh pr edit {item.number} --repo {repo} --add-label "triage review"')
                case _:
                    cmds.append(f'gh issue edit {item.number} --repo {repo} --add-label "triage review"')
        case (_, "needs reproduction"):
            match item.kind:
                case "pr":
                    cmds.append(f'gh pr edit {item.number} --repo {repo} --add-label "needs reproduction"')
                case _:
                    cmds.append(f'gh issue edit {item.number} --repo {repo} --add-label "needs reproduction"')
        case (_, "needs research"):
            match item.kind:
                case "pr":
                    cmds.append(f'gh pr edit {item.number} --repo {repo} --add-label "needs research"')
                case _:
                    cmds.append(f'gh issue edit {item.number} --repo {repo} --add-label "needs research"')
        case _:
            pass

    return cmds

def main():
    parser = argparse.ArgumentParser(description="Apply triage labels")
    parser.add_argument("--dry-run", action="store_true", help="Show commands without running")
    parser.add_argument("--apply", action="store_true", help="Actually apply labels")
    parser.add_argument("--issue", type=str, help="Apply to single issue number")
    parser.add_argument("--category", choices=["high", "redirect", "normal", "all"], default="all",
                        help="Apply to specific category")
    parser.add_argument("--kind", choices=["issue", "pr", "all"], default="all", help="Apply to issues or PRs")
    parser.add_argument("--repo", type=str, default=DEFAULT_REPO, help="Default GitHub repo (owner/name)")
    parser.add_argument(
        "--decisions",
        type=str,
        default="",
        help="Path to triage decisions json (defaults to issues/triage_decisions.json next to this script)",
    )
    args = parser.parse_args()

    if not args.dry_run and not args.apply:
        print("Must specify --dry-run or --apply")
        sys.exit(1)

    decisions_path = (
        Path(args.decisions)
        if args.decisions
        else (Path(__file__).resolve().parent / "triage_decisions.json")
    )
    decisions = load_decisions(decisions_path)

    all_commands = []

    for item in iter_items(decisions):
        if args.kind != "all" and item.kind != args.kind:
            continue

        if args.issue and item.number != args.issue:
            continue

        if args.category != "all":
            priority = item.decision.get("priority", "normal")
            action = item.decision.get("action", "")

            if args.category == "high" and priority != "high":
                continue
            elif args.category == "redirect" and action != "redirect":
                continue
            elif args.category == "normal" and (priority == "high" or action == "redirect"):
                continue

        repo = item.decision.get("repo", args.repo)
        cmds = generate_commands(item, item.decision, repo)

        if cmds:
            title = item.decision.get("title", "")
            note = item.decision.get("note", "")
            print(f"\n# {item.kind} {item.number}: {title}")
            if note:
                print(f"# Note: {note}")
            for cmd in cmds:
                print(cmd)
                all_commands.append(cmd)

    if args.apply and all_commands:
        print(f"\n\n{'='*60}")
        print(f"Applying {len(all_commands)} commands...")
        print(f"{'='*60}\n")

        for cmd in all_commands:
            print(f"Running: {cmd}")
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"  ERROR: {result.stderr}")
            else:
                print(f"  OK")

    if args.dry_run:
        print(f"\n\n# Total: {len(all_commands)} commands (dry run - not applied)")

if __name__ == "__main__":
    main()
