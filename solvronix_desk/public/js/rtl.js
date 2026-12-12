/* =============================================================================
   Solvronix Desk — Arabic / RTL runtime fixes
   -----------------------------------------------------------------------------
   Loaded after the theme's own desk JavaScript (see hooks.py). It does only
   three things, all no-ops outside html[dir="rtl"]:

     1. Keeps the document direction in sync if a language pack sets lang
        without dir, and re-applies when Frappe changes either at runtime.
     2. Mirrors direction-bearing SVG icons (chevron/arrow left ↔ right).
     3. Re-implements the theme's viewport-clamp helper for RTL, where a fixed
        dropdown must be clamped with right/left reversed.

   Nothing here rewrites theme markup or runs on LTR pages.
   ============================================================================= */

(function () {
  "use strict";

  var RTL_LANGS = { ar: 1, he: 1, fa: 1, ps: 1, ur: 1 };
  var XHTML = "http://www.w3.org/1999/xlink";
  var FLIP_RE = /(?:^|[-_])(?:(?:chevron|arrow|caret|angle)-(?:right|left)|(?:right|left)-(?:chevron|arrow|caret|angle))(?:[-_]|$)/i;
  var lastDirection = null;

  function root() {
    return document.documentElement;
  }

  function isRtl() {
    var el = root();
    if (!el) return false;
    if ((el.getAttribute("dir") || "").toLowerCase() === "rtl") return true;
    var lang = (el.getAttribute("lang") || "").toLowerCase().slice(0, 2);
    return !!RTL_LANGS[lang];
  }

  /* ── 1. Direction sync ──────────────────────────────────────────────────── */
  function syncDirection() {
    var el = root();
    if (!el) return;
    var rtl = isRtl();
    if (rtl && el.getAttribute("dir") !== "rtl") {
      el.setAttribute("dir", "rtl");
    }
    el.classList.toggle("st-rtl", rtl);
  }

  /* ── 2. Directional icon mirroring ──────────────────────────────────────── */
  function isDirectionalIcon(svg) {
    var uses = svg.querySelectorAll("use");
    for (var i = 0; i < uses.length; i++) {
      var href =
        uses[i].getAttribute("href") ||
        uses[i].getAttributeNS(XHTML, "href") ||
        "";
      if (FLIP_RE.test(href)) return true;
    }
    return false;
  }

  function setFlipped(svg, flipped) {
    if (flipped) {
      if (svg.getAttribute("data-st-rtl-flipped") === "1") return;
      svg.setAttribute("data-st-rtl-flipped", "1");
      /* Use the individual `scale` property so a CSS transform (for example
         the sidebar collapse chevron's rotate(180deg)) still applies. */
      svg.style.scale = "-1 1";
    } else if (svg.getAttribute("data-st-rtl-flipped") === "1") {
      svg.removeAttribute("data-st-rtl-flipped");
      svg.style.scale = "";
    }
  }

  function syncIcons(force) {
    var rtl = isRtl();
    var rescanAll = force || lastDirection !== rtl;
    var selector = rescanAll ? "svg" : "svg:not([data-st-rtl-checked])";
    var icons = document.querySelectorAll(selector);
    for (var i = 0; i < icons.length; i++) {
      setFlipped(icons[i], rtl && isDirectionalIcon(icons[i]));
      icons[i].setAttribute("data-st-rtl-checked", "1");
    }
    lastDirection = rtl;
  }

  /* ── 3. RTL viewport clamp ──────────────────────────────────────────────── */
  function clampRtl(el, gutter) {
    if (!el || !el.getBoundingClientRect) return;
    var g = gutter == null ? 8 : gutter;
    var vw = document.documentElement.clientWidth || window.innerWidth;
    if (el.offsetWidth > vw - g * 2) el.style.width = vw - g * 2 + "px";

    var rect = el.getBoundingClientRect();
    if (rect.right > vw - g || rect.left < g) {
      var right = Math.min(
        Math.max(vw - rect.right, g),
        Math.max(g, vw - g - rect.width)
      );
      el.style.right = Math.max(g, right) + "px";
      el.style.left = "auto";
    }
  }

  function clampLtr(el, gutter) {
    if (!el || !el.getBoundingClientRect) return;
    var g = gutter == null ? 8 : gutter;
    var vw = document.documentElement.clientWidth || window.innerWidth;
    if (el.offsetWidth > vw - g * 2) el.style.width = vw - g * 2 + "px";

    var rect = el.getBoundingClientRect();
    if (rect.right > vw - g || rect.left < g) {
      var left = Math.min(Math.max(rect.left, g), vw - g - rect.width);
      el.style.left = Math.max(g, left) + "px";
      el.style.right = "auto";
    }
  }

  /* Keep the theme's public helper working in both directions. If our file is
     loaded before solvronix_desk.js, the fallback still behaves correctly and
     installClamp() runs again on DOM ready to wrap the real implementation. */
  function installClamp() {
    var previous = window.stClampToViewport;
    if (previous && previous.__stRtlWrapper) return;

    var wrapped = function (el, gutter) {
      return isRtl() ? clampRtl(el, gutter) : clampLtr(el, gutter);
    };
    wrapped.__stRtlWrapper = true;
    window.stClampToViewport = wrapped;
  }

  /* ── Boot + observation ─────────────────────────────────────────────────── */
  var scheduled = false;
  function refresh() {
    if (scheduled) return;
    scheduled = true;
    window.setTimeout(function () {
      scheduled = false;
      syncDirection();
      syncIcons();
      installClamp();
    }, 80);
  }

  syncDirection();
  installClamp();

  if (document.readyState === "loading") {
    document.addEventListener(
      "DOMContentLoaded",
      function () {
        refresh();
        window.setTimeout(installClamp, 0);
      },
      { once: true }
    );
  } else {
    refresh();
    window.setTimeout(installClamp, 0);
  }

  if (typeof window.MutationObserver === "function") {
    new window.MutationObserver(refresh).observe(document.documentElement, {
      subtree: true,
      childList: true,
      attributes: true,
      attributeFilter: ["dir", "lang"],
    });
  }

  document.addEventListener("frappe:language-changed", refresh);
  window.addEventListener("resize", refresh, { passive: true });
})();
