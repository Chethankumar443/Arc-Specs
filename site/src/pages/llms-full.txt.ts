import type { APIRoute } from "astro";
import {
  site,
  playbooks,
  playbookFamilies,
  capabilities,
  faqs,
  installFaqs,
  limits,
  hostPaths,
  usagePrompts,
  factsStrip,
  fiveStages,
} from "@/data/site";
import { abs } from "@/lib/url";

export const GET: APIRoute = () => {
  const lines: string[] = [];
  lines.push(`# ${site.name}`);
  lines.push(`${site.tagline}`);
  lines.push("");
  lines.push(`URL: ${abs("")}`);
  lines.push(`Repository: ${site.repo}`);
  lines.push(`Author: ${site.author.name} (${site.author.github}, ${site.author.email})`);
  lines.push(`License: ${site.license}, copyright 2026 ${site.author.name}`);
  lines.push(`Version: ${site.version}, last reviewed ${site.lastReviewedLabel}`);
  lines.push("");
  lines.push("## Summary");
  lines.push("");
  lines.push(site.longDescription);
  lines.push("");
  lines.push(site.shortDescription);
  lines.push("");
  lines.push("## At a glance");
  lines.push("");
  for (const fact of factsStrip) lines.push(`- ${fact.label}: ${fact.value}. ${fact.note}`);
  lines.push("");
  lines.push("## How the loop works");
  lines.push("");
  lines.push("1. Frame the work. The agent reads the repository, chooses a right-sized profile (Quick, Standard or Full), asks only genuine blocking questions in one batch and records every material unknown as an explicit AS-xx assumption.");
  lines.push("2. Review and plan. It applies a critical architecture review, records DEC-xx decisions with the strongest rejected alternatives and risks, and writes only the artifacts the selected profile needs.");
  lines.push("3. Verify and hand off. You run the deterministic validator. Exit 0 proves structural traceability; the handoff names the first runnable task and the commands you run yourself.");
  lines.push("4. Converge with evidence. After the build, paste your command output. Converge records docs/EVIDENCE.md only from what you reported, separates code observations from test results, and reports drift.");
  lines.push("");
  lines.push("## Five stages");
  lines.push("");
  for (const d of fiveStages) {
    lines.push(`- ${d.name} (${d.full}), ${d.verb.toLowerCase()}: ${d.job} Signal: ${d.signal} Timeline: ${d.timeline}`);
  }
  lines.push("");
  lines.push("## Capabilities");
  lines.push("");
  for (const cap of capabilities) lines.push(`- ${cap.title} (${cap.files}): ${cap.body}`);
  lines.push("");
  lines.push("## The 8 reference guides");
  lines.push("");
  for (const family of playbookFamilies) {
    lines.push(`### ${family.name}`);
    lines.push("");
    lines.push(family.note);
    lines.push("");
    for (const p of playbooks.filter((item) => item.family === family.name)) {
      lines.push(`#### ${p.title}`);
      lines.push("");
      lines.push(`Reference: ${p.file}`);
      lines.push("");
      lines.push(`Use it when: ${p.when}`);
      lines.push(`What you get: ${p.output}`);
      lines.push(`Example prompt: ${p.prompt}`);
      lines.push("");
    }
  }
  lines.push("## Install, use, update and remove");
  lines.push("");
  lines.push("There are three routes. Use one route per agent.");
  lines.push("");
  lines.push("### Route A: Python installer");
  lines.push("");
  lines.push("Requires Python 3.10+ (standard library only). Run from the Arc Specs checkout.");
  lines.push("");
  lines.push("```");
  lines.push("python scripts/install.py --agent claude");
  lines.push("python scripts/install.py --agent claude --scope project");
  lines.push("python scripts/install.py --skills-dir ~/.config/opencode/skills");
  lines.push("python scripts/install.py --agent claude --dry-run");
  lines.push("python scripts/install.py --agent claude --force");
  lines.push("python scripts/install.py --agent claude --hook .");
  lines.push("```");
  lines.push("");
  lines.push("Use py -3 on Windows or python3 on macOS and Linux when python is unavailable. The installer refuses unsafe destinations and never modifies your project documents.");
  lines.push("");
  lines.push("### Route B: Claude Code plugin");
  lines.push("");
  lines.push("```");
  lines.push(`claude plugin marketplace add ${site.repoSlug}`);
  lines.push("/plugin marketplace add " + site.repoSlug);
  lines.push("claude plugin install arc-specs@arc-specs");
  lines.push("/plugin install arc-specs@arc-specs");
  lines.push("claude plugin list");
  lines.push("claude plugin update arc-specs@arc-specs");
  lines.push("claude plugin uninstall arc-specs@arc-specs");
  lines.push("claude plugin marketplace update arc-specs");
  lines.push("```");
  lines.push("");
  lines.push("Five installable plugins ship in the marketplace: arc-specs (core, required), arc-specs-cloud (cloud-session edition), arc-specs-ponytail, arc-specs-find-skills and arc-specs-prompt-translator. Integration plugins bundle routing only and never install companion skills or hooks. The plugin skill is namespaced as /arc-specs:arc-specs.");
  lines.push("");
  lines.push("### Route C: manual copy");
  lines.push("");
  lines.push(`Clone ${site.repo}.git, then copy the package root into your agent's skills directory. A copy in .agents/skills/arc-specs/ works for Antigravity, OpenCode, Codex, Cursor and most Agent Skills hosts; Claude Code reads .claude/skills/arc-specs/. Keep SKILL.md at the root of the installed folder. Update by replacing the folder; remove by deleting it.`);
  lines.push("");
  lines.push("### Host paths");
  lines.push("");
  for (const row of hostPaths) lines.push(`- ${row.host}: project ${row.project}; global ${row.global}`);
  lines.push("");
  lines.push("### Everyday prompts");
  lines.push("");
  for (const item of usagePrompts) lines.push(`- ${item.job}: "${item.prompt}"`);
  lines.push("");
  lines.push("## Honest limits");
  lines.push("");
  for (const limit of limits) lines.push(`- ${limit}`);
  lines.push("");
  lines.push("## Frequently asked questions");
  lines.push("");
  for (const faq of faqs) {
    lines.push(`### ${faq.question}`);
    lines.push("");
    lines.push(faq.answer);
    lines.push("");
  }
  lines.push("## Install and update questions");
  lines.push("");
  for (const faq of installFaqs) {
    lines.push(`### ${faq.question}`);
    lines.push("");
    lines.push(faq.answer);
    lines.push("");
  }
  lines.push("## Source repository layout");
  lines.push("");
  lines.push("- SKILL.md: hub with router, profiles, quick path, mode contracts and command policy");
  lines.push("- references/: 6 reference guides loaded on demand");
  lines.push("- scripts/: verify_specs.py, install.py and build_plugins.py");
  lines.push("- hooks/: optional user-installed pre-commit hook");
  lines.push("- evals/: behavioral scenarios and scoring rubric");
  lines.push("- plugins/: five generated installable plugin packages");
  lines.push("- site/: Astro source for the website");
  lines.push("- docs/: built static site deployed to GitHub Pages");
  lines.push("- assets/: README banner and brand assets");
  lines.push("- README.md: full documentation and FAQ");
  lines.push("- LICENSE: MIT");
  lines.push("");
  return new Response(lines.join("\n"), {
    headers: { "Content-Type": "text/plain; charset=utf-8" },
  });
};
