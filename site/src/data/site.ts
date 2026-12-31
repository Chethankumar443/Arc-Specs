// Single source of truth for every fact, link and list rendered on the site,
// in the JSON-LD, in sitemap.xml, llms.txt and llms-full.txt.
// Update the version/lastReviewed here when the skill ships a new release.

export const site = {
  name: "Arc Specs",
  skillId: "arc-specs",
  tagline: "Spec it right. Prove every change.",
  origin: "https://chethankumar443.github.io",
  base: "/Arc-Specs/",
  home: "https://chethankumar443.github.io/Arc-Specs/",
  repo: "https://github.com/Chethankumar443/Arc-Specs",
  repoSlug: "Chethankumar443/Arc-Specs",
  releases: "https://github.com/Chethankumar443/Arc-Specs/releases",
  licenseUrl: "https://github.com/Chethankumar443/Arc-Specs/blob/main/LICENSE",
  version: "2.3.0",
  lastReviewed: "2026-12-31",
  lastReviewedLabel: "31 Dec 2026",
  license: "MIT",
  price: "Free, MIT licensed",
  author: {
    name: "Chethan Kumar Jagadish Ulavi",
    handle: "Chethankumar443",
    handleAt: "@Chethankumar443",
    github: "https://github.com/Chethankumar443",
    email: "chethankumar.ulavi.00075@gmail.com",
  },
  shortDescription:
    "Free, open-source Agent Skill for right-sized project and feature planning with a decision ledger, explicit assumptions, traceable requirements and evidence over claims.",
  longDescription:
    "Arc Specs is a free, MIT-licensed Agent Skill for right-sized project and feature planning. It handles small changes in chat without documents, turns larger ideas into the smallest useful set of planning documents, and keeps decisions, assumptions, requirements, tasks and tests traceable. A deterministic standard-library validator checks structure and traceability; a later Converge mode records only user-reported evidence against the locked spec. The agent never runs your build, test or deploy commands.",
  meta: {
    home: {
      title: "Arc Specs: Spec it right. Prove every change.",
      description:
        "A free, open-source Agent Skill for right-sized planning with a decision ledger, explicit assumptions, deterministic traceability and evidence over claims.",
    },
    install: {
      title: "Install and update: Arc Specs",
      description:
        "Install Arc Specs with the Python installer, the Claude Code plugin marketplace, or a manual copy. Commands for install, use, update and removal on every Agent Skills host.",
    },
    playbooks: {
      title: "The reference guides: Arc Specs",
      description:
        "Browse the reference guides inside Arc Specs: quick path, workflow, architecture review, templates, Grill, Assess, Converge and the deterministic validator.",
    },
    notFound: {
      title: "Page not found: Arc Specs",
      description:
        "That page is not in the ledger. Return to the overview, install guide or reference guide index.",
    },
  },
} as const;

export type PlaybookFamily =
  | "Understand the work"
  | "Clarify and decide"
  | "Plan and review"
  | "Verify and converge";

export interface Playbook {
  slug: string;
  file: string;
  title: string;
  family: PlaybookFamily;
  when: string;
  output: string;
  prompt: string;
  featured?: boolean;
}

