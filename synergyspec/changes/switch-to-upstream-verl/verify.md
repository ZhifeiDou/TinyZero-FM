## Verification Report: switch-to-upstream-verl

Generated: 2026-05-10
Schema: spec-driven
Verifier inputs: proposal.md, usecases.md, specs/training-stack/spec.md, design.md, tasks.md, audit.md, spec-tests.md, test-report.md, test-plan.md

### Summary

| Dimension | Status |
|-----------|--------|
| Completeness | 28 / 37 tasks ticked · 10 / 10 requirements have implementation evidence · 9 unticked tasks are Phase E (user-deferred by design) |
| Correctness | 10 / 10 requirements covered in code · 0 spec / code divergences detected · scenarios: 9 ✅ locally · 8 ⚠️ gated on Phase E (TP-1 … TP-7) |
| Coherence | 8 / 8 design.md decisions adhered to · test-file naming and pytest style consistent with the (now-minimal) `tests/sanity/` convention |

Overall: **no CRITICAL issues in code or design.** All open items are the *explicitly deferred* Phase E execution gates the user opted to own at the start of the TDD run.

---

### Issues by Priority

#### CRITICAL — Must fix before archive

None against code, design, or tests.

The 9 unchecked task checkboxes are **deferred by design**, not unfinished work. They map 1:1 to the test plan's TP-1 … TP-7 manual procedures and the user's explicit "I'll run the smoke test" decision recorded at the start of `/synergyspec-tdd`. If you want strict "all-green-before-archive" semantics, treat the list below as the gate; otherwise document the deferral in archive notes.

Deferred tasks:
- `tasks.md:21` — 2.3 pip install in clean env (covered by TP-1)
- `tasks.md:27` — 3.3 `import verl` resolves to site-packages (covered by TP-2)
- `tasks.md:72` — 8.1 follow rewritten README end-to-end (covered by TP-1…TP-4)
- `tasks.md:73` — 8.2 countdown preprocessing end-to-end (covered by TP-3)
- `tasks.md:74` — 8.3 smoke training to first checkpoint (covered by TP-5)
- `tasks.md:75` — 8.4 OOM mitigations accepted (covered by TP-6, TP-7)
- `tasks.md:76` — 8.5 wandb run exists with step records (covered by TP-5 expected result)
- `tasks.md:80` — 9.1 update audit.md with as-shipped resolutions (post-Phase-E housekeeping)
- `tasks.md:81` — 9.2 confirm modified-file set matches the planned scope (post-Phase-E housekeeping)

#### WARNING — Should consider

- **W1 — Integration-level coverage for 4 requirements is Phase-E-only.** Requirements R4 (preprocessing imports), R5 (training entrypoint), R6 (Hydra keys at runtime), R7 (OOM mitigations) have only hard-skipped stubs running in CI. The code change supporting each requirement is in place (audited against upstream 0.7.1 in `audit.md`), but no automated check exercises them. Recommendation: when you run TP-1 … TP-7, replace the `@pytest.mark.skip` markers in `tests/env/` with real assertions captured from the live run — this converts each manual gate into a permanent regression check.

- **W2 — README still carries the upstream deprecation notice.** `README.md:3` says "This repo is no longer actively maintained. For running RL experiments, please directly use the latest veRL library." Given this change makes the repo *use* the latest veRL library, the notice is now partially stale. Recommendation: edit or remove during archive prep. (Flagged but not actioned during TDD because it wasn't in the proposal's What-Changes list.)

#### SUGGESTION — Nice to fix

- **S1 — Consider committing in the documented commit-per-step order.** The design.md migration plan calls for one commit per step (1-8). Currently all changes are in the working tree as a single uncommitted blob. Recommendation: when committing, follow design.md §"Migration Plan" so the history matches the documented review path.

