# T8–T11 Research Project: Certifying Screening Agent Pairs Without In-Review Labels

Problem B (a certifier for reviewer or verifier agents), refined to title/abstract screening of medical systematic reviews: before an AI screening pair is put to work on a new review, certify its false-exclusion rate and the dependence between its two agents, using only completed reviews. Builds on T6 (escape rates) and T7 (dependence-aware certificates).

## Language

### Agents being certified

**First agent**:
The AI screener whose include/exclude decision is the first one made on each record. Inherited from T7.
_Avoid_: primary model, base agent

**Second agent**:
The agent paired with the first agent, either a second reviewer agent or a verifier agent; a record is excluded only when both agents exclude it.
_Avoid_: checker, critic, judge

**Second reviewer agent**:
A second agent that decides each record blind to the first agent's decision. Inherited from T7.
_Avoid_: double-checker, verifier

**Verifier agent**:
A second agent that sees the first agent's decision and reason and judges whether it is correct. Inherited from T7.
_Avoid_: checker, critic, judge

**Agent pair**:
A first agent and a second agent with fixed models, prompts and settings; the unit that a certificate is issued to.
_Avoid_: pipeline, system, ensemble

**Echo**:
A second agent's tendency to repeat the first agent's decision rather than reach its own, so that its errors fall on the same records.
_Avoid_: anchoring, sycophancy (unless quoting a paper)

### What is certified

**TA screening**:
Title/abstract screening: deciding from a record's title and abstract alone whether it meets a review's eligibility criteria.
_Avoid_: abstract screening, first-pass screening

**Escape**:
An eligible record (by expert TA-level judgment) that the agent pair excludes. Inherited from T6/T7, narrowed to false exclusions.
_Avoid_: false pass, leak, miss

**Combined escape rate**:
The share of a review's eligible records that both agents exclude; equals one minus the agent pair's recall, e1·P(e2 | e1).
_Avoid_: joint error, pipeline error

**Dependence lift**:
P(e2 | e1) / P(e2): how much more likely the second agent is to exclude an eligible record when the first agent already wrongly excluded it.
_Avoid_: correlation (too generic), error overlap

**Workload**:
The share of a review's records that the agent pair sends on to human full-text screening.
_Avoid_: cost, effort

**Certifier**:
The method that, before deployment, states an upper bound on an agent pair's combined escape rate on a new review, and its dependence lift, without expert labels from that review.
_Avoid_: validator, evaluator, auditor

**Certificate**:
The certifier's statement for one agent pair and version: the combined escape rate on a new review from the bank's population is at most U with probability at least 1 − α. Narrows the T6/T7 term, which allowed in-review audits.
_Avoid_: guarantee, proof, validation

### Data

**Review bank**:
The set of completed reviews whose expert TA-level decisions already exist and on which agent pairs are run to issue certificates.
_Avoid_: training set, calibration set (reserve for the split roles inside the bank)

**New review**:
A review the agent pair will screen, with no expert labels available to the certifier.
_Avoid_: target review, test review (reserve "test" for the evaluation split)

**Out-of-population review**:
A new review not drawn from the bank's population (here, a software-engineering review certified with a medical bank).
_Avoid_: out-of-domain, OOD review