export const playbooks: Playbook[] = [
  {
    slug: "quick-path",
    file: "SKILL.md",
    title: "Quick path and router",
    family: "Understand the work",
    when: "You have a small project, bug fix or change, or you need the agent to choose the right path before reading more.",
    output: "Chat-only refined intent, key assumptions and acceptance checks, or a routed mode with no unnecessary documents.",
    prompt: "Fix the CSV export bug; keep it quick.",
    featured: true,
  },
  {
    slug: "workflow",
    file: "references/workflow.md",
    title: "Profiles and workflow",
    family: "Understand the work",
    when: "You want a Standard or Full plan, brownfield evolution, config handling or mode boundaries.",
    output: "Profile selection, exact writes, handoff rules and mode contracts.",
    prompt: "Plan user invitations with a decision ledger and traceable requirements.",
  },
  {
    slug: "grill",
    file: "references/grill.md",
    title: "Grill mode",
    family: "Clarify and decide",
    when: "You want every material doubt surfaced before planning or building, or you say “grill me”.",
    output: "Numbered batches of questions with options, defaults, delegated assumptions, deferred items and a proceed recommendation.",
    prompt: "Grill me on this idea before we write any code.",
  },
  {
    slug: "assess",
    file: "references/assess.md",
    title: "Assess mode",
    family: "Clarify and decide",
    when: "You need a timeboxed feasibility or go/no-go call before committing to a plan.",
    output: "Read-only comparison of 2-4 options including reuse or do nothing, then Go, Clarify or No-go with evidence, assumptions and risks.",
    prompt: "Assess whether we should build this in-house or reuse a vendor. Go or no-go?",
  },
  {
    slug: "architecture-review",
    file: "references/architecture-review.md",
    title: "Architecture review",
    family: "Plan and review",
    when: "A Standard or Full plan needs a critical look at design, alternatives, contracts and failure modes.",
    output: "Chosen design, strongest rejected alternatives, material risks and a required Alternatives and Risks table.",
    prompt: "Review the architecture for the sync engine and record alternatives and risks.",
    featured: true,
  },
  {
    slug: "templates",
    file: "references/templates.md",
    title: "Document templates",
    family: "Plan and review",
    when: "The agent is about to write SPEC.md, PLAN.md, DECISIONS.md or Full-only documents.",
    output: "Exact headings and tables the validator reads: DEC-xx, AS-xx, FR/NFR, tasks, tests, evidence, change log and phase gates.",
    prompt: "Write the Standard profile documents from these templates.",
  },
  {
    slug: "converge",
    file: "references/converge.md",
    title: "Evidence converge",
    family: "Verify and converge",
    when: "Work has been built and you want it checked against the locked spec without invented passes.",
    output: "docs/EVIDENCE.md from user-reported output only, code observations separated from test results, updated task statuses and gates, and drift notes.",
    prompt: "I ran the tests; here is the output. Converge the spec with evidence.",
    featured: true,
  },
  {
    slug: "validator",
    file: "scripts/verify_specs.py",
    title: "Deterministic validator",
    family: "Verify and converge",
    when: "You need to check document structure, IDs, links, task dependencies, evidence rows or phase gates.",
    output: "Exit 0 for structurally traceable docs, or exit 1 with rule ID, file, line, problem and suggested action. Exit 2 for usage errors.",
    prompt: "Run verify_specs.py for the full profile with --ui --deploy --evidence.",
    featured: true,
  },
];

export const playbookFamilies: { name: PlaybookFamily; note: string }[] = [
  { name: "Understand the work", note: "Choose the smallest profile that fits and route the request." },
  { name: "Clarify and decide", note: "Surface real doubts, challenge assumptions, and call feasibility honestly." },
  { name: "Plan and review", note: "Record the design, rejected alternatives and exact traceable document tables." },
  { name: "Verify and converge", note: "Prove structure deterministically, then tie delivered work to user-reported evidence." },
];

export interface Capability {
  title: string;
  body: string;
  files: string;
}

