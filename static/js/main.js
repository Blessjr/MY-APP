// Small, dependency-free interactions for the site.
(function () {
  "use strict";

  document.documentElement.classList.add("js");

  /* ---------- Compact navigation ---------- */
  const toggle = document.getElementById("nav-toggle");
  const menu = document.getElementById("compact-menu");
  const iconOpen = document.getElementById("icon-open");
  const iconClose = document.getElementById("icon-close");

  if (toggle && menu) {
    const setOpen = (open) => {
      menu.classList.toggle("hidden", !open);
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
      if (iconOpen) iconOpen.classList.toggle("hidden", open);
      if (iconClose) iconClose.classList.toggle("hidden", !open);
    };

    toggle.addEventListener("click", () => {
      setOpen(menu.classList.contains("hidden"));
    });

    // Close when a link is tapped or Escape is pressed.
    menu.addEventListener("click", (event) => {
      if (event.target.closest("a")) setOpen(false);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") setOpen(false);
    });

    // Reset state when returning to desktop width.
    window.matchMedia("(min-width: 768px)").addEventListener("change", (event) => {
      if (event.matches) setOpen(false);
    });
  }

  /* ---------- Header shadow on scroll ---------- */
  const header = document.getElementById("site-header");
  if (header) {
    const onScroll = () => {
      header.classList.toggle("shadow-rest", window.scrollY > 8);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* ---------- Scroll reveal ---------- */
  const revealTargets = document.querySelectorAll("[data-reveal]");
  if (revealTargets.length && "IntersectionObserver" in window) {
    document.documentElement.classList.add("reveal-ready");

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
    );

    revealTargets.forEach((el) => observer.observe(el));
  }

  /* ---------- Back / return button ---------- */
  const backButton = document.querySelector("[data-go-back]");
  if (backButton) {
    backButton.addEventListener("click", () => {
      const fallback = backButton.getAttribute("data-fallback") || "/";
      const referrer = document.referrer;
      let sameOriginReferrer = false;

      try {
        sameOriginReferrer =
          !!referrer && new URL(referrer).origin === window.location.origin;
      } catch (_error) {
        sameOriginReferrer = false;
      }

      if (sameOriginReferrer && window.history.length > 1) {
        window.history.back();
        return;
      }

      window.location.assign(fallback);
    });
  }

  /* ---------- Password visibility toggles ---------- */
  document.querySelectorAll("[data-password-toggle]").forEach((button) => {
    const wrapper = button.closest(".password-field");
    const input = wrapper && wrapper.querySelector("input");
    if (!input) return;

    const showIcon = button.querySelector("[data-icon-show]");
    const hideIcon = button.querySelector("[data-icon-hide]");

    const setVisible = (visible) => {
      input.type = visible ? "text" : "password";
      button.setAttribute("aria-pressed", String(visible));
      button.setAttribute(
        "aria-label",
        visible ? "Hide password" : "Show password"
      );
      if (showIcon) showIcon.classList.toggle("hidden", visible);
      if (hideIcon) hideIcon.classList.toggle("hidden", !visible);
    };

    button.addEventListener("click", () => {
      setVisible(input.type === "password");
      input.focus({ preventScroll: true });
    });
  });

  /* ---------- Destructive actions ---------- */
  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const message = form.getAttribute("data-confirm");
      if (message && !window.confirm(message)) {
        event.preventDefault();
      }
    });
  });

  /* ---------- Footer year ---------- */
  document.querySelectorAll("[data-current-year]").forEach((el) => {
    el.textContent = String(new Date().getFullYear());
  });
})();
