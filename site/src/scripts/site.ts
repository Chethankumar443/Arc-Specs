// Page behaviour shared by every route. The site uses Astro's ClientRouter,
// so every handler is attached on astro:page-load and removed on before-swap.

import { initMotion } from "./motion";

const INTRO_HOLD_MS = 2350;
const INTRO_LEAVE_MS = 560;
const INTRO_KEY = "arc-specs-intro-seen";

let cleanupPage: (() => void) | null = null;
let introStarted = false;
let handledOnce = false;

function prefersReducedMotion(): boolean {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

function finishIntro(intro: HTMLElement) {
  intro.classList.add("is-leaving");
  window.setTimeout(() => {
    intro.hidden = true;
    intro.classList.remove("is-playing", "is-leaving");
    document.documentElement.classList.remove("intro-active");
    // Deep links such as /playbooks/#grill can only scroll once the intro
    // overlay releases the page.
    const hash = window.location.hash.slice(1);
    if (hash) {
      const target = document.getElementById(decodeURIComponent(hash));
      if (target) target.scrollIntoView({ block: "start" });
    }
    // Let the GSAP motion layer know the hero can start its entrance.
    window.dispatchEvent(new CustomEvent("arc:intro-done"));
  }, INTRO_LEAVE_MS);
}

function playIntro() {
  const intro = document.getElementById("intro");
  if (!intro) return;
  if (introStarted) {
    intro.hidden = true;
    return;
  }

  // Intro.astro's inline boot script reveals the cover before first paint.
  if (intro.dataset.pending === "1") {
    delete intro.dataset.pending;
    introStarted = true;
    intro.hidden = false;
    document.documentElement.classList.add("intro-active");
    requestAnimationFrame(() => {
      requestAnimationFrame(() => intro.classList.add("is-playing"));
    });
    window.setTimeout(() => finishIntro(intro), INTRO_HOLD_MS);
    return;
  }

  // Fallback: show the cover once per tab. Skip it for deep links and reduced motion.
  let seen = false;
  try {
    seen = sessionStorage.getItem(INTRO_KEY) === "1";
  } catch {
    seen = false;
  }
  if (seen || prefersReducedMotion() || window.location.hash) {
    introStarted = true;
    intro.hidden = true;
    return;
  }

  introStarted = true;
  try {
    sessionStorage.setItem(INTRO_KEY, "1");
  } catch {
    /* storage can be unavailable in private contexts */
  }
  intro.hidden = false;
  document.documentElement.classList.add("intro-active");

  requestAnimationFrame(() => {
    requestAnimationFrame(() => intro.classList.add("is-playing"));
  });

  window.setTimeout(() => finishIntro(intro), INTRO_HOLD_MS);
}

function initPage() {
  if (cleanupPage) {
    cleanupPage();
    cleanupPage = null;
  }

  const cleanups: Array<() => void> = [];

  // Header hairline + scroll progress bar.
  const header = document.getElementById("site-header");
  const scrollBar = document.querySelector<HTMLElement>(".scroll-progress");
  if (header || scrollBar) {
    const onScroll = () => {
      if (header) header.classList.toggle("is-scrolled", window.scrollY > 8);
      if (scrollBar) {
        const scrollable = document.documentElement.scrollHeight - window.innerHeight;
        const pct = scrollable > 0 ? Math.min(1, Math.max(0, window.scrollY / scrollable)) : 0;
        scrollBar.style.transform = `scaleX(${pct})`;
      }
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    cleanups.push(() => {
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
    });
  }

  // Close the mobile menu after choosing a link.
  document.querySelectorAll<HTMLDetailsElement>(".nav-mobile").forEach((details) => {
    const onClick = (event: Event) => {
      const target = event.target as HTMLElement | null;
      if (target?.closest("a")) details.open = false;
    };
    details.addEventListener("click", onClick);
    cleanups.push(() => details.removeEventListener("click", onClick));
  });

  // Copy buttons (Command component).
  const copyFallback = (text: string): boolean => {
    try {
      const area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      const ok = document.execCommand("copy");
      area.remove();
      return ok;
    } catch {
      return false;
    }
  };

  document.querySelectorAll<HTMLButtonElement>(".copy-btn[data-copy]").forEach((button) => {
    const text = button.getAttribute("data-copy") || "";
    const labelEl = button.querySelector<HTMLElement>(".copy-btn__text");
    let timer: number | null = null;
    const onClick = async () => {
      let ok = false;
      try {
        if (navigator.clipboard && window.isSecureContext) {
          await navigator.clipboard.writeText(text);
          ok = true;
        }
      } catch {
        ok = false;
      }
      if (!ok) ok = copyFallback(text);
      if (!ok) return;
      button.classList.add("is-copied");
      if (labelEl) labelEl.textContent = "Copied";
      if (timer) window.clearTimeout(timer);
      timer = window.setTimeout(() => {
        button.classList.remove("is-copied");
        if (labelEl) labelEl.textContent = "Copy";
      }, 1700);
    };
    button.addEventListener("click", onClick);
    cleanups.push(() => {
      button.removeEventListener("click", onClick);
      if (timer) window.clearTimeout(timer);
    });
  });

  // Accessible tabs: [data-tabs] container holds [role=tab] buttons with
  // aria-controls pointing at [role=tabpanel] elements anywhere on the page.
  document.querySelectorAll<HTMLElement>("[data-tabs]").forEach((group) => {
    const tabs = Array.from(group.querySelectorAll<HTMLButtonElement>('[role="tab"]'));
    if (!tabs.length) return;

    const activate = (tab: HTMLButtonElement, focus = false, announce = true) => {
      let activePanel: HTMLElement | null = null;
      tabs.forEach((other) => {
        const selected = other === tab;
        other.setAttribute("aria-selected", selected ? "true" : "false");
        other.tabIndex = selected ? 0 : -1;
        const panelId = other.getAttribute("aria-controls");
        const panel = panelId ? document.getElementById(panelId) : null;
        if (panel) {
          panel.classList.toggle("is-active", selected);
          panel.hidden = !selected;
          if (selected) activePanel = panel;
        }
      });
      if (focus) tab.focus();
      if (announce) {
        window.dispatchEvent(
          new CustomEvent("arc:tabchange", {
            detail: { group, tab, panel: activePanel },
          }),
        );
      }
    };

    const onKeyDown = (event: KeyboardEvent) => {
      const current = tabs.indexOf(document.activeElement as HTMLButtonElement);
      if (current < 0) return;
      let next = current;
      if (event.key === "ArrowRight" || event.key === "ArrowDown") next = (current + 1) % tabs.length;
      else if (event.key === "ArrowLeft" || event.key === "ArrowUp") next = (current - 1 + tabs.length) % tabs.length;
      else if (event.key === "Home") next = 0;
      else if (event.key === "End") next = tabs.length - 1;
      else return;
      event.preventDefault();
      activate(tabs[next], true);
    };

    tabs.forEach((tab) => {
      const onClick = () => activate(tab);
      tab.addEventListener("click", onClick);
      tab.addEventListener("keydown", onKeyDown);
      cleanups.push(() => {
        tab.removeEventListener("click", onClick);
        tab.removeEventListener("keydown", onKeyDown);
      });
    });

    // Deep links like /install/#installer or /#stages open the matching tab.
    const applyHash = () => {
      const hash = decodeURIComponent(window.location.hash.slice(1));
      if (!hash) return;
      const target = document.getElementById(hash);
      if (!target) return;
      const panel = target.closest<HTMLElement>('[role="tabpanel"]');
      const match = tabs.find((tab) => {
        const panelId = tab.getAttribute("aria-controls");
        return panelId === target.id || (panel && panelId === panel.id);
      });
      if (match) activate(match, false, false);
    };
    applyHash();
    window.addEventListener("hashchange", applyHash);
    cleanups.push(() => window.removeEventListener("hashchange", applyHash));
  });

  // GSAP motion layer (reveals, split text, scrub, parallax, accordion, filter).
  const cleanupMotion = initMotion();

  cleanupPage = () => {
    cleanupMotion();
    cleanups.forEach((fn) => fn());
  };
}

function onPageLoad() {
  handledOnce = true;
  // playIntro() must run before initPage() so motion can detect that the intro
  // overlay is holding the page and defer the hero entrance until it releases.
  playIntro();
  initPage();
}

document.addEventListener("astro:page-load", onPageLoad);

document.addEventListener("astro:before-swap", () => {
  if (cleanupPage) {
    cleanupPage();
    cleanupPage = null;
  }
});

window.setTimeout(() => {
  if (!handledOnce) onPageLoad();
}, 250);
