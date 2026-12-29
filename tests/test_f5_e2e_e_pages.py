"""Testes da Fase 5: workflow GitHub Pages, README final e fluxo E2E completo em Node VM."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGES_YML = ROOT / ".github" / "workflows" / "pages.yml"
README = ROOT / "README.md"


def test_workflow_github_pages_valido() -> None:
    assert PAGES_YML.exists()
    conteudo = PAGES_YML.read_text(encoding="utf-8")
    assert "pages: write" in conteudo
    assert "id-token: write" in conteudo
    assert "actions/upload-pages-artifact@v3" in conteudo
    assert "path: site" in conteudo
    assert "actions/deploy-pages@v4" in conteudo


def test_readme_final_documenta_fases_kpis_e_pages() -> None:
    texto = README.read_text(encoding="utf-8")
    for marcador in (
        "F1:",
        "F2:",
        "F3:",
        "F4:",
        "F5:",
        "1.280",
        "112",
        "8,8%",
        "196",
        "https://wendellbarbosacosta-cmyk.github.io/lumina-saude-landing-ops/",
        "painel_conversao.html",
        "canva.link/rqefzzkxmlg8ico",
    ):
        assert marcador in texto, f"Marcador ausente no README.md: {marcador}"


def test_e2e_fluxo_completo_tracker_lead_form_e_dashboard() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível no ambiente")

    script_node = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

function makeStorage() {
  const data = new Map();
  return {
    getItem: (k) => (data.has(k) ? data.get(k) : null),
    setItem: (k, v) => data.set(k, String(v)),
    removeItem: (k) => data.delete(k),
    clear: () => data.clear()
  };
}

function makeElement(tag = "div") {
  const listeners = {};
  const attrs = {};
  return {
    tagName: tag.toUpperCase(),
    id: "",
    className: "",
    textContent: "",
    value: "",
    checked: false,
    disabled: false,
    colSpan: 1,
    max: 1,
    valueNum: 0,
    children: [],
    get firstChild() { return this.children[0] || null; },
    appendChild(child) { this.children.push(child); return child; },
    removeChild(child) {
      const idx = this.children.indexOf(child);
      if (idx >= 0) this.children.splice(idx, 1);
      return child;
    },
    addEventListener(ev, fn) { listeners[ev] = listeners[ev] || []; listeners[ev].push(fn); },
    async dispatch(ev, evtObj) {
      for (const fn of (listeners[ev] || [])) {
        await fn(evtObj || { preventDefault() {} });
      }
    },
    setAttribute(k, v) { attrs[k] = String(v); },
    getAttribute(k) { return attrs[k] || null; },
    querySelector(sel) {
      if (sel === 'button[type="submit"]') return submitBtn;
      return null;
    },
    querySelectorAll() { return []; },
    closest() { return { id: "hero" }; },
    focus() {},
    reset() {
      this.nome.value = "";
      this.whatsapp.value = "";
      this.especialidade.value = "";
      this.mensagem.value = "";
      this.consentimento_lgpd.checked = false;
    }
  };
}

const submitBtn = makeElement("button");
const form = makeElement("form");
form.nome = makeElement("input");
form.whatsapp = makeElement("input");
form.especialidade = makeElement("select");
form.mensagem = makeElement("textarea");
form.consentimento_lgpd = makeElement("input");
const feedback = makeElement("div");

const elementsById = {
  "lead-form": form,
  "form-feedback": feedback,
  "filter-canal": Object.assign(makeElement("select"), { value: "todos" }),
  "btn-clear-demo": makeElement("button"),
  "kpi-visitas": makeElement("strong"),
  "kpi-leads": makeElement("strong"),
  "kpi-conversao": makeElement("strong"),
  "kpi-cliques": makeElement("strong"),
  "demo-counter": makeElement("span"),
  "table-count": makeElement("span"),
  "chart-canais": makeElement("div"),
  "chart-especialidades": makeElement("div"),
  "leads-tbody": makeElement("tbody")
};

const domListeners = [];
const localStorage = makeStorage();
const sessionStorage = makeStorage();

const sandbox = {
  window: {
    location: {
      search: "?utm_source=Instagram&utm_medium=Reels&utm_campaign=e2e_teste",
      pathname: "/index.html"
    },
    localStorage,
    sessionStorage,
    dataLayer: [],
    setTimeout,
    clearTimeout
  },
  document: {
    addEventListener(ev, fn) { if (ev === "DOMContentLoaded") domListeners.push(fn); },
    getElementById(id) { return elementsById[id] || null; },
    querySelectorAll() { return []; },
    createElement(tag) { return makeElement(tag); }
  },
  URLSearchParams,
  TextEncoder,
  Uint8Array, Uint32Array, DataView, Math, Date, Object, Array, Set, JSON, String, Boolean,
  Error, Number, unescape, encodeURIComponent, console
};
sandbox.window.window = sandbox.window;
sandbox.window.document = sandbox.document;

for (const file of [
  "site/assets/js/config.js",
  "site/assets/js/tracker.js",
  "site/assets/js/lead_form.js",
  "site/assets/js/synthetic_data.js",
  "site/assets/js/dashboard.js"
]) {
  vm.runInNewContext(fs.readFileSync(file, "utf8"), sandbox);
}

(async () => {
  // Inicializa página e captura UTM + page_view
  for (const fn of domListeners) fn();

  const utm = sandbox.window.LuminaTracker.getUtm();
  assert.strictEqual(utm.utm_source, "instagram");
  assert.strictEqual(utm.utm_medium, "reels");
  assert.strictEqual(utm.utm_campaign, "e2e_teste");

  // 1. Submissão sem LGPD deve ser rejeitada
  form.nome.value = "Teste Sem LGPD";
  form.whatsapp.value = "(61) 90000-1111";
  form.especialidade.value = "Nutrição";
  form.consentimento_lgpd.checked = false;
  await form.dispatch("submit");
  assert.ok(feedback.className.includes("is-error"));
  assert.strictEqual(sandbox.window.LuminaLeadForm.getLeadsDemo().length, 0);

  // 2. Submissão válida com payload XSS deve sanitizar e anonimizar
  form.nome.value = "<script>alert(9)</script>Beatriz Demo";
  form.whatsapp.value = "(61) 90000-4321";
  form.especialidade.value = "Pilates";
  form.mensagem.value = "Quero <b>horário</b> pela manhã";
  form.consentimento_lgpd.checked = true;
  await form.dispatch("submit");

  // Aguarda microtasks da Promise de handleSubmit
  await new Promise((r) => setTimeout(r, 30));

  const leads = sandbox.window.LuminaLeadForm.getLeadsDemo();
  assert.strictEqual(leads.length, 1);
  assert.strictEqual(leads[0].nome, "Beatriz Demo");
  assert.strictEqual(leads[0].whatsapp_mascarado, "(61) *****-4321");
  assert.strictEqual(leads[0].contato_hash_sha256.length, 64);
  assert.strictEqual(leads[0].utm_source, "instagram");
  assert.strictEqual(leads[0].modo_envio, "demo_local");
  assert.ok(!JSON.stringify(leads[0]).includes("90000-4321"));

  const eventos = sandbox.window.LuminaTracker.getEvents().map((e) => e.event_name);
  assert.ok(eventos.includes("page_view"));
  assert.ok(eventos.includes("lead_submit_error"));
  assert.ok(eventos.includes("lead_submit_success"));

  // 3. Dispara renderização do dashboard (change no filtro) e confirma consolidação
  await elementsById["filter-canal"].dispatch("change");
  const firstRowText = elementsById["leads-tbody"].children[0].children.map((td) => td.textContent);
  console.log(JSON.stringify({
    visitas: elementsById["kpi-visitas"].textContent,
    leads: elementsById["kpi-leads"].textContent,
    firstRowNome: firstRowText[2],
    firstRowMask: firstRowText[3],
    firstRowBadge: elementsById["leads-tbody"].children[0].children[6].children[0].textContent
  }));
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
    res = subprocess.run(
        ["node", "-e", script_node],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(res.stdout.strip())
    assert out["visitas"] in ("1.281", "1,281")
    assert out["leads"] == "113"
    assert out["firstRowNome"] == "Beatriz Demo"
    assert out["firstRowMask"] == "(61) *****-4321"
    assert out["firstRowBadge"] == "Demo ao vivo"
