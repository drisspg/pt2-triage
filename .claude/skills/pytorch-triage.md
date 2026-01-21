# PyTorch Triage Oncall Skill

This skill helps the PyTorch triage oncall clear the triage queues for `pytorch/pytorch` by routing issues/PRs, applying labels, and leaving a first-line response.

**Labels reference:** See `labels/triage_labels.json` for the full catalog of labels suitable for triage. This file excludes CI triggers, test configs, release notes, and deprecated labels.

## Canonical Queues (internal shortcuts)

- Issues to triage: `https://fburl.com/pytorch-needs-triage`
- PRs to triage: `https://fburl.com/pytorch-pulls-need-triage`
- Triage review meeting queue: `https://fburl.com/pytorch-needs-discussion`

## CLI Queries (fallback when needed)

### Issues (excluding already-routed)

GitHub doesn't support wildcard label exclusion, so we explicitly exclude all oncall labels:

```bash
gh issue list --repo pytorch/pytorch \
  --search 'is:open is:issue -label:triaged -label:"triage review" -label:"oncall: cpu inductor" -label:"oncall: distributed" -label:"oncall: distributed checkpointing" -label:"oncall: export" -label:"oncall: fx" -label:"oncall: java" -label:"oncall: jit" -label:"oncall: mobile" -label:"oncall: package/deploy" -label:"oncall: profiler" -label:"oncall: pt2" -label:"oncall: quantization" -label:"oncall: r2p" -label:"oncall: releng" -label:"oncall: speech_infra" -label:"oncall: visualization"' \
  --limit 100 --json number,title,labels,createdAt,author
```

### PRs (OSS contributions needing review)

The canonical PR triage query filters for open source contributions that need reviewer assignment:

```bash
gh pr list --repo pytorch/pytorch \
  --search 'is:open base:main -label:triaged draft:false label:"open source" -review:approved' \
  --limit 50 --json number,title,labels,createdAt,author,files
```

This excludes:
- Draft PRs
- PRs already approved
- Internal (non-OSS) PRs

**Note:** Skip PRs with "WIP" or "DO NOT MERGE" in the title manually.

## Goals

- End of rotation: triage queues empty (or everything in `triage review` / redirected / transferred).
- Every OSS PR has a reviewer (or is explicitly exempt, e.g. Caffe2-only with no clear reviewer).
- Every issue gets an appropriate first response (request info, redirect, or acknowledgment).

---

## Labels You Must NEVER Add

The bot must never add these labels during issue triage:

| Prefix/Category | Reason |
|-----------------|--------|
| `ciflow/*` | CI job triggers for PRs only |
| `test-config/*` | Test suite selectors for PRs only |
| `release notes: *` | Auto-assigned for release notes |
| `ci-*`, `ci:*` | CI infrastructure controls |
| Any label containing "deprecated" | Obsolete |

These are already excluded from `labels/triage_labels.json`.

---

## Issue Triage (for each issue)

### 0) Already Routed — SKIP

**If an issue already has ANY `oncall:` label, SKIP IT entirely.** Do not:
- Add any labels
- Add `triaged`
- Leave comments
- Do any triage work

That issue belongs to the sub-oncall team. They own their queue.

### 1) Question vs Bug/Feature

- If it is a question (not a bug report or feature request): close and point to `https://discuss.pytorch.org/`.
- If unclear: request additional information (minimal repro, full logs, `collect_env.py` output).

### 2) Transfer (domain library or ExecuTorch)

If the issue belongs in another repo (vision/text/audio/RL/ExecuTorch/etc.), transfer the issue and **STOP**.

Decision field:
- `action`: `transfer`
- `transfer_to_repo`: `pytorch/vision` (example)

### 3) Redirect to Secondary Oncall

**CRITICAL:** When redirecting to an oncall queue, apply exactly one `oncall: ...` label and **STOP**. Do NOT:
- Add any `module:` labels
- Mark it `triaged`
- Do any further triage work

The sub-oncall team will handle their own triage. Your job is only to route it to them.

#### Oncall Redirect Labels

