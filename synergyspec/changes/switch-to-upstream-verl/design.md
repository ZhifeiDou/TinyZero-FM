## Context

TinyZero-FM was forked from TinyZero, which itself is a thin layer over a snapshot of veRL (`verl/version/version` reads `0.1`). The veRL snapshot is vendored into the repo root as `verl/`, declared as the project's own Python package via `pyproject.toml` (`[project] name = "verl"` with dynamic version sourced from `verl/version/version`). Installation today is `pip install -e .` from the repo root, which installs that vendored copy as the importable `verl` module.

Constraints inherited from the current state:
- `requirements.txt` carries old upper bounds: `vllm<=0.6.3`, `tensordict<0.6`, `transformers<4.48`. These bounds were chosen for compatibility with the vendored 0.1 snapshot.
- `scripts/train_tiny_zero.sh` invokes `python -m verl.trainer.main_ppo` with a long Hydra-style argument list (`actor_rollout_ref.*`, `critic.*`, `algorithm.*`, `trainer.*`).
- `examples/data_preprocess/*.py` import `verl.utils.hdfs_io` (countdown, multiply, gsm8k, hellaswag, math_dataset, arth), `verl.utils.fs` (full_hh_rlhf), and `verl.utils.reward_score.math` (math_dataset).
- `patches/megatron_v4.patch` exists; its target is unclear without inspection.
- The README already carries a deprecation notice pointing users at upstream veRL.

Stakeholders: maintainer (this repo), researchers running the documented countdown experiment, the upstream veRL project (no obligations imposed on them).

## Use Case Coverage
See `usecases.md` "Use Case Traceability Mapping" section for the complete list of use case steps.
This design addresses the following use case steps:
- UC1-S1: Conda env creation → out-of-scope (unchanged)
- UC1-S2: Install torch + vLLM at documented pins → Decision 3 (pin lift) + Decision 6 (README sync)
- UC1-S3: Install Ray and upstream `verl` at documented pin → Decision 1 (pin upstream) + Decision 6
- UC1-S4: Install non-veRL deps from `requirements.txt` → Decision 3 (pin compatibility)
- UC1-S5: `import verl` resolves to upstream → Decision 2 (delete vendored tree) + Decision 4 (packaging)
- UC1-E3a: Pinned upstream incompatible with installed Python/CUDA → Decision 1 (selection process records the matrix); Risk R1
- UC1-E4a: Transitive pin conflict → Decision 3
- UC2-S2 / UC2-E2a / UC2-E2b: Preprocessing imports from upstream → Decision 5 (import audit) + Decision 7 (smoke matrix)
- UC3-S2 / UC3-E2a: Training entrypoint resolves → Decision 5 + Decision 7
- UC3-E2b: Hydra config keys match upstream → Decision 5 + Decision 7
- UC3-E3a / UC3-E4a: OOM mitigations remain operative → Decision 7 (smoke test exercises them)
- UC4-S2 / UC4-E2a / UC4-E3b: Maintainer can bump version cleanly → Decision 4 (packaging shape) + Decision 8 (patch policy)

### Unaddressed Use Case Steps
- UC3-S3, UC3-S4, UC3-S5, UC3-S6 are runtime steps inside upstream veRL itself; this change does not redesign them — it merely ensures we point at upstream so that whatever upstream does, runs.
- UC4-S1, UC4-S3, UC4-S4 are maintainer workflow steps; their support is implicit in Decisions 4 and 8.

## Goals / Non-Goals

**Goals:**
- Eliminate the vendored `verl/` directory from the repo.
- Depend on a specific, published upstream `verl` release.
- Lift `requirements.txt` upper bounds to a set compatible with that release.
- Keep the documented researcher experience working: README install → countdown preprocessing → `bash scripts/train_tiny_zero.sh` produces a wandb run.
- Make future upstream version bumps a one-or-two-file change.

**Non-Goals:**
- Bit-identical numerical reproduction of the original TinyZero "aha-moment" runs. Switching framework versions will perturb rollouts; the original wandb logs remain as historical reference.
- Adding new RL tasks, reward shapes, or model families. Anything beyond restoring parity on countdown/multiplication/math/gsm8k is out of scope.
- Re-vendoring upstream veRL into a fork. If something breaks against upstream, we file an issue or carry a documented patch — we do not re-fork.
- Introducing a CI workflow. Smoke testing in this change is local-only; a CI pipeline can be a follow-up change.

