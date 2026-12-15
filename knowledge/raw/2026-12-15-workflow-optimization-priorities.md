# Workflow optimization priorities — maintainer decision

Date: 2026-12-15. Source: the maintainer's discussion after the Workflow Toolkit 7.0.0 release.
The maintainer prioritized more effective work even when it consumes more tokens, and approved
recording the following guidance for future Toolkit updates. It is not a policy for consuming projects.

Judge first-pass correctness, escaped defects, unnecessary human intervention, review rework and
fidelity to requirements before elapsed time and token use. Preserve independent verification.
Compare representative outcomes, not instruction length. No new mandatory stage was requested.

## Release evaluation observations

The release comparison used isolated Python consumers with WTK 6.7.0 (`daee5231`) and the 7.0.0
candidate (`6679a6f5`), GPT-6.3 Astra at medium effort, and fresh `omp -p --mode json` sessions.
The operator summed assistant usage counters including cached input, counted tool starts and
summed session durations from `/usr/bin/time -p`. These are session totals, not billing figures.

| Workload | Version | Tool calls | Seconds | Uncached input | Cached input | Output |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| One checks-only Lean feature | 6.7.0 | 102 | 303.03 | 128444 | 1189605 | 9191 |
| One checks-only Lean feature | 7.0.0 | 81 | 301.79 | 132852 | 1254461 | 9446 |
| Three documentation link fixes, summed | 6.7.0 | 40 | 84.04 | 57798 | 394159 | 1747 |
| Three documentation link fixes, summed | 7.0.0 | 51 | 111.64 | 62448 | 389998 | 2079 |

The feature added an exact, case-sensitive count of open rows. Each run used planning, a scheduled
stop, independent criteria review, a fresh builder and independent standard verification. Both
passed the same 1,555 input combinations and killed three faults. The runs used four and five
checks respectively. Both used the project's on-demand Deep Review setting without invoking it.
Local closeout was simulated; no consumer was published. All six link fixes changed only the README.
Neither workload needed human clarification. These observations do not measure long-term defect rates.
