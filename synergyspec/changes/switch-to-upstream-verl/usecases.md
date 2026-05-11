# Use Cases: switch-to-upstream-verl

Generated: 2026-05-10

## Overview

This document captures the use cases for migrating TinyZero-FM from a vendored `verl/` snapshot to the upstream veRL package. Use cases follow Cockburn's methodology and focus on the actors who interact with the training stack.

## Actor-Goal List

| Actor | Goal |
|-------|------|
| Fresh installer | Set up TinyZero-FM from a clean machine and reach a runnable training environment |
| RL researcher | Train a TinyZero-style model on countdown/multiplication without hitting infra-induced failures |
| Data preparer | Generate the training/validation parquet datasets from the included preprocessing scripts |
| Maintainer | Inherit upstream veRL fixes without manually re-vendoring code |

## Use Cases

### Use Case: Install TinyZero-FM environment
**Primary Actor**: Fresh installer
**Goal**: Reach a state where the documented training command can be run.

#### Stakeholders & Interests
- Fresh installer: Wants the README's install steps to succeed against current PyPI versions.
- Project: Wants installation to depend on a published, version-pinned upstream veRL rather than a local source tree.

#### Preconditions
- A supported Python (≥ 3.9) environment exists.
- Network access to PyPI is available.

#### Trigger
The user follows the README installation section.

#### Main Success Scenario
1. Fresh installer creates the conda environment and activates it.
2. Fresh installer installs torch and vLLM at the documented pins.
3. Fresh installer installs Ray and the upstream `verl` package at the documented pin.
4. Fresh installer installs TinyZero-FM's own (non-veRL) dependencies declared in `requirements.txt`.
5. System reports successful installation; `python -c "import verl"` resolves to the upstream package.

#### Extensions
3a. The pinned upstream veRL version is incompatible with the installed Python or CUDA toolkit.
  3a1. System surfaces a pip resolver error referencing the conflict.
  3a2. Fresh installer consults the README's compatibility matrix and adjusts torch/CUDA accordingly.
4a. A transitive pin (vllm, transformers, tensordict) conflicts with upstream veRL's requirements.
  4a1. System fails resolution; the installer reports the conflict.
  4a2. Maintainer updates `requirements.txt` to remove the obsolete upper bound.

#### Postconditions
- `import verl` loads the upstream package — not a local `verl/` directory.
- The repo no longer contains a vendored `verl/` package.

---

### Use Case: Generate training data
**Primary Actor**: Data preparer
**Goal**: Produce `train.parquet` and `test.parquet` for the countdown task.

#### Stakeholders & Interests
- Data preparer: Wants the preprocessing scripts to import veRL utilities successfully against the upstream package.
- Project: Wants `examples/data_preprocess/*.py` to remain valid without local-fork-only imports.

#### Preconditions
- UC: Install TinyZero-FM environment has succeeded.

#### Trigger
The user runs `python ./examples/data_preprocess/countdown.py --local_dir <path>`.

#### Main Success Scenario
1. Data preparer invokes the countdown preprocessing script.
2. Script imports `verl.utils.hdfs_io.copy` / `verl.utils.hdfs_io.makedirs` from upstream.
3. Script downloads / generates the countdown dataset.
4. Script writes `train.parquet` and `test.parquet` to the requested directory.
5. System reports completion.

#### Extensions
2a. Upstream veRL has renamed or removed `verl.utils.hdfs_io`.
  2a1. System raises `ImportError`.
  2a2. Maintainer updates the import path in the preprocessing script to match upstream.
#### Postconditions
- Parquet files exist at the requested path.
- Preprocessing scripts compile against upstream veRL with no local-only symbol references.

---

### Use Case: Train a TinyZero model
**Primary Actor**: RL researcher
**Goal**: Run the documented training script end-to-end on countdown without infra-induced failures.

#### Stakeholders & Interests
- RL researcher: Wants the training to start, progress, and not crash from outdated framework bugs.
- Project: Wants `scripts/train_tiny_zero.sh` to remain valid as a reference run against upstream veRL.

#### Preconditions
- UC: Install TinyZero-FM environment has succeeded.
- UC: Generate training data has succeeded.
- Required env vars (`N_GPUS`, `BASE_MODEL`, `DATA_DIR`, `ROLLOUT_TP_SIZE`, `EXPERIMENT_NAME`, `VLLM_ATTENTION_BACKEND`) are set.

#### Trigger
The user runs `bash ./scripts/train_tiny_zero.sh`.

#### Main Success Scenario
1. RL researcher launches the training script.
2. System resolves `python -m verl.trainer.main_ppo` against the upstream package.
3. System loads the base model, initializes Ray, and starts rollout/critic workers.
4. System runs PPO updates for the configured epochs, logging to wandb.
5. System saves checkpoints at the configured frequency.
6. RL researcher observes the loss decreasing and the "aha moment" emerging.

#### Extensions
2a. Upstream veRL has renamed the `main_ppo` entrypoint or moved it under a new module path.
  2a1. System raises `ModuleNotFoundError`.
  2a2. Maintainer updates `scripts/train_tiny_zero.sh` to call the renamed entrypoint.
