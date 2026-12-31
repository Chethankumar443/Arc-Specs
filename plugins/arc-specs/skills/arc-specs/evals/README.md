# Arc Specs Evals

Behavioral evals for the skill itself. The unit tests in `tests/` prove the validator works; these scenarios test whether the skill changes agent behavior in the right direction.

- [`scenarios.md`](scenarios.md) - 14 fixed scenarios covering Quick, Standard, Full, Grill, Assess, Converge, handoff, safety, and fallbacks.
- [`rubric.md`](rubric.md) - scoring dimensions, hard fails, comparison protocol, and report template.

This is a manual or harness-driven protocol, not an automated benchmark. Run each scenario in a fresh session with the same model and fixtures for every system being compared, then score the transcript and any written artifacts. Do not put expected answers or the rubric in the tested agent's prompt.
