# Architecture Review Checklist

Use this during Frame and Plan for Standard and Full work. It is a thinking checklist, not a new document: findings go into `Approach and Architecture`, `Alternatives and Risks`, `DECISIONS.md`, or an explicit assumption. Give the strongest one to three rejected alternatives and the material risks; do not write a survey of every item.

## Review stance

- Prefer the simplest design that satisfies the requirements and negative constraints.
- Challenge any new service, dependency, abstraction, queue, cache, or datastore that is not forced by a requirement.
- Name the failure mode and the rollback path before calling an architecture safe.
- Treat unverified claims about load, cost, security, or compatibility as assumptions.
- Do not block low-risk work for ceremony. Scale depth to blast radius.

## Checklist

### 1. Alternatives and scope

- What is the smallest design that works? Why is it rejected?
- Can an existing module, standard library feature, or installed service be reused instead of adding new code or infrastructure?
- Which requirements drive the design, and which are just preferences?
- What is explicitly out of scope for this version?

### 2. Boundaries and data ownership

- What are the main components, and what does each own?
- Where does state live, who may write it, and how does it stay consistent?
- Is there a single source of truth, or hidden shared mutable state?
- What data is created, transformed, retained, and deleted?

### 3. Contracts and compatibility

- Which APIs, events, schemas, files, or DTOs change?
- Who consumes them, and what breaks if the shape changes?
- Is the change additive and backward compatible, versioned, or intentionally breaking?
- Are validation, limits, error shapes, and idempotency defined?
- For UI work, are routes, guards, shared components, and loading/empty/error states covered?

### 4. Failure modes and recovery

- What fails first under normal use: network, database, queue, third-party API, disk, clock, or user input?
- What happens on retry, duplicate request, timeout, partial write, or crash mid-operation?
- Is the operation idempotent where retries are possible?
- What is backed up, and how is the change reversed?

### 5. Security, privacy, and abuse

- What are the trust boundaries and entry points?
- How are authentication, authorization, and tenant isolation enforced?
- What secrets or sensitive data are stored or logged, and how are they redacted?
- What abuse cases exist: enumeration, injection, replay, quota exhaustion, unsafe uploads?
- Which compliance or retention constraints apply?

### 6. Accessibility and user-facing quality (UI only)

- Can every flow be completed by keyboard and assistive technology?
- Are focus, labels, errors, loading, empty, and disabled states defined?
- What happens with slow networks, small screens, and long text?
- Is color alone used to convey meaning?

### 7. Performance, capacity, and cost

- What is the expected load, data volume, and latency target?
- Which operation is most likely to become the bottleneck?
- Is there an N+1 query, unbounded list, synchronous external call, or full-table scan?
- What is the cost driver, and is there a budget or guardrail?

### 8. Operations and rollout

- How will the change be deployed, monitored, and diagnosed?
- What is the health check, and what signal means "roll back now"?
- Is the migration expandable and contractible, or a risky big-bang rewrite?
- Who owns the system after handoff, and what are the known limits?

## Recording the result

Add only material findings:

- **Approach and Architecture:** chosen design, data flow, and why simpler options lost.
- **Alternatives and Risks:** at least one rejected alternative and at least one material risk with mitigation or accepted residual risk.
- **Contracts and Data Model:** include when a shared contract or schema changes.
- **DECISIONS.md:** lock a choice when it changes scope, architecture, cost, risk, or a contract; use `none - <reason>` when a decision has no requirement impact.
- **Assumptions and Open Questions:** record any unresolved point with a safe default or revisit trigger.

Red flags that deserve an explicit answer:

- a distributed system or new datastore for a single-user tool;
- a shared contract change with no consumer list or compatibility note;
- destructive migration with no backup or rollback step;
- secrets in source, logs, prompts, or client code;
- "add tests and security later";
- an unbounded retry, list, or external call in the critical path;
- a UI flow with no error, empty, loading, keyboard, or focus definition.