2b. Upstream veRL has changed Hydra config keys used by the script (e.g., `actor_rollout_ref.actor.ppo_mini_batch_size`).
  2b1. System raises a Hydra resolution error or rejects unknown keys.
  2b2. Maintainer maps the renamed keys to upstream's current schema.
3a. Ray placement-group allocation fails on the available GPUs.
  3a1. System surfaces the Ray error.
  3a2. RL researcher consults the README OOM note and enables `critic.model.enable_gradient_checkpointing=True`.
4a. vLLM rollout worker OOMs mid-training.
  4a1. System raises CUDA OOM.
  4a2. RL researcher lowers `actor_rollout_ref.rollout.gpu_memory_utilization` and reruns.

#### Postconditions
- A wandb run exists with non-trivial training progress.
- Checkpoints are written to the configured save path.

---

### Use Case: Inherit upstream improvement
**Primary Actor**: Maintainer
**Goal**: Pick up a bug fix or perf improvement from upstream veRL without re-vendoring.

#### Stakeholders & Interests
- Maintainer: Wants upstream releases to flow in via a version bump.
- Project: Wants to avoid carrying patches that drift from upstream.

#### Preconditions
- The vendored `verl/` directory has already been removed from the repo (this change is complete).
- An upstream veRL release exists that contains the desired fix.

#### Trigger
Maintainer learns of a relevant upstream release.

#### Main Success Scenario
1. Maintainer identifies the upstream version to adopt.
2. Maintainer updates the `verl` pin in `requirements.txt`.
3. Maintainer runs `scripts/train_tiny_zero.sh` against a smoke dataset to confirm the script still works.
4. Maintainer commits the version bump.

#### Extensions
2a. The upstream release has a transitive incompatibility with another pinned dependency (vllm, tensordict, transformers).
  2a1. Maintainer updates the conflicting pin in `requirements.txt`.
3a. The smoke run fails because upstream renamed a Hydra key or entrypoint.
  3a1. Maintainer updates `scripts/train_tiny_zero.sh` per the upstream changelog.
3b. The previously-needed `patches/megatron_v4.patch` no longer applies.
  3b1. Maintainer evaluates whether upstream has absorbed the fix; if so, deletes the patch.

#### Postconditions
- `requirements.txt` references the new upstream version.
- A successful smoke training run has been recorded.

---

## Notes
- All use cases are User-goal level (single-sitting outcomes).
- The "no vendored verl/" invariant is shared across UC1, UC2, UC3, and UC4 — it is the central system-level postcondition of this change.
- Each extension is a candidate negative-path test.

## Use Case Traceability Mapping
This section provides a centralized mapping of all use case steps for reference by specs, design, and tasks.

| Use Case Step | Description |
|---------------|-------------|
| UC1-S1 | Fresh installer creates and activates the conda environment |
| UC1-S2 | Fresh installer installs torch and vLLM at documented pins |
| UC1-S3 | Fresh installer installs Ray and upstream `verl` at the documented pin |
| UC1-S4 | Fresh installer installs TinyZero-FM's non-veRL dependencies from `requirements.txt` |
| UC1-S5 | System reports success; `import verl` resolves to upstream package |
| UC1-E3a | Pinned upstream veRL is incompatible with installed Python / CUDA |
| UC1-E4a | A transitive pin in `requirements.txt` conflicts with upstream veRL |
| UC2-S1 | Data preparer invokes the countdown preprocessing script |
| UC2-S2 | Script imports `verl.utils.hdfs_io` from upstream |
| UC2-S3 | Script downloads / generates the dataset |
| UC2-S4 | Script writes `train.parquet` and `test.parquet` |
| UC2-S5 | System reports completion |
| UC2-E2a | Upstream renamed/removed `verl.utils.hdfs_io` |
| UC3-S1 | RL researcher launches `scripts/train_tiny_zero.sh` |
| UC3-S2 | System resolves `python -m verl.trainer.main_ppo` against upstream |
| UC3-S3 | System loads base model, starts Ray, starts rollout/critic workers |
| UC3-S4 | System runs PPO updates and logs to wandb |
| UC3-S5 | System saves checkpoints at configured frequency |
| UC3-S6 | RL researcher observes training progress |
| UC3-E2a | Upstream renamed `main_ppo` entrypoint |
| UC3-E2b | Upstream changed Hydra config keys used by the script |
| UC3-E3a | Ray placement-group allocation fails |
| UC3-E4a | vLLM rollout worker OOMs |
| UC4-S1 | Maintainer identifies the upstream version to adopt |
| UC4-S2 | Maintainer updates the `verl` pin in `requirements.txt` |
| UC4-S3 | Maintainer runs the training script as a smoke test |
| UC4-S4 | Maintainer commits the version bump |
| UC4-E2a | Upstream release conflicts with another pinned dependency |
| UC4-E3a | Smoke run fails due to upstream Hydra/entrypoint rename |
| UC4-E3b | `patches/megatron_v4.patch` no longer applies |

### Mapping Guidelines for Downstream Artifacts:
- **Specs**: Reference steps using "**Implements**: UC1-S1 - [description]"
- **Design**: Reference steps using "**Addresses**: UC1-S1 - [description]"
- **Tasks**: Reference steps using "(Addresses: UC1-S1)" or "(Addresses: UC1-S1, UC1-S2)"