- **S2 — `OLD_README.md` references the obsolete vendored install.** Out of scope for this change (it's an archived doc), but a future cleanup change could either remove it or add a banner pointing readers at the new README.

---

### Completeness — Detail

**Tasks**: 28 / 37 ticked. Breakdown:

| Group | Status |
|-------|--------|
| 1 Audit (1.1–1.4) | 4/4 ✅ |
| 2 Pins (2.1–2.3) | 2/3 (2.3 = Phase E) |
| 3 Repackage (3.1–3.3) | 2/3 (3.3 = Phase E) |
| 4 Delete verl/ (4.1, 4.2) | 2/2 ✅ |
| 4b Delete vendored examples (4b.1–4b.8) | 8/8 ✅ |
| 5 Patch references (5.1–5.4) | 4/4 ✅ |
| 6 Patches re-eval (6.1–6.3) | 3/3 ✅ |
| 7 README sync (7.1–7.3) | 3/3 ✅ |
| 8 Smoke test (8.1–8.5) | 0/5 (all Phase E) |
| 9 Hand-off (9.1, 9.2) | 0/2 (all Phase E) |

**Requirements**: 10 / 10 have implementation evidence in code:

| Req | Evidence | Verified by |
|-----|----------|-------------|
| R1 Upstream verl is sole source | `verl/` deleted; `pyproject.toml` no longer names this repo as `verl` | `test_repo_layout.py` (3 tests) ✅ + TP-2 ⚠️ |
| R2 Pinned upstream version | `requirements.txt:11` carries `verl==0.7.1` | `test_pins.py::test_verl_is_pinned_exactly` ✅ + TP-1 ⚠️ |
| R3 Co-dep pins compatible | `requirements.txt:13–14` lifted vllm / tensordict to verl 0.7.1's ranges; `transformers<4.48` bound dropped | `test_pins.py` (3 tests) ✅ + TP-1 ⚠️ |
| R4 Preprocessing imports from upstream | countdown.py / multiply.py / hellaswag.py import lines unchanged; upstream still exposes `verl.utils.hdfs_io` per audit | `test_repo_layout.py::test_tinyzero_data_preprocess_scripts_kept` ✅ + TP-3 ⚠️ |
| R5 Training entrypoint resolves | `scripts/train_tiny_zero.sh:1` invokes `python3 -m verl.trainer.main_ppo`; upstream still ships that module per audit | `test_train_script.py::test_entrypoint_is_main_ppo` ✅ + TP-4 ⚠️ |
| R6 Hydra keys match upstream | 4 deprecated batch-size keys migrated to `_per_gpu` suffix | `test_train_script.py` (4 tests) ✅ + TP-5 ⚠️ |
| R7 OOM mitigations operative | README install section + audit table both confirm the override paths exist on upstream 0.7.1 | TP-6, TP-7 ⚠️ |
| R8 Patches evaluated | `patches/megatron_v4.patch` deleted because the megatron backend isn't used by TinyZero's FSDP path | `test_patches.py` (2 tests) ✅ |
| R9 Maintainer can bump cleanly | The `verl==0.7.1` pin exists in exactly one file (`requirements.txt`); README reads the version dynamically; tests are version-agnostic | `test_pins.py::test_verl_version_pin_lives_only_in_requirements_txt` ✅ |
| R10 README matches package set | README install section rewritten to point at `pip install -r requirements.txt`; references the same verl version as `requirements.txt` | `test_readme.py` (5 tests) ✅ |

### Correctness — Detail

No divergences detected between spec language and implementation. Cross-check of every requirement against shipped code: each `### Requirement:` block in `specs/training-stack/spec.md` is supported by at least one concrete change in the diff (file deletion, pin edit, script edit, or README rewrite), and each `#### Scenario:` block has a corresponding test row in `spec-tests.md`.

The stale "Math preprocessing imports succeed" scenario was already removed during `/synergyspec-gen-tests`; no other stale scenarios remain.

### Coherence — Detail

**design.md decisions vs. as-shipped:**

| Decision | As-shipped |
|----------|------------|
| D1 Pin a single upstream release | `verl==0.7.1` in `requirements.txt:11` ✅ |
| D2 Delete `verl/` wholesale | `verl/` removed via `git rm -r`; guarded by `test_vendored_verl_directory_gone` ✅ |
| D3 Lift upper bounds | vllm / tensordict / transformers bounds updated ✅ |
| D4 Stop declaring this repo as the `verl` package | `pyproject.toml` rewritten to bare `[build-system]` + `[tool.pytest.ini_options]`; `setup.py` deleted ✅ |
| D5 Audit every `verl.*` import and entrypoint | `audit.md` produced; all touch-points verified against upstream 0.7.1 ✅ |
| D6 README is single source of truth for install commands | README rewritten to reference `pip install -r requirements.txt`; pins read from `requirements.txt` by tests ✅ |
| D7 One smoke test gates the change | TP-5 documented; user-executed per agreement ⚠️ (deferred, not skipped) |
| D8 Patches gated on a written justification | `patches/megatron_v4.patch` deleted because not used by FSDP-only countdown path ✅ |

**Pattern consistency**: new test files placed under `tests/sanity/` (no env required) and `tests/env/` (env-gated). This is a clean split; no other patterns to compare against because all prior tests under `tests/` were vendored from upstream and deleted as part of this change.

### Final Assessment

**No critical issues in code, tests, design, or specs.** 2 WARNINGS worth considering before archive (W1 — promote Phase E stubs to real assertions after running them; W2 — refresh README deprecation notice). 9 unchecked tasks are explicit Phase-E deferrals captured in `test-plan.md` as TP-1 … TP-7.

Recommended path:
1. Run Phase E (TP-1 … TP-7) on a target machine.
2. While running each TP, replace the corresponding `@pytest.mark.skip` body in `tests/env/` with a concrete assertion captured from the live run.
3. Tick `tasks.md` Group 8 boxes as TPs pass.
4. Decide on the README deprecation notice (W2).
5. Then run `/synergyspec-archive-change`.

📍 Blast radius: No existing specs impacted → see `spec-blast-radius.md`. (`synergyspec/specs/` is empty; this change introduces the first capability.)
