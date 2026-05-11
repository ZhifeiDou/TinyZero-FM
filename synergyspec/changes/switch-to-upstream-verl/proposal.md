## Why

TinyZero-FM currently vendors a frozen snapshot of veRL (`verl/` at version 0.1) and pins its dependencies to old upper bounds (`vllm<=0.6.3`, `tensordict<0.6`, `transformers<4.48`). This stack is showing performance and stability issues — most visibly in OOM failures already noted in commit history (`96b4d57 Fix Ray OOM`) — and the project's own README now directs users to *"directly use the latest veRL library."* Moving off the vendored fork lets us inherit upstream stability/perf fixes (vLLM tensor-parallel improvements, Ray placement-group fixes, throughput patches) instead of re-deriving them locally.

## What Changes

- Remove the vendored `verl/` package directory (currently 30+ files importing as `verl.workers.*`, `verl.trainer.*`, `verl.utils.*`).
- **BREAKING**: Replace local `pip install -e .` (which builds the vendored `verl` package) with a pinned dependency on the upstream `verl` package.
- Update `requirements.txt` and `setup.py` / `pyproject.toml`: drop the `name = "verl"` package metadata, add upstream `verl` as a dependency, and lift the `vllm<=0.6.3` / `tensordict<0.6` / `transformers<4.48` upper bounds to versions compatible with upstream veRL's current release.
- Verify TinyZero-specific entrypoints still resolve against upstream APIs:
  - `python -m verl.trainer.main_ppo` invocation in `scripts/train_tiny_zero.sh`.
  - `from verl.utils.hdfs_io import copy, makedirs` and `from verl.utils.fs` imports across `examples/data_preprocess/*.py`.
  - `from verl.utils.reward_score.math import ...` in `examples/data_preprocess/math_dataset.py`.
- Re-evaluate `patches/megatron_v4.patch` — determine whether it is still needed against upstream or can be dropped.
- Update the README installation section to install upstream veRL instead of the local package.

## Capabilities

### New Capabilities
- `training-stack`: Defines the RL training infrastructure dependency — which veRL version is used, how it is installed, which entrypoints and utilities TinyZero-FM relies on, and the version pins of co-dependencies (vLLM, Ray, torch, transformers, tensordict).

### Modified Capabilities
<!-- No existing specs in this repo; nothing to delta. -->

## Impact

- **Code**: Deletion of the entire vendored `verl/` tree. No changes expected to `examples/data_preprocess/*.py` source if upstream preserves the `verl.utils.hdfs_io` / `verl.utils.fs` / `verl.utils.reward_score.math` import paths; otherwise minor import rewrites.
- **Build/packaging**: `setup.py` and `pyproject.toml` change from declaring `name = "verl"` (with dynamic version sourced from `verl/version/version`) to declaring TinyZero-FM as its own package (or no package at all if scripts-only). `pip install -e .` will no longer compile the vendored verl.
- **Dependencies**: Bumped `vllm`, `tensordict`, `transformers` pins. Possibly bumped `torch` / `flash-attn`.
- **Scripts**: `scripts/train_tiny_zero.sh` may need adjustment if upstream renamed Hydra config keys or moved `main_ppo`.
- **Patches**: `patches/megatron_v4.patch` may be obsolete or need a refreshed offset against upstream.
- **Reproducibility**: Existing experiment logs (wandb runs, the published Twitter/wandb thread) were produced against vendored verl 0.1 — switching upstream may produce numerically different rollouts. We accept this; the goal is forward stability, not bit-identical reproduction.
- **Docs**: README install steps and the OLD_README archived doc both reference the vendored install path.
