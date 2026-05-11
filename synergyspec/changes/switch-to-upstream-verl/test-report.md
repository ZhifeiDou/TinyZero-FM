## Test Report: switch-to-upstream-verl

Generated: 2026-05-10
Source: `spec-tests.md` + pytest run

### Test Run Results

```
platform: win32, Python 3.12.10, pytest 9.0.2
collected 32 items

PASSED:  25
SKIPPED:  7  (Phase E — all stubs auto-skip with @pytest.mark.skip)
FAILED:   0
```

No PBT tests exist (intentional — see `spec-tests.md` PBT Decision). No counterexamples to promote.

### Use Case Coverage Summary

| Use Case | Happy path | Extensions | Overall (testable in CI) |
|----------|------------|------------|--------------------------|
| UC1 Install env | 3/3 unit ✅, 2 of those have ⚠️ integration counterparts | 1 extension ⚠️ (1 out-of-system) | ✅ unit complete · ⚠️ integration needs Phase E |
| UC2 Generate data | 1/1 testable step ⚠️ (4 owned by upstream/user) | 1 ⚠️ | ⚠️ entirely Phase E |
| UC3 Train | 1/1 testable step ✅ unit + ⚠️ integration (5 owned by upstream/user) | 1 ✅ unit · 3 ⚠️ integration (1 has unit also) | ✅ unit complete · ⚠️ integration + GPU needs Phase E |
| UC4 Inherit upstream | 1/1 testable step ✅ (3 user actions) | 1 ✅ · 1 ⚠️ (1 subsumed) | ✅ |

Overall: **17 / 24 testable requirements green in CI** (71%) · 7 hard-skipped pending Phase E · 14 out-of-system or upstream-owned (not in scope).

### Covered Requirements

- ✅ **UC1-S2** install torch + vllm at documented pins (`tests/sanity/test_readme.py::test_readme_python_version_at_least_3_10`, `::test_readme_does_not_pin_obsolete_vllm`)
- ✅ **UC1-S3** install ray + upstream verl (`tests/sanity/test_pins.py::test_verl_is_pinned_exactly`)
- ✅ **UC1-S5 (unit half)** repo no longer ships verl (`tests/sanity/test_repo_layout.py::test_vendored_verl_directory_gone`, `::test_setup_py_gone`, `::test_pyproject_does_not_declare_verl_package`)
- ✅ **UC3-S2 (unit half)** train script invokes `verl.trainer.main_ppo` (`tests/sanity/test_train_script.py::test_entrypoint_is_main_ppo`)
- ✅ **UC3-E2b (unit half)** 4 deprecated Hydra keys migrated to `_per_gpu` (`tests/sanity/test_train_script.py::test_no_deprecated_*` × 4)
- ✅ **UC4-S2** verl pin lives only in requirements.txt (`tests/sanity/test_pins.py::test_verl_version_pin_lives_only_in_requirements_txt`)
- ✅ **UC4-E3b** obsolete patches removed / retained patches documented (`tests/sanity/test_patches.py::test_no_obsolete_patches_remain`, `::test_each_retained_patch_is_documented`)
- ✅ **R3.S2** no stale upper bounds (`tests/sanity/test_pins.py::test_vllm_lower_bound_at_least_0_8_5`, `::test_tensordict_lower_bound_at_least_0_8_0`, `::test_transformers_upper_bound_lifted`)
- ✅ **R10.S1** README does not instruct local-package install (`tests/sanity/test_readme.py::test_readme_does_not_instruct_local_verl_install`)
- ✅ **R10.S2** README pins match requirements.txt (`tests/sanity/test_readme.py::test_readme_pins_verl_by_name`, `::test_readme_verl_pin_matches_requirements_txt`)
- ✅ Repo-structure invariants — vendored examples deleted, TinyZero scripts kept, vendored tests deleted (`tests/sanity/test_repo_layout.py` × 4)

### Uncovered Requirements (need Phase E run)

- ⚠️ **UC1-S4** install non-verl deps from requirements.txt — pip dry-run resolution in clean env (`tests/env/test_installed_verl.py::test_pip_resolves_requirements_txt_in_clean_env` — hard-skipped)
- ⚠️ **UC1-S5 (integration half)** `import verl` resolves to site-packages, not repo (`tests/env/test_installed_verl.py::test_import_verl_resolves_to_site_packages` — hard-skipped)
- ⚠️ **UC1-E4a** transitive pin conflict surfaces as pip error (covered by the same pip-dry-run test as UC1-S4)
- ⚠️ **UC2-S2 / UC2-E2a** countdown.py imports `verl.utils.hdfs_io` from upstream (`tests/env/test_installed_verl.py::test_countdown_preprocessing_imports_succeed` — hard-skipped)
- ⚠️ **UC3-S2 (integration half) / UC3-E2a** `python -m verl.trainer.main_ppo --help` succeeds (`tests/env/test_installed_verl.py::test_main_ppo_entrypoint_is_importable` — hard-skipped)
- ⚠️ **UC3-E2b (integration half)** Hydra accepts every key=value at launch (`tests/env/test_smoke_training.py::test_training_launches_without_unknown_key_errors` — hard-skipped, GPU)
- ⚠️ **UC3-E3a** `critic.model.enable_gradient_checkpointing=True` accepted (`tests/env/test_smoke_training.py::test_gradient_checkpointing_override_accepted` — hard-skipped, GPU)
- ⚠️ **UC3-E4a** `actor_rollout_ref.rollout.gpu_memory_utilization` accepted (`tests/env/test_smoke_training.py::test_gpu_memory_utilization_override_accepted` — hard-skipped, GPU)
- ⚠️ **UC4-E2a** subsumed by UC1-S4 (same pip-resolution test)

→ See `test-plan.md` for the manual steps to verify these in Phase E.

### Out-of-System / Upstream-Owned (not in test scope)

- UC1-S1 conda env creation (user action)
- UC1-E3a Python/CUDA matrix incompatibility (documented in `audit.md`, surfaces as pip resolution failure → covered by UC1-S4)
- UC2-S1, UC2-S3, UC2-S4, UC2-S5 (owned by `countdown.py` and upstream verl)
- UC3-S1, UC3-S3, UC3-S4, UC3-S5, UC3-S6 (training-loop internals owned by upstream verl)
- UC4-S1, UC4-S3, UC4-S4 (maintainer process steps; UC4-S3 is the same smoke run as UC3)
- UC4-E3a (subsumed by UC3-E2a / UC3-E2b)

### PBT Results

Not applicable. No PBT framework introduced; decision and rationale recorded in `spec-tests.md` § PBT Decision. All spec scenarios are structural file invariants with no parameterizable input space.
