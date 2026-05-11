# Spec Blast Radius: switch-to-upstream-verl
Generated: 2026-05-10

## Summary
No existing specs impacted by this change.

## Detail

This change introduces the first capability spec the repository has ever shipped (`specs/training-stack/spec.md` inside the change folder). The project-level `synergyspec/specs/` directory is empty — there are no prior specs that could be affected. Once this change archives, `training-stack` becomes the seed spec for future changes to reason against.

## Code diff scope (for future blast-radius runs)

Files touched (uncommitted at verification time):
- modified: `README.md`, `pyproject.toml`, `requirements.txt`, `scripts/train_tiny_zero.sh`
- deleted:  `setup.py`; `verl/` (vendored package); `patches/megatron_v4.patch`; `examples/{split_placement,ppo_trainer,grpo_trainer,sft,ray,generation}/`; `examples/data_preprocess/{arth,gsm8k,full_hh_rlhf,math_dataset}.py`; `tests/{e2e,gpu_utility,model,ray,rollout,utility,verl}/`; `tests/__init__.py`; `tests/sanity/{check_license.py,test_import.py}`
- kept:     `examples/data_preprocess/{countdown,multiply,hellaswag}.py`; `scripts/train_tiny_zero.sh`
- added:    `tests/sanity/{test_pins,test_repo_layout,test_train_script,test_readme,test_patches}.py`; `tests/env/{test_installed_verl,test_smoke_training}.py`; `synergyspec/changes/switch-to-upstream-verl/{audit,spec-tests,test-report,test-plan,spec-blast-radius}.md`

These touch-points map cleanly to the change's own `training-stack` capability and no other surface — confirming the change is well-scoped.
