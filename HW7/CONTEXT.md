# T7 Literature Survey: Certifying Verifier and Reviewer Agents

Task T7, Topic 3: a PRISMA-style survey of how to measure the reliability of a verifier or reviewer agent against expert judgments, test whether its errors are independent of the first agent's, and attach a confidence level to its outputs. Builds on the T6 proposal (certifying AI-assisted living reviews).

## Language

**First agent**:
The AI reviewer whose answer (e.g., a screening decision or an extracted value) is being checked.
_Avoid_: primary model, base agent

**Verifier agent**:
An agent that judges whether the first agent's answer is correct and supported by the evidence it cites (Topic 1).
_Avoid_: checker, critic, judge (use "LLM judge" only when quoting the literature)

**Second reviewer agent**:
An agent that produces its own answer, with evidence and rationale, without seeing the first agent's answer (Topic 2).
_Avoid_: double-checker, verifier

**Certification**:
Measuring a verifier or second reviewer agent's error rates against expert judgments, testing whether its errors are independent of the first agent's, and attaching a confidence level to its outputs (Topic 3).
_Avoid_: validation, benchmarking

**Expert judgment**:
The human reference decision an agent's output is scored against.
_Avoid_: ground truth, gold label (unless quoting a paper)

**Escape**:
A wrong AI output that passes a cheap check. Inherited from T6.
_Avoid_: false pass, leak, miss

**Escape rate**:
The share of wrong outputs at one review stage that a given check lets through. Inherited from T6.
_Avoid_: false-negative rate

**Certificate**:
A statistical statement, backed by a stated amount of human verification, that a review's error at some stage is below a threshold with stated confidence. Inherited from T6.
_Avoid_: guarantee, proof, validation
