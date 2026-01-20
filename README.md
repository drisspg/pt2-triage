# PT2 Oncall Triage

This directory contains tools and documentation for PT2 oncall issue triage.

## Quick Start

1. **Fetch issues to triage:**
   ```bash
   gh issue list --repo pytorch/pytorch \
     --search 'is:open is:issue label:"oncall: pt2" -label:triaged -label:"triage review" -label:"oncall: export" -label:"oncall: cpu inductor"' \
     --limit 100 --json number,title,labels,createdAt,author
   ```

2. **Save issue details for review:**
   ```bash
   for issue in <issue_numbers>; do
     gh issue view $issue --repo pytorch/pytorch --json number,title,body,labels,author,createdAt > issues/$issue.json
   done
   ```

3. **Review with Claude Code:**
   ```
   Read the skill files in .claude/skills/ and help me triage these issues
   ```

4. **Apply labels:**
   ```bash
   python3 issues/apply_triage.py --dry-run  # Preview
   python3 issues/apply_triage.py --apply    # Apply
   ```

## Files

```
pt2-triage/
├── .claude/skills/
│   ├── pt2-triage.md        # Main triage instructions
│   └── pt2-triage-rubric.md # Labeling decision guidelines
├── issues/
│   ├── *.json               # Individual issue data
│   ├── triage_decisions.json # Triage decisions (source of truth)
│   └── apply_triage.py      # Script to apply labels
└── README.md
```

## Workflow

### 1. Fetch and Review Issues

Pull the current triage queue and save each issue to a JSON file for review.

### 2. Analyze Each Issue

For each issue, determine:
- **Component labels** (dynamo, inductor, dynamic shapes, etc.)
- **Priority** (high if: crash, silent wrong results, regression)
- **Action** (triaged, needs research, redirect)

See `.claude/skills/pt2-triage-rubric.md` for detailed guidance.

### 3. Record Decisions

Edit `issues/triage_decisions.json` with your decisions:

```json
{
  "ISSUE_NUMBER": {
    "title": "Issue title",
    "priority": "high|normal",
    "add_labels": ["label1", "label2"],
    "remove_labels": [],
    "action": "triaged|needs research|redirect",
    "note": "Brief explanation"
  }
}
```

### 4. Apply Labels

```bash
# Preview all changes
python3 issues/apply_triage.py --dry-run

# Apply to specific category
python3 issues/apply_triage.py --dry-run --category high

# Apply to single issue
python3 issues/apply_triage.py --apply --issue 172693

# Apply all
python3 issues/apply_triage.py --apply
```

## Key Rubric Points

### Don't Over-Tag

- **dynamo vs dynamic shapes:** If `dynamic=False` fixes it → `module: dynamic shapes` only
- **pt2-dispatcher:** Only if the bug is IN dispatcher code, not just on the call path
- **When unsure:** Better to under-tag than over-tag

### Don't Redirect Incorrectly

Ask: "Where would the fix be made?"
- Fix in PT2 code → PT2 owns it, don't redirect
- Fix in MKLDNN code → redirect to `oncall: cpu inductor`
- Fix in export-specific code → redirect to `oncall: export`

### High Priority Criteria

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
| Areas | `module: compile ux`, `module: compile-time`, `compile-cache` |
| Status | `triaged`, `needs research`, `needs reproduction`, `actionable` |
| Redirects | `oncall: cpu inductor`, `oncall: export`, `oncall: distributed` |

## Tips

- Check issue comments for debugging info before deciding on component labels
- For correctness issues without clear signals, run repro with different backends:
  - `backend="aot_eager"` passes but `backend="inductor"` fails → inductor bug
  - `backend="aot_eager"` fails → pt2-dispatcher bug
- Add domain labels (e.g., `module: dtensor`) for visibility even when not redirecting