export const capabilities: Capability[] = [
  {
    title: "Right-sized profiles",
    body: "Quick handles small changes in chat with no documents. Standard writes three core docs. Full adds testing, navigation, deployment and phase gates when risk demands it.",
    files: "SKILL.md",
  },
  {
    title: "Decision ledger",
    body: "Every locked decision is a DEC-xx row in docs/DECISIONS.md. Assumptions, scope changes, gates and verdicts stay recorded; reversals use Supersedes instead of rewriting history.",
    files: "docs/DECISIONS.md",
  },
  {
    title: "Explicit assumptions",
    body: "Material unknowns are never silent. Each becomes an AS-xx row with kind, resolution or revisit trigger. Opt-in Grill surfaces every doubt in numbered batches with defaults and You decide.",
    files: "AS-xx table, references/grill.md",
  },
  {
    title: "Critical architecture review",
    body: "The senior architect mandate challenges unclear, wasteful or risky ideas and records the chosen design, strongest rejected alternatives, risks and optional contracts before code is written.",
    files: "references/architecture-review.md",
  },
  {
    title: "Real traceability",
    body: "Requirements link symmetrically to DEC rows. Every FR and NFR is covered by at least one task and one test mapping row. Tasks carry status, dependencies and cycle checks.",
    files: "DEC <-> FR/NFR, Tasks",
  },
  {
    title: "Deterministic validator",
    body: "A standard-library Python validator checks exact headings, prose, tables, IDs, links, dependencies, placeholders, evidence and phase gates. Exit 0 proves structure, not that the plan is good.",
    files: "scripts/verify_specs.py",
  },
  {
    title: "Assess and Grill",
    body: "Read-only Assess compares options and ends Go, Clarify or No-go. Grill is an optional exhaustive clarification interview that writes no files and starts no implementation until you agree.",
    files: "references/assess.md, grill.md",
  },
  {
    title: "Evidence-backed converge",
    body: "After implementation, Converge records only your reported command output in docs/EVIDENCE.md. Code observations stay separate from test results; tasks and phase gates move only when evidence supports it.",
    files: "docs/EVIDENCE.md, references/converge.md",
  },
  {
    title: "Brownfield and safety",
    body: "Update living specs in place, keep unaffected IDs stable, archive superseded plans under docs/changes/ and append to evidence. The agent never runs install, build, test or deploy commands.",
    files: "references/workflow.md, command policy",
  },
];

export interface Faq {
  question: string;
  answer: string;
}

export const faqs: Faq[] = [
  {
    question: "Is Arc Specs free?",
    answer:
      "Yes. It is free and open source under the MIT license. There is no paid tier, no account and no API key. Your agent's own model and web-search usage is billed by whoever provides your agent.",
  },
  {
    question: "What makes it different from a spec template?",
    answer:
      "A template only gives you headings. Arc Specs routes the request, chooses a right-sized profile, challenges assumptions, records decisions, checks deterministic traceability and hands off to a coding workflow. Small changes stay chat-only with no documents at all.",
  },
  {
    question: "Which AI agents does it work with?",
    answer:
      "Any host that follows the open Agent Skills format, including Claude Code, Codex, Cursor, OpenCode and Antigravity. It is plain Markdown with no runtime dependency. Optional plugin packages cover Claude Code and Codex, including a cloud-session edition and opt-in integrations.",
  },
  {
    question: "Does it need API keys, Node.js or third-party Python packages?",
    answer:
      "No. The skill needs only an agent that can read and write files and fetch web pages. The optional validator, installer and plugin builder require Python 3.10+ and use only the standard library. Node.js is only for building this website in the repository.",
  },
  {
    question: "Does it run my build, tests or install commands?",
    answer:
      "No. The command policy keeps you in charge: the agent never runs install, build, test, lint, migration, deploy or server commands, and only read-only git commands are allowed by default. It prints the exact commands and expected result for you to run. Anything you have not run is reported as unverified.",
  },
  {
    question: "What is the decision ledger?",
    answer:
      "docs/DECISIONS.md records the raw request, locked DEC-xx decisions, explicit AS-xx assumptions, scope or contract changes, gates, verdicts and a change log. Decisions link to FR/NFR requirements in both directions. Reversals add a new row with Supersedes rather than editing old history.",
  },
  {
    question: "When do I get documents instead of a chat-only answer?",
    answer:
      "Quick is the default for small projects, bug fixes and small changes and writes nothing. Standard applies when docs or traceability are requested, multiple sessions or components are involved, or a shared contract changes. Full applies to money, permissions, privacy, safety, regulated data, multi-consumer migrations, multiple teams or long-lived production systems. A high-risk trigger is not silenced by asking for quick.",
  },
  {
    question: "What does Converge mode do?",
    answer:
      "After implementation, Converge compares code and tests against the locked spec. It never edits code, tests or requirements. It records docs/EVIDENCE.md only from user-reported command output, separates code observations (Observed, Partial, Missing) from test results (Pass, Fail, Unverified), updates tasks and Full phase gates only when evidence supports them, and reports requirement drift.",
  },
  {
    question: "What does verify_specs.py check, and what does it not check?",
    answer:
      "It checks required files, exact heading order, non-empty prose, assumptions, symmetric DEC and FR/NFR links, alternatives and risks, optional contracts, task statuses and dependencies, test coverage, evidence rows, change logs, phase gates, placeholders, AGENTS.md routing, .arc-specs.json and Mermaid fences. It does not judge whether the architecture is right, requirements are complete, referenced tests exist or pass, or deployment works. Exit 0 means structurally traceable, not that the plan is good or the build is done.",
  },
  {
    question: "Can I use it on an existing repository or for client projects?",
    answer:
      "Yes. Arc Specs keeps living specs, updates affected sections while keeping unaffected IDs stable, archives superseded plans under docs/changes/ when you want history, and appends to evidence. Run it in each project or client folder. The MIT license lets you use, modify and share it while keeping the copyright notice.",
  },
];