| Label | When to use |
|-------|-------------|
| `oncall: pt2` | torch.compile, dynamo, inductor, aotdispatch, dynamic shapes |
| `oncall: jit` | TorchScript issues |
| `oncall: distributed` | Distributed training (DDP, FSDP, RPC, c10d) |
| `oncall: export` | torch.export issues |
| `oncall: quantization` | Quantization issues |
| `oncall: mobile` | Mobile (iOS/Android), excludes ExecuTorch |
| `oncall: profiler` | Profiler issues (CPU, GPU, Kineto) |
| `oncall: releng` | Release engineering, CI infrastructure |
| `oncall: package/deploy` | torch.package, torch.deploy |
| `oncall: java` | Java bindings |
| `oncall: visualization` | TensorBoard integration |

**Note:** `oncall: cpu inductor` is a sub-queue of PT2. For general triage, just use `oncall: pt2`.

### 4) Label the issue (if NOT transferred/redirected)

Only if the issue stays in the general queue:
- Add 1+ `module: ...` labels based on the affected area
- If flaky test: add `module: flaky-tests`
- If feature request: add `feature`
- If small improvement: add `enhancement`

### 5) High Priority — REQUIRES HUMAN REVIEW

**CRITICAL:** If you believe an issue is high priority, you MUST:
1. Set `action` to `triage review` (not `triaged`)
2. Set `priority` to `high`
3. Add a note explaining why you think it's high priority

The human will review and decide whether to add the `high priority` label. Do NOT directly add `high priority` without human confirmation.

High priority criteria:
- Crash / segfault / illegal memory access
- Silent correctness issue (wrong results without error)
- Regression from a prior version
- Internal assert failure
- Many users affected
- Core component or popular model impact

### 6) Mark triaged

If not transferred/redirected and not flagged for review, add `triaged`.

---

## PR Triage (for each PR)

### Goal
Label OSS PRs appropriately and mark them triaged. **Do NOT assign reviewers** — that's the author's or maintainer's responsibility.

### 1) Skip already-triaged PRs

If PR already has `triaged` label, skip it.

### 2) Add appropriate labels

Based on the files changed and PR content, add relevant `module:` labels:
- Check the files changed to determine affected areas
- Add 1-2 `module:` labels that match the code being modified
- Common patterns:
  - `aten/src/ATen/native/` → `module: nn` or specific op module
  - `torch/_inductor/` → `module: inductor`
  - `torch/_dynamo/` → `module: dynamo`
  - `torch/distributed/` → relevant distributed module
  - `cmake/` or build files → `module: build`
  - `c10/` → `module: internals`

### 3) Skip or flag problematic PRs

- **Spam PRs** (trivial cosmetic edits with no value): Close with standard message
- **DO NOT MERGE / test PRs**: Skip these entirely
- **Duplicate PRs**: Note in decision and consider closing

### 4) Record decision

Add to `prs` map in `issues/triage_decisions.json`:
```json
"172953": {
  "title": "fix: d3 cdn unreachable",
  "add_labels": ["module: docs"],
  "action": "triaged"
}
```

**Note:** Only assign reviewers (`add_reviewers`) if you're absolutely certain who should review. In most cases, just label and mark triaged.

---

## Decisions File + Applying

Decisions live in `issues/triage_decisions.json` and can include both issues and PRs:

- Issues: `issues` map
- PRs: `prs` map

Then apply:
```bash
python3 issues/apply_triage.py --dry-run
python3 issues/apply_triage.py --apply
python3 issues/apply_triage.py --apply --kind pr
python3 issues/apply_triage.py --apply --issue 12345
```

### Supported decision fields

- `repo`: optional, defaults to `pytorch/pytorch`
- `title`: display only
- `priority`: `high|normal|low` (used for filtering and human review flagging)
- `add_labels`: list of labels to add
- `remove_labels`: list of labels to remove
- `action`: `triaged|triage review|needs reproduction|needs research|redirect|transfer|close`
- `comment`: optional comment body (supports multi-line)
- `transfer_to_repo`: required when `action` is `transfer`
- `add_reviewers`: PR-only, list of GitHub usernames
- `note`: explanation for human review (especially for high priority proposals)
