# PyTorch Triage (Oncall)

Tools for triaging PyTorch GitHub issues/PRs with Claude Code.

## Two Parallel Flows

| Flow | Skill File | Use When |
|------|------------|----------|
| **General Triage** | `pytorch-triage.md` | You are triaging the main PyTorch queue (routes to oncalls) |
| **PT2 Triage** | `pt2-triage.md` | You are the PT2 oncall triaging `oncall: pt2` issues |

## Quick Start

```bash
cd /path/to/pt2-triage

# Start Claude Code
claude

# For general triage:
# "Read pytorch-triage.md and help me triage PyTorch issues"

# For PT2-specific triage:
# "Read pt2-triage.md and help me triage PT2 issues"
```

Claude will:
1. Fetch untriaged issues/PRs from pytorch/pytorch
2. Analyze each item and propose labels / routing actions
3. Record decisions in `issues/triage_decisions.json`
4. Apply actions via `gh` (`issue edit`, `pr edit`, transfer, close, comment)

## Repository Structure

```
pt2-triage/
├── .claude/
│   └── skills/
│       ├── pytorch-triage.md        # General triage workflow (routes to oncalls)
│       ├── pytorch-triage-rubric.md # General triage rubric
│       ├── pt2-triage.md            # PT2-specific deep-triage workflow
│       └── pt2-triage-rubric.md     # PT2-specific labeling guidelines
├── issues/
│   ├── triage_decisions.json        # Triage decisions (populated during session)
│   └── apply_triage.py              # Batch action application script
├── labels/
│   ├── pytorch_pytorch_labels.json  # All 621 labels from pytorch/pytorch
│   ├── triage_labels.json           # 313 labels curated for triage
│   └── TRIAGE_LABELS.md             # Human-readable label reference
└── README.md
```

## Manual Commands

### Fetch untriaged issues (general queue)

```bash
gh issue list --repo pytorch/pytorch \
  --search 'is:open is:issue -label:triaged -label:"triage review"' \
  --limit 100 --json number,title,labels,createdAt,author
```

### Fetch PT2 queue

```bash
gh issue list --repo pytorch/pytorch \
  --search 'is:open is:issue label:"oncall: pt2" -label:triaged -label:"triage review" -label:"oncall: export" -label:"oncall: cpu inductor"' \
  --limit 100 --json number,title,labels,createdAt,author
```

### Save issue details for offline review

```bash
gh issue view <number> --repo pytorch/pytorch --json number,title,body,labels,author,createdAt > issues/<number>.json
```

### Apply triage actions

```bash
# Preview changes
python3 issues/apply_triage.py --dry-run

# Apply to single issue
python3 issues/apply_triage.py --apply --issue 12345

# Apply all
python3 issues/apply_triage.py --apply

# Filter by category
python3 issues/apply_triage.py --apply --category high
python3 issues/apply_triage.py --apply --category redirect

# Apply only PR decisions
python3 issues/apply_triage.py --apply --kind pr
```

## Triage Decision Format

The `issues/triage_decisions.json` file tracks decisions:

```json
{
  "generated": "2026-01-20",
  "issues": {
    "12345": {
      "title": "Issue title",
      "priority": "high|normal",
      "repo": "pytorch/pytorch",
      "add_labels": ["module: dynamo", "module: dynamic shapes"],
      "remove_labels": [],
      "action": "triaged|needs research|redirect|triage review",
      "note": "Brief explanation"
    }
  },
  "prs": {
    "54321": {
      "title": "PR title",
      "add_reviewers": ["some-reviewer"],
      "add_labels": ["triaged"],
      "remove_labels": [],
      "action": "triaged",
      "note": "Brief explanation"
    }
  }
}
```

## Key Differences Between Flows

### General Triage
- Routes issues TO oncall queues (pt2, distributed, export, etc.)
- When adding `oncall: X` label → **STOP**, do not add module labels
- High priority proposals → always flag for human review

### PT2 Triage
- Deep-triages issues already in `oncall: pt2` queue
- Adds specific `module:` labels (dynamo, inductor, dynamic shapes, etc.)
- May redirect to sub-oncalls (cpu inductor, export)

## Labels Reference

See `labels/TRIAGE_LABELS.md` for categorized label tables, or `labels/triage_labels.json` for the machine-readable list.

313 labels are curated for triage (excludes CI triggers, test configs, release notes, deprecated).
