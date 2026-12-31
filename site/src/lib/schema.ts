import {
  playbooks,
  site,
  faqs,
  installFaqs,
  type Faq,
} from "@/data/site";
import { abs } from "@/lib/url";

type Json = Record<string, unknown>;

const AUTHOR_ID = `${site.home}#author`;
const WEBSITE_ID = `${site.home}#website`;
const SOFTWARE_ID = `${site.home}#software`;
const OG_IMAGE = abs("og-image.png");

function person(): Json {
  return {
    "@type": "Person",
    "@id": AUTHOR_ID,
    name: site.author.name,
    url: site.author.github,
    sameAs: [site.author.github],
    email: `mailto:${site.author.email}`,
  };
}

function website(): Json {
  return {
    "@type": "WebSite",
    "@id": WEBSITE_ID,
    url: site.home,
    name: site.name,
    alternateName: site.skillId,
    description: site.longDescription,
    inLanguage: "en",
    publisher: { "@id": AUTHOR_ID },
  };
}

function software(): Json {
  return {
    "@type": "SoftwareApplication",
    "@id": SOFTWARE_ID,
    name: site.name,
    alternateName: site.skillId,
    applicationCategory: "DeveloperApplication",
    applicationSubCategory: "Project planning, specification and traceability Agent Skill",
    operatingSystem:
      "Any Agent Skills host: Claude Code, Codex, Cursor, OpenCode, Antigravity",
    description: site.longDescription,
    url: site.home,
    downloadUrl: site.repo,
    codeRepository: site.repo,
    softwareVersion: site.version,
    datePublished: site.lastReviewed,
    dateModified: site.lastReviewed,
    license: site.licenseUrl,
    isAccessibleForFree: true,
    encodingFormat: "text/markdown",
    softwareRequirements:
      "An agent that can read and write files and fetch web pages. Python 3.10+ is optional, only for the installer, validator and plugin builder, and uses the standard library alone.",
    offers: {
      "@type": "Offer",
      price: "0",
      priceCurrency: "USD",
    },
    author: { "@id": AUTHOR_ID },
    publisher: { "@id": AUTHOR_ID },
    keywords:
      "Arc Specs, Agent Skills, project planning, decision ledger, DEC-xx, FR-xx traceability, explicit assumptions, architecture review, deterministic validator, evidence over claims, Claude Code skill, Codex skill, OpenCode skill",
  };
}

function faqPage(items: Faq[], url: string, name: string): Json {
  return {
    "@type": "FAQPage",
    "@id": `${url}#faq`,
    url: `${url}#faq`,
    name,
    inLanguage: "en",
    isPartOf: { "@id": WEBSITE_ID },
    mainEntity: items.map((item) => ({
      "@type": "Question",
      name: item.question,
      acceptedAnswer: {
        "@type": "Answer",
        text: item.answer,
      },
    })),
  };
}

function breadcrumb(pageUrl: string, pageName: string): Json {
  return {
    "@type": "BreadcrumbList",
    "@id": `${pageUrl}#breadcrumb`,
    itemListElement: [
      {
        "@type": "ListItem",
        position: 1,
        name: "Overview",
        item: site.home,
      },
      {
        "@type": "ListItem",
        position: 2,
        name: pageName,
        item: pageUrl,
      },
    ],
  };
}

export type PageKey = "home" | "install" | "playbooks" | "notFound";

export function buildGraph(options: {
  page: PageKey;
  title: string;
  description: string;
  path?: string;
  noindex?: boolean;
}): Json {
  const { page, title, description, path = "", noindex = false } = options;
  const pageUrl = abs(path);
  const graph: Json[] = [website(), software(), person()];

  const pageNode: Json = {
    "@type": page === "playbooks" ? "CollectionPage" : "WebPage",
    "@id": `${pageUrl}#webpage`,
    url: pageUrl,
    name: title,
    description,
    inLanguage: "en",
    isPartOf: { "@id": WEBSITE_ID },
    about: { "@id": SOFTWARE_ID },
    author: { "@id": AUTHOR_ID },
    primaryImageOfPage: {
      "@type": "ImageObject",
      url: OG_IMAGE,
      width: 1200,
      height: 630,
    },
    datePublished: site.lastReviewed,
    dateModified: site.lastReviewed,
  };

  if (noindex) {
    pageNode.isPartOf = { "@id": WEBSITE_ID };
  }

  if (page === "install" || page === "playbooks") {
    pageNode.breadcrumb = { "@id": `${pageUrl}#breadcrumb` };
    graph.push(
      breadcrumb(pageUrl, page === "install" ? "Install & update" : "Reference guides"),
    );
  }

  if (page === "playbooks") {
    pageNode.mainEntity = {
      "@type": "ItemList",
      "@id": `${pageUrl}#playbook-list`,
      numberOfItems: playbooks.length,
      itemListOrder: "https://schema.org/ItemListOrderAscending",
      itemListElement: playbooks.map((p, i) => ({
        "@type": "ListItem",
        position: i + 1,
        url: `${pageUrl}#${p.slug}`,
        item: {
          "@type": "CreativeWork",
          "@id": `${pageUrl}#${p.slug}`,
          name: p.title,
          alternateName: p.file,
          description: `${p.when} Output: ${p.output}`,
          isPartOf: { "@id": SOFTWARE_ID },
          creator: { "@id": AUTHOR_ID },
          url: `${pageUrl}#${p.slug}`,
        },
      })),
    };
  }

  graph.push(pageNode);

  if (page === "home") {
    graph.push(
      faqPage(faqs, site.home, "Frequently asked questions about Arc Specs"),
    );
  }

  if (page === "install") {
    graph.push(
      faqPage(installFaqs, pageUrl, "Install and update questions"),
      {
        "@type": "HowTo",
        "@id": `${pageUrl}#howto`,
        name: "How to install Arc Specs",
        description:
          "Install the free, MIT-licensed Arc Specs Agent Skill with the Python installer, the Claude Code plugin marketplace, or a manual copy.",
        totalTime: "PT1M",
        tool: [{ "@id": SOFTWARE_ID }],
        step: [
          {
            "@type": "HowToStep",
            position: 1,
            name: "Clone the repository",
            text: "Clone https://github.com/Chethankumar443/Arc-Specs.git and open a terminal in the checkout. The installer and validator live in scripts/.",
            url: `${pageUrl}#installer`,
          },
          {
            "@type": "HowToStep",
            position: 2,
            name: "Install the skill",
            text: "Run python scripts/install.py --agent claude for Claude Code at user scope, or use --scope project, --skills-dir for another host, or copy the skill folder by hand. Use py -3 on Windows when python is unavailable.",
          },
          {
            "@type": "HowToStep",
            position: 3,
            name: "Open your project and ask for a plan",
            text: "Start a session in your project and describe the work. Small changes stay chat-only in the Quick profile; larger work gets a decision ledger and traceable requirements.",
          },
          {
            "@type": "HowToStep",
            position: 4,
            name: "Run the validator yourself",
            text: "Run verify_specs.py with the profile you used. Exit 0 means the documents are structurally traceable; the agent never runs your build, test or deploy commands.",
          },
        ],
      },
    );
  }

  return {
    "@context": "https://schema.org",
    "@graph": graph,
  };
}

export function serializeJsonLd(data: unknown): string {
  return JSON.stringify(data).replace(/</g, "\\u003c");
}
