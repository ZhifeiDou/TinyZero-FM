# Audit: switch-to-upstream-verl

Generated: 2026-05-10
Audit method: ripgrep across `examples/` and `scripts/` + WebFetch of `github.com/volcengine/verl/tree/v0.7.1`.

## 0. In-scope vs. out-of-scope

User decision (recorded during TDD execution): the vendored-upstream example scripts and notebooks (`examples/split_placement/`, `examples/ppo_trainer/`, `examples/grpo_trainer/`, `examples/sft/`, `examples/ray/`, `examples/generation/`, the `verl_getting_started.ipynb`, and the non-TinyZero data-prep scripts: `arth.py`, `gsm8k.py`, `full_hh_rlhf.py`, `math_dataset.py`) will be **deleted** rather than ported. They were vendored along with the verl 0.1 snapshot and are not used by the TinyZero countdown/multiplication path.

| File / dir | Disposition |
|---|---|
| `verl/` (vendored package) | **Delete** |
| `setup.py` | **Delete** |
| `pyproject.toml` (`name = "verl"` block) | **Rewrite** (drop the project block) |
| `examples/data_preprocess/countdown.py` | **Keep & verify** |
| `examples/data_preprocess/multiply.py` | **Keep & verify** |
| `examples/data_preprocess/hellaswag.py` | **Keep & verify** (TinyZero-style, contains "TinyZero" markers) |
| `examples/data_preprocess/arth.py` | **Delete** (vendored upstream) |
| `examples/data_preprocess/gsm8k.py` | **Delete** (vendored upstream) |
| `examples/data_preprocess/full_hh_rlhf.py` | **Delete** (vendored upstream) |
| `examples/data_preprocess/math_dataset.py` | **Delete** (vendored upstream) |
| `examples/split_placement/` | **Delete** (vendored upstream, 2 files) |
| `examples/ppo_trainer/` | **Delete** (12 .sh scripts + notebook) |
| `examples/grpo_trainer/` | **Delete** (4 .sh scripts) |
| `examples/sft/` | **Delete** (vendored upstream) |
| `examples/ray/` | **Delete** (tutorial.ipynb) |
| `examples/generation/` | **Delete** (vendored upstream) |
| `scripts/train_tiny_zero.sh` | **Keep & verify** |
| `scripts/format.sh` | **Keep** (not verl-coupled) |
| `patches/megatron_v4.patch` | **Re-evaluate** (Task 6.x) |
| `requirements.txt` | **Edit** (Task 2.x) |
| `README.md` | **Edit** (Task 7.x) |

## 1. Python `from verl.*` imports — in-scope only

Only files marked **Keep & verify** above are listed.

| File:line | Import | Upstream status (v0.7.1) |
|---|---|---|
| `examples/data_preprocess/countdown.py:11` | `from verl.utils.hdfs_io import copy, makedirs` | **unchanged** — `verl/utils/hdfs_io.py` exists |
| `examples/data_preprocess/multiply.py:22` | `from verl.utils.hdfs_io import copy, makedirs` | **unchanged** — same |
| `examples/data_preprocess/hellaswag.py:23` | `from verl.utils.hdfs_io import copy, makedirs` | **unchanged** — same |

No code edits required in any kept Python file. Verification will be `python -c "from verl.utils.hdfs_io import copy, makedirs"` against an installed upstream verl.

## 2. Shell entrypoint — `scripts/train_tiny_zero.sh`

```
python3 -m verl.trainer.main_ppo
```

| Element | Upstream status (v0.7.1) |
|---|---|
| `verl.trainer.main_ppo` module | **unchanged** — `verl/trainer/main_ppo.py` exists |

### Hydra `key=value` arguments

Looked up against `verl/trainer/config/{ppo_trainer,actor/actor,critic/critic,rollout/rollout,model/hf_model,data/legacy_data}.yaml` on v0.7.1.