export const limits: string[] = [
  "It is a skill: instructions the agent follows, not enforced software.",
  "The validator proves structural traceability, not that the architecture is right, the requirements are complete, or the build works.",
  "The agent never runs install, build, test, lint, migration, deploy, or server commands. You run them and report the output.",
  "Converge cannot make unrun checks pass. Anything you did not report stays unverified.",
  "Quick writes no documents. Ask for Standard when you want a decision ledger and traceability.",
  "Optional plugins route to companion skills only when those companions are already installed. Nothing is installed automatically.",
];

export const factsStrip = [
  { value: "3", label: "core documents", note: "SPEC.md, PLAN.md and DECISIONS.md for Standard." },
  { value: "6", label: "reference guides", note: "Loaded only when a profile or mode needs them." },
  { value: "0", label: "third-party dependencies", note: "Python 3.10+ standard library only." },
  { value: "MIT", label: "free and open", note: "Use it, modify it, share it." },
];

/* — The five stages: Frame, Review, Plan, Verify, Converge — */

export interface Stage {
  key: "frame" | "review" | "plan" | "verify" | "converge";
  name: string;
  full: string;
  verb: string;
  job: string;
  signal: string;
  timeline: string;
}

export const fiveStages: Stage[] = [
  {
    key: "frame",
    name: "Frame",
    full: "Frame the real problem",
    verb: "Scope",
    job: "Read the repository, ask only genuine blocking questions in one batch, and challenge assumptions before writing anything. Material unknowns become explicit assumptions.",
    signal: "A chosen profile, real scope and at most five blocking questions.",
    timeline: "Minutes, not meetings.",
  },
  {
    key: "review",
    name: "Review",
    full: "Critical architecture review",
    verb: "Challenge",
    job: "Apply the senior architect checklist: compare alternatives, name risks, check contracts and reject wasteful or duplicated designs.",
    signal: "Chosen design and strongest rejected alternatives recorded in PLAN.md.",
    timeline: "Before any code is written.",
  },
  {
    key: "plan",
    name: "Plan",
    full: "Profile-sized artifacts",
    verb: "Record",
    job: "Write only what the selected profile needs. Quick writes nothing; Standard writes three core docs; Full adds testing, navigation, deployment and phase gates.",
    signal: "Exact tables for DEC-xx, AS-xx, FR/NFR, tasks, tests and coverage.",
    timeline: "One pass; no ceremony for small work.",
  },
  {
    key: "verify",
    name: "Verify",
    full: "Deterministic traceability check",
    verb: "Prove",
    job: "The user runs verify_specs.py. It checks headings, IDs, links, dependencies, placeholders and evidence with no third-party packages.",
    signal: "Exit 0 for structurally traceable docs, or a rule-by-rule issue list.",
    timeline: "Seconds to run; exit 0/1/2.",
  },
  {
    key: "converge",
    name: "Converge",
    full: "Evidence-backed converge",
    verb: "Deliver",
    job: "After build, record only user-reported output in EVIDENCE.md. Separate code observations from test results and update tasks or gates only when evidence supports it.",
    signal: "EV-xx rows tied to FR/NFR and tasks; Done tasks and Pass gates cite real evidence.",
    timeline: "After build, on demand.",
  },
];

