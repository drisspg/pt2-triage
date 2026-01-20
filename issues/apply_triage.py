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

def load_decisions():
    with open("triage_decisions.json", "r") as f:
        return json.load(f)

def generate_command(issue_num, decision):
    """Generate gh issue edit command for an issue."""
    cmds = []

    # Add labels
    if decision.get("add_labels"):
        labels = ",".join(decision["add_labels"])
        cmds.append(f'gh issue edit {issue_num} --repo pytorch/pytorch --add-label "{labels}"')

    # Remove labels
    if decision.get("remove_labels"):
        for label in decision["remove_labels"]:
            cmds.append(f'gh issue edit {issue_num} --repo pytorch/pytorch --remove-label "{label}"')

    # Mark as triaged (unless it's a redirect or needs triage review)
    action = decision.get("action", "")
    if action == "triaged":
        cmds.append(f'gh issue edit {issue_num} --repo pytorch/pytorch --add-label "triaged"')
    elif action == "needs reproduction":
        cmds.append(f'gh issue edit {issue_num} --repo pytorch/pytorch --add-label "needs reproduction"')
    elif action == "needs research":
        cmds.append(f'gh issue edit {issue_num} --repo pytorch/pytorch --add-label "needs research"')
    # Note: "triage review" is auto-added when "high priority" is added
    # Note: "redirect" issues just get the oncall label, no "triaged" label

    return cmds

def main():
    parser = argparse.ArgumentParser(description="Apply triage labels")
    parser.add_argument("--dry-run", action="store_true", help="Show commands without running")
    parser.add_argument("--apply", action="store_true", help="Actually apply labels")
    parser.add_argument("--issue", type=str, help="Apply to single issue number")
    parser.add_argument("--category", choices=["high", "redirect", "normal", "all"], default="all",
                        help="Apply to specific category")
    args = parser.parse_args()

    if not args.dry_run and not args.apply:
        print("Must specify --dry-run or --apply")
        sys.exit(1)

    decisions = load_decisions()

    all_commands = []

    for issue_num, decision in decisions["issues"].items():
        # Filter by issue number if specified
        if args.issue and issue_num != args.issue:
            continue

        # Filter by category if specified
        if args.category != "all":
            priority = decision.get("priority", "normal")
            action = decision.get("action", "")

            if args.category == "high" and priority != "high":
                continue
            elif args.category == "redirect" and action != "redirect":
                continue
            elif args.category == "normal" and (priority == "high" or action == "redirect"):
                continue

        cmds = generate_command(issue_num, decision)

        if cmds:
            print(f"\n# {issue_num}: {decision['title']}")
            print(f"# Note: {decision.get('note', '')}")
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
