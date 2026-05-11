## Test Plan: switch-to-upstream-verl

Generated: 2026-05-10
Source: `test-report.md`

Coverage in CI is 17/24 (71%) of testable requirements. The remaining 7 are gated on a real environment (clean conda env + installed upstream verl 0.7.1; the last 3 also need a GPU and the Qwen2.5-0.5B base model). They map to the hard-skipped stubs under `tests/env/`. Each entry below describes the manual procedure.

### Summary

| ID | UC Step(s) | Reason | Tool |
|----|------------|--------|------|
| TP-1 | UC1-S4, UC1-E4a, UC4-E2a | ENV | conda + pip |
| TP-2 | UC1-S5 (integration) | ENV | python REPL |
| TP-3 | UC2-S2, UC2-E2a | ENV | python REPL |
| TP-4 | UC3-S2 (integration), UC3-E2a | ENV | python -m |
| TP-5 | UC3 full flow, UC3-E2b (integration) | ENV (GPU + base model) | bash |
| TP-6 | UC3-E3a | ENV (GPU + base model) | bash |
| TP-7 | UC3-E4a | ENV (GPU + base model) | bash |

Each TP corresponds to flipping one or more `@pytest.mark.skip` markers under `tests/env/` once the procedure succeeds — or simply ticking the matching checkbox in `tasks.md` Group 8.

---

## TP-1: UC1-S4 / UC1-E4a / UC4-E2a — pip resolves `requirements.txt` cleanly

**Blocking reason**: ENV — requires a clean conda environment where nothing is pre-installed. Cannot run reliably inside the developer's existing env.
**Recommended tool**: `conda` + `pip`

**Preconditions**
- Working `conda` install
- Network access to PyPI
- A target CUDA toolchain that the chosen torch / vllm wheels support

**Test Steps**
1. `conda create -n tinyzero-fm-smoke python=3.10 -y`
2. `conda activate tinyzero-fm-smoke`
3. `pip install -r requirements.txt`

**Expected Result**
- `pip` resolves all dependencies without printing `ERROR: Cannot install ...` or `ResolutionImpossible`.
- The final installed set includes `verl==0.7.1`, `vllm>=0.8.5,<=0.12.0`, `tensordict>=0.8.0,<=0.10.0,!=0.9.0`, `ray>=2.41.0`.
- `pip check` exits 0.

**Failure indicators**
- `ResolutionImpossible: ...` — a transitive pin in `requirements.txt` conflicts with upstream verl. Narrow with `pip install verl==0.7.1` alone, then add the next pin, and so on. Update `requirements.txt` to remove the conflicting bound and re-run the suite (`test_pins.py` will catch any pin that drifts off the verl-required range).
- A wheel that doesn't exist for your Python / CUDA — bump the matrix block at the top of `requirements.txt` or pick an older verl pin.

**Automation path**
Once it passes once, remove `@pytest.mark.skip` from `tests/env/test_installed_verl.py::test_pip_resolves_requirements_txt_in_clean_env` to keep it running locally going forward (or gate it behind `pytest --run-env`).

---

## TP-2: UC1-S5 — `import verl` resolves to upstream, not the repo

**Blocking reason**: ENV — needs the upstream `verl` package installed.
**Recommended tool**: python REPL

**Preconditions**
- TP-1 succeeded; `verl` is installed in the active environment.

**Test Steps**
1. `cd <repo root>`
2. `python -c "import verl; print(verl.__file__)"`

**Expected Result**
- The printed path contains `site-packages` (e.g., `.../tinyzero-fm-smoke/Lib/site-packages/verl/__init__.py` or `.../envs/.../site-packages/...`).
- The printed path does **not** contain the absolute path to this repository.

**Failure indicators**
- Path points inside the repo — means a vendored `verl/` directory has reappeared (re-run `test_repo_layout.py::test_vendored_verl_directory_gone`) or `PYTHONPATH` is pointing the wrong way.

**Automation path**
Remove the skip on `tests/env/test_installed_verl.py::test_import_verl_resolves_to_site_packages`.

---

## TP-3: UC2-S2 / UC2-E2a — countdown preprocessing imports succeed

**Blocking reason**: ENV — `countdown.py` does `from verl.utils.hdfs_io import copy, makedirs`, which only resolves with verl installed.
**Recommended tool**: python

**Preconditions**
- TP-1 succeeded.

**Test Steps**
1. `python -c "from verl.utils.hdfs_io import copy, makedirs; print('ok')"`
2. (Optional, fuller check) `python ./examples/data_preprocess/countdown.py --local_dir /tmp/td_smoke`

**Expected Result**
- Step 1 prints `ok` with no traceback.
- Step 2 produces `/tmp/td_smoke/train.parquet` and `/tmp/td_smoke/test.parquet`.

**Failure indicators**
- `ImportError: cannot import name 'copy' from 'verl.utils.hdfs_io'` — upstream renamed the symbol; audit again and update `countdown.py`'s import line.
- `ModuleNotFoundError: No module named 'verl.utils.hdfs_io'` — module was relocated; same fix path.

**Automation path**
Remove the skip on `tests/env/test_installed_verl.py::test_countdown_preprocessing_imports_succeed`.

---

## TP-4: UC3-S2 / UC3-E2a — `python -m verl.trainer.main_ppo` is importable

**Blocking reason**: ENV — needs upstream verl.
**Recommended tool**: python -m

**Preconditions**
- TP-1 succeeded.

**Test Steps**
1. `python -m verl.trainer.main_ppo --help`

**Expected Result**
- Exits 0.
- Prints Hydra's help banner (or verl's own help) without `ModuleNotFoundError`.

