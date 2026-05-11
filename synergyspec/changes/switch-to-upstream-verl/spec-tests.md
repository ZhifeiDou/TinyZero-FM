# Spec-Test Mapping: switch-to-upstream-verl
Generated: 2026-05-10

## Use Case ID Mapping

| Use Case | Title |
|----------|-------|
| UC1 | Install TinyZero-FM environment |
| UC2 | Generate training data |
| UC3 | Train a TinyZero model |
| UC4 | Inherit upstream improvement |

## PBT Decision

Property-based testing is **intentionally omitted** for this change.

Every spec scenario is a structural invariant over repo state (e.g., "WHEN inspector reads requirements.txt, THEN verl pin is present") with no parameterizable input space. Hypothesis would either run the same single assertion repeatedly, or generate random inputs that the test ignores — pure ceremony, no coverage gain. The `hypothesis` package is not introduced as a dependency. If a future change adds algorithmic code (parsers, data structures), PBT can be revisited then.

User-confirmed (2026-05-10).

## Requirement Traceability Matrix

| ID | Requirement | Type | Test Type | Test Case | Status |
|----|-------------|------|-----------|-----------|--------|
| UC1 | Install env — full flow | Flow | Integration | `tests/env/test_installed_verl.py::test_import_verl_resolves_to_site_packages` | ⚠️ skipped (Phase E) |
| UC1-S1 | conda env creation | Step | — | — | ❌ out-of-system (user action) |
| UC1-S2 | install torch + vllm at documented pins | Step | Unit | `tests/sanity/test_readme.py::test_readme_python_version_at_least_3_10`, `::test_readme_does_not_pin_obsolete_vllm` | ✅ |
| UC1-S3 | install ray + upstream verl | Step | Unit | `tests/sanity/test_pins.py::test_verl_is_pinned_exactly` | ✅ |
| UC1-S4 | install non-verl deps | Step | Integration | `tests/env/test_installed_verl.py::test_pip_resolves_requirements_txt_in_clean_env` | ⚠️ skipped (Phase E) |
| UC1-S5 | `import verl` resolves to site-packages | Step | Integration | `tests/env/test_installed_verl.py::test_import_verl_resolves_to_site_packages` | ⚠️ skipped (Phase E) |
| UC1-S5 | (cont) repo no longer ships verl | Step | Unit | `tests/sanity/test_repo_layout.py::test_vendored_verl_directory_gone`, `::test_setup_py_gone`, `::test_pyproject_does_not_declare_verl_package` | ✅ |
| UC1-E3a | pinned upstream incompatible with installed Python/CUDA | Extension | — | — | ❌ out-of-system (compat matrix documented in `audit.md` and `requirements.txt` comment block) |
| UC1-E4a | transitive pin conflict | Extension | Integration | `tests/env/test_installed_verl.py::test_pip_resolves_requirements_txt_in_clean_env` | ⚠️ skipped (Phase E) |
| UC2 | Generate data — full flow | Flow | Integration | `tests/env/test_installed_verl.py::test_countdown_preprocessing_imports_succeed` | ⚠️ skipped (Phase E) |
| UC2-S1 | invoke countdown preprocessing | Step | — | — | ❌ user action |
| UC2-S2 | script imports `verl.utils.hdfs_io` | Step | Integration | `tests/env/test_installed_verl.py::test_countdown_preprocessing_imports_succeed` | ⚠️ skipped (Phase E) |
| UC2-S3 | dataset generation | Step | — | — | ❌ owned by countdown.py / upstream |
| UC2-S4 | write parquet files | Step | — | — | ❌ owned by countdown.py / upstream |
| UC2-S5 | report completion | Step | — | — | ❌ owned by countdown.py |
| UC2-E2a | upstream renamed/removed `verl.utils.hdfs_io` | Extension | Integration | `tests/env/test_installed_verl.py::test_countdown_preprocessing_imports_succeed` | ⚠️ skipped (Phase E) |
| UC3 | Train — full flow | Flow | Integration | `tests/env/test_smoke_training.py::test_training_launches_without_unknown_key_errors` | ⚠️ skipped (Phase E, GPU) |
| UC3-S1 | launch training script | Step | — | — | ❌ user action |
| UC3-S2 | resolve `verl.trainer.main_ppo` | Step | Unit | `tests/sanity/test_train_script.py::test_entrypoint_is_main_ppo` | ✅ |
| UC3-S2 | (cont) entrypoint importable under upstream | Step | Integration | `tests/env/test_installed_verl.py::test_main_ppo_entrypoint_is_importable` | ⚠️ skipped (Phase E) |
| UC3-S3 | load model, start Ray, start workers | Step | — | — | ❌ owned by upstream verl |
| UC3-S4 | run PPO updates, log to wandb | Step | — | — | ❌ owned by upstream verl |
| UC3-S5 | save checkpoints | Step | — | — | ❌ owned by upstream verl |
| UC3-S6 | observe training progress | Step | — | — | ❌ user observation |
| UC3-E2a | upstream renamed `main_ppo` | Extension | Integration | `tests/env/test_installed_verl.py::test_main_ppo_entrypoint_is_importable` | ⚠️ skipped (Phase E) |
| UC3-E2b | upstream changed Hydra config keys | Extension | Unit | `tests/sanity/test_train_script.py::test_no_deprecated_actor_ppo_micro_batch_size`, `::test_no_deprecated_rollout_log_prob_micro_batch_size`, `::test_no_deprecated_ref_log_prob_micro_batch_size`, `::test_no_deprecated_critic_ppo_micro_batch_size` | ✅ |
| UC3-E2b | (cont) Hydra accepts all overrides at launch | Extension | Integration | `tests/env/test_smoke_training.py::test_training_launches_without_unknown_key_errors` | ⚠️ skipped (Phase E, GPU) |
| UC3-E3a | Ray placement failure → gradient-checkpointing mitigation | Extension | Integration | `tests/env/test_smoke_training.py::test_gradient_checkpointing_override_accepted` | ⚠️ skipped (Phase E, GPU) |
| UC3-E4a | vLLM rollout OOM → gpu_memory_utilization mitigation | Extension | Integration | `tests/env/test_smoke_training.py::test_gpu_memory_utilization_override_accepted` | ⚠️ skipped (Phase E, GPU) |
| UC4 | Inherit upstream improvement — full flow | Flow | — | — | ❌ multi-session maintainer process; not a single test |
| UC4-S1 | identify upstream version | Step | — | — | ❌ user action |
| UC4-S2 | update verl pin in requirements.txt | Step | Unit | `tests/sanity/test_pins.py::test_verl_version_pin_lives_only_in_requirements_txt` | ✅ |
| UC4-S3 | smoke run after bump | Step | — | — | ❌ same as UC3 smoke (Phase E) |
| UC4-S4 | commit the bump | Step | — | — | ❌ user action |
| UC4-E2a | upstream release conflicts with another pin | Extension | Integration | `tests/env/test_installed_verl.py::test_pip_resolves_requirements_txt_in_clean_env` | ⚠️ skipped (Phase E) |
| UC4-E3a | smoke run fails due to upstream rename | Extension | — | — | ❌ subsumed by UC3-E2a / UC3-E2b |
| UC4-E3b | `patches/megatron_v4.patch` no longer applies | Extension | Unit | `tests/sanity/test_patches.py::test_no_obsolete_patches_remain`, `::test_each_retained_patch_is_documented` | ✅ |