## Decisions

### Decision 1: Pin a single upstream veRL release
**Addresses**: UC1-S3 - Fresh installer installs upstream `verl` at the documented pin
**Rationale**: A single pin (e.g., `verl==0.X.Y`) gives reproducible installs for researchers and gives the maintainer one number to bump. A floating range produces silent drift.
**Approach**: Select the latest upstream veRL release that (a) still exposes the entrypoints and import paths used by `scripts/train_tiny_zero.sh` and `examples/data_preprocess/*.py`, and (b) is compatible with a vLLM/torch combination we can install on the target hardware. Record the chosen version, the matching torch/vLLM/CUDA matrix, and a one-line note on why this version was chosen, in a short comment block at the top of `requirements.txt`.
**Alternative considered**: `verl @ git+https://github.com/volcengine/verl@<sha>` — Rejected because git pins are slower to install, harder to mirror, and ambiguous to maintainers who expect semantic versions.

### Decision 2: Delete the vendored `verl/` directory wholesale
**Addresses**: UC1-S5 - `import verl` resolves to upstream package
**Rationale**: Keeping the vendored tree as dead code creates an import shadowing hazard — Python will prefer the local `verl/` over a site-packages install whenever the working directory is on `sys.path`. The only way to guarantee the import contract is to remove it.
**Approach**: `git rm -r verl/` in a single commit. Git history preserves the snapshot for archeology; no need to keep it on disk.
**Alternative considered**: Rename to `verl_legacy/` — Rejected because it still bloats the repo and invites accidental imports.