**Failure indicators**
- `No module named verl.trainer.main_ppo` — upstream renamed the entrypoint; update `scripts/train_tiny_zero.sh` and rerun.

**Automation path**
Remove the skip on `tests/env/test_installed_verl.py::test_main_ppo_entrypoint_is_importable`.

---

## TP-5: UC3 full flow / UC3-E2b (runtime) — smoke training to first checkpoint

**Blocking reason**: ENV — requires a GPU and the Qwen2.5-0.5B base model on disk.
**Recommended tool**: bash

**Preconditions**
- TP-1, TP-3, TP-4 all green.
- Qwen2.5-0.5B base model downloaded (`huggingface-cli download Qwen/Qwen2.5-0.5B`).
- `nvidia-smi` shows at least 1 working GPU with enough VRAM (≈ 24 GB recommended for the small model; lower works with TP-6 / TP-7 mitigations).
- Countdown parquet files from TP-3 step 2.

**Test Steps**
1. `export N_GPUS=1`
2. `export BASE_MODEL=<absolute path to Qwen2.5-0.5B>`
3. `export DATA_DIR=/tmp/td_smoke`
4. `export ROLLOUT_TP_SIZE=1`
5. `export EXPERIMENT_NAME=smoke-switch-to-upstream-verl`
6. `export VLLM_ATTENTION_BACKEND=XFORMERS`
7. Edit the last line of `scripts/train_tiny_zero.sh` temporarily: `trainer.total_epochs=15` → `trainer.total_epochs=1`, and lower `trainer.save_freq=100` → `trainer.save_freq=10` so the run reaches a checkpoint quickly. (Revert when done.)
8. `bash ./scripts/train_tiny_zero.sh`

**Expected Result**
- No Hydra `Could not override` or `Key not in struct` errors at startup.
- The training loop enters PPO step 1 (wandb logs at least one step's worth of metrics).
- At least one checkpoint is written under the configured save path before the run ends.

**Failure indicators**
- `Could not override 'actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu'` or similar — the audit's classification of that key as "deprecated → renamed" is wrong on the pinned verl version; revisit the audit.
- `CUDA out of memory` during model load — proceed to TP-6 to validate gradient-checkpointing mitigation.
- `CUDA out of memory` during rollout — proceed to TP-7 to validate `gpu_memory_utilization` mitigation.
- Process hangs at Ray initialization — confirm `ray>=2.41.0` is installed and ports aren't blocked.

**Automation path**
Remove the skip on `tests/env/test_smoke_training.py::test_training_launches_without_unknown_key_errors`. The test body still raises (placeholder); replace it with whatever signal you trust (e.g., a wandb run-id assertion or a "checkpoint X exists" assertion against the configured save path).

---

## TP-6: UC3-E3a — `critic.model.enable_gradient_checkpointing=True` accepted

**Blocking reason**: ENV — same as TP-5.

**Preconditions**
- TP-5 succeeded or is the parent test you're now stressing.

**Test Steps**
1. Same env setup as TP-5 (steps 1–7).
2. Run training with the override appended: `bash ./scripts/train_tiny_zero.sh critic.model.enable_gradient_checkpointing=True`
   (Or modify `train_tiny_zero.sh` to insert the override on its own line.)

**Expected Result**
- Hydra accepts the override without `Could not override` or `Key not in struct`.
- The critic worker logs indicate gradient checkpointing is enabled (search wandb / stdout for "gradient_checkpointing" or look for the per-step memory footprint dropping vs TP-5).

**Failure indicators**
- Hydra rejects the key — upstream moved `enable_gradient_checkpointing` outside `critic.model.*`. Re-audit `verl/trainer/config/model/hf_model.yaml` against the actual installed version and update the README's documented mitigation.

**Automation path**
Remove the skip on `test_gradient_checkpointing_override_accepted`. Test body should be replaced with a real assertion (parse wandb or stdout).

---

## TP-7: UC3-E4a — `actor_rollout_ref.rollout.gpu_memory_utilization` accepted

**Blocking reason**: ENV — same as TP-5.

**Preconditions**
- TP-5 succeeded.

**Test Steps**
1. Same env setup as TP-5.
2. `bash ./scripts/train_tiny_zero.sh actor_rollout_ref.rollout.gpu_memory_utilization=0.2`

**Expected Result**
- Hydra accepts the override.
- vLLM rollout worker initializes with the lower utilization (visible in worker startup logs, e.g., "Memory profiling determined... 0.2 of GPU memory").

**Failure indicators**
- Hydra rejects the key — upstream renamed; re-audit `verl/trainer/config/rollout/rollout.yaml` and update the README.
- vLLM ignores the override silently — this is an upstream bug; file with the verl project.

**Automation path**
Remove the skip on `test_gpu_memory_utilization_override_accepted`. Replace its body with a stdout-grep assertion on the vLLM init log.

---

## How to Run These Tests

For **ENV** tests (TP-1 … TP-4): work in a freshly-created conda env. Follow the steps top-to-bottom; each successive TP assumes its predecessors passed.

For **ENV (GPU + base model)** tests (TP-5 … TP-7): the GPU and downloaded base model are the rate-limiters. Run TP-5 once to confirm the pipeline. TP-6 and TP-7 piggyback on the same training command with one extra override each.

When all 7 pass:
1. Tick the corresponding boxes in `tasks.md` Group 8.
2. Optionally remove the `@pytest.mark.skip` markers in `tests/env/*` and replace each test body with a real assertion that captures what you observed (run-id, log line, exit code). This converts the manual gate into a permanent regression check for the next maintainer.