### Spec-requirement coverage

| Spec requirement | Scenario | Test (sanity = ✅, Phase E = ⚠️ skipped) |
|---|---|---|
| R1 Upstream verl is sole source | Importing verl resolves to upstream | `test_import_verl_resolves_to_site_packages` ⚠️ |
| R1 Upstream verl is sole source | Repo no longer ships vendored verl | `test_vendored_verl_directory_gone` ✅ |
| R2 Pinned upstream version | requirements.txt pins verl | `test_verl_is_pinned_exactly` ✅ |
| R2 Pinned upstream version | Fresh install resolves the pin | `test_pip_resolves_requirements_txt_in_clean_env` ⚠️ |
| R3 Co-dependency pins compatible | pip resolution succeeds | `test_pip_resolves_requirements_txt_in_clean_env` ⚠️ |
| R3 Co-dependency pins compatible | No stale upper bounds remain | `test_vllm_lower_bound_at_least_0_8_5`, `test_tensordict_lower_bound_at_least_0_8_0`, `test_transformers_upper_bound_lifted` ✅ |
| R4 Preprocessing imports from upstream | Countdown preprocessing imports succeed | `test_countdown_preprocessing_imports_succeed` ⚠️ |
| R5 Training entrypoint resolves | Training entrypoint is importable | `test_main_ppo_entrypoint_is_importable` ⚠️ |
| R6 Hydra config keys match upstream | Training launches without unknown-key errors | `test_training_launches_without_unknown_key_errors` ⚠️ |
| R7 OOM mitigations operative | Gradient checkpointing override accepted | `test_gradient_checkpointing_override_accepted` ⚠️ |
| R7 OOM mitigations operative | GPU memory utilization override accepted | `test_gpu_memory_utilization_override_accepted` ⚠️ |
| R8 Patches evaluated against upstream | Each retained patch is documented | `test_each_retained_patch_is_documented` ✅ |
| R8 Patches evaluated against upstream | Obsolete patches are removed | `test_no_obsolete_patches_remain` ✅ |
| R9 Maintainer can bump cleanly | Version bump is a single-file change | `test_verl_version_pin_lives_only_in_requirements_txt` ✅ |
| R10 README matches package set | README does not instruct local-package install | `test_readme_does_not_instruct_local_verl_install` ✅ |
| R10 README matches package set | README pins match requirements.txt | `test_readme_verl_pin_matches_requirements_txt` ✅ |

