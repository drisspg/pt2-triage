# Triage Labels Reference

Generated: 2026-01-21T22:14:13Z
Total: 313 labels (curated for issue triage)

---

## Oncall Redirect Labels

Add ONE of these and STOP. Do not add module labels or mark triaged.

| Label | Description |
|-------|-------------|
| `oncall: cpu inductor` | CPU Inductor issues for Intel team to triage |
| `oncall: distributed` | Add this issue/PR to distributed oncall triage queue |
| `oncall: distributed checkpointing` | Oncall label should be attached to any issues related to distributed checkpointing. |
| `oncall: export` | Add this issue/PR to Export oncall triage queue |
| `oncall: fx` | Add this issue/PR to FX oncall triage queue |
| `oncall: java` | Add this issue/PR to Java bindings oncall triage queue |
| `oncall: jit` | Add this issue/PR to JIT oncall triage queue |
| `oncall: mobile` | Related to mobile support, including iOS and Android |
| `oncall: package/deploy` | Add issue/PR to torch.package TODO board |
| `oncall: profiler` | profiler-related issues (cpu, gpu, kineto) |
| `oncall: pt2` | Add this issue/PR to PT2 (torch.compile/dynamo/inductor) oncall triage queue |
| `oncall: quantization` | Quantization support in PyTorch |
| `oncall: r2p` | Add this issue/PR to R2P (elastic) oncall triage queue |
| `oncall: releng` | In support of CI and Release Engineering |
| `oncall: speech_infra` | Speech Infra oncall |
| `oncall: visualization` | Related to visualization in PyTorch, e.g., tensorboard |

---

## Status Labels

| Label | Description |
|-------|-------------|
| `triaged` | This issue has been looked at a team member, and triaged and prioritized into an appropriate module |
| `triage review` | Needs discussion at weekly triage meeting |
| `high priority` | Crash, silent correctness, regression, or many users affected. Auto-adds triage review. |
| `low priority` | We're unlikely to get around to doing this in the near future |
| `needs reproduction` | Ensure you have actionable steps to reproduce the issue. Someone else needs to confirm the repro. |
| `needs research` | We need to decide whether or not this merits inclusion, based on research world |
| `needs design` | We want to add this feature but we need to figure out how first |
| `actionable` | Clear what needs to be done to fix this issue |
| `feature` | A request for a proper, new feature. |
| `enhancement` | Not as big of a feature, but technically not a bug. Should be easy to fix |
| `function request` | A request for a new function or the addition of new arguments/modes to an existing function. |
| `good first issue` | Good for new open source contributors |
| `OSS contribution wanted` | PR from open source contributors welcome to solve this issue. |
| `small` | We think this is a small issue to fix. Consider knocking off high priority small issues |
| `large` | We think that this is a pretty chunky piece of work |
| `has workaround` |  |
| `proposal accepted` | The core team has reviewed the feature request and agreed it would be a useful addition to PyTorch |
| `skipped` | Denotes a (flaky) test currently skipped in CI. |
| `security` |  |

---

## Module Labels (most common)

| Label | Description |
|-------|-------------|
| `module: nn` | Related to torch.nn |
| `module: autograd` | Related to torch.autograd, and the autograd engine in general |
| `module: cuda` | Related to torch.cuda, and CUDA support in general |
| `module: cpu` | CPU specific problem (e.g., perf, algorithm) |
| `module: dynamo` | Related to TorchDynamo (torch.compile frontend/tracing) |
| `module: inductor` | Related to TorchInductor (torch.compile codegen backend) |
| `module: dynamic shapes` | Related to symbolic/dynamic shapes in torch.compile |
| `module: functorch` | Pertaining to torch.func or pytorch/functorch |
| `module: fsdp` |  |
| `module: ddp` | Issues/PRs related distributed data parallel training |
| `module: c10d` | Issues/PRs related to collective communications and process groups |
| `module: dataloader` | Related to torch.utils.data.DataLoader and Sampler |
| `module: optimizer` | Related to torch.optim |
| `module: serialization` | Issues related to serialization (e.g., via pickle, or otherwise) of PyTorch objects |
| `module: build` | Build system issues |
| `module: docs` | Related to our documentation, both in docs/ and docblocks |
| `module: tests` | Issues related to tests (not the torch.testing module) |
| `module: flaky-tests` | Problem is a flaky test in CI |
| `module: performance` | Issues related to performance, either of kernel code or framework glue |
| `module: memory usage` | PyTorch is using more memory than it should, or it is leaking memory |
| `module: crash` | Problem manifests as a hard crash, as opposed to a RuntimeError |
| `module: correctness (silent)` | issue that returns an incorrect result silently |
| `module: regression` | It used to work, and now it doesn't |
| `module: mps` | Related to Apple Metal Performance Shaders framework |
| `module: rocm` | AMD GPU support for Pytorch |
| `module: xpu` | Intel XPU related issues |
| `module: onnx` | Related to torch.onnx |
| `module: sparse` | Related to torch.sparse |
| `module: complex` | Related to complex number support in PyTorch |
| `module: custom-operators` | custom operators, custom ops, custom-operators, custom-ops |
| `module: compile ux` | UX issues related to torch.compile |
| `module: compile-time` | Compilation mechanism or time spent in (re)compilation, tracing, startup |

See `labels/triage_labels.json` for all 247 module labels.