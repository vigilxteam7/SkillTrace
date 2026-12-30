/* SkillTrace — interface behaviour.
   Plain DOM, no framework, no CDN. Everything here degrades gracefully:
   navigation, forms and links work without JavaScript. */
(function () {
  "use strict";

  /* ---------- Mobile navigation drawer ---------- */
  function initNav() {
    var toggle = document.querySelector("[data-nav-toggle]");
    var scrim = document.querySelector("[data-nav-scrim]");
    var sidebar = document.getElementById("sidebar");
    if (!toggle || !sidebar) return;

    function setOpen(open) {
      document.body.classList.toggle("nav-open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
      if (open) {
        var first = sidebar.querySelector("a, button");
        if (first) first.focus();
      } else {
        toggle.focus();
      }
    }

    toggle.addEventListener("click", function () {
      setOpen(!document.body.classList.contains("nav-open"));
    });
    if (scrim) scrim.addEventListener("click", function () { setOpen(false); });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && document.body.classList.contains("nav-open")) setOpen(false);
    });
    /* Following a link closes the drawer; the page then navigates normally. */
    sidebar.addEventListener("click", function (event) {
      if (event.target.closest("a") && window.matchMedia("(max-width: 840px)").matches) {
        document.body.classList.remove("nav-open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  /* ---------- Public header menu (small screens) ---------- */
  function initPublicNav() {
    var nav = document.querySelector("[data-public-nav]");
    var toggle = document.querySelector("[data-public-nav-toggle]");
    if (!nav || !toggle) return;
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    });
  }

  /* ---------- Flash messages ---------- */
  function initFlash() {
    document.querySelectorAll(".flash").forEach(function (flash) {
      var close = flash.querySelector("button");
      if (close) close.addEventListener("click", function () { flash.remove(); });
      window.setTimeout(function () {
        flash.style.transition = "opacity 300ms ease";
        flash.style.opacity = "0";
        window.setTimeout(function () { flash.remove(); }, 320);
      }, 9000);
    });
  }

  /* ---------- Live word counts on long-answer boxes ---------- */
  function initCounters() {
    document.querySelectorAll("[data-counter]").forEach(function (area) {
      var target = document.getElementById(area.getAttribute("data-counter"));
      if (!target) return;
      var update = function () {
        var words = area.value.trim().split(/\s+/).filter(Boolean).length;
        target.textContent = words + (words === 1 ? " word" : " words");
        target.classList.toggle("strong", words >= 40);
      };
      area.addEventListener("input", update);
      update();
    });
  }

  /* ---------- Confirm destructive actions ---------- */
  function initConfirms() {
    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
      form.addEventListener("submit", function (event) {
        if (!window.confirm(form.getAttribute("data-confirm"))) event.preventDefault();
      });
    });
  }

  /* ---------- Registration: show the fields for the chosen role ---------- */
  function initRoleSwitch() {
    var radios = document.querySelectorAll("[data-role-radio]");
    if (!radios.length) return;
    var panels = document.querySelectorAll("[data-role-panel]");
    var sync = function () {
      var checked = document.querySelector("[data-role-radio]:checked");
      var role = checked ? checked.value : "student";
      panels.forEach(function (panel) {
        panel.hidden = panel.getAttribute("data-role-panel") !== role;
      });
    };
    radios.forEach(function (radio) { radio.addEventListener("change", sync); });
    sync();
  }

  /* ---------- Demo credential quick-fill on the login page ---------- */
  function initDemoFill() {
    document.querySelectorAll("[data-fill-email]").forEach(function (button) {
      button.addEventListener("click", function () {
        var email = document.getElementById("email");
        var password = document.getElementById("password");
        if (email) email.value = button.getAttribute("data-fill-email");
        if (password) password.value = button.getAttribute("data-fill-password") || "";
        if (password) password.focus();
      });
    });
  }

  /* ---------- Assessment: keep the selected option visually marked ---------- */
  function initSingleChoice() {
    document.querySelectorAll("[data-choice-group]").forEach(function (group) {
      group.addEventListener("change", function () {
        group.querySelectorAll(".q-option-body, .radio-card-body").forEach(function (body) {
          body.classList.remove("is-selected");
        });
        var checked = group.querySelector("input:checked");
        if (checked && checked.nextElementSibling) {
          checked.nextElementSibling.classList.add("is-selected");
        }
      });
    });
  }

  /* ---------- Onboarding welcome: auto-advance after the short intro ---------- */
  function initWelcomeStage() {
    var stage = document.querySelector("[data-welcome-stage]");
    if (!stage || !stage.classList.contains("is-animated")) return;
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) return; // static text stays until the student chooses to continue
    var target = stage.getAttribute("data-next-url");
    if (!target) return;
    window.setTimeout(function () {
      window.location.assign(target);
    }, 1900);
  }

  document.addEventListener("DOMContentLoaded", function () {
    initNav();
    initPublicNav();
    initFlash();
    initCounters();
    initConfirms();
    initRoleSwitch();
    initDemoFill();
    initSingleChoice();
    initWelcomeStage();
  });
})();
