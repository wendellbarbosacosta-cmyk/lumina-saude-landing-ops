/* Interações acessíveis da Landing Page (F2) — somente textContent, zero HTML dinâmico */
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

  function showFeedback(el, message, type) {
    if (!el) {
      return;
    }
    el.textContent = message;
    el.className = "form-feedback is-visible " + (type === "error" ? "is-error" : "is-success");
  }

  function initFormPreviewValidation() {
    const form = document.getElementById("lead-form");
    const feedback = document.getElementById("form-feedback");
    if (!form || !feedback) {
      return;
    }

    form.addEventListener("submit", function (event) {
      event.preventDefault();

      const nome = (form.nome.value || "").trim();
      const digitos = (form.whatsapp.value || "").replace(/\D+/g, "");
      const semDdi =
        (digitos.length === 12 || digitos.length === 13) && digitos.startsWith("55")
          ? digitos.slice(2)
          : digitos;
      const especialidade = form.especialidade.value || "";
      const lgpdOk = Boolean(form.consentimento_lgpd.checked);

      if (nome.length < 2) {
        showFeedback(feedback, "Informe seu nome completo para continuar.", "error");
        form.nome.focus();
        return;
      }

      if (semDdi.length !== 10 && semDdi.length !== 11) {
        showFeedback(feedback, "Informe um WhatsApp válido com DDD (10 ou 11 dígitos).", "error");
        form.whatsapp.focus();
        return;
      }

      if (!ESPECIALIDADES.has(especialidade)) {
        showFeedback(feedback, "Selecione uma especialidade da lista.", "error");
        form.especialidade.focus();
        return;
      }

      if (!lgpdOk) {
        showFeedback(feedback, "Marque o consentimento LGPD para prosseguir.", "error");
        form.consentimento_lgpd.focus();
        return;
      }

      showFeedback(
        feedback,
        "Pré-validação concluída em modo demo para " +
          especialidade +
          ". Na F3 este envio conectará ao Google Sheets / n8n e ao Painel de Conversão.",
        "success"
      );
      form.reset();
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initMenuMobile();
    initFaqAccordion();
    initServicePreselect();
    initFormPreviewValidation();
  });
})();