/* — Install routes — */

export interface CommandLine {
  label?: string;
  command: string;
  note?: string;
}

export const quickInstall = [
  {
    id: "installer",
    label: "Python installer",
    kicker: "Python 3.10+, standard library only",
    lines: [
      {
        label: "User scope for Claude Code (~/.claude/skills/arc-specs)",
        command: "python scripts/install.py --agent claude",
      },
      {
        label: "Project scope (./.claude/skills/arc-specs)",
        command: "python scripts/install.py --agent claude --scope project",
      },
      {
        label: "Or any agent with a skills directory",
        command: "python scripts/install.py --skills-dir ~/.config/opencode/skills",
      },
    ],
    note: "Run it from your Arc Specs checkout. Use py -3 on Windows or python3 elsewhere when python is unavailable. Add --dry-run to preview; --force updates an existing install.",
  },
  {
    id: "plugin",
    label: "Claude Code plugin",
    kicker: "Managed installs and updates",
    lines: [
      {
        label: "Add the marketplace once",
        command: "claude plugin marketplace add Chethankumar443/Arc-Specs",
      },
      {
        label: "Install the core plugin",
        command: "claude plugin install arc-specs@arc-specs",
      },
      {
        label: "Or add the cloud edition",
        command: "claude plugin install arc-specs-cloud@arc-specs",
      },
    ],
    note: "Five installable plugins ship in this marketplace: core, cloud, ponytail, find-skills and prompt-translator. Integration plugins bundle routing only and never install companion skills or hooks.",
  },
  {
    id: "manual",
    label: "Copy by hand",
    kicker: "No installer required",
    lines: [
      {
        label: "Clone the repository",
        command: "git clone https://github.com/Chethankumar443/Arc-Specs.git",
      },
      {
        label: "Copy the skill folder",
        command: "arc-specs/  →  .agents/skills/arc-specs/",
      },
      {
        label: "Claude Code projects use",
        command: ".claude/skills/arc-specs/",
      },
    ],
    note: "Copy the package root: SKILL.md, references/, scripts/, tests/, evals/, hooks/ and LICENSE. One copy in .agents/skills/ works for Antigravity, OpenCode, Codex, Cursor and most Agent Skills hosts.",
  },
];

export const hostPaths = [
  {
    host: "Antigravity (IDE, App, CLI)",
    project: ".agents/skills/arc-specs/",
    global: "~/.gemini/config/skills/arc-specs/ or ~/.agents/skills/arc-specs/",
  },
  {
    host: "OpenCode",
    project: ".opencode/skills/arc-specs/ (also reads .agents/skills/)",
    global: "~/.config/opencode/skills/arc-specs/ or ~/.agents/skills/arc-specs/",
  },
  {
    host: "Claude Code",
    project: ".claude/skills/arc-specs/",
    global: "~/.claude/skills/arc-specs/",
  },
  {
    host: "Codex, Cursor and other Agent Skills hosts",
    project: ".agents/skills/arc-specs/",
    global: "~/.agents/skills/arc-specs/",
  },
];