## Use Case Details

### UC1: Install TinyZero-FM environment

#### Main Scenario
- **UC1-S1**: conda env creation — out-of-system
- **UC1-S2**: install torch + vllm → `tests/sanity/test_readme.py:test_readme_python_version_at_least_3_10` and `:test_readme_does_not_pin_obsolete_vllm` (Unit) ✅
- **UC1-S3**: install ray + upstream verl → `tests/sanity/test_pins.py:test_verl_is_pinned_exactly` (Unit) ✅
- **UC1-S4**: install non-verl deps → `tests/env/test_installed_verl.py:test_pip_resolves_requirements_txt_in_clean_env` (Integration, Phase E) ⚠️
- **UC1-S5**: import verl resolves to site-packages → `tests/env/test_installed_verl.py:test_import_verl_resolves_to_site_packages` (Integration, Phase E) ⚠️ + `tests/sanity/test_repo_layout.py:test_vendored_verl_directory_gone` (Unit) ✅

#### Extensions
- **UC1-E3a**: Python/CUDA incompatibility → out-of-system; documented in `audit.md` matrix and `requirements.txt` comment block
- **UC1-E4a**: transitive pin conflict → `tests/env/test_installed_verl.py:test_pip_resolves_requirements_txt_in_clean_env` (Integration, Phase E) ⚠️

#### Full Flow Tests
- `UC1` "Install env, end-to-end" → `tests/env/test_installed_verl.py:test_import_verl_resolves_to_site_packages` (Integration, Phase E) ⚠️

---

### UC2: Generate training data

#### Main Scenario
- **UC2-S1**: invoke countdown preprocessing — user action
- **UC2-S2**: script imports `verl.utils.hdfs_io` → `tests/env/test_installed_verl.py:test_countdown_preprocessing_imports_succeed` (Integration, Phase E) ⚠️
- **UC2-S3..S5**: dataset gen, parquet write, report — owned by `countdown.py` / upstream

