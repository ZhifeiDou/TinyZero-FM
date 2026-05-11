## Implementation Overview

This task list implements the `use-traj-tool-call-reward` change.

## 1. Define scorer data structures and parser

- [ ] 1.1 Add a trajectory/tool-call reward module, e.g. `verl/utils/reward_score/trajectory_tool_call.py`, or the equivalent local extension path if the upstream veRL migration has landed (Addresses: UC3-S4)
- [ ] 1.2 Define normalized observed/expected call structures with `name`, `arguments`, optional `id`, and `position` (Addresses: UC2-S4, UC3-S4)
- [ ] 1.3 Implement expected-call extraction from `reward_model.expected_tool_calls`, `reward_model.ground_truth.expected_tool_calls`, and list-valued `reward_model.ground_truth` (Addresses: UC2-S4, UC2-E4a)
- [ ] 1.4 Implement observed-call extraction for the chosen initial trajectory representation (Addresses: UC3-S4, UC3-E4a)

## 2. Add ToolACE mock dataset preprocessing

- [ ] 2.1 Inspect a small `Team-ACE/ToolACE` sample and document the exact fields used for user turns, assistant tool calls, tool results, and final answers (Addresses: UC1-S1, UC1-S2, UC1-S3, UC1-S4)
- [ ] 2.2 Add a ToolACE preprocessing script, e.g. `examples/data_preprocess/toolace.py`, that emits train/test parquet rows (Addresses: UC1-S1, UC1-S6)
- [ ] 2.3 Convert ToolACE assistant tool-call turns into ordered `reward_model.expected_tool_calls` (Addresses: UC1-S3, UC1-S5)
- [ ] 2.4 Preserve tool results and final assistant answers under `extra_info` for debugging and future reward extensions (Addresses: UC1-S4)
- [ ] 2.5 Add a small fixture or sampled row to test nested metadata survives parquet serialization (Addresses: UC1-S6)

## 3. Implement deterministic scoring

- [ ] 3.1 Implement argument matching modes: `exact`, `subset`, and `ignore` (Addresses: UC3-E5c)
- [ ] 3.2 Implement required-call coverage scoring (Addresses: UC3-E5a)
- [ ] 3.3 Implement optional order-sensitive matching (Addresses: UC2-S5, UC3-S5)
- [ ] 3.4 Implement extra-call handling controlled by `allow_extra_calls` (Addresses: UC3-E5b)
- [ ] 3.5 Implement diagnostics for malformed calls, missing required calls, argument mismatch, and extra calls (Addresses: UC3-E4a, UC3-E5a, UC3-E5b, UC3-E5c)
- [ ] 3.6 Expose `compute_score(...) -> float` for reward-manager compatibility and an internal result-returning function for tests/debugging (Addresses: UC3-S6, UC4-S6)

## 4. Route reward manager to the trajectory scorer

- [ ] 4.1 Update `RewardManager.__call__` to read the full `reward_model` metadata for each row (Addresses: UC3-S3)
- [ ] 4.2 Select the trajectory scorer when `reward_model.type == "trajectory_tool_call"` (Addresses: UC3-S2)
- [ ] 4.3 Preserve legacy math/gsm8k/multiply/countdown scorer behavior for existing data sources (Addresses: UC3-S7)
- [ ] 4.4 Keep the sequence-level score assigned to `reward_tensor[i, valid_response_length - 1]` (Addresses: UC3-S7)

## 5. Add tests

- [ ] 5.1 Add unit tests for exact-match tool-call scoring (Addresses: UC4-S1)
- [ ] 5.2 Add unit tests for missing required calls (Addresses: UC4-S2)
- [ ] 5.3 Add unit tests for extra disallowed calls (Addresses: UC4-S3)
- [ ] 5.4 Add unit tests for wrong arguments under each matching mode (Addresses: UC4-S4)
- [ ] 5.5 Add unit tests for missing/malformed expected and observed metadata (Addresses: UC4-S5)
- [ ] 5.6 Add a focused reward-manager routing test using a minimal `DataProto` fixture or the smallest existing fixture style in the repo (Addresses: UC3-S2, UC3-S3, UC3-S7)

## 6. Add dataset example/documentation

- [ ] 6.1 Add a minimal ToolACE-derived example row or documentation snippet showing `reward_model.type = "trajectory_tool_call"` and `expected_tool_calls` (Addresses: UC1-S1, UC1-S2, UC1-S3, UC1-S5)
- [ ] 6.2 Document default scoring settings and how omitted settings are handled (Addresses: UC2-S5, UC2-E5a)
- [ ] 6.3 Confirm nested metadata survives the intended parquet preprocessing path (Addresses: UC1-S6, UC2-S6)

## 7. Verify

- [ ] 7.1 Run the ToolACE preprocessor on a small sample and confirm parquet output (Addresses: UC1-S6)
- [ ] 7.2 Run the new scorer unit tests (Addresses: UC4-S1, UC4-S2, UC4-S3, UC4-S4, UC4-S5, UC4-S6)
- [ ] 7.3 Run the reward-manager routing test (Addresses: UC3-S2, UC3-S3, UC3-S7)
- [ ] 7.4 Run existing reward-score tests or a small import smoke test to confirm legacy reward scorers still work (Addresses: UC3-S7)
