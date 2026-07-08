/* ============================================================
   RASHFAN — Main JS (Vanilla, no dependencies)
   يعيد إنتاج تفاعلات framer-motion الأصلية بأسلوب مباشر.
   ============================================================ */

(function () {
  "use strict";

  /* ---------- Smooth scroll helper (shared) ---------- */
  function scrollToId(id) {
    if (id === "hero") {
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: "smooth" });
  }

  document.querySelectorAll("[data-scroll-to]").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      e.preventDefault();
      scrollToId(btn.getAttribute("data-scroll-to"));
      closeMobileMenu();
    });
  });

  /* ---------- Navbar scroll state ---------- */
  const navbar = document.getElementById("navbar");
  function updateNavbar() {
    if (window.scrollY > 60) navbar.classList.add("is-scrolled");
    else navbar.classList.remove("is-scrolled");
  }
  updateNavbar();
  window.addEventListener("scroll", updateNavbar, { passive: true });

  /* ---------- Mobile menu ---------- */
  const navToggle = document.getElementById("navToggle");
  const mobileMenu = document.getElementById("mobileMenu");
  let menuOpen = false;

  function closeMobileMenu() {
    menuOpen = false;
    mobileMenu.classList.remove("is-open");
    navToggle.classList.remove("is-open");
    navToggle.setAttribute("aria-expanded", "false");
  }

  navToggle.addEventListener("click", function (e) {
    e.stopPropagation();
    menuOpen = !menuOpen;
    mobileMenu.classList.toggle("is-open", menuOpen);
    navToggle.classList.toggle("is-open", menuOpen);
    navToggle.setAttribute("aria-expanded", String(menuOpen));
  });

  document.addEventListener("click", function () {
    if (menuOpen) closeMobileMenu();
  });
  mobileMenu.addEventListener("click", function (e) { e.stopPropagation(); });

  /* ---------- Side navbar: visibility + active section ---------- */
  const sideNav = document.getElementById("sideNav");
  const sideItems = Array.from(document.querySelectorAll(".side-nav__item"));
  const sections = ["hero", "story", "products", "brewing", "testimonials", "contact"];

  function updateSideNav() {
    if (!sideNav) return;

    const scrollY = window.scrollY;
    sideNav.classList.toggle("is-visible", scrollY > 120);

    let current = "hero";
    sections.forEach(function (id) {
      if (id === "hero") return;
      const el = document.getElementById(id);
      if (!el) return;
      const top = el.getBoundingClientRect().top;
      if (top <= window.innerHeight * 0.45) current = id;
    });

    sideItems.forEach(function (item) {
      item.setAttribute("data-active", String(item.getAttribute("data-section") === current));
    });
  }
  updateSideNav();
  window.addEventListener("scroll", updateSideNav, { passive: true });

  sideItems.forEach(function (item) {
    item.addEventListener("click", function () {
      scrollToId(item.getAttribute("data-section"));
    });
  });

  /* ---------- Split text: word-by-word spring reveal (AnimatedText) ---------- */
  document.querySelectorAll("[data-split-text]").forEach(function (el) {
    const words = el.textContent.trim().split(/\s+/);
    el.textContent = "";
    el.style.display = "inline-flex";
    el.style.flexWrap = "wrap";
    words.forEach(function (word, i) {
      const span = document.createElement("span");
      span.className = "split-word";
      span.style.setProperty("--w", i);
      span.textContent = word;
      el.appendChild(span);
    });
  });

  /* ---------- Generic scroll reveal (IntersectionObserver) ---------- */
  const revealTargets = document.querySelectorAll("[data-reveal], [data-split-text]");

  if ("IntersectionObserver" in window) {
    const revealObserver = new IntersectionObserver(
      function (entries, observer) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            if (entry.target.hasAttribute("data-split-text")) {
              entry.target.querySelectorAll(".split-word").forEach(function (w) {
                w.classList.add("is-visible");
              });
            } else {
              entry.target.classList.add("is-visible");
            }
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.2, rootMargin: "0px 0px -100px 0px" }
    );
    revealTargets.forEach(function (el) { revealObserver.observe(el); });
  } else {
    revealTargets.forEach(function (el) {
      el.classList.add("is-visible");
      el.querySelectorAll(".split-word").forEach(function (w) { w.classList.add("is-visible"); });
    });
  }

  /* ---------- Hero scroll-linked fade/translate ---------- */
  const hero = document.getElementById("hero");
  const heroInner = document.getElementById("heroInner");
  let heroTicking = false;

  function updateHero() {
    const heroHeight = hero.offsetHeight || window.innerHeight;
    const progress = Math.min(Math.max(window.scrollY / heroHeight, 0), 1);
    const y = progress * 50; // 0% -> 50%
    const opacity = 1 - Math.min(progress / 0.8, 1);
    heroInner.style.transform = "translateY(" + y + "%)";
    heroInner.style.opacity = String(opacity);
    heroTicking = false;
  }
  function requestHero() {
    if (!heroTicking) { heroTicking = true; requestAnimationFrame(updateHero); }
  }
  if (hero && heroInner) {
    updateHero();
    window.addEventListener("scroll", requestHero, { passive: true });
    window.addEventListener("resize", requestHero);
  }

  /* ---------- Story image parallax ---------- */
  const parallaxEls = Array.from(document.querySelectorAll("[data-parallax]"));
  let parallaxTicking = false;

  function updateParallax() {
    const vh = window.innerHeight;
    parallaxEls.forEach(function (el) {
      const range = parseFloat(el.getAttribute("data-parallax-range")) || 10;
      const rect = el.parentElement.getBoundingClientRect();
      // maps section scroll from "enters bottom" to "exits top" onto -range% .. +range%
      const total = rect.height + vh;
      const traveled = vh - rect.top;
      const progress = Math.min(Math.max(traveled / total, 0), 1);
      const value = -range + progress * range * 2;
      el.style.transform = "translateY(" + value + "%)";
    });
    parallaxTicking = false;
  }
  function requestParallax() {
    if (!parallaxTicking) { parallaxTicking = true; requestAnimationFrame(updateParallax); }
  }
  if (parallaxEls.length) {
    updateParallax();
    window.addEventListener("scroll", requestParallax, { passive: true });
    window.addEventListener("resize", requestParallax);
  }

  /* ---------- Product cards now use the generic scroll-reveal
     system above (data-reveal="scale") instead of a scroll-linked
     position:sticky animation — that mechanism had no real scroll
     runway and was the root cause of the broken-scroll bug. ---------- */

  /* ---------- Newsletter form (matches original: prevent default only) ---------- */
  const newsletterForm = document.getElementById("newsletterForm");
  if (newsletterForm) {
    newsletterForm.addEventListener("submit", function (e) {
      e.preventDefault();
    });
  }

  /* ---------- Footer year ---------- */
  const footerYear = document.getElementById("footerYear");
  if (footerYear) footerYear.textContent = String(new Date().getFullYear());
})();