#### Extensions
- **UC2-E2a**: upstream removed `verl.utils.hdfs_io` → `tests/env/test_installed_verl.py:test_countdown_preprocessing_imports_succeed` ⚠️

#### Full Flow Tests
- `UC2` "Run countdown preprocessing" → `tests/env/test_installed_verl.py:test_countdown_preprocessing_imports_succeed` ⚠️

---

### UC3: Train a TinyZero model

#### Main Scenario
- **UC3-S1**: launch training script — user action
- **UC3-S2**: resolve `verl.trainer.main_ppo` →
  - `tests/sanity/test_train_script.py:test_entrypoint_is_main_ppo` (Unit) ✅
  - `tests/env/test_installed_verl.py:test_main_ppo_entrypoint_is_importable` (Integration, Phase E) ⚠️
- **UC3-S3..S6**: training loop, wandb, checkpoints — owned by upstream verl

#### Extensions
- **UC3-E2a**: upstream renamed `main_ppo` → `tests/env/test_installed_verl.py:test_main_ppo_entrypoint_is_importable` ⚠️
- **UC3-E2b**: upstream changed Hydra config keys →
  - `tests/sanity/test_train_script.py:test_no_deprecated_actor_ppo_micro_batch_size`, `:test_no_deprecated_rollout_log_prob_micro_batch_size`, `:test_no_deprecated_ref_log_prob_micro_batch_size`, `:test_no_deprecated_critic_ppo_micro_batch_size` (Unit) ✅
  - `tests/env/test_smoke_training.py:test_training_launches_without_unknown_key_errors` (Integration, Phase E + GPU) ⚠️
- **UC3-E3a**: Ray placement failure → `tests/env/test_smoke_training.py:test_gradient_checkpointing_override_accepted` ⚠️
- **UC3-E4a**: vLLM rollout OOM → `tests/env/test_smoke_training.py:test_gpu_memory_utilization_override_accepted` ⚠️

#### Full Flow Tests
- `UC3` "Smoke training" → `tests/env/test_smoke_training.py:test_training_launches_without_unknown_key_errors` ⚠️

---

### UC4: Inherit upstream improvement

#### Main Scenario
- **UC4-S1**: identify upstream version — user action
- **UC4-S2**: update verl pin in `requirements.txt` → `tests/sanity/test_pins.py:test_verl_version_pin_lives_only_in_requirements_txt` (Unit) ✅
- **UC4-S3**: smoke run after bump — same as UC3 full flow
- **UC4-S4**: commit the bump — user action

#### Extensions
- **UC4-E2a**: upstream release conflicts with another pin → `tests/env/test_installed_verl.py:test_pip_resolves_requirements_txt_in_clean_env` ⚠️
- **UC4-E3a**: smoke run fails due to upstream rename — subsumed by UC3-E2a / UC3-E2b
- **UC4-E3b**: `patches/megatron_v4.patch` no longer applies → `tests/sanity/test_patches.py:test_no_obsolete_patches_remain`, `:test_each_retained_patch_is_documented` ✅

#### Full Flow Tests
- `UC4` is a multi-session maintainer process; no single integration test captures it. The combination of UC4-S2's unit test plus the UC3 smoke run constitutes effective coverage.

## Summary

| Status | Count | Notes |
|--------|-------|-------|
| ✅ Locally passing | 17 | Cover R1.S2, R2.S1, R3.S2, R8 (both), R9, R10 (both), R6 Unit half, plus repo-structure invariants |
| ⚠️ Phase E (skipped stubs) | 7 | Require installed upstream verl and/or a GPU; ticked by user during smoke run |
| ❌ Out-of-system / user action | 14 | Not testable as unit/integration (conda env creation, upstream-owned behavior, maintainer process steps); coverage relies on the corresponding Phase E full-flow test |

Total assertions wired: 25 locally green + 7 Phase-E gated = 32. PBT intentionally omitted (see PBT Decision section).
