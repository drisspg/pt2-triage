# PT2 Oncall Triage Skill

This skill helps the PT2 oncall deep-triage issues already labeled `oncall: pt2` in pytorch/pytorch.

**Use this when:** You are the PT2 oncall and need to triage the PT2 queue specifically.

**Labels reference:** See `labels/triage_labels.json` for valid labels. See also `pt2-triage-rubric.md` for labeling decision guidelines.

## Query URL

Issues to triage: https://github.com/pytorch/pytorch/issues?q=is%3Aopen+is%3Aissue+label%3A%22oncall%3A+pt2%22+-label%3Atriaged+-label%3A%22triage+review%22+-label%3A%22oncall%3A+export%22+-label%3A%22oncall%3A+cpu+inductor%22

## Goal

Your job is to ensure the triage list is EMPTY by marking all issues as triaged.

## Triage Steps (For Each Issue)

### 1. Fetch Issues
```bash
gh issue list --repo pytorch/pytorch --search 'is:open is:issue label:"oncall: pt2" -label:triaged -label:"triage review" -label:"oncall: export" -label:"oncall: cpu inductor"' --limit 100 --json number,title,labels,createdAt,author
```

### 2. For Each Issue, Analyze and Determine:

#### A. Should it belong to another oncall?
Apply ONE of these labels and do nothing else:
- `oncall: export` - for export-related issues
- `oncall: distributed` - for distributed training issues
- `oncall: cpu inductor` - for CPU Inductor issues
- For eager issues, REMOVE the `oncall: pt2` label

#### B. Is it in the wrong category?
- For general questions, close and redirect to https://discuss.pytorch.org/

#### C. Is it HIGH PRIORITY?

**CRITICAL:** If you believe an issue is high priority, you MUST flag it for human review:
1. Set `action` to `triage review` (not `triaged`)
2. Set `priority` to `high`
3. Add a note explaining why

Do NOT directly add `high priority` label without human confirmation.