export const usagePrompts = [
  { job: "Plan a small change", prompt: "Fix the CSV export bug; keep it quick." },
  {
    job: "Plan a feature",
    prompt: "Plan user invitations with a decision ledger and traceable requirements.",
  },
  {
    job: "Plan a high-risk system",
    prompt: "Plan payments and permissions. Full profile with phase gates.",
  },
  {
    job: "Review the architecture",
    prompt: "Review the architecture for the sync engine and record alternatives and risks.",
  },
  { job: "Grill an idea", prompt: "Grill me on this idea before we write any code." },
  {
    job: "Assess feasibility",
    prompt: "Assess whether we should build this in-house or reuse a vendor. Go or no-go?",
  },
  {
    job: "Hand off to build",
    prompt: "Give the coding workflow a compact handoff from docs/PLAN.md.",
  },
  {
    job: "Converge after build",
    prompt: "I ran the tests; here is the output. Converge the spec with evidence.",
  },
  { job: "Audit a repository", prompt: "Audit this repository for what breaks under load." },
  { job: "Review a pull request", prompt: "Review this PR against the locked spec." },
];

export const installFaqs: Faq[] = [
  {
    question: "The skill is installed, but my agent doesn't seem to use it. What now?",
    answer:
      "Start a new session in the project where you installed it, then ask a task in plain language, for example: Plan user invitations with a decision ledger and traceable requirements. In Claude Code you can also check the skill appears in the slash menu, or run /reload-plugins after installing the plugin. For a manual copy, confirm the folder contains SKILL.md at its root.",
  },
  {
    question: "python, python3 or py is not found.",
    answer:
      "The installer and validator need Python 3.10 or newer. On Windows try py -3; on macOS and Linux try python3. If you cannot install Python, use the manual copy route: the skill itself is plain Markdown, though you will not be able to run the optional validator or installer.",
  },
  {
    question: "I installed it twice: as a skill and as the Claude Code plugin. Is that a problem?",
    answer:
      "They load under different names, so nothing breaks, but you only need one. A standalone skill is invoked as /arc-specs; the plugin skill is namespaced as /arc-specs:arc-specs. Keep whichever update path you prefer and remove the other.",
  },
  {
    question: "What is the slash command for the Claude Code plugin?",
    answer:
      "Plugin skills are namespaced by plugin name, so the command is /arc-specs:arc-specs. You rarely need to type it: describe the task in plain language and Claude loads the skill when it matches. With a standalone install the command is /arc-specs.",
  },
  {
    question: "Will updating or reinstalling erase my project documents?",
    answer:
      "No. docs/SPEC.md, docs/PLAN.md, docs/DECISIONS.md and docs/EVIDENCE.md live in your project. The installer replaces only the installed skill files. Back up project documents like any other repository files; they are plain Markdown.",
  },
  {
    question: "How do I know which version I have?",
    answer:
      "Check the plugin manifest or the GitHub releases page for the latest release. This site documents version 2.3.0, reviewed 31 Dec 2026.",
  },
  {
    question: "Can I install it in more than one agent on the same machine?",
    answer:
      "Yes. Use the installer with --skills-dir for each host, or keep one manual copy in .agents/skills/arc-specs/ that is read by Antigravity, OpenCode, Codex, Cursor and most Agent Skills hosts. Claude Code reads .claude/skills/arc-specs/.",
  },
];

export const repoTree = [
  { path: "SKILL.md", note: "hub: router, profiles, quick path, mode contracts, command policy" },
  { path: "references/", note: "six guides: workflow, architecture review, templates, grill, assess, converge" },
  { path: "scripts/", note: "verify_specs.py, install.py and build_plugins.py" },
  { path: "hooks/", note: "optional user-installed pre-commit hook" },
  { path: "evals/", note: "behavioral scenarios and scoring rubric" },
  { path: "plugins/", note: "five generated installable plugin packages" },
  { path: "site/", note: "Astro source for this website" },
  { path: "docs/", note: "built static site served by GitHub Pages" },
  { path: "assets/", note: "README banner, demo GIF and generated brand assets" },
  { path: "README.md", note: "full documentation and instructions" },
  { path: "LICENSE", note: "MIT, © 2026 Chethan Kumar Jagadish Ulavi" },
];

