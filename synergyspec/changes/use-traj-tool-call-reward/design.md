## Context

The current PPO reward integration lives in `verl/trainer/main_ppo.py`.

Current flow:

```
DataProto batch
    │
    ▼
RewardManager.__call__
    │
    ├─ decode prompt + response tokens into sequences_str
    ├─ read data_item.non_tensor_batch["reward_model"]["ground_truth"]
    ├─ select scorer from data_source
    └─ score = compute_score(solution_str=sequences_str, ground_truth=ground_truth)
```

The math scorer at `verl/utils/reward_score/math.py` only checks whether the final boxed answer matches `ground_truth`. Tool-use training needs a different contract: the reward function must inspect structured trajectory/tool-call metadata and compare it with observed tool-call behavior.

## Use Case Coverage

See `usecases.md` "Use Case Traceability Mapping" for the complete step list.

This design addresses:
- UC1-S1 through UC1-S6: ToolACE conversion into mock training rows.
- UC2-S1 through UC2-S6: generic dataset metadata contract for expected tool calls.
- UC3-S1 through UC3-S7: reward-manager routing, extraction, scoring, and tensor placement.
- UC3-E4a, UC3-E5a, UC3-E5b, UC3-E5c: malformed, missing, extra, and wrong-argument cases.
- UC4-S1 through UC4-S6: deterministic test coverage.

## Goals / Non-Goals

**Goals:**
- Add a deterministic rule scorer for trajectory/tool-call reward.
- Keep the PPO reward tensor contract unchanged.
- Support partial credit and diagnostics.
- Make the dataset format explicit enough that examples can be generated reproducibly.
- Avoid coupling the scorer to a specific live external tool runtime.

**Non-Goals:**
- Executing tools during reward computation.
- Validating external side effects.
- Adding a learned reward model.
- Introducing dense per-step rewards; this change remains sequence-level.

## Proposed Data Contract

ToolACE is the initial mock dataset. The preprocessor should read ToolACE conversations and treat assistant tool-call turns as the expected trajectory. The initial implementation does not need to execute tools; it only converts the dataset's recorded tool-use trace into expected call metadata.

Preferred output row shape:

```json
{
  "data_source": "toolace/<task-name>",
  "prompt": [{"role": "user", "content": "..."}],
  "reward_model": {
    "style": "rule",
    "type": "trajectory_tool_call",
    "expected_tool_calls": [
      {
        "name": "search",
        "arguments": {"query": "weather in Boston"},
        "required": true,
        "match": "subset",
        "order": 0
      }
    ],
    "scoring": {
      "order_matters": true,
      "allow_extra_calls": false
    }
  },
  "extra_info": {
    "split": "train",
    "index": 0
  }
}
```

The scorer should also accept `reward_model.ground_truth` for backward compatibility with existing reward-manager assumptions, but new datasets should prefer `expected_tool_calls`.

## ToolACE Conversion

ToolACE examples are multi-turn tool-use conversations. The preprocessor should normalize them into:

```
ToolACE row
    │
    ├─ first user turn(s)          → prompt
    ├─ assistant tool-call turn(s) → reward_model.expected_tool_calls
    ├─ tool result turn(s)         → extra_info.tool_results, if useful
    └─ final assistant turn        → extra_info.reference_answer, if present
```

The expected tool-call list should preserve the order from the ToolACE conversation. Tool results are useful context for debugging and later reward extensions, but the first scorer should not require them.

## Decisions

### Decision 1: Select scorer by `reward_model.type`
**Addresses**: UC3-S2, UC3-S3

`data_source` is useful but too coarse. A reward type stored next to reward metadata is a cleaner selector. The reward manager should check `reward_model.type == "trajectory_tool_call"` before falling back to data-source-based scorers.

### Decision 2: Pass row metadata to scorers that need it
**Addresses**: UC3-S3

Keep existing scorers compatible by adding an adapter layer:

```
if reward_model.type == "trajectory_tool_call":
    score = trajectory_tool_call.compute_score(
        solution_str=sequences_str,
        reward_model=reward_model,
        extra_info=extra_info,
    )
else:
    score = legacy_compute_score(solution_str=sequences_str, ground_truth=ground_truth)
```

This avoids forcing every existing math/countdown/gsm8k scorer to accept extra metadata.

### Decision 3: Score sequence-level reward only
**Addresses**: UC3-S7

The existing trainer expects a token-level tensor and currently stores one scalar at the final valid response token. This change keeps that contract. Dense step rewards can be a later change once trajectory timestamps and token alignment are well-defined.

### Decision 4: Normalize observed and expected calls before matching
**Addresses**: UC3-S4, UC3-S5

Create a small normalization layer that converts supported representations into a common internal shape:

```
ToolCall(
    name: str,
    arguments: dict,
    id: optional str,
    position: int
)
```

Matching logic should operate only on normalized calls.

### Decision 5: Return diagnostics from internal scorer, scalar from public scorer
**Addresses**: UC3-E4a, UC3-E5a, UC3-E5b, UC3-E5c, UC4-S6

The PPO reward path needs only a float. Tests and debugging need reasons. Implement an internal `score_trajectory(...) -> ScoreResult` and expose `compute_score(...) -> float` for reward-manager compatibility.

### Decision 6: Use ToolACE as the mock dataset
**Addresses**: UC1-S1, UC1-S2, UC1-S3, UC1-S4, UC1-S5, UC1-S6

ToolACE is the first target because it already contains tool-use conversations with tool calls and tool results. It gives us realistic trajectory structure before private user trajectory data exists. Private data can later reuse the same normalized `expected_tool_calls` contract.

## Scoring Model

Default scoring should be simple and deterministic:

```
score = weighted_match_credit - penalties
score = clamp(score, 0.0, 1.0)
```

Initial components:
- Required tool coverage.
- Tool name match.
- Argument match.
- Order match when `order_matters` is enabled.
- Extra-call penalty when `allow_extra_calls` is false.
- Malformed-data penalty.

The exact weights should live in one configuration object or constants table, and tests should lock the defaults.

## Risks / Trade-offs

- **R1: Observed tool-call representation is ambiguous.** The first implementation should support one structured representation and fail clearly for unsupported formats.
- **R2: Reward hacking through syntactic tool-call text.** This change scores declared calls, not real tool execution. A future sandbox/execution verifier may be needed.
- **R3: Upstream veRL migration changes where this code should live.** If the upstream migration lands first, implement this as local extension code and keep changes to upstream package internals minimal.
- **R4: Argument matching can become task-specific.** Start with `exact`, `subset`, and `ignore`; add custom predicates only when there is a concrete dataset need.

## Migration Plan

1. Add scorer module and unit tests for normalization, matching, scoring, and diagnostics.
2. Add a ToolACE preprocessor that downloads/loads a small split and emits TinyZero-FM parquet rows.
3. Update reward manager selection to route `reward_model.type = "trajectory_tool_call"` to the new scorer.
4. Add a tiny fixture dataset row or test fixture that mimics parquet-loaded ToolACE metadata.
5. Add documentation/example metadata showing how a tool-call reward row should be authored.
6. Run focused tests plus a small reward-manager smoke test.

## Open Questions

- What exact ToolACE message schema should the first preprocessor support after sampling the dataset?
- Should expected calls live under `reward_model.expected_tool_calls` only, or should `ground_truth` remain accepted long-term?
- Should the reward penalize missing final natural-language answer quality, or only tool-call behavior?
