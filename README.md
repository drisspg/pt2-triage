# PT2 Oncall Triage

Tools for triaging PyTorch PT2 GitHub issues with Claude Code.

## Quick Start

```bash
cd /path/to/pt2-triage

# Start Claude Code and begin triage
claude

# Then say:
# "Read the skill files in .claude/skills/ and help me triage PT2 issues"
```

Claude will:
1. Fetch untriaged issues from pytorch/pytorch
2. Analyze each issue and propose labels
3. Record decisions in `issues/triage_decisions.json`
4. Apply labels via `gh issue edit`

## Repository Structure

```
pt2-triage/
├── .claude/
│   ├── settings.local.json     # Pre-approved gh commands
│   └── skills/
│       ├── pt2-triage.md       # Main triage workflow
│       └── pt2-triage-rubric.md # Labeling guidelines
├── issues/
│   ├── triage_decisions.json   # Triage decisions (populated during session)
│   └── apply_triage.py         # Batch label application script
└── README.md
```

## Manual Commands

### Fetch untriaged issues

```bash
gh issue list --repo pytorch/pytorch \
  --search 'is:open is:issue label:"oncall: pt2" -label:triaged -label:"triage review" -label:"oncall: export" -label:"oncall: cpu inductor"' \
  --limit 100 --json number,title,labels,createdAt,author
```

### Save issue details for offline review

```bash
gh issue view <number> --repo pytorch/pytorch --json number,title,body,labels,author,createdAt > issues/<number>.json
```

### Apply labels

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
      "add_labels": ["module: dynamo", "module: dynamic shapes"],
      "remove_labels": [],
      "action": "triaged|needs research|redirect|triage review",
      "note": "Brief explanation"
    }
  }
}
```

## High Priority Criteria

- Crash (segfault, device-side assert)
- Silently wrong results
- Regression
- Flaky test
- Important model/customer

## Common Labels

| Category | Labels |
|----------|--------|
| Core | `module: dynamo`, `module: inductor`, `module: dynamic shapes` |
| Dispatcher | `module: pt2-dispatcher`, `module: aotdispatch`, `module: faketensor` |
| Functorch | `module: functorch`, `dynamo-functorch` |
| UX | `module: compile ux`, `module: compile-time` |
| Redirects | `oncall: cpu inductor`, `oncall: export`, `oncall: distributed` |

## Key Rubric Points

**Don't over-tag:**
- `dynamic=False` fixes it → `module: dynamic shapes` only, not `module: dynamo`
- `pt2-dispatcher` only if bug is IN dispatcher code, not just on call path

**Don't redirect incorrectly:**
- Ask "where would the fix be made?"
- Fix in PT2 code → PT2 owns it
- Fix in MKLDNN → redirect to `oncall: cpu inductor`

See `.claude/skills/pt2-triage-rubric.md` for detailed guidelines.
