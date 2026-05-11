## Implementation Overview
This task list implements the `switch-to-upstream-verl` change.
See `usecases.md` "Use Case Traceability Mapping" section for the complete list of use case steps.
Each task below indicates which use case step(s) it implements.

The order below matches the migration plan in `design.md`. Each numbered section corresponds to one logical commit; finish a section before moving to the next.

## 1. Audit current `verl.*` touch-points

- [x] 1.1 Enumerate every `from verl.*` / `import verl` site in `examples/` and write the resulting (file, import) pairs into a working note inside this change folder (e.g., `audit.md`) (Addresses: UC2-S2, UC2-E2a, UC2-E2b)
- [x] 1.2 Enumerate every `python -m verl.*` invocation and every Hydra `key=value` argument used in `scripts/train_tiny_zero.sh` and add to the audit note (Addresses: UC3-S2, UC3-E2a, UC3-E2b)
- [x] 1.3 For each entry in the audit, look up the symbol/entrypoint/key in the candidate upstream veRL release; mark each as `unchanged`, `renamed → <new>`, or `removed` (Addresses: UC2-E2a, UC2-E2b, UC3-E2a, UC3-E2b)
- [x] 1.4 Pick the upstream veRL version that minimizes `removed` entries and is compatible with a torch / vLLM / CUDA combination we can install; record the choice plus the matrix in the audit note (Addresses: UC1-S3, UC1-E3a)

> Audit completed 2026-05-10; results in `audit.md`. Recommended pin: `verl==0.7.1`. All TinyZero touch-points (entrypoint, Hydra keys, hdfs_io util) are present on upstream; four batch-size keys are deprecated but still accepted. Scope expanded by user decision: delete vendored-upstream examples (see Group 4b below).

## 2. Update dependency pins

- [x] 2.1 Add `verl==<chosen-version>` to `requirements.txt` with a brief rationale comment naming the matching torch/vLLM/CUDA matrix (Addresses: UC1-S3, UC1-E3a) — pinned `verl==0.7.1`; matrix recorded in comment block
- [x] 2.2 Lift the `vllm<=0.6.3`, `tensordict<0.6`, `transformers<4.48` upper bounds in `requirements.txt` to whatever upstream veRL accepts; remove redundant bounds entirely (Addresses: UC1-S4, UC1-E4a) — guarded by `tests/sanity/test_pins.py` (4/4 passing)
- [ ] 2.3 In a clean Python env, run `pip install -r requirements.txt` and confirm pip resolves the closure with no conflicts; if it fails, narrow the conflict and adjust pins (Addresses: UC1-S4, UC1-E4a)

## 3. Repackage the repo as scripts-only

- [x] 3.1 Rewrite `pyproject.toml` to drop the `[project] name = "verl"` block and the dynamic version pointer to `verl/version/version`; keep only what tooling needs (Addresses: UC1-S5, UC4-S2) — guarded by `tests/sanity/test_repo_layout.py::test_pyproject_does_not_declare_verl_package`
- [x] 3.2 Delete `setup.py` (Addresses: UC1-S5) — guarded by `test_repo_layout.py::test_setup_py_gone`
- [ ] 3.3 In a clean env, confirm `pip install -r requirements.txt` still installs everything needed and that `python -c "import verl; print(verl.__file__)"` prints a site-packages path, not a repo path (Addresses: UC1-S5)

## 4. Remove the vendored verl/ tree

- [x] 4.1 `git rm -r verl/` and commit (Addresses: UC1-S5) — guarded by `test_repo_layout.py::test_vendored_verl_directory_gone`
- [x] 4.2 Confirm no remaining references to the vendored `verl/version/version` file exist anywhere in the repo (Addresses: UC1-S5) — guarded by `test_repo_layout.py::test_pyproject_does_not_declare_verl_package`

## 4b. Delete vendored-upstream example scripts and notebooks

These were vendored along with the verl 0.1 snapshot and are not used by the TinyZero countdown/multiplication path. User confirmed (2026-05-10) they should be deleted.

- [x] 4b.1 `git rm -r examples/split_placement/` (Addresses: scope cleanup)
- [x] 4b.2 `git rm -r examples/ppo_trainer/` — 12 .sh scripts plus `verl_getting_started.ipynb` (Addresses: scope cleanup)
- [x] 4b.3 `git rm -r examples/grpo_trainer/` — 4 .sh scripts (Addresses: scope cleanup)
- [x] 4b.4 `git rm -r examples/sft/` (Addresses: scope cleanup)
- [x] 4b.5 `git rm -r examples/ray/` — `tutorial.ipynb` (Addresses: scope cleanup)
- [x] 4b.6 `git rm -r examples/generation/` (Addresses: scope cleanup)
- [x] 4b.7 `git rm` the four vendored data-prep scripts: `examples/data_preprocess/arth.py`, `gsm8k.py`, `full_hh_rlhf.py`, `math_dataset.py` (Addresses: scope cleanup)
- [x] 4b.8 Confirm `examples/data_preprocess/` still contains `countdown.py`, `multiply.py`, `hellaswag.py` and nothing else (Addresses: scope cleanup) — guarded by `test_repo_layout.py::test_tinyzero_data_preprocess_scripts_kept`