| Hydra key | Status |
|---|---|
| `data.train_files` | unchanged |
| `data.val_files` | unchanged |
| `data.train_batch_size` | unchanged |
| `data.val_batch_size` | unchanged |
| `data.max_prompt_length` | unchanged |
| `data.max_response_length` | unchanged |
| `actor_rollout_ref.model.path` | unchanged |
| `actor_rollout_ref.model.use_remove_padding` | unchanged |
| `actor_rollout_ref.actor.use_dynamic_bsz` | unchanged |
| `actor_rollout_ref.actor.optim.lr` | unchanged |
| `actor_rollout_ref.actor.ppo_mini_batch_size` | unchanged |
| `actor_rollout_ref.actor.ppo_micro_batch_size` | **deprecated → `..._per_gpu`** (still accepted, prints warning) |
| `actor_rollout_ref.rollout.log_prob_micro_batch_size` | **deprecated → `..._per_gpu`** (still accepted, prints warning) |
| `actor_rollout_ref.rollout.tensor_model_parallel_size` | unchanged |
| `actor_rollout_ref.rollout.gpu_memory_utilization` | unchanged |
| `actor_rollout_ref.ref.log_prob_micro_batch_size` | **deprecated → `..._per_gpu`** (assumed; mirrors actor) |
| `critic.optim.lr` | unchanged |
| `critic.model.path` | unchanged |
| `critic.model.enable_gradient_checkpointing` | unchanged (in `model/hf_model.yaml`) |
| `critic.ppo_micro_batch_size` | **deprecated → `..._per_gpu`** (still accepted) |
| `algorithm.kl_ctrl.kl_coef` | unchanged |
| `+trainer.val_before_train` | unchanged |
| `trainer.logger` | unchanged |
| `trainer.default_hdfs_dir` | unchanged |
| `trainer.n_gpus_per_node` | unchanged |
| `trainer.nnodes` | unchanged |
| `trainer.save_freq` | unchanged |
| `trainer.test_freq` | unchanged |
| `trainer.project_name` | unchanged |
| `trainer.experiment_name` | unchanged |
| `trainer.total_epochs` | unchanged |

**Net:** the script will run as-is on verl 0.7.1, with deprecation warnings on the four `ppo_micro_batch_size` / `log_prob_micro_batch_size` keys. Migration to the `_per_gpu` suffix is recommended but optional for this change. Decision recorded under Task 5.3 below.

## 3. Recommended upstream pin

**Recommended: `verl==0.7.1`** (the current latest stable release as of 2026-05).

### Compatibility matrix (from upstream `pyproject.toml` + extras)

| Component | Upstream constraint | Current TinyZero pin | Action |
|---|---|---|---|
| Python | ≥ 3.10 | 3.9 (README only) | **Bump README to `python=3.10`** |
| ray | ≥ 2.41.0 | unbounded in `requirements.txt` | OK; pip will pull a compatible version |
| vllm | ≤ 0.12.0, ≥ 0.8.5 (vllm extra) | `<= 0.6.3` | **Lift to `>=0.8.5,<=0.12.0`** |
| tensordict | ≤ 0.10.0, ≥ 0.8.0 (excluding 0.9.0) | `< 0.6` | **Lift to `>=0.8.0,<=0.10.0,!=0.9.0`** |
| transformers | unspecified in core | `< 4.48` | **Drop the upper bound** (let verl/upstream pick) |
| torch | not version-pinned by verl core | `2.4.0` (in README) | **Bump to a 2.x version compatible with vllm 0.8.5+** (suggested: 2.6+; final pick depends on installer's CUDA) |
| flash-attn | optional (gpu extra) | unbounded | OK |

### Why 0.7.1 (not 0.6.x)
- All TinyZero touch-points (entrypoint module, Hydra keys, hdfs_io util) are still present.
- 0.7.1 carries vllm 0.17 / SGLang 0.5.9 support and async trainer refactors that explicitly target the kind of OOM/throughput issues that motivated this change (the original `Fix Ray OOM` commit `96b4d57`).
- Pinning the latest stable means future bumps are smaller diffs.

### Risk
- Python ≥ 3.10 forces a README rewrite to `python=3.10`. Older "for < $30" hardware that runs old CUDA may be incompatible with vllm 0.8.5+. We accept this; the alternative is staying on a stack with the bugs the user already reported.

## 4. patches/

Single file: `patches/megatron_v4.patch`. Not yet inspected against v0.7.1 — handled in Task 6.x of `tasks.md`.

## 5. Open questions resolved by this audit

- **OQ1 (target verl version)** → 0.7.1 (recommended; user confirms before requirements.txt edits).
- **OQ2 (megatron patch)** → still open; will be resolved in Task 6 by reading the patch and comparing against upstream's megatron path on 0.7.1.
- **OQ3 (pyproject.toml fate)** → keep a minimal stub (no `[project]` block) for tooling; record decision in Task 3.1.
- **OQ4 (CUDA/hardware story)** → vllm ≥ 0.8.5 forces a more recent CUDA than the original "for < $30" run. Document in `requirements.txt` comments and the README; do not block on it.