High priority criteria:
- **Crash** (segfault or illegal memory access, NOT RuntimeError)
- **Silently wrong results** (correctness issue)
- **Regression** (something used to work but doesn't anymore)
- **Flaky test** (usually indicates regression somewhere)
- **Important model regressed** in performance (>10%)
- **Important customers** like Huggingface or common usage patterns

#### D. Add Component Labels (1+)
Core components:
- `module: aotinductor` - AOTInductor issues
- `module: compile-time` - Compilation time issues
- `module: compiled autograd` - Compiled autograd issues
- `module: cuda graphs` - CUDA graphs issues
- `module: decompositions` - Decomposition issues
- `module: dynamic shapes` - Dynamic shape issues
- `module: dynamo` - TorchDynamo issues
- `module: inductor` - Inductor issues
- `module: pt2-dispatcher` - PT2 dispatcher umbrella (aotdispatch, functionalization, faketensor, custom-op, etc.)
- `module: higher order operators` - torch.cond and similar
- `module: functorch` - torch.func/functorch issues
- `module: autograd` - Autograd issues
- `module: upstream triton` - Triton-related issues
- `module: flex attention` - Flex attention issues

Testing & tooling:
- `module: ci` - CI issues
- `module: tests` - Test issues
- `module: flaky-tests` - Flaky test issues
- `module: benchmark` - Benchmark issues
- `module: minifier` - Minifier issues
- `module: logging` - Logging issues

Documentation:
- `module: docs` - Documentation issues

#### E. Add Holistic Area Labels (if applicable)
UX-related:
- `module: performance` - Performance issues
- `module: compile-time` - Compilation time issues
- `module: graph breaks` - Graph break issues
- `module: memory usage` - Memory usage issues
- `module: compile ux` - UX issues (unclear APIs, bad error messages, programming model)

Technical:
- `module: dynamic shapes` - Dynamic shape issues
- `oncall: distributed` - Distributed PT2 issues
- `module: pt2 optimizer` - Compiled optimizer issues

#### F. Label Issue Type
- `feature` - Feature requests (may take weeks/months)
- `internal ramp-up task` - Good for ramping up team members
- `good first issue` - Good for OSS contributors
- `topic: fuzzer` - Issues found by fuzzers (check rtol/atol, avoid index comparison)
- `module: correctness (silent)` - Silent correctness issues
- `skipped` - Skipped tests
- `enhancement` - Small improvements
- `actionable` - Clear what needs to be done

#### G. Try to Come Up With Minimal Repro
If possible, identify or create a minimal reproduction case.

### 3. Mark Issue Status

- `needs reproduction` - If blocked waiting for reproduction (close if no answer in 3 weeks)
- `needs research` - Waiting for someone to evaluate if feature is wanted
- `needs design` - Waiting for someone to design the feature
- `actionable` - Clear what needs to be done
- `triage review` - If uncertain about any of the above (discuss at meeting)
- `triaged` - After completing triage

## Fuzzer Issue Criteria
For issues from fuzzers (`topic: fuzzer`):
1. Ensure rtol/atol are at default tolerances
2. Don't compare indices of max/min (avoids tolerance requirements)
3. When comparing eager vs torch.compile, use higher precision result as baseline
4. Use `torch._dynamo.utils.same` with `fp64_ref` for comparison
5. If criteria met and bug appears easy/common: triage to relevant subteam
6. If complex and rare: add `low priority` label

## Bug on Older Release
- Check if the issue is fixed in main
- If fixed in main, close with note about which version contains fix
- If not fixed, continue normal triage

## Won't Fix but Welcome Community PRs
- Add label: `OSS contribution wanted`
- Add comment explaining that we won't prioritize but welcome PRs
- Mark as `triaged`

## ROCm-related Test Failures
- Tag with `module: rocm`
- Often route to ROCm team

## Human Feedback Workflow

When triaging issues, present each issue with:
1. Issue number, title, and link
2. Brief summary of the issue
3. Proposed labels with reasoning
4. Proposed priority (high/normal/low)
5. Any questions or uncertainties

Then ask the human to:
- Approve the proposed triage
- Modify labels
- Skip to discuss at meeting (add `triage review`)

## Applying Labels

To add labels:
```bash
gh issue edit <number> --repo pytorch/pytorch --add-label "label1,label2"
```

To remove labels:
```bash
gh issue edit <number> --repo pytorch/pytorch --remove-label "label1"
```

To mark as triaged:
```bash
gh issue edit <number> --repo pytorch/pytorch --add-label "triaged"
```

## Example Triage Output Format

```
## Issue #12345: torch.compile fails with dynamic shapes

**Link:** https://github.com/pytorch/pytorch/issues/12345
**Author:** someuser
**Created:** 2026-01-15

**Summary:**
User reports torch.compile crashes when using dynamic shapes with a transformer model.
Includes stack trace showing SymPy error.

**Proposed Labels:**
- `module: dynamo` - Error in dynamo tracing
- `module: dynamic shapes` - Dynamic shapes related
- `module: inductor` - Error occurs during inductor compilation

**Priority:** Normal (RuntimeError, not crash/correctness issue)

**Proposed Action:** Add labels and mark as `triaged`

---
Approve (y), Modify (m), Skip to review (s), or Next (n)?
```

## Common Label Combinations

| Issue Type | Labels |
|------------|--------|
| Dynamic shapes crash | `module: dynamo`, `module: dynamic shapes` |
| Inductor codegen error | `module: inductor` |
| Wrong results | `module: correctness (silent)`, `high priority` |
| Compile time slow | `module: compile-time`, `module: startup-compile-tracing time` |
| Graph break issue | `module: dynamo`, `module: graph breaks` |
| CUDA graphs issue | `module: cuda graphs` |
| Export issue | `oncall: export` (redirect) |
| Distributed issue | `oncall: distributed` (redirect) |
| CPU inductor issue | `oncall: cpu inductor` (redirect) |
| Functorch/torch.func | `module: functorch`, `dynamo-functorch` |
| Custom operator | `module: pt2-dispatcher`, `module: custom-operators` |
