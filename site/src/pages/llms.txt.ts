import type { APIRoute } from "astro";
import { site, playbooks, playbookFamilies, faqs, limits } from "@/data/site";
import { abs } from "@/lib/url";

export const GET: APIRoute = () => {
  const lines: string[] = [];
  lines.push(`# ${site.name}`);
  lines.push("");
  lines.push(`> ${site.longDescription}`);
  lines.push("");
  lines.push(`Version ${site.version}, reviewed ${site.lastReviewedLabel}. License: ${site.license}. Author: ${site.author.name} (${site.repo}).`);
  lines.push("");
  lines.push("## Pages");
  lines.push("");
  lines.push(`- [Overview](${abs("")}): what the skill is, the five stages, the decision ledger and honest limits.`);
  lines.push(`- [Install and update](${abs("install/")}): install, use, update and remove with the Python installer, the Claude Code plugin or a manual copy.`);
  lines.push(`- [Reference guides](${abs("playbooks/")}): the 8 reference guides and the deterministic validator, when to use each and what it returns.`);
  lines.push("");
  lines.push("## Five stages");
  lines.push("");
  lines.push("Arc Specs works through Frame, Review, Plan, Verify and Converge. It right-sizes process to risk: Quick stays in chat with no documents, Standard writes three core docs, and Full adds testing, navigation, deployment and phase gates.");
  lines.push("");
  lines.push("## Quick install");
  lines.push("");
  lines.push("```");
  lines.push(`git clone ${site.repo}.git`);
  lines.push("python scripts/install.py --agent claude");
  lines.push(`claude plugin marketplace add ${site.repoSlug}`);
  lines.push("claude plugin install arc-specs@arc-specs");
  lines.push("```");
  lines.push("");
  lines.push("Requires an agent that can read and write files and fetch web pages. No scripts, API keys, accounts or configuration files are required for the skill itself. The optional installer and validator need Python 3.10+ and use only the standard library.");
  lines.push("");
  lines.push("## The 8 reference guides");
  lines.push("");
  for (const family of playbookFamilies) {
    lines.push(`### ${family.name}`);
    lines.push("");
    for (const p of playbooks.filter((item) => item.family === family.name)) {
      lines.push(`- [${p.title}](${abs(`playbooks/#${p.slug}`)}): ${p.when} Output: ${p.output}`);
    }
    lines.push("");
  }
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
  lines.push("## Plain files");
  lines.push("");
  lines.push(`- [Full text for assistants](${abs("llms-full.txt")})`);
  lines.push(`- [Sitemap](${abs("sitemap.xml")})`);
  lines.push(`- [Source repository](${site.repo})`);
  lines.push("");
  return new Response(lines.join("\n"), {
    headers: { "Content-Type": "text/plain; charset=utf-8" },
  });
};