> Additional cleanup not in original tasks.md: deleted vendored upstream test suite (`tests/{e2e,gpu_utility,model,ray,rollout,utility,verl}/`, `tests/__init__.py`, `tests/sanity/{check_license.py,test_import.py}`). Reason: every file in those dirs imported verl internals and would fail to collect once `verl/` was removed. `tests/sanity/` now contains only the two assertion files added for this change: `test_pins.py` and `test_repo_layout.py`. Guarded by `test_repo_layout.py::test_vendored_tests_gone`.

## 5. Patch any renamed references in scripts and examples

For each entry from the audit (1.3) flagged as `renamed`:

- [x] 5.1 Update import paths in any flagged file under `examples/data_preprocess/` so it imports from the new upstream path (Addresses: UC2-S2, UC2-E2a, UC2-E2b) — no-op: per audit, `verl.utils.hdfs_io` is unchanged on upstream 0.7.1
- [x] 5.2 Update the `python -m verl.<module>` entrypoint in `scripts/train_tiny_zero.sh` if upstream renamed `main_ppo` (Addresses: UC3-S2, UC3-E2a) — no-op: `verl.trainer.main_ppo` is unchanged on upstream 0.7.1 (guarded by `test_train_script.py::test_entrypoint_is_main_ppo`)
- [x] 5.3 Update any renamed Hydra config keys in `scripts/train_tiny_zero.sh` to match the upstream schema (Addresses: UC3-E2b) — migrated 4 deprecated batch-size keys to `_per_gpu` suffix (guarded by 4 tests in `test_train_script.py`)
- [x] 5.4 For each updated file, run `python -c "import <module>"` (or `bash -n` on the shell script) as a quick syntactic check (Addresses: UC2-S2, UC3-S2) — `bash -n scripts/train_tiny_zero.sh` passes

## 6. Re-evaluate `patches/`

- [x] 6.1 Open `patches/megatron_v4.patch` and identify what fix it carries and what upstream code it targets (Addresses: UC4-E3b) — patch targets NVIDIA Megatron-LM (not verl) for verl's megatron training backend
- [x] 6.2 Check whether the same fix is already present in the chosen upstream veRL version (Addresses: UC4-E3b) — N/A: the patch is consumed only by the megatron backend, which TinyZero countdown training (FSDP backend) does not use
- [x] 6.3 If the fix is upstream: delete the patch file. If still needed: prepend a header comment with the upstream version targeted, the issue/PR link, and a "remove when" condition (Addresses: UC4-E3b) — deleted (user-confirmed 2026-05-10); `patches/` directory removed

## 7. Sync the README

- [x] 7.1 Replace the README's `pip install -e .` step with `pip install -r requirements.txt` (or `pip install verl==<version>` plus `pip install -r requirements.txt`), so it reflects the post-change install path (Addresses: UC1-S2, UC1-S3) — guarded by `test_readme.py::test_readme_does_not_instruct_local_verl_install`
- [x] 7.2 Update the version pins shown in the README to match `requirements.txt` (Addresses: UC1-S2) — Python bumped to 3.10; verl/vllm pins removed from inline shell (pulled via `pip install -r requirements.txt`); guarded by `test_readme.py` (4 tests)
- [x] 7.3 Add a short note under "Citation" or near the wandb link clarifying that the linked wandb run was produced against the original vendored veRL 0.1 stack and that fresh runs may differ numerically (Addresses: UC3-S6 — context preservation) — note added in the install section

## 8. Smoke test the new stack

- [ ] 8.1 In a clean conda env, follow the rewritten README install steps end-to-end on a target machine (Addresses: UC1-S1, UC1-S2, UC1-S3, UC1-S4, UC1-S5)
- [ ] 8.2 Run `python ./examples/data_preprocess/countdown.py --local_dir <tmp>` and confirm `train.parquet` and `test.parquet` are produced without `ImportError` (Addresses: UC2-S1, UC2-S2, UC2-S3, UC2-S4, UC2-S5)
- [ ] 8.3 Run `bash ./scripts/train_tiny_zero.sh` with the README's "Single GPU" configuration (Qwen2.5-0.5B base) and `trainer.total_epochs=1`, plus a small batch size, until the first checkpoint is saved (Addresses: UC3-S1, UC3-S2, UC3-S3, UC3-S4, UC3-S5)
- [ ] 8.4 Verify the documented OOM mitigations still work: rerun the same smoke command with `critic.model.enable_gradient_checkpointing=True` and a lowered `actor_rollout_ref.rollout.gpu_memory_utilization=0.2`; confirm Hydra accepts both overrides (Addresses: UC3-E3a, UC3-E4a)
- [ ] 8.5 Confirm a wandb run was created and contains training-step records (Addresses: UC3-S6)

## 9. Final hand-off

- [ ] 9.1 Update the change folder's audit note (`audit.md`) with the as-shipped resolutions for any open questions in `design.md` (Addresses: meta — supports UC4-S1)
- [ ] 9.2 Confirm the only files modified outside this change folder are: `requirements.txt`, `pyproject.toml`, `setup.py` (deleted), `verl/` (deleted), `README.md`, possibly individual files in `examples/` and `scripts/`, and possibly `patches/` (Addresses: UC4-S2 — establishes the "single-file bump" baseline for future maintainers)
