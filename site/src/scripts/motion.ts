// GSAP motion layer for Arc Specs.
// Every animation is scoped with gsap.context() and reverted before Astro's
// ClientRouter swaps the page. All decoration is additive: content stays
// readable and navigable without JavaScript and for reduced-motion users.

import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
import { Flip } from "gsap/Flip";
import { DrawSVGPlugin } from "gsap/DrawSVGPlugin";

gsap.registerPlugin(ScrollTrigger, SplitText, Flip, DrawSVGPlugin);

const FINE_POINTER = "(hover: hover) and (pointer: fine)";

type Cleanup = () => void;

function prefersReducedMotion(): boolean {
  return (
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
}

function showEverything() {
  document.documentElement.classList.remove("motion");
  document.querySelectorAll<HTMLElement>("[data-reveal]").forEach((el) => {
    el.classList.add("is-visible");
  });
}

export function initMotion(): Cleanup {
  if (prefersReducedMotion()) {
    showEverything();
    return () => {};
  }

  let active = true;
  let started = false;
  let ctx: gsap.Context | null = null;
  const cleanups: Cleanup[] = [];
  const liveAnimations: gsap.core.Animation[] = [];
  const splits: SplitText[] = [];

  const track = <T extends gsap.core.Animation>(animation: T): T => {
    liveAnimations.push(animation);
    return animation;
  };

  // Safety net: if something in this module takes too long or fails on a
  // client-side navigation, never leave reveal content invisible.
  const guardTimer = window.setTimeout(() => {
    if (active && !started) {
      showEverything();
    }
  }, 3200);
  cleanups.push(() => window.clearTimeout(guardTimer));

  const start = () => {
    if (!active || started) return;
    started = true;
    window.clearTimeout(guardTimer);
    document.documentElement.classList.add("motion-ready");

    try {
      ctx = gsap.context(() => {
        const finePointer = window.matchMedia(FINE_POINTER).matches;

        /* ---------------------------------------------------------
           Header + reveal system
           --------------------------------------------------------- */

        const headerBar = document.querySelector<HTMLElement>(".site-header__bar");
        if (headerBar) {
          gsap.from(headerBar, { y: -18, opacity: 0, duration: 0.7, ease: "power3.out" });
        }

        const reveals = gsap.utils.toArray<HTMLElement>("[data-reveal]");
        reveals.forEach((el) => {
          const markVisible = () => el.classList.add("is-visible");
          gsap.fromTo(
            el,
            { y: 30, opacity: 0 },
            {
              y: 0,
              opacity: 1,
              duration: 0.85,
              ease: "power3.out",
              onStart: markVisible,
              onComplete: markVisible,
              scrollTrigger: {
                trigger: el,
                start: "top 88%",
                once: true,
              },
            },
          );
        });

        /* ---------------------------------------------------------
           Hero / inner-page hero entrance
           --------------------------------------------------------- */

        const hero = document.querySelector<HTMLElement>(".hx-hero");
        const pageHeroItems = gsap.utils.toArray<HTMLElement>(".hx-page-hero__item");
        const notFoundCode = document.querySelector<HTMLElement>("[data-notfound-code]");
        const introTl = gsap.timeline({ defaults: { ease: "power3.out" } });

        if (hero) {
          const badge = hero.querySelector<HTMLElement>(".hx-hero__badge");
          const words = hero.querySelectorAll<HTMLElement>(".hx-split-word");
          const copyBits = hero.querySelectorAll<HTMLElement>(
            ".hx-hero__lead, .hx-hero__actions, .hx-hero__proof",
          );
          const visual = hero.querySelector<HTMLElement>(".hx-hero__visual");
          const mockBits = hero.querySelectorAll<HTMLElement>("[data-hero-row], [data-hero-file]");
          const marquee = hero.querySelector<HTMLElement>(".hx-marquee");

          if (badge) {
            introTl.from(badge, { y: -14, opacity: 0, duration: 0.55 });
          }
          if (words.length) {
            introTl.from(
              words,
              {
                yPercent: 118,
                rotate: 3,
                opacity: 0,
                duration: 0.9,
                stagger: 0.055,
                ease: "power4.out",
              },
              "-=0.28",
            );
          }
          if (copyBits.length) {
            introTl.from(
              copyBits,
              { y: 18, opacity: 0, duration: 0.7, stagger: 0.08 },
              "-=0.45",
            );
          }
          if (visual) {
            introTl.from(
              visual,
              {
                y: 46,
                opacity: 0,
                scale: 0.95,
                duration: 1.05,
                ease: "power3.out",
              },
              "-=0.68",
            );
          }
          if (mockBits.length) {
            introTl.from(
              mockBits,
              { x: 12, opacity: 0, duration: 0.45, stagger: 0.05 },
              "-=0.42",
            );
          }
          if (marquee) {
            introTl.from(marquee, { opacity: 0, y: 14, duration: 0.6 }, "-=0.3");
          }
        }

        if (pageHeroItems.length) {
          introTl.from(pageHeroItems, {
            y: 24,
            opacity: 0,
            duration: 0.75,
            stagger: 0.09,
          });
        }

        if (notFoundCode) {
          introTl
            .fromTo(
              notFoundCode,
              { y: 38, opacity: 0, scale: 0.94, rotate: -2 },
              { y: 0, opacity: 1, scale: 1, rotate: 0, duration: 1, ease: "power4.out" },
            )
            .from(
              document.querySelectorAll<HTMLElement>("[data-notfound-item]"),
              { y: 18, opacity: 0, duration: 0.65, stagger: 0.09 },
              "-=0.55",
            );
        }

        /* ---------------------------------------------------------
           Ambient backdrop, cursor light, marquees
           --------------------------------------------------------- */

        gsap.utils.toArray<HTMLElement>(".fx-backdrop__orb").forEach((orb, i) => {
          gsap.to(orb, {
            x: i % 2 === 0 ? 48 : -42,
            y: i === 1 ? 56 : -34,
            duration: 13 + i * 4,
            ease: "sine.inOut",
            yoyo: true,
            repeat: -1,
          });
        });

        const glow = document.querySelector<HTMLElement>(".cursor-glow");
        if (glow && finePointer) {
          gsap.set(glow, { x: window.innerWidth / 2, y: window.innerHeight / 2 });
          const glowX = gsap.quickTo(glow, "x", { duration: 0.55, ease: "power3" });
          const glowY = gsap.quickTo(glow, "y", { duration: 0.55, ease: "power3" });
          const onPointerMove = (event: PointerEvent) => {
            glowX(event.clientX);
            glowY(event.clientY);
          };
          window.addEventListener("pointermove", onPointerMove, { passive: true });
          cleanups.push(() => window.removeEventListener("pointermove", onPointerMove));
        }

        gsap.utils.toArray<HTMLElement>("[data-marquee]").forEach((wrapper) => {
          const trackEl = wrapper.querySelector<HTMLElement>(
            ".hx-marquee__track, .hx-guide-marquee__track",
          );
          if (!trackEl) return;
          const isGuides = trackEl.classList.contains("hx-guide-marquee__track");
          gsap.to(trackEl, {
            xPercent: -50,
            duration: isGuides ? 44 : 30,
            ease: "none",
            repeat: -1,
          });
        });

        /* ---------------------------------------------------------
           Hero tilt, floating chips, parallax orbs, magnetic buttons
           --------------------------------------------------------- */

        if (finePointer) {
          gsap.utils.toArray<HTMLElement>(".hx-hero__visual").forEach((zone) => {
            const tiltEl = zone.querySelector<HTMLElement>("[data-tilt]");
            if (!tiltEl) return;
            gsap.set(tiltEl, { transformPerspective: 1200, transformOrigin: "50% 50%" });
            const rotX = gsap.quickTo(tiltEl, "rotationX", { duration: 0.5, ease: "power3" });
            const rotY = gsap.quickTo(tiltEl, "rotationY", { duration: 0.5, ease: "power3" });
            const onMove = (event: PointerEvent) => {
              const rect = zone.getBoundingClientRect();
              if (!rect.width || !rect.height) return;
              const px = (event.clientX - rect.left) / rect.width - 0.5;
              const py = (event.clientY - rect.top) / rect.height - 0.5;
              rotX(-py * 7);
              rotY(px * 9);
            };
            const onLeave = () => {
              rotX(0);
              rotY(0);
            };
            zone.addEventListener("pointermove", onMove);
            zone.addEventListener("pointerleave", onLeave);
            cleanups.push(() => {
              zone.removeEventListener("pointermove", onMove);
              zone.removeEventListener("pointerleave", onLeave);
            });
          });

          gsap.utils.toArray<HTMLElement>(".btn--magnetic").forEach((button) => {
            const xTo = gsap.quickTo(button, "x", { duration: 0.35, ease: "power3" });
            const yTo = gsap.quickTo(button, "y", { duration: 0.35, ease: "power3" });
            const onMove = (event: PointerEvent) => {
              const rect = button.getBoundingClientRect();
              if (!rect.width || !rect.height) return;
              xTo((event.clientX - (rect.left + rect.width / 2)) * 0.22);
              yTo((event.clientY - (rect.top + rect.height / 2)) * 0.28);
            };
            const onLeave = () => {
              xTo(0);
              yTo(0);
            };
            button.addEventListener("pointermove", onMove);
            button.addEventListener("pointerleave", onLeave);
            cleanups.push(() => {
              button.removeEventListener("pointermove", onMove);
              button.removeEventListener("pointerleave", onLeave);
            });
          });

          gsap.utils.toArray<HTMLElement>("[data-spotlight]").forEach((card) => {
            const onMove = (event: PointerEvent) => {
              const rect = card.getBoundingClientRect();
              if (!rect.width || !rect.height) return;
              card.style.setProperty("--spot-x", `${event.clientX - rect.left}px`);
              card.style.setProperty("--spot-y", `${event.clientY - rect.top}px`);
            };
            card.addEventListener("pointermove", onMove, { passive: true });
            cleanups.push(() => card.removeEventListener("pointermove", onMove));
          });
        }

        const floatChips = gsap.utils.toArray<HTMLElement>("[data-float]");
        if (floatChips.length) {
          gsap.to(floatChips, {
            y: -10,
            duration: 3.2,
            ease: "sine.inOut",
            yoyo: true,
            repeat: -1,
            stagger: 0.45,
          });
        }

        const parallaxOrbs = gsap.utils.toArray<HTMLElement>(
          ".hx-page-hero__orb, .hx-notfound__orb",
        );
        parallaxOrbs.forEach((orb, i) => {
          const host = orb.parentElement;
          if (!host) return;
          gsap.to(orb, {
            yPercent: i % 2 === 0 ? 22 : -18,
            ease: "none",
            scrollTrigger: {
              trigger: host,
              start: "top top",
              end: "bottom top",
              scrub: 0.5,
            },
          });
        });

        const halo = document.querySelector<HTMLElement>(".hx-hero__halo");
        if (halo && hero) {
          gsap.to(halo, {
            yPercent: 16,
            ease: "none",
            scrollTrigger: {
              trigger: hero,
              start: "top top",
              end: "bottom top",
              scrub: 0.6,
            },
          });
        }

        /* ---------------------------------------------------------
           SplitText: statement scrub + CTA headline
           --------------------------------------------------------- */

        gsap.utils.toArray<HTMLElement>("[data-scrub-words]").forEach((statement) => {
          try {
            const split = SplitText.create(statement, {
              type: "words",
              wordsClass: "hx-word",
              ignore: ".hx-inline-chip",
            });
            splits.push(split);
            if (split.words.length) {
              gsap.fromTo(
                split.words,
                { opacity: 0.16 },
                {
                  opacity: 1,
                  ease: "none",
                  stagger: 0.08,
                  scrollTrigger: {
                    trigger: statement,
                    start: "top 82%",
                    end: "bottom 56%",
                    scrub: 0.6,
                  },
                },
              );
            }
            const chips = statement.querySelectorAll<HTMLElement>(".hx-inline-chip");
            if (chips.length) {
              gsap.from(chips, {
                scale: 0.4,
                opacity: 0,
                duration: 0.5,
                stagger: 0.2,
                ease: "back.out(1.7)",
                scrollTrigger: {
                  trigger: statement,
                  start: "top 74%",
                  once: true,
                },
              });
            }
          } catch {
            /* SplitText is an enhancement; the statement stays readable. */
          }
        });

        gsap.utils.toArray<HTMLElement>("[data-split-cta]").forEach((title) => {
          try {
            const split = SplitText.create(title, {
              type: "words",
              wordsClass: "hx-cta-word",
            });
            splits.push(split);
            if (split.words.length) {
              gsap.from(split.words, {
                yPercent: 110,
                opacity: 0,
                duration: 0.8,
                stagger: 0.04,
                ease: "power3.out",
                scrollTrigger: {
                  trigger: title,
                  start: "top 85%",
                  once: true,
                },
              });
            }
          } catch {
            /* keep the headline visible */
          }
        });

        /* ---------------------------------------------------------
           Counters
           --------------------------------------------------------- */

        gsap.utils.toArray<HTMLElement>("[data-count]").forEach((el) => {
          const target = Number(el.dataset.count);
          if (!Number.isFinite(target)) return;
          const counter = { value: 0 };
          gsap.to(counter, {
            value: target,
            duration: 1.4,
            ease: "power2.out",
            snap: { value: 1 },
            scrollTrigger: { trigger: el, start: "top 88%", once: true },
            onUpdate: () => {
              el.textContent = String(Math.round(counter.value));
            },
            onComplete: () => {
              el.textContent = String(target);
            },
          });
        });

        /* ---------------------------------------------------------
           Sticky profile stack
           --------------------------------------------------------- */

        const profileEls = gsap.utils.toArray<HTMLElement>(".hx-profile");
        profileEls.forEach((profile, index) => {
          const card = profile.querySelector<HTMLElement>("[data-profile-card]");
          if (!card) return;
          gsap.fromTo(
            card,
            { opacity: 0 },
            {
              opacity: 1,
              duration: 0.65,
              ease: "power2.out",
              scrollTrigger: { trigger: profile, start: "top 88%", once: true },
            },
          );
          const next = profileEls[index + 1];
          if (!next) return;
          gsap.to(card, {
            scale: 0.94,
            y: -10,
            ease: "none",
            scrollTrigger: {
              trigger: next,
              start: "top 92%",
              end: "top 34%",
              scrub: 0.4,
            },
          });
        });

        /* ---------------------------------------------------------
           Stages: tab rail + panel transitions
           --------------------------------------------------------- */

        const stageTabs = document.querySelector<HTMLElement>("[data-stage-tabs]");
        if (stageTabs) {
          const tabs = Array.from(stageTabs.querySelectorAll<HTMLElement>('[role="tab"]'));
          gsap.from(tabs, {
            x: -16,
            opacity: 0,
            duration: 0.5,
            stagger: 0.06,
            ease: "power2.out",
            scrollTrigger: { trigger: stageTabs, start: "top 82%", once: true },
          });
          const activePanel = document.querySelector<HTMLElement>(
            '.hx-stage-panel.is-active:not([hidden])',
          );
          if (activePanel) {
            const panelItems = activePanel.querySelectorAll<HTMLElement>(".hx-stage-panel__anim");
            gsap.from(panelItems, {
              y: 16,
              opacity: 0,
              duration: 0.55,
              stagger: 0.06,
              ease: "power2.out",
              scrollTrigger: { trigger: activePanel, start: "top 82%", once: true },
            });
          }
        }

        const onTabChange = (event: Event) => {
          const detail = (
            event as CustomEvent<{
              group: HTMLElement;
              tab: HTMLElement;
              panel: HTMLElement | null;
            }>
          ).detail;
          if (!detail) return;
          const { group, tab, panel } = detail;

          if (group.hasAttribute("data-stage-tabs")) {
            const tabs = Array.from(group.querySelectorAll<HTMLElement>('[role="tab"]'));
            const index = Math.max(0, tabs.indexOf(tab));
            const fill = document.querySelector<HTMLElement>("[data-stage-fill]");
            if (fill && tabs.length) {
              track(
                gsap.to(fill, {
                  scaleY: (index + 1) / tabs.length,
                  duration: 0.5,
                  ease: "power2.out",
                  overwrite: true,
                }),
              );
            }
            if (panel) {
              const items = panel.querySelectorAll<HTMLElement>(".hx-stage-panel__anim");
              if (items.length) {
                track(
                  gsap.fromTo(
                    items,
                    { y: 16, opacity: 0 },
                    {
                      y: 0,
                      opacity: 1,
                      duration: 0.5,
                      stagger: 0.055,
                      ease: "power2.out",
                      overwrite: true,
                    },
                  ),
                );
              }
            }
          } else if (panel) {
            const card = panel.querySelector<HTMLElement>(".hx-route-card") ?? panel;
            track(
              gsap.fromTo(
                card,
                { y: 14, opacity: 0 },
                { y: 0, opacity: 1, duration: 0.45, ease: "power2.out", overwrite: true },
              ),
            );
          }
        };
        window.addEventListener("arc:tabchange", onTabChange);
        cleanups.push(() => window.removeEventListener("arc:tabchange", onTabChange));

        /* ---------------------------------------------------------
           Three moves: mini UI choreography
           --------------------------------------------------------- */

        gsap.utils.toArray<HTMLElement>("[data-mini]").forEach((step) => {
          const kind = step.dataset.mini;
          const trigger = { trigger: step, start: "top 78%", once: true };
          if (kind === "chat") {
            gsap.from(step.querySelectorAll<HTMLElement>("[data-bubble]"), {
              y: 14,
              opacity: 0,
              duration: 0.55,
              stagger: 0.16,
              ease: "power2.out",
              scrollTrigger: trigger,
            });
          } else if (kind === "checks") {
            gsap.from(step.querySelectorAll<HTMLElement>("[data-check]"), {
              x: -10,
              opacity: 0,
              duration: 0.45,
              stagger: 0.08,
              ease: "power2.out",
              scrollTrigger: trigger,
            });
          } else if (kind === "terminal") {
            gsap.from(step.querySelectorAll<HTMLElement>("[data-term-line]"), {
              x: -10,
              opacity: 0,
              duration: 0.45,
              stagger: 0.16,
              ease: "power2.out",
              scrollTrigger: trigger,
            });
          }
        });

        /* ---------------------------------------------------------
           Ledger: bars, rows, drawn rail
           --------------------------------------------------------- */

        const ledger = document.querySelector<HTMLElement>("[data-ledger]");
        if (ledger) {
          const ledgerTrigger = { trigger: ledger, start: "top 74%", once: true };
          gsap.from(ledger.querySelectorAll<HTMLElement>("[data-ledger-row]"), {
            x: 18,
            opacity: 0,
            duration: 0.55,
            stagger: 0.09,
            ease: "power2.out",
            scrollTrigger: ledgerTrigger,
          });
          gsap.fromTo(
            ledger.querySelectorAll<HTMLElement>("[data-ledger-bar]"),
            { scaleX: 0 },
            {
              scaleX: 1,
              duration: 0.9,
              stagger: 0.12,
              ease: "power3.out",
              scrollTrigger: ledgerTrigger,
            },
          );
          const railPath = ledger.querySelector<SVGPathElement>(".hx-ledger-rail path");
          if (railPath) {
            gsap.fromTo(
              railPath,
              { drawSVG: "0%" },
              {
                drawSVG: "100%",
                duration: 1.1,
                ease: "power2.out",
                scrollTrigger: ledgerTrigger,
              },
            );
          }
        }

        /* ---------------------------------------------------------
           Guides marquee line draw + footer
           --------------------------------------------------------- */

        document.querySelectorAll<SVGPathElement>(".hx-moves__line path").forEach((path) => {
          const host = path.closest<HTMLElement>(".hx-moves__grid-wrap");
          if (!host) return;
          gsap.fromTo(
            path,
            { strokeDashoffset: 160 },
            {
              strokeDashoffset: 0,
              ease: "none",
              scrollTrigger: {
                trigger: host,
                start: "top 85%",
                end: "bottom 45%",
                scrub: 0.5,
              },
            },
          );
        });

        const footer = document.querySelector<HTMLElement>(".site-footer");
        if (footer) {
          const footerTop = footer.querySelector<HTMLElement>(".footer-top");
          const footerWord = footer.querySelector<HTMLElement>(".footer-wordmark");
          if (footerTop) {
            gsap.from(footerTop, {
              y: 24,
              opacity: 0,
              duration: 0.8,
              ease: "power3.out",
              scrollTrigger: { trigger: footer, start: "top 88%", once: true },
            });
          }
          if (footerWord) {
            gsap.from(footerWord, {
              y: 56,
              opacity: 0,
              duration: 1,
              ease: "power3.out",
              scrollTrigger: { trigger: footer, start: "top 84%", once: true },
            });
          }
        }

        /* ---------------------------------------------------------
           FAQ accordion (smooth height + fade)
           --------------------------------------------------------- */

        const faqItems = Array.from(document.querySelectorAll<HTMLDetailsElement>("[data-faq]"));
        const closeFaq = (item: HTMLDetailsElement, immediate = false) => {
          if (!item.open) return;
          const answer = item.querySelector<HTMLElement>(".faq-item__answer");
          if (!answer) {
            item.open = false;
            return;
          }
          if (immediate) {
            item.open = false;
            gsap.set(answer, { clearProps: "height,opacity" });
            return;
          }
          item.classList.add("is-closing");
          track(
            gsap.to(answer, {
              height: 0,
              opacity: 0,
              duration: 0.3,
              ease: "power2.in",
              overwrite: true,
              onComplete: () => {
                item.open = false;
                item.classList.remove("is-closing");
                gsap.set(answer, { clearProps: "height,opacity" });
              },
            }),
          );
        };

        faqItems.forEach((item) => {
          const summary = item.querySelector<HTMLElement>("summary");
          const answer = item.querySelector<HTMLElement>(".faq-item__answer");
          if (!summary || !answer) return;

          const onClick = (event: Event) => {
            event.preventDefault();
            if (item.open) {
              track(
                gsap.fromTo(
                  answer,
                  { height: answer.offsetHeight, opacity: 1 },
                  {
                    height: 0,
                    opacity: 0,
                    duration: 0.3,
                    ease: "power2.in",
                    overwrite: true,
                    onComplete: () => {
                      item.open = false;
                      item.classList.remove("is-closing");
                      gsap.set(answer, { clearProps: "height,opacity" });
                    },
                  },
                ),
              );
              return;
            }

            faqItems.forEach((other) => {
              if (other !== item) closeFaq(other);
            });

            item.open = true;
            gsap.set(answer, { height: 0, opacity: 0 });
            track(
              gsap.to(answer, {
                height: "auto",
                opacity: 1,
                duration: 0.42,
                ease: "power2.out",
                overwrite: true,
                onComplete: () => gsap.set(answer, { clearProps: "height,opacity" }),
              }),
            );
          };

          summary.addEventListener("click", onClick);
          cleanups.push(() => summary.removeEventListener("click", onClick));
        });

        /* ---------------------------------------------------------
           Playbooks: family filter with GSAP Flip
           --------------------------------------------------------- */

        const filterButtons = Array.from(
          document.querySelectorAll<HTMLButtonElement>("[data-filter]"),
        );
        const playbookCards = Array.from(
          document.querySelectorAll<HTMLElement>("[data-playbook-card]"),
        );
        const filterCount = document.querySelector<HTMLElement>("[data-filter-count]");
        const familyBlocks = Array.from(
          document.querySelectorAll<HTMLElement>("[data-family-block]"),
        );
        const tocGroups = Array.from(document.querySelectorAll<HTMLElement>("[data-toc-group]"));

        if (filterButtons.length && playbookCards.length) {
          const applyFilter = (value: string) => {
            const visibleBefore = playbookCards.filter(
              (card) => !card.classList.contains("is-filtered-out"),
            );
            let state: Flip.FlipState | null = null;
            try {
              state = Flip.getState(visibleBefore);
            } catch {
              state = null;
            }

            let visibleCount = 0;
            playbookCards.forEach((card) => {
              const match = value === "all" || card.dataset.family === value;
              card.classList.toggle("is-filtered-out", !match);
              if (match) visibleCount += 1;
            });
            familyBlocks.forEach((block) => {
              const show = value === "all" || block.dataset.familyBlock === value;
              block.classList.toggle("is-empty", !show);
            });
            tocGroups.forEach((group) => {
              const show = value === "all" || group.dataset.tocGroup === value;
              group.classList.toggle("is-filtered-out", !show);
            });
            filterButtons.forEach((button) => {
              button.setAttribute(
                "aria-pressed",
                button.dataset.filter === value ? "true" : "false",
              );
            });
            if (filterCount) {
              filterCount.textContent = `${visibleCount} guide${visibleCount === 1 ? "" : "s"}`;
            }
            const activeToc = document.querySelector<HTMLElement>(
              ".hx-toc .toc__link.is-active",
            );
            if (activeToc?.closest(".toc__group.is-filtered-out")) {
              activeToc.classList.remove("is-active");
            }

            if (state) {
              try {
                const flip = Flip.from(state, {
                  duration: 0.5,
                  ease: "power2.inOut",
                  scale: true,
                  onEnter: (elements) =>
                    gsap.fromTo(
                      elements,
                      { opacity: 0, scale: 0.94 },
                      { opacity: 1, scale: 1, duration: 0.4, ease: "power2.out" },
                    ),
                  onLeave: (elements) =>
                    gsap.to(elements, {
                      opacity: 0,
                      scale: 0.94,
                      duration: 0.25,
                      ease: "power2.in",
                    }),
                });
                if (flip) track(flip);
              } catch {
                /* filtering still works without the Flip transition */
              }
            }

            window.requestAnimationFrame(() => ScrollTrigger.refresh());
            const refreshTimer = window.setTimeout(() => {
              if (active) ScrollTrigger.refresh();
            }, 560);
            cleanups.push(() => window.clearTimeout(refreshTimer));
          };

          filterButtons.forEach((button) => {
            const onClick = () => applyFilter(button.dataset.filter || "all");
            button.addEventListener("click", onClick);
            cleanups.push(() => button.removeEventListener("click", onClick));
          });
        }

        /* ---------------------------------------------------------
           Scrollspy: install subnav + playbooks TOC
           --------------------------------------------------------- */

        if ("IntersectionObserver" in window) {
          const subnavLinks = Array.from(
            document.querySelectorAll<HTMLAnchorElement>("[data-subnav-link]"),
          );
          if (subnavLinks.length) {
            const sections = subnavLinks
              .map((link) => document.getElementById(link.dataset.subnavLink || ""))
              .filter((el): el is HTMLElement => Boolean(el));
            const observer = new IntersectionObserver(
              (entries) => {
                entries.forEach((entry) => {
                  if (!entry.isIntersecting) return;
                  const id = entry.target.id;
                  subnavLinks.forEach((link) => {
                    link.classList.toggle("is-active", link.dataset.subnavLink === id);
                  });
                });
              },
              { rootMargin: "-130px 0px -62% 0px", threshold: 0 },
            );
            sections.forEach((section) => observer.observe(section));
            cleanups.push(() => observer.disconnect());
          }

          const tocLinks = Array.from(
            document.querySelectorAll<HTMLAnchorElement>("[data-toc-link]"),
          );
          if (tocLinks.length && playbookCards.length) {
            const tocObserver = new IntersectionObserver(
              (entries) => {
                entries.forEach((entry) => {
                  if (!entry.isIntersecting) return;
                  const id = entry.target.id;
                  tocLinks.forEach((link) => {
                    link.classList.toggle("is-active", link.dataset.tocLink === id);
                  });
                });
              },
              { rootMargin: "-130px 0px -64% 0px", threshold: 0 },
            );
            playbookCards.forEach((card) => tocObserver.observe(card));
            cleanups.push(() => tocObserver.disconnect());
          }
        }

        /* Refresh once web fonts have settled so trigger positions are exact. */
        if (document.fonts?.ready) {
          document.fonts.ready
            .then(() => {
              if (active && started) ScrollTrigger.refresh();
            })
            .catch(() => {});
        }
      }, document.body);
    } catch {
      try {
        ctx?.revert();
      } catch {
        /* ignore */
      }
      ctx = null;
      showEverything();
    }
  };

  // First visit: wait for the intro overlay to release the page so the hero
  // entrance is actually seen. Later navigations have no intro and start now.
  const intro = document.getElementById("intro");
  const introActive =
    Boolean(intro && !intro.hidden) &&
    document.documentElement.classList.contains("intro-active");

  if (introActive) {
    const onIntroDone = () => {
      window.removeEventListener("arc:intro-done", onIntroDone);
      start();
    };
    window.addEventListener("arc:intro-done", onIntroDone, { once: true });
    cleanups.push(() => window.removeEventListener("arc:intro-done", onIntroDone));
    const introFallback = window.setTimeout(start, 4200);
    cleanups.push(() => window.clearTimeout(introFallback));
  } else {
    start();
  }

  return () => {
    if (!active) return;
    active = false;
    window.clearTimeout(guardTimer);
    cleanups.forEach((fn) => {
      try {
        fn();
      } catch {
        /* ignore cleanup errors */
      }
    });
    cleanups.length = 0;
    liveAnimations.forEach((animation) => {
      try {
        animation.kill();
      } catch {
        /* ignore */
      }
    });
    liveAnimations.length = 0;
    try {
      ctx?.revert();
    } catch {
      /* ignore */
    }
    ctx = null;
    splits.forEach((split) => {
      try {
        split.revert();
      } catch {
        /* ignore */
      }
    });
    splits.length = 0;
    document.documentElement.classList.remove("motion-ready");
  };
}
