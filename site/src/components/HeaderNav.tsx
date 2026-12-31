import CardNav from "@/components/reactbits/CardNav";
import { LOGO_PATH, LOGO_VIEWBOX } from "@/data/logo";

interface HeaderNavProps {
  homeHref: string;
  installHref: string;
  playbooksHref: string;
  repoHref: string;
}

export default function HeaderNav({
  homeHref,
  installHref,
  playbooksHref,
  repoHref,
}: HeaderNavProps) {
  const items = [
    {
      label: "Explore",
      description: "How Arc Specs turns a rough request into traceable work.",
      links: [
        { label: "Overview", href: homeHref },
        { label: "Five stages", href: `${homeHref}#disciplines` },
        { label: "How it works", href: `${homeHref}#how-it-works` },
      ],
    },
    {
      label: "Installation",
      description: "Three ways to add Arc Specs to your agent.",
      links: [
        { label: "Install guide", href: installHref },
        { label: "Python installer", href: `${installHref}#installer` },
        { label: "Update & remove", href: `${installHref}#update` },
      ],
    },
    {
      label: "Reference guides",
      description: "Eight focused guides loaded on demand.",
      links: [
        { label: "All 8 guides", href: playbooksHref },
        { label: "Architecture review", href: `${playbooksHref}#architecture-review` },
        { label: "Evidence converge", href: `${playbooksHref}#converge` },
      ],
    },
    {
      label: "Project",
      description: "Open-source, MIT-licensed plain Markdown.",
      links: [
        { label: "GitHub repository", href: repoHref },
        { label: "Raise an issue", href: `${repoHref}/issues` },
        { label: "Open a PR", href: `${repoHref}/pulls` },
      ],
    },
  ];

  const logo = (
    <span className="brand-inline">
      <svg
        width="26"
        height="26"
        viewBox={LOGO_VIEWBOX}
        fill="none"
        aria-hidden="true"
        className="brand__mark"
      >
        <path d={LOGO_PATH} fill="currentColor" />
      </svg>
      <span className="brand__name">Arc Specs</span>
    </span>
  );

  return (
    <CardNav
      logo={logo}
      logoAlt="Arc Specs, back to overview"
      logoHref={homeHref}
      items={items}
      cta={{ label: "Install", href: installHref }}
      cardEffect="rise"
      openOn="click"
      maxWidth={960}
      cardHeight={164}
    />
  );
}