### Decision 3: Lift the upper bounds in `requirements.txt`
**Addresses**: UC1-S4 - Install non-veRL deps; UC1-E4a - Transitive pin conflict
**Rationale**: The current bounds (`vllm<=0.6.3`, `tensordict<0.6`, `transformers<4.48`) were chosen to match the vendored 0.1 snapshot. Once upstream veRL is pinned, those bounds either become irrelevant (upstream's own pins govern) or actively conflict.
**Approach**: For each of `vllm`, `tensordict`, `transformers`, `flash-attn`, `torch`: drop the bound if upstream veRL doesn't require it; otherwise bump it to match upstream's compatibility window. Run `pip install -r requirements.txt` in a clean env to verify resolution.

### Decision 4: Stop declaring this repo as the `verl` package
**Addresses**: UC1-S5; UC4-S2 - clean version bumps
**Rationale**: `pyproject.toml` currently declares `name = "verl"` with dynamic version from `verl/version/version`. After deletion, that file disappears and the package metadata is wrong. Two options:
  (a) Convert the repo to a script-only project: keep `pyproject.toml` minimal (no `[project]` section, just `[build-system]` for tooling) or delete it and `setup.py`. Researchers run `python` against checked-out scripts; they do not `pip install` TinyZero-FM itself.
  (b) Rename the package to `tinyzero_fm` with its own version. This requires identifying what would actually go inside that package — at present, nothing in the repo is meant to be importable as a library; the `examples/` and `scripts/` are entrypoints, not modules.
**Approach**: Adopt (a). Delete `setup.py`. Rewrite `pyproject.toml` to the bare minimum (or delete it). The README install instructions become: install upstream veRL + co-deps + run scripts directly from the checkout.
**Alternative considered**: (b) above — Rejected because it adds maintenance with no payoff; nothing currently imports `tinyzero_fm`.

### Decision 5: Audit every `verl.*` import and entrypoint against upstream
**Addresses**: UC2-S2, UC2-E2a, UC2-E2b, UC3-S2, UC3-E2a, UC3-E2b
**Rationale**: Upstream may have renamed `verl.utils.hdfs_io` → `verl.utils.fs`, moved `verl.utils.reward_score.math`, or restructured `verl.trainer.main_ppo`. Every reference must resolve.
**Approach**: Enumerate the set of touch-points (already done: 7 preprocessing scripts, 1 training script, the Hydra arg keys in that script). For each, verify against the pinned upstream version. Where an upstream rename is in effect, update the local reference in the smallest possible diff. Capture the audit result as a short table inside this design doc when implementation begins (or in tasks.md).

### Decision 6: README is the single source of truth for install commands
**Addresses**: UC1-S2, UC1-S3
**Rationale**: Today the README and `requirements.txt` independently describe install steps; if they drift, the fresh-installer experience breaks.
**Approach**: After updating `requirements.txt`, rewrite the README "Installation" section so the commands shown match the pins in `requirements.txt`. The OLD_README is left untouched (it's an archived doc).

### Decision 7: One smoke test gates the change
**Addresses**: UC3-E3a, UC3-E4a, plus implicit verification of UC2-S* and UC3-S*
**Rationale**: We cannot prove parity numerically, but we can prove the documented researcher path runs end-to-end on the new stack.
**Approach**: The smoke run is `bash scripts/train_tiny_zero.sh` with the small Qwen2.5-0.5B base model from the README's "Single GPU" path, training for a small number of steps (`trainer.total_epochs=1` plus a low `data.train_batch_size`). Success criteria: training loop enters and reaches the first checkpoint save without crashing. The smoke run is the human-executed gate before this change ships; it is not yet automated CI.

### Decision 8: Patches are gated on a written justification
**Addresses**: UC4-E3b
**Rationale**: A patch left in the tree without explanation will rot.
**Approach**: For each file in `patches/`, attempt to determine whether it is still needed. If yes, prepend a header comment naming the upstream version it targets, the upstream issue/PR it tracks, and a deletion checklist. If no, delete the file.

## Risks / Trade-offs

- **R1: Pinned upstream version is stale within months.** → Decision 4's clean packaging shape makes a future bump cheap (one `requirements.txt` line, one smoke test).
- **R2: Upstream veRL deletes or moves a `verl.utils.*` symbol used by preprocessing.** → Decision 5's audit catches it during this change; future bumps catch it during the smoke run (Decision 7).
- **R3: vLLM upper-bound lift forces a torch / CUDA bump that breaks the README's "for < $30" hardware story.** → Document the hardware/CUDA matrix as a comment in `requirements.txt` (Decision 1). If the gap is large, leave the README's hardware story intact and pin a slightly older upstream veRL release that still works on older CUDA.
- **R4: `patches/megatron_v4.patch` represents a bespoke fix that's never been upstreamed.** → Decision 8 forces explicit justification; if the maintainer can't recall why the patch exists, that's a strong signal to delete it.
- **R5: Numerical drift surprises a researcher reading the wandb log linked in the README.** → Acknowledge in the README that the published wandb run was on vendored verl 0.1; new runs may differ.
- **R6: Removing `pyproject.toml`'s `name = "verl"` could break some user's existing local install of the fork.** → No backward-compat shim. The README deprecation notice already warns users; any installer hitting an error gets a clear pip resolution failure rather than a silent regression.

## Migration Plan

This is a single-PR change, executed in this order so that each commit is mechanically reviewable and revertible:

1. Audit (Decision 5) — produce the import/entrypoint table; commit the table inside the change folder if useful, but no code changes yet.
2. Update `requirements.txt`: add `verl==<chosen-version>`, lift `vllm`/`tensordict`/`transformers` bounds, add the rationale comment block (Decisions 1, 3).
3. Update `pyproject.toml` and delete `setup.py` (Decision 4). Verify `pip install -r requirements.txt` succeeds in a clean env.
4. Delete the vendored `verl/` directory in its own commit (Decision 2).
5. Patch any preprocessing or training-script references that the audit flagged as renamed (Decision 5). One commit per file changed.
6. Re-evaluate `patches/` contents (Decision 8). One commit per patch added/removed/annotated.
7. Update the README install section (Decision 6).
8. Run the smoke test (Decision 7). On success, the change is ready to ship.

**Rollback strategy:** Each step above is its own commit. If the smoke test fails at step 8, the failure narrows to the most recent commit, and `git revert` is sufficient. If the entire change needs to be backed out, reverting the merge commit restores the vendored `verl/` and the old pins.

## Open Questions

- **OQ1: What is the target upstream veRL version?** This requires a quick check of upstream's release notes against the entrypoints we use. Resolved during step 1 of the migration plan.
- **OQ2: Is `patches/megatron_v4.patch` still meaningful?** Cannot be answered without reading the patch and comparing to upstream. Resolved during step 6.
- **OQ3: Do we drop `pyproject.toml` entirely, or keep an empty `[build-system]`?** Recommendation: keep a minimal `pyproject.toml` so editor tooling (black, ruff) still has a project root marker. Final call deferred to implementation.
- **OQ4: Should the README hardware story be revisited if upstream forces a CUDA bump?** Decision deferred until we know the actual upstream torch/CUDA matrix.
