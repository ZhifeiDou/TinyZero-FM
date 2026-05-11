# Capability: trajectory-tool-call-reward

## Overview

TinyZero-FM shall support deterministic rule-based rewards for user trajectory tool-call behavior. The reward shall compare expected tool calls from dataset metadata with observed tool calls from the generated trajectory and return a normalized scalar suitable for the existing PPO token-level reward tensor.

## Requirements

### Requirement: ToolACE can be converted into mock training rows
**Implements**: UC1-S1, UC1-S2, UC1-S3, UC1-S4, UC1-S5, UC1-S6, UC1-E3a, UC1-E3b

The system shall include a preprocessing path for the public `Team-ACE/ToolACE` dataset. The preprocessor shall convert ToolACE tool-use conversations into TinyZero-FM parquet rows with `reward_model.type = "trajectory_tool_call"`.

The preprocessor shall:
- Preserve the user prompt in the existing chat-style `prompt` field.
- Extract assistant tool-call turns into ordered `reward_model.expected_tool_calls`.
- Preserve tool result turns and final assistant answers in `extra_info` when present.
- Emit `data_source` values prefixed with `toolace/`.

#### Scenario: ToolACE row becomes rewardable parquet row
**Given** a ToolACE example with a user request and at least one assistant tool call
**When** the preprocessor converts the example
**Then** the output row contains `reward_model.type = "trajectory_tool_call"`
**And** `reward_model.expected_tool_calls` contains the ordered expected calls
**And** the row can be serialized to parquet

### Requirement: Dataset rows declare trajectory/tool-call reward metadata
**Implements**: UC2-S2, UC2-S3, UC2-S4, UC2-S5, UC2-S6, UC2-E4a, UC2-E5a

Dataset rows that use this reward shall include `reward_model.style = "rule"` and `reward_model.type = "trajectory_tool_call"`.

The row shall include expected tool-call metadata in one of these fields:
- `reward_model.expected_tool_calls`
- `reward_model.ground_truth.expected_tool_calls`
- `reward_model.ground_truth` when it is itself a list of expected tool-call objects

Each expected tool-call object shall support:
- `name`: required tool name.
- `arguments`: optional expected JSON-compatible arguments.
- `required`: optional boolean, default `true`.
- `match`: optional argument matching mode, one of `exact`, `subset`, or `ignore`, default `subset`.
- `order`: optional integer for ordered matching.

#### Scenario: Valid row contains expected calls
**Given** a dataset row with `reward_model.type = "trajectory_tool_call"`
**And** the row contains `expected_tool_calls`
**When** the row is loaded from parquet
**Then** the scorer can read the expected call list without lossy conversion

#### Scenario: Missing expected calls
**Given** a dataset row with `reward_model.type = "trajectory_tool_call"`
**And** no expected tool-call metadata exists
**When** the scorer evaluates the row
**Then** it returns zero reward
**And** it records a diagnostic reason of `missing_expected_tool_calls`

### Requirement: Scorer extracts observed calls from supported trajectory representations
**Implements**: UC3-S1, UC3-S4, UC3-E4a

The scorer shall extract observed tool calls from at least one structured representation. The initial supported representation shall be JSON-compatible tool-call records embedded in either row metadata or decoded response text.

Observed call objects shall normalize to:
- `name`: tool name.
- `arguments`: JSON-compatible argument object, default `{}`.
- `id`: optional call id.
- `position`: observed order.

#### Scenario: Structured observed calls are present
**Given** a generated example with structured observed tool calls
**When** the scorer extracts observed calls
**Then** it returns normalized call objects preserving names, arguments, ids, and order

#### Scenario: Tool-call syntax is malformed
**Given** a generated response that claims to contain tool calls
**And** the tool-call syntax cannot be parsed
**When** the scorer extracts observed calls
**Then** it returns zero observed calls
**And** it records a diagnostic reason of `malformed_observed_tool_calls`

### Requirement: Scorer computes normalized partial credit
**Implements**: UC3-S5, UC3-S6, UC3-E5a, UC3-E5b, UC3-E5c, UC4-S1, UC4-S2, UC4-S3, UC4-S4

The scorer shall return a float in `[0.0, 1.0]`.

The default score shall combine:
- Tool name match credit.
- Required call coverage credit.
- Argument match credit.
- Optional order credit.
- Penalties for disallowed extra calls and malformed data.

Exact weights shall be configurable, with defaults documented in code and tests. A perfect expected trajectory shall score `1.0`. A trajectory with no required calls matched shall score `0.0`.

#### Scenario: Exact match
**Given** expected calls and observed calls have the same names, arguments, and order
**When** the scorer evaluates them
**Then** the score is `1.0`

#### Scenario: Missing required call
**Given** one expected call is required
**And** no observed call matches it
**When** the scorer evaluates the trajectory
**Then** the score is less than `1.0`
**And** the diagnostic includes `missing_required_call`

#### Scenario: Wrong arguments
**Given** an observed call has the expected tool name
**And** its arguments do not satisfy the configured match mode
**When** the scorer evaluates the trajectory
**Then** the score is reduced
**And** the diagnostic includes `argument_mismatch`

#### Scenario: Extra disallowed call
**Given** observed calls include a tool not allowed by the expected call set
**When** the scorer evaluates the trajectory
**Then** the score is reduced
**And** the diagnostic includes `extra_tool_call`

### Requirement: Reward manager routes trajectory examples to the new scorer
**Implements**: UC3-S2, UC3-S3, UC3-S7

The reward manager shall select the trajectory/tool-call scorer when `reward_model.type = "trajectory_tool_call"` or when the configured data source maps to the trajectory scorer.

The integration shall preserve the existing reward tensor shape and place the scalar score on the final valid response token unless dense trajectory rewards are introduced by a future change.

#### Scenario: PPO reward function scores trajectory row
**Given** a `DataProto` item with `reward_model.type = "trajectory_tool_call"`
**When** `RewardManager.__call__` evaluates the batch
**Then** it passes decoded response and row metadata to the trajectory scorer
**And** it writes the returned scalar to the final valid response token

### Requirement: Tests cover scorer and integration behavior
**Implements**: UC4-S1, UC4-S2, UC4-S3, UC4-S4, UC4-S5, UC4-S6

The change shall include unit tests for scorer behavior and a focused reward-manager test or fixture that verifies routing.

#### Scenario: Unit tests are deterministic
**Given** fixed expected-call and observed-call fixtures
**When** tests are run repeatedly
**Then** each fixture returns the same score and diagnostic set
