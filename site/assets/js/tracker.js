/* Tracker de UTMs e eventos de conversão (F3) — desacoplado de GA4/Pixel, zero segredos */
(function () {
  "use strict";

  const UTM_STORAGE_KEY = "lumina_utm_v1";
  const EVENTS_STORAGE_KEY = "lumina_demo_events_v1";
  const MAX_DEMO_EVENTS = 500;

  const EVENTOS_VALIDOS = new Set([
    "page_view",
    "section_view",
    "cta_whatsapp_click",
    "form_start",
    "lead_submit_success",
    "lead_submit_error"
  ]);

  const DEFAULT_UTM = {
    utm_source: "direto",
    utm_medium: "organico",
    utm_campaign: "institucional"
  };

  function limparTexto(valor, maxLen) {
    if (typeof valor !== "string") {
      return "";
    }
    return valor
      .replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1>/gi, " ")
      .replace(/<[^>]+>/g, " ")
      .replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/g, "")
      .replace(/\s+/g, " ")
      .trim()
      .slice(0, maxLen);
  }

  function limparUtmValor(valor, padrao) {
    if (typeof valor !== "string" || !valor.trim()) {
      return padrao;
    }
    const normalizado = valor
      .trim()
      .toLowerCase()
      .replace(/[^a-z0-9_-]+/g, "_")
      .replace(/^_+|_+$/g, "");
    return (normalizado || padrao).slice(0, 64);
  }

  function lerStorageJson(storage, chave, fallback) {
    try {
      const bruto = storage.getItem(chave);
      return bruto ? JSON.parse(bruto) : fallback;
    } catch (_err) {
      return fallback;
    }
  }

  function gravarStorageJson(storage, chave, valor) {
    try {
      storage.setItem(chave, JSON.stringify(valor));
    } catch (_err) {
      /* Storage indisponível ou cheio: segue sem interromper a navegação. */
    }
  }

  function capturarUtmSessao() {
    const salvo = lerStorageJson(window.sessionStorage, UTM_STORAGE_KEY, null);
    const params = new URLSearchParams(window.location.search || "");
    const temQueryUtm =
      params.has("utm_source") || params.has("utm_medium") || params.has("utm_campaign");

    if (!temQueryUtm && salvo && typeof salvo === "object") {
      return {
        utm_source: limparUtmValor(salvo.utm_source, DEFAULT_UTM.utm_source),
        utm_medium: limparUtmValor(salvo.utm_medium, DEFAULT_UTM.utm_medium),
        utm_campaign: limparUtmValor(salvo.utm_campaign, DEFAULT_UTM.utm_campaign)
      };
    }

    const utm = {
      utm_source: limparUtmValor(params.get("utm_source"), DEFAULT_UTM.utm_source),
      utm_medium: limparUtmValor(params.get("utm_medium"), DEFAULT_UTM.utm_medium),
      utm_campaign: limparUtmValor(params.get("utm_campaign"), DEFAULT_UTM.utm_campaign)
    };
    gravarStorageJson(window.sessionStorage, UTM_STORAGE_KEY, utm);
    return utm;
  }

  function getEvents() {
    const lista = lerStorageJson(window.localStorage, EVENTS_STORAGE_KEY, []);
    return Array.isArray(lista) ? lista : [];
  }

  function sanitizarMetadata(metadata) {
    const limpo = {};
    if (!metadata || typeof metadata !== "object") {
      return limpo;
    }
    Object.keys(metadata).forEach(function (chave) {
      const k = limparTexto(String(chave), 40);
      if (k) {
        limpo[k] = limparTexto(String(metadata[chave]), 120);
      }
    });
    return limpo;
  }

  function track(eventName, payload) {
    if (!EVENTOS_VALIDOS.has(eventName)) {
      return null;
    }

    const dados = payload && typeof payload === "object" ? payload : {};
    const utm = capturarUtmSessao();
    const cfg = window.LUMINA_CONFIG || {};
    const pagePath = limparTexto(window.location.pathname || "/", 120) || "/";

    const evento = {
      event_name: eventName,
      timestamp_iso: new Date().toISOString(),
      page_path: pagePath.startsWith("/") ? pagePath : "/" + pagePath,
      section: limparTexto(dados.section || "global", 40) || "global",
      utm_source: utm.utm_source,
      utm_medium: utm.utm_medium,
      utm_campaign: utm.utm_campaign,
      metadata: sanitizarMetadata(dados.metadata)
    };

    /* Compatível com GTM/GA4 (dataLayer) sem carregar script externo */
    window.dataLayer = Array.isArray(window.dataLayer) ? window.dataLayer : [];
    window.dataLayer.push(Object.assign({ event: eventName }, evento));

    /* Meta Pixel apenas se explicitamente configurado no ambiente */
    if (cfg.META_PIXEL_ID && typeof window.fbq === "function") {
      window.fbq("trackCustom", eventName, {
        section: evento.section,
        utm_source: evento.utm_source,
        utm_campaign: evento.utm_campaign
      });
    }

    /* Persistência local em modo demo para alimentar o Painel de Conversão (F4) */
    const historico = getEvents();
    historico.push(evento);
    if (historico.length > MAX_DEMO_EVENTS) {
      historico.splice(0, historico.length - MAX_DEMO_EVENTS);
    }
    gravarStorageJson(window.localStorage, EVENTS_STORAGE_KEY, historico);

    return evento;
  }

  function initSectionObserver() {
    const secoes = ["servicos", "como-funciona", "depoimentos", "faq", "agendar"];
    if (typeof window.IntersectionObserver !== "function") {
      return;
    }

    const vistas = new Set();
    const observer = new window.IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          const id = entry.target.id;
          if (entry.isIntersecting && id && !vistas.has(id)) {
            vistas.add(id);
            track("section_view", { section: id });
          }
        });
      },
      { threshold: 0.25 }
    );

    secoes.forEach(function (id) {
      const el = document.getElementById(id);
      if (el) {
        observer.observe(el);
      }
    });
  }

  function initClickAndFormTracking() {
    document.querySelectorAll("[data-cta]").forEach(function (el) {
      el.addEventListener("click", function () {
        const ctaId = el.getAttribute("data-cta") || "cta";
        const isWhatsapp = ctaId.indexOf("whatsapp") !== -1;
        if (isWhatsapp) {
          const sec = el.closest("section");
          track("cta_whatsapp_click", {
            section: sec && sec.id ? sec.id : "header",
            metadata: { cta: ctaId }
          });
        }
      });
    });

    const form = document.getElementById("lead-form");
    if (form) {
      let formIniciado = false;
      form.addEventListener(
        "focusin",
        function () {
          if (!formIniciado) {
            formIniciado = true;
            track("form_start", { section: "agendar" });
          }
        },
        { once: false }
      );
    }
  }

  window.LuminaTracker = Object.freeze({
    EVENTOS_VALIDOS: Array.from(EVENTOS_VALIDOS),
    UTM_STORAGE_KEY: UTM_STORAGE_KEY,
    EVENTS_STORAGE_KEY: EVENTS_STORAGE_KEY,
    getUtm: capturarUtmSessao,
    getEvents: getEvents,
    track: track
  });

  document.addEventListener("DOMContentLoaded", function () {
    capturarUtmSessao();
    track("page_view", { section: "hero" });
    initSectionObserver();
    initClickAndFormTracking();
  });
})();
