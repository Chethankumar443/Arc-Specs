# Grill Mode

An exhaustive, opt-in clarification interview. Use it when the user says "grill me", "grill this idea", "interrogate me", "ask me everything first", "don't assume - clarify first", or invokes `/grill`.

Works in any AI agent or IDE: skill-capable agents load this file directly; other tools can use the portable prompt at the end.

## When to use

- **Do not run Grill automatically.** Use it only when the user asks to be grilled, or when the agent has a genuine doubt that needs clarification and the remaining doubts are too broad for a normal one-batch question set.
- For a normal task with a doubt, ask only the blocking question(s) in one batch: up to 3 for Quick, up to 5 for Standard/Full, with a recommended default and "You decide". Do not turn a routine task into an interview.
- If a reasonable default exists and the impact is low, state the assumption and move on.
- Full exhaustive Grill below is opt-in for any size: small change or large project.

## Contract

- **Goal:** expose every material doubt before a plan, spec, or code exists.
- **Read-only:** write no files and start no implementation during Grill.
- **Ask instead of inventing:** if the user has not answered, the item is not a requirement.
- **Discover, do not ask:** facts the repository or environment can answer are read during recon, not asked back.
- **User controls the exit:** the user may end the grill at any time. Unanswered items become explicit assumptions or deferred items, never silent decisions.

## Protocol

1. **Recon first (read-only):** read manifests, README, existing specs/`AGENTS.md`, and only the few source files needed. Note the stack, existing constraints, and facts the user does not need to repeat.
2. **Build the doubt list** across these areas, skipping any that are genuinely irrelevant:
   - problem and users: who hurts, what outcome, what triggered the work;
   - scope and non-goals: what is in, what is explicitly out;
   - behavior and acceptance: exact observable behavior, edge cases, errors;
   - data and contracts: schemas, APIs, migrations, compatibility, ownership;
   - architecture and stack: constraints, integrations, build vs reuse;
   - UX and accessibility: flows, screens, states, keyboard and screen-reader needs;
   - security, privacy, and abuse: secrets, permissions, sensitive data, threat actors;
   - failure and recovery: retries, offline behavior, backups, rollback;
   - rollout and operations: environments, monitoring, cost, ownership;
   - success criteria and verification: how done will be measured.
3. **Ask in numbered batches of up to 8 questions.** Each question includes:
   - why it matters (one line);
   - two or three concrete options with a recommended default;
   - a "You decide" or "Defer" choice.

   ```text
   Q1. <question> (why it matters)
       A) <option> (Recommended) - <reason>
       B) <option>
       C) You decide
   ```

4. **Update after every batch:** revise the doubt list from the answers. Ask a follow-up only when an answer creates a new material question. Continue until the stop condition is met.
5. **Challenge assumptions:** when an answer conflicts with existing repository constraints, a simpler option, or another answer, say so and ask which one wins.
6. **Do not bundle decisions:** never present a recommendation as already decided, and do not write code or docs "while waiting" for answers.

## Stop condition

Stop when every material doubt is:

- answered by the user;
- explicitly delegated ("you decide"), recorded as an assumption with the chosen default and rationale;
- explicitly deferred, recorded with a safe default and a revisit trigger;
- resolved by repository evidence.

Then reply in chat with only this summary:

```text
Confirmed: <answers that constrain the work>
Assumptions (delegated): <item -> chosen default -> why>
Deferred: <item -> safe default -> revisit when>
Still blocking: <none, or the remaining questions>
Next: <recommended profile: Quick/Standard/Full, and Plan or Build>
```

Ask "Proceed to Plan/Build, or stay in Grill?" Do not start either until the user agrees.

## Handoff to Plan mode

If the user proceeds, carry the confirmed answers, assumptions, and deferred items into Plan mode. Locked answers become `DEC-xx` rows; decisions with no requirement impact use the explicit `none - <reason>` row. Delegated assumptions, deferred items, and clarified facts that are not decisions become `AS-xx` rows in the `Assumptions and Open Questions` table with an explicit default or revisit trigger. Do not re-ask what was already answered.

## Portable prompt for any AI agent or IDE

For tools that cannot load skills, paste this before the implementation request:

> Before planning, writing docs, or changing code, grill me. Read the repository first so you do not ask facts you can discover. Then list your material doubts across scope, behavior, data and contracts, architecture, UX and accessibility, security and privacy, failure and recovery, rollout, and success criteria. Ask them in numbered batches, each with why it matters, two or three options, a recommended default, and "You decide" or "Defer". Never fill an unanswered gap silently: an unanswered item becomes an explicit assumption with its default and rationale, or a deferred item with a revisit trigger. Challenge conflicting or risky answers. Do not write code or docs until I say "Proceed"; then summarize Confirmed, Assumptions, Deferred, and Still blocking first.
