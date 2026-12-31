# Assess Mode

A read-only, chat-only feasibility or go/no-go assessment. Use it when the user asks "is this worth building?", "assess this idea", "research spike", or asks for a recommendation before committing to a plan. It produces a decision, not a full spec.

## Contract

- **Read-only:** no docs, no code changes, no installs, no build or test commands.
- **Chat-only:** the result is a short report in chat. If the user chooses to proceed, hand off to Quick or to Standard/Full planning.
- **Timeboxed:** default to the smallest evidence that changes the decision. Go deeper only when the user asks or when the cost of being wrong is high.
- **Evidence over opinion:** separate what was observed from what is assumed. Cite URLs and access dates for external facts.

## Steps

1. **State the decision.** One sentence: what is being decided, by whom, and by when. If the decision is unclear, ask one blocking question; otherwise state the interpretation as an assumption.
2. **Recon the context.** For a repository, read only manifests, README, relevant source, and existing specs or decisions. For an external question, use at most 3-5 authoritative sources and record their dates.
3. **Check hard constraints.** Budget, deadline, team size, stack, data sensitivity, compliance, operational capacity, and switching cost. Flag any constraint that makes the idea impossible or much more expensive.
4. **Compare 2-4 options.** Always include "do nothing / reuse existing" when it is viable. For each, state value, effort, main risk, reversibility, and the evidence behind the estimate.
5. **Choose a verdict.**
   - **Go:** evidence supports proceeding and the main risks have mitigations.
   - **Clarify:** one or two unknowns could reverse the decision; name the cheapest experiment or question that resolves them.
   - **No-go:** the cost, risk, or constraint breach outweighs the value; name the simpler alternative if one exists.
6. **Recommend the next path.** Quick for a small build, Standard for a documented change, Full for high-risk work, or a bounded spike for a remaining unknown. Do not start planning or building until the user agrees.

## Output format

```text
Verdict: <Go | Clarify | No-go>
Decision: <the question assessed>
Recommendation: <2-4 sentences, including the simplest viable option>
Evidence: <observed facts, sources, and dates; repo file:line where relevant>
Assumptions: <what was assumed and what would change the answer>
Risks / unknowns: <top 1-3, each with a mitigation or test>
Next step: <Quick | Standard | Full | bounded spike, and what the user should decide>
```

## Guardrails

- Do not turn an assessment into a full architecture document; link to the relevant checklist item if deeper review is needed.
- Do not run install, build, test, migration, deploy, or server commands. If a spike needs one, write the exact command for the user and mark the result unverified until reported.
- Do not recommend a new dependency or service without stating the cost and the simpler alternative.
- If the user says "go", use the normal planning flow: Quick for low-risk small work, Standard or Full when a trigger applies.
