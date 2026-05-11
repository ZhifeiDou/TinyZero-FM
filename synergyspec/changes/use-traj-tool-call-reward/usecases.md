# Use Cases: use-traj-tool-call-reward

Generated: 2026-05-10

## Overview

This document captures use cases for replacing the sample math reward path with a trajectory/tool-call reward path. The goal is to train and evaluate tool-use behavior from structured user trajectory expectations rather than boxed math answers.

The first mock dataset is `Team-ACE/ToolACE`. Its recorded tool-use conversations provide the initial source of expected trajectories until private user trajectory data is available.

## Actor-Goal List

| Actor | Goal |
|-------|------|
| Dataset preparer | Convert ToolACE into TinyZero-FM parquet rows |
| Dataset author | Encode expected tool-call behavior for each training example |
| RL trainer | Train a policy using reward from trajectory tool calls |
| Reward developer | Add and validate scoring rules for tool-call traces |
| Maintainer | Keep reward integration compatible with current and upstream veRL paths |

## Use Cases

### Use Case: Convert ToolACE for mock training
**Primary Actor**: Dataset preparer
**Goal**: Produce TinyZero-FM parquet rows from ToolACE conversations.

#### Preconditions
- The `Team-ACE/ToolACE` dataset is accessible through the local dataset loading path.
- A small split or sample size is selected for mock training.

#### Trigger
Dataset preparer runs the ToolACE preprocessing script.

#### Main Success Scenario
1. Dataset preparer loads ToolACE examples.
2. System reads the user request from each conversation.
3. System extracts assistant tool-call turns as ordered expected tool calls.
4. System preserves tool result turns and final assistant answers in `extra_info` when present.
5. System writes rows with `reward_model.type = "trajectory_tool_call"`.
6. System writes train/test parquet files.

#### Extensions
3a. A ToolACE row has no assistant tool call.
  3a1. System skips the row or marks it unusable for trajectory reward with a clear count in preprocessing logs.
3b. A ToolACE row has an unsupported tool-call schema.
  3b1. System fails that row with a diagnostic rather than silently writing wrong metadata.

#### Postconditions
- A mock ToolACE-derived dataset exists for reward-function development and small PPO smoke runs.

---

### Use Case: Author a tool-call reward example
**Primary Actor**: Dataset author
**Goal**: Create a dataset row that can be scored by the trajectory/tool-call reward.

#### Preconditions
- The dataset row contains a user prompt.
- The expected tool behavior is known.

#### Trigger
The dataset author prepares a tool-use training or validation dataset.

#### Main Success Scenario
1. Dataset author writes the prompt in the existing `prompt` chat format.
2. Dataset author sets `reward_model.style` to `rule`.
3. Dataset author sets `reward_model.type` to `trajectory_tool_call`.
4. Dataset author stores expected tool calls in `reward_model.ground_truth` or `reward_model.expected_tool_calls`.
5. Dataset author stores optional scoring settings such as order sensitivity and argument matching mode.
6. System can serialize the row to parquet without losing nested metadata.

#### Extensions
4a. Expected tool calls are missing.
  4a1. Reward scorer returns a validation error or zero reward with a clear diagnostic.
5a. Scoring settings are omitted.
  5a1. Reward scorer uses documented defaults.

#### Postconditions
- The row contains enough structured metadata for deterministic reward scoring.

---

### Use Case: Score a generated trajectory
**Primary Actor**: RL trainer
**Goal**: Convert a model response containing tool-call behavior into a scalar reward.

#### Preconditions
- A batch item contains prompt tokens, response tokens, `data_source`, and reward metadata.
- The model output includes tool-call information in a supported representation.

#### Trigger
The PPO trainer calls the reward function for a generated batch.

#### Main Success Scenario
1. Reward manager decodes the generated response.
2. Reward manager identifies the row as a trajectory/tool-call reward example.
3. Reward manager passes decoded response plus structured row metadata to the tool-call scorer.
4. Scorer extracts observed tool calls from the generated trajectory.
5. Scorer compares observed calls with expected calls.
6. Scorer returns a normalized reward between 0.0 and 1.0.
7. Reward manager writes the reward to the final valid response token, preserving the current PPO reward tensor contract.

#### Extensions
4a. The generated response has malformed tool-call syntax.
  4a1. Scorer assigns the malformed-call penalty and records the reason.
5a. Required tool call is missing.
  5a1. Scorer applies the missing-call penalty.
5b. Extra disallowed tool call appears.
  5b1. Scorer applies the extra-call penalty.
5c. Tool name matches but arguments are wrong.
  5c1. Scorer applies the argument-mismatch penalty.

#### Postconditions
- PPO receives a token-level reward tensor with the sequence-level tool-call reward placed at the final response token.

---

### Use Case: Validate reward behavior locally
**Primary Actor**: Reward developer
**Goal**: Prove the scorer handles positive and negative examples before training.

#### Preconditions
- Unit test fixtures define expected calls and generated traces.

#### Trigger
Reward developer runs the reward tests.

#### Main Success Scenario
1. Test suite runs exact-match cases.
2. Test suite runs missing-call cases.
3. Test suite runs extra-call cases.
4. Test suite runs wrong-argument cases.
5. Test suite runs malformed-metadata cases.
6. All cases return deterministic scores and diagnostics.

#### Postconditions
- The scorer is covered independently of a full PPO run.

## Use Case Traceability Mapping

| Use Case Step | Description |
|---------------|-------------|
| UC1-S1 | Dataset preparer loads ToolACE examples |
| UC1-S2 | System reads user request from ToolACE conversation |
| UC1-S3 | System extracts assistant tool-call turns as ordered expected calls |
| UC1-S4 | System preserves tool results and final answers in `extra_info` |
| UC1-S5 | System writes `reward_model.type = "trajectory_tool_call"` |
| UC1-S6 | System writes train/test parquet files |
| UC1-E3a | ToolACE row has no assistant tool call |
| UC1-E3b | ToolACE row has unsupported tool-call schema |
| UC2-S1 | Dataset author writes prompt in existing chat format |
| UC2-S2 | Dataset author sets `reward_model.style` to `rule` |
| UC2-S3 | Dataset author sets `reward_model.type` to `trajectory_tool_call` |
| UC2-S4 | Dataset author stores expected tool calls |
| UC2-S5 | Dataset author stores optional scoring settings |
| UC2-S6 | System serializes row to parquet with nested metadata intact |
| UC2-E4a | Expected tool calls are missing |
| UC2-E5a | Scoring settings are omitted |
| UC3-S1 | Reward manager decodes generated response |
| UC3-S2 | Reward manager selects trajectory/tool-call reward path |
| UC3-S3 | Reward manager passes response and row metadata to scorer |
| UC3-S4 | Scorer extracts observed tool calls |
| UC3-S5 | Scorer compares observed and expected calls |
| UC3-S6 | Scorer returns normalized reward |
| UC3-S7 | Reward manager writes reward to final valid response token |
| UC3-E4a | Generated response has malformed tool-call syntax |
| UC3-E5a | Required tool call is missing |
| UC3-E5b | Extra disallowed tool call appears |
| UC3-E5c | Tool arguments are wrong |
| UC4-S1 | Unit tests run exact-match cases |
| UC4-S2 | Unit tests run missing-call cases |
| UC4-S3 | Unit tests run extra-call cases |
| UC4-S4 | Unit tests run wrong-argument cases |
| UC4-S5 | Unit tests run malformed-metadata cases |
| UC4-S6 | Scores and diagnostics are deterministic |
