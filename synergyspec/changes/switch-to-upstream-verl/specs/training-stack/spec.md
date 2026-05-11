# Spec: training-stack

Generated: 2026-05-10

## Overview
This spec defines requirements for the `training-stack` capability — the RL training infrastructure that TinyZero-FM depends on. After this change, that stack is the upstream veRL package rather than a vendored snapshot.
See `usecases.md` "Use Case Traceability Mapping" section for the complete list of use case steps.

## Use Case Traceability
This spec implements the following use case steps:
- UC1-S3, UC1-S4, UC1-S5, UC1-E3a, UC1-E4a (install)
- UC2-S2, UC2-E2a (data preprocessing imports)
- UC3-S2, UC3-E2a, UC3-E2b, UC3-E3a, UC3-E4a (training entrypoint and runtime)
- UC4-S2, UC4-E2a, UC4-E3b (upstream uptake)

## ADDED Requirements

### Requirement: Upstream veRL is the sole source of veRL code
**Implements**: UC1-S5 - System reports success; `import verl` resolves to upstream package
The system SHALL depend on the published upstream `verl` distribution and SHALL NOT contain a vendored `verl/` package directory inside this repository.

#### Scenario: Importing verl resolves to upstream
- **WHEN** the user runs `python -c "import verl; print(verl.__file__)"` in an environment installed per the README
- **THEN** the printed path points at the site-packages installation of the upstream `verl` package, not at any directory inside the TinyZero-FM repo

#### Scenario: Repo no longer ships vendored veRL
- **WHEN** an inspector lists the top level of the repository
- **THEN** no directory named `verl/` exists at the repo root

### Requirement: Pinned upstream veRL version
**Implements**: UC1-S3 - Fresh installer installs upstream `verl` at the documented pin
The project SHALL pin a specific upstream `verl` version (or version range) in `requirements.txt`, so that fresh installs are reproducible.

#### Scenario: requirements.txt pins verl
- **WHEN** an inspector reads `requirements.txt`
- **THEN** a line of the form `verl==<X>` or `verl>=<X>,<Y` is present and references a real published upstream release

#### Scenario: Fresh install resolves the pin
- **WHEN** a fresh installer follows the README install steps end to end
- **THEN** pip resolves and installs the pinned upstream `verl` version with no errors

### Requirement: Co-dependency pins are compatible with upstream veRL
**Implements**: UC1-S4 - Fresh installer installs TinyZero-FM's non-veRL dependencies; UC1-E4a - A transitive pin conflicts with upstream veRL
The `requirements.txt` upper bounds on `vllm`, `tensordict`, and `transformers` SHALL be lifted to versions that are compatible with the pinned upstream veRL release.

#### Scenario: pip resolution succeeds
- **WHEN** pip resolves the full dependency closure of `requirements.txt` together with the pinned `verl`
- **THEN** no version-conflict error is raised

#### Scenario: No stale upper bounds remain
- **WHEN** an inspector compares `requirements.txt` to upstream veRL's declared dependencies
- **THEN** TinyZero-FM does not impose an upper bound that excludes a version upstream supports unless the bound is justified in a comment

### Requirement: Data preprocessing scripts import from upstream
**Implements**: UC2-S2 - Script imports `verl.utils.hdfs_io` from upstream; UC2-E2a
Every retained script under `examples/data_preprocess/` (`countdown.py`, `multiply.py`, `hellaswag.py`) SHALL import veRL utilities through paths that exist in the pinned upstream version.

#### Scenario: Countdown preprocessing imports succeed
- **WHEN** the user runs `python examples/data_preprocess/countdown.py --local_dir <tmp>` in an installed environment
- **THEN** the script completes without raising `ImportError` from any `verl.*` symbol

### Requirement: Training entrypoint resolves to upstream
**Implements**: UC3-S2 - System resolves `python -m verl.trainer.main_ppo` against upstream; UC3-E2a
The training script (`scripts/train_tiny_zero.sh`) SHALL invoke a `python -m verl.<module>` entrypoint that exists in the pinned upstream veRL version.

#### Scenario: Training entrypoint is importable
- **WHEN** the user runs `python -m verl.trainer.main_ppo --help` (or the equivalent upstream entrypoint referenced in the script) in an installed environment
- **THEN** the command exits 0 and prints help — no `ModuleNotFoundError`

### Requirement: Hydra config keys match upstream
**Implements**: UC3-E2b - Upstream changed Hydra config keys used by the script
Every `key=value` argument passed by `scripts/train_tiny_zero.sh` SHALL correspond to a key accepted by the pinned upstream veRL Hydra config schema.

#### Scenario: Training launches without unknown-key errors
- **WHEN** the training script is launched with the documented environment variables set
- **THEN** Hydra does not reject any of the script's `key=value` arguments as unknown

### Requirement: Documented OOM mitigations remain operative
**Implements**: UC3-E3a - Ray placement-group failure; UC3-E4a - vLLM rollout OOM
The README's documented OOM mitigations (`critic.model.enable_gradient_checkpointing=True` and lowering `actor_rollout_ref.rollout.gpu_memory_utilization`) SHALL remain valid Hydra overrides on the pinned upstream version.

#### Scenario: Gradient checkpointing override is accepted
- **WHEN** the user appends `critic.model.enable_gradient_checkpointing=True` to the training script invocation
- **THEN** Hydra accepts the override and the critic worker initializes with gradient checkpointing enabled

#### Scenario: GPU memory utilization override is accepted
- **WHEN** the user lowers `actor_rollout_ref.rollout.gpu_memory_utilization` from `0.4` to a smaller value
- **THEN** Hydra accepts the override and the vLLM rollout worker is configured with the lower utilization

### Requirement: Patches are evaluated against upstream
**Implements**: UC4-E3b - `patches/megatron_v4.patch` no longer applies
The `patches/` directory SHALL contain only patches that are still required against the pinned upstream veRL version. Each remaining patch file SHALL include a header comment naming the upstream commit / version it targets and the upstream issue or PR it tracks.

#### Scenario: Each retained patch is documented
- **WHEN** an inspector opens any file under `patches/`
- **THEN** the file begins with a comment block stating the upstream version it targets and a link to the relevant issue/PR

#### Scenario: Obsolete patches are removed
- **WHEN** a patch's fix is present in the pinned upstream version
- **THEN** the patch file does not exist under `patches/`

### Requirement: Maintainer can bump upstream version cleanly
**Implements**: UC4-S2 - Maintainer updates the `verl` pin in `requirements.txt`; UC4-E2a
A maintainer SHALL be able to adopt a new upstream veRL release by changing only `requirements.txt` (and, if necessary, the README's documented pins), with no edits to a vendored copy.

#### Scenario: Version bump is a single-file change in the common case
- **WHEN** the maintainer adopts a compatible new upstream release
- **THEN** the only repository file modified is `requirements.txt` (plus possibly README install instructions)

### Requirement: README installation matches the package set
**Implements**: UC1-S2 - Fresh installer installs torch and vLLM at documented pins; UC1-S3
The README installation section SHALL reflect the post-change install path (install upstream veRL by name, not via `pip install -e .` of a local package).

#### Scenario: README does not instruct local-package install of veRL
- **WHEN** an inspector reads the README installation section
- **THEN** it does not contain a `pip install -e .` step whose intent is to install a local `verl` package

#### Scenario: README pins match requirements.txt
- **WHEN** an inspector compares the version pins shown in the README to those in `requirements.txt`
- **THEN** the two are consistent for `verl`, `vllm`, and `torch`
