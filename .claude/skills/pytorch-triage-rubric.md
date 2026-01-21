# PyTorch Triage Rubric (General)

Use this rubric to keep triage decisions consistent, minimal, and easy for domain owners to act on.

## Routing Order (do the first matching thing and STOP)

0. **Already routed** — if issue has ANY `oncall:` label, SKIP entirely (don't touch it)
1. **Transfer** to another repo (vision/text/audio/RL/ExecuTorch/etc.)
2. **Redirect** to a dedicated oncall queue (`oncall: ...`) — add the label and STOP
3. Otherwise: label modules + flag priority + mark triaged

## Oncall Labels — Hands Off

**If an issue already has an `oncall:` label, skip it entirely.** The sub-oncall owns it.

When YOU add an `oncall: ...` label (redirecting), do NOT:
- Add any `module:` labels
- Mark it `triaged`
- Do any further triage

The sub-oncall owns their queue and will do their own labeling.

## High Priority — ALWAYS Flag for Human Review

Never directly apply `high priority` without human confirmation.

If you think an issue is high priority:
1. Set `action: "triage review"`
2. Set `priority: "high"`
3. Add a `note` explaining why

Criteria for high priority:
- Crash / segfault / illegal memory access
- Silent correctness issue
- Regression from a prior version
- Internal assert failure
- Many users affected (reactions, many distinct reporters)
- Core component impact or popular model perf/accuracy regression

## Labels You Must NEVER Add

| Pattern | Reason |
|---------|--------|
| `ciflow/*` | CI triggers for PRs |
| `test-config/*` | Test suite selectors for PRs |
| `release notes: *` | Auto-assigned for release notes |
| `ci-*`, `ci:*` | CI infrastructure |
| Anything with "deprecated" | Obsolete |

Use `labels/triage_labels.json` as the authoritative list of valid triage labels.

## Asking for More Info (common requests)

- Minimal reproducer script
- Full logs (not truncated)
- `collect_env.py` output

If there is not enough information and the reporter goes idle, close with a note to reopen when they can provide the requested info.

## Labeling Principles

- Prefer a few precise `module: ...` labels over many vague ones
- `feature` = new capability that doesn't exist
- `enhancement` = improvement to existing functionality
- `module: flaky-tests` for flaky test failures

## PR Triage Principles

**Query for OSS PRs needing triage:**
```bash
gh pr list --repo pytorch/pytorch \
  --search 'is:open base:main -label:triaged draft:false label:"open source" -review:approved sort:updated-desc' \
  --limit 50 --json number,title,labels,createdAt,author,files
```

**Goal:** Label PRs appropriately and mark triaged. **Do NOT assign reviewers** — that's the author's or maintainer's job.

**What to do:**
1. Check if PR already has appropriate `module:` labels
2. If yes → just add `triaged`
3. If no → add appropriate `module:` label(s), then add `triaged`

**File path → label mapping:**
| Path pattern | Label |
|--------------|-------|
| `aten/src/ATen/native/` | `module: nn` or specific op |
| `torch/_inductor/` | `module: inductor` |
| `torch/_dynamo/` | `module: dynamo` |
| `torch/distributed/` | relevant distributed module |
| `cmake/`, build files | `module: build` |
| `c10/` | `module: internals` |
| `torch/utils/viz/` | `module: docs` or viz-related |

**Skip these PRs:**
- DO NOT MERGE / test PRs
- Spam PRs (close with standard message)
- Duplicate PRs (note and consider closing)
