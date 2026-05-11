# Proposal: Improved Math Equation Rewards

## Summary

Transform the current naive binary math reward scoring system into a sophisticated multi-dimensional reward function that provides granular feedback on mathematical reasoning quality, step validity, and answer correctness.

## Problem

The current math reward implementation (`verl/utils/reward_score/math.py`) suffers from several limitations:

### 1. Binary Reward (All-or-Nothing)
- Returns only 0 or 1 based on exact string match
- No credit for correct reasoning with minor formatting errors
- No feedback on partial correctness
- Poor training signal for RL optimization

### 2. No Step-by-Step Validation
- Only checks the final boxed answer
- Ignores the quality of intermediate reasoning steps
- Cannot detect logically sound but slightly wrong solutions

### 3. String-Based Comparison Only
- Relies on string normalization and exact matching
- No mathematical expression evaluation
- Sensitive to formatting variations (e.g., `\frac{1}{2}` vs `0.5` vs `1/2`)
- Cannot handle equivalent mathematical representations

### 4. No Partial Credit System
- Correct format but wrong answer = 0 reward
- Partially correct solution = 0 reward
- Missing the opportunity to guide model learning with nuanced feedback

## Solution

Implement an enhanced math reward system with the following improvements:

### Multi-Dimensional Scoring
```
Total Score = α·format_score + β·steps_score + γ·answer_score
```

Where:
- **Format Score (0-0.2)**: Proper use of `\boxed{}`, clear step structure
- **Steps Score (0-0.3)**: Valid mathematical expressions in intermediate steps
- **Answer Score (0-0.5)**: Mathematical equivalence to ground truth, not just string match

### Key Features

1. **Mathematical Expression Evaluation**
   - Parse and evaluate mathematical expressions using SymPy
   - Compare answers by mathematical equivalence, not string equality
   - Handle equivalent forms: `\frac{1}{2}` = `0.5` = `1/2`

2. **Step-by-Step Validation**
   - Parse reasoning steps from the solution
   - Validate intermediate calculations
   - Award partial credit for correct reasoning chains

3. **Hierarchical Reward Structure**
   - No answer found: 0.0
   - Format only correct: 0.1
   - Valid steps but wrong answer: 0.3
   - Correct answer but poor format: 0.8
   - Perfect solution: 1.0

4. **Configurable Reward Weights**
   - Allow customization of score component weights
   - Support task-specific reward configurations
   - Maintain backward compatibility with existing binary mode

## Success Criteria

- [ ] Mathematical equivalence detection (e.g., `\frac{1}{2}` = `0.5`)
- [ ] Step validation for intermediate reasoning
- [ ] Partial credit system working (0.0-1.0 scale)
- [ ] Configurable reward weights
- [ ] Backward compatibility with existing datasets
- [ ] Performance: <10ms overhead per solution

## Scope

### In Scope
- Rewrite of `verl/utils/reward_score/math.py`
- Addition of mathematical expression parsing (SymPy)
- Step extraction and validation logic
- Configurable scoring parameters

### Out of Scope
- Changes to dataset preprocessing
- New model architectures
- Modifications to RL training loop
- UI/visualization components

## Impact

### Benefits
- **Better Training Signal**: Dense rewards improve RL convergence
- **Fairer Evaluation**: Mathematical equivalence over string matching
- **Step-wise Feedback**: Model learns from partial correctness
- **Flexible Configuration**: Adapt to different math task requirements

### Risks
- **Computational Cost**: SymPy evaluation adds overhead (mitigated by caching)
- **Complexity**: More complex reward logic requires careful testing
- **Backward Compatibility**: Existing eval scripts may expect binary rewards

## Alternatives Considered

| Approach | Pros | Cons |
|----------|------|------|
| Keep binary | Simple, fast | Poor training signal |
| Neural reward model | Flexible, learnable | Requires training data, black box |
| Rule-based (chosen) | Interpretable, controllable | Requires careful rule design |
| Hybrid (rules + neural) | Best of both | More complex to implement |

## References

- Current implementation: `verl/utils/reward_score/math.py`
- Related work: `verl/utils/reward_score/countdown.py` (has expression evaluation)
- SymPy documentation: https://docs.sympy.org/
- ReFT paper (reasoning with reinforced fine-tuning) scoring approach

## Timeline

- **Phase 1**: Core expression evaluation and equivalence detection
- **Phase 2**: Step extraction and validation
- **Phase 3**: Partial credit system and configuration
- **Phase 4**: Testing, optimization, and integration