export interface ProfileCard {
  key: "quick" | "standard" | "full";
  name: string;
  label: string;
  when: string;
  output: string;
  bullets: string[];
  stamp: string;
}

export const profiles: ProfileCard[] = [
  {
    key: "quick",
    name: "Quick",
    label: "No docs",
    when: "Small projects, bug fixes and small changes with no high-risk trigger.",
    output: "Chat-only scope, assumptions and acceptance checks.",
    bullets: [
      "Answers in chat, writes nothing",
      "Up to 3 blocking questions in one batch",
      "Escalates if a real risk appears",
    ],
    stamp: "01",
  },
  {
    key: "standard",
    name: "Standard",
    label: "3 core files",
    when: "Docs or traceability requested, multiple sessions or components, or a shared contract changes.",
    output: "docs/SPEC.md, docs/PLAN.md, docs/DECISIONS.md and optional AGENTS.md.",
    bullets: [
      "Decision ledger with DEC-xx rows",
      "Explicit AS-xx assumptions",
      "Symmetric DEC <-> FR/NFR links",
    ],
    stamp: "02",
  },
  {
    key: "full",
    name: "Full",
    label: "Phase gates",
    when: "Money, permissions, privacy, safety, regulated data, migrations, multiple teams or long-lived production.",
    output: "Standard plus TESTING.md, NAVIGATION.md, DEPLOYMENT.md and phase gates.",
    bullets: [
      "Testing and regression groups",
      "UI navigation and deploy docs",
      "Four phase gates bound to evidence",
    ],
    stamp: "03",
  },
];

export interface ModeCard {
  name: string;
  writes: string;
  body: string;
  tone: "red" | "yellow" | "cream" | "ink";
}

export const modeCards: ModeCard[] = [
  {
    name: "Quick",
    writes: "Nothing",
    body: "Chat-only scope, acceptance checks or the smallest complete change.",
    tone: "yellow",
  },
  {
    name: "Plan",
    writes: "Profile files",
    body: "Spec, architecture review, plan, decisions and user-run validation.",
    tone: "red",
  },
  {
    name: "Grill",
    writes: "Nothing",
    body: "Opt-in exhaustive interview in numbered batches with defaults and deferrals.",
    tone: "cream",
  },
  {
    name: "Assess",
    writes: "Nothing",
    body: "Read-only feasibility comparison ending in Go, Clarify or No-go.",
    tone: "ink",
  },
  {
    name: "Converge",
    writes: "Evidence.md",
    body: "Tie delivered code and tests to FR/NFR using only your reported output.",
    tone: "yellow",
  },
  {
    name: "Audit",
    writes: "Nothing by default",
    body: "Ranked repository audit with file:line evidence and net savings.",
    tone: "cream",
  },
  {
    name: "Review",
    writes: "Nothing by default",
    body: "Diff or PR review against the locked spec, ending Ship or Fix first.",
    tone: "red",
  },
];

export interface LedgerRow {
  id: string;
  kind: string;
  text: string;
  link: string;
  tone: string;
}

export const ledgerRows: LedgerRow[] = [
  { id: "DEC-001", kind: "decision", text: "Right-size process to risk", link: "FR-001", tone: "locked" },
  { id: "AS-001", kind: "assumption", text: "One team, two sessions", link: "revisit", tone: "watch" },
  { id: "FR-003", kind: "requirement", text: "Every requirement has a test", link: "T-004", tone: "linked" },
  { id: "EV-001", kind: "evidence", text: "Validator exited 0 (user-reported)", link: "Pass", tone: "pass" },
];
