---
type: Decision
title: Workflow optimization priorities
description: Judge Toolkit changes by correct, independent completion before comparing time and token use.
tags: [workflow-toolkit, verification, effectiveness]
status: stable
generated: { by: openai/gpt-6.3-astra, at: 2026-12-15T05:20:35Z }
sources:
  - id: priorities
    resource: ../../raw/2026-12-15-workflow-optimization-priorities.md
    title: Maintainer decision and release comparison
    last_modified: 2026-12-15
  - id: metrics
    resource: ../../../.agents/skills/wtk/references/execution-metrics.md
    title: Execution metrics and accounting boundaries
    last_modified: 2026-11-06
---

# Workflow optimization priorities

A faster run that misses a requirement is not an improvement. This decision guides Toolkit
maintenance; it adds no consumer policy, telemetry requirement or release gate.[^priorities]

## How to compare changes

1. **Check the outcome first.** Compare the original requirements with what passed independent
   verification on the first attempt. Include missed requirements and defects discovered later.
   An unverified result is not a first-pass success.
2. **Check the work needed to get there.** Count avoidable interruptions and rework after review.
   Do not count a required approval as friction to eliminate. The [workflow contract](/decisions/workflow-toolkit-contract.md)
   separates the builder from the Verifier so that the author cannot define success by narrowing the proof.
3. **Compare cost at equivalent quality.** Use the same tasks, starting state, model, effort and
   tools where possible. Compare elapsed time and token use, including retries and delegated work.
   Separate cached input from new input and output. Note missing measurements rather than treating
   them as zero.[^metrics]

## What the 7.0.0 comparison establishes

Both versions met the same observable requirements in the isolated trials. The 7.0.0 feature run
used fewer tool calls but more tokens. On the smaller documentation task, total tool calls and
elapsed time increased. Neither tool count nor the number of checks predicts better outcomes.[^priorities]

These samples support neither a general savings claim nor a higher first-pass success rate.
They also cannot establish the cost or benefit of [default Deep Review](/decisions/deep-review-cadence.md):
the feature trial used the project's opt-out. Evaluate that trade-off on work where the review runs.

[^priorities]: Maintainer decision and matched 6.7.0 and 7.0.0 consumer observations.
[^metrics]: Execution metrics — verification–fix loops and accounting boundaries.
