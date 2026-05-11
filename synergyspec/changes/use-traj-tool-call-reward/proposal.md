## Why

TinyZero-FM currently uses task-specific rule rewards such as `verl.utils.reward_score.math.compute_score`, which score a decoded final answer against a static ground truth. That works for boxed-answer math datasets, but it does not reward the behavior this change is interested in: whether a user trajectory contains the right tool-call behavior.

For tool-use training, the meaningful signal is often in the trajectory itself: which tool was called, with what arguments, in what order, whether required calls were omitted, and whether disallowed calls were made. A final-answer-only reward cannot distinguish a model that reached an answer through the expected tool path from one that guessed, hallucinated tool results, or called unsafe/irrelevant tools.

## What Changes

- Add a trajectory/tool-call reward path that scores model responses using structured tool-call expectations stored with each dataset row.
- Replace use of the sample math reward for the new tool-use data source with a `trajectory_tool_call` reward scorer.
- Use the public ToolACE dataset (`Team-ACE/ToolACE`) as the mock training dataset before private user trajectory data is available.
- Add a ToolACE preprocessing path that converts its multi-turn tool-use conversations into TinyZero-FM parquet rows.
- Extend the reward manager integration so a reward scorer can inspect per-example trajectory metadata, not only `solution_str` and `ground_truth`.
- Define a dataset contract for tool-call rewards under `reward_model`, including expected calls, optional ordering requirements, argument matching rules, and score weights.
- Add focused tests for exact matches, missing calls, extra calls, wrong arguments, and malformed trajectory data.

## Capabilities

### New Capabilities
- `trajectory-tool-call-reward`: Defines how TinyZero-FM scores model outputs against expected user trajectory tool-call behavior.

### Modified Capabilities
<!-- No mainline specs currently exist in this repo; this change adds a delta spec only. -->

## Impact

- **Reward scoring**: Adds a new scorer, likely under `verl/utils/reward_score/trajectory_tool_call.py`, or an upstream-compatible local path if `switch-to-upstream-verl` lands first.
- **Reward manager**: `verl/trainer/main_ppo.py` currently calls scorers as `compute_score(solution_str=..., ground_truth=...)`. This change needs a small adapter so tool-call scorers can receive `reward_model` and `extra_info` metadata for the current row.
- **Dataset format**: ToolACE rows become the first supported mock dataset shape. The preprocessing output stores expected tool-call metadata under `reward_model.expected_tool_calls`.
- **Training scripts**: The existing PPO path can remain the entrypoint, but the data source or reward style must select the new scorer.
- **Compatibility with upstream veRL migration**: If `switch-to-upstream-verl` is implemented first, this change should avoid modifying vendored `verl/` and instead use the extension mechanism available in the pinned upstream version.

## Non-Goals

- Building a full tool execution sandbox.
- Verifying real external side effects from tools.
- Training or serving a neural reward model.
- Rewriting PPO, rollout generation, or advantage computation.
- Keeping the previous improved-math-rewards proposal as-is; this change supersedes that direction for the current reward work.

## Open Questions

- What exact ToolACE columns and message schema should the preprocessor support after inspecting a downloaded sample?
- Should argument matching be strict JSON equality, subset matching, schema validation, or custom per-tool predicates?
- Should order matter globally, per tool, or only for specific required call groups?
- Should the scorer reward only planned tool calls, or also validate that tool results were consumed correctly in the final response?
