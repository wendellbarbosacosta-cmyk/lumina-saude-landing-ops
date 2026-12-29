/* Interações acessíveis de navegação da Landing Page (F2/F3) — zero HTML dinâmico */
(function () {
  "use strict";

  const ESPECIALIDADES = new Set([
    "Nutrição",
    "Psicologia",
    "Fisioterapia",
    "Pilates"
  ]);

  function initMenuMobile() {
    const toggle = document.querySelector(".menu-toggle");
    const nav = document.getElementById("nav-principal");
    if (!toggle || !nav) {
      return;
    }

    toggle.addEventListener("click", function () {
      const expanded = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!expanded));
      nav.classList.toggle("is-open", !expanded);
    });

    nav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        toggle.setAttribute("aria-expanded", "false");
        nav.classList.remove("is-open");
      });
    });
  }

  function initFaqAccordion() {
    const triggers = document.querySelectorAll(".faq-trigger");
    triggers.forEach(function (btn) {
      btn.addEventListener("click", function () {
        const isExpanded = btn.getAttribute("aria-expanded") === "true";
        const panelId = btn.getAttribute("aria-controls");
        const panel = panelId ? document.getElementById(panelId) : null;
        const icon = btn.querySelector(".faq-icon");

        btn.setAttribute("aria-expanded", String(!isExpanded));
        if (panel) {
          panel.hidden = isExpanded;
        }
        if (icon) {
          icon.textContent = isExpanded ? "+" : "−";
        }
      });
    });
  }

  function initServicePreselect() {
    const select = document.getElementById("lead-especialidade");
    const nomeInput = document.getElementById("lead-nome");
    const buttons = document.querySelectorAll("[data-select-especialidade]");

    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        const chosen = btn.getAttribute("data-select-especialidade") || "";
        if (select && ESPECIALIDADES.has(chosen)) {
          select.value = chosen;
        }
        const section = document.getElementById("agendar");
        if (section) {
          section.scrollIntoView({ behavior: "smooth" });
        }
        if (nomeInput) {
          window.setTimeout(function () {
            nomeInput.focus();
          }, 350);
        }
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initMenuMobile();
    initFaqAccordion();
    initServicePreselect();
  });
})();
