"""Testes da Fase 3: tracker UTM/eventos, lead_form LGPD/SHA-256 e templates exportáveis."""

from __future__ import annotations

import json
import re
from pathlib import Path

from src.contracts import ESPECIALIDADES_VALIDAS, EVENTOS_VALIDOS

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
INDEX_HTML = SITE_DIR / "index.html"
TRACKER_JS = SITE_DIR / "assets" / "js" / "tracker.js"
LEAD_FORM_JS = SITE_DIR / "assets" / "js" / "lead_form.js"
UI_JS = SITE_DIR / "assets" / "js" / "ui.js"
INT_DIR = ROOT / "integrations"
APPS_SCRIPT = INT_DIR / "google_sheets_apps_script.gs"
N8N_JSON = INT_DIR / "n8n_lead_capture_workflow.json"
INT_README = INT_DIR / "README_INTEGRACOES.md"


def test_arquivos_f3_existem() -> None:
    for arq in (TRACKER_JS, LEAD_FORM_JS, APPS_SCRIPT, N8N_JSON, INT_README):
        assert arq.exists(), f"Arquivo ausente: {arq.relative_to(ROOT)}"


def test_ordem_scripts_e_sem_listener_duplicado_em_ui() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    scripts = re.findall(r'<script\s+src="([^"]+)"\s*></script>', html)
    assert scripts == [
        "assets/js/config.js",
        "assets/js/tracker.js",
        "assets/js/lead_form.js",
        "assets/js/ui.js",
    ]

    ui_src = UI_JS.read_text(encoding="utf-8")
    assert "initFormPreviewValidation" not in ui_src
    assert 'addEventListener("submit"' not in ui_src


def test_tracker_js_contratos_e_persistencia_demo() -> None:
    src = TRACKER_JS.read_text(encoding="utf-8")
    for evento in EVENTOS_VALIDOS:
        assert f'"{evento}"' in src, f"Evento ausente em tracker.js: {evento}"
    assert "sessionStorage" in src
    assert "localStorage" in src
    assert "lumina_utm_v1" in src
    assert "lumina_demo_events_v1" in src
    assert "dataLayer" in src
    assert "fbq" in src


def test_lead_form_js_contratos_lgpd_sha256_e_resiliencia() -> None:
    src = LEAD_FORM_JS.read_text(encoding="utf-8")
    for esp in ESPECIALIDADES_VALIDAS:
        assert f'"{esp}"' in src, f"Especialidade ausente em lead_form.js: {esp}"
    assert "consentimento_lgpd" in src
    assert "mascararWhatsapp" in src
    assert "SHA-256" in src
    assert "lumina_demo_leads_v1" in src
    assert "AbortController" in src
    assert "webhook_ok" in src
    assert "demo_local" in src
    assert "fallback_local" in src


def test_n8n_workflow_json_valido_e_sem_credenciais() -> None:
    raw = N8N_JSON.read_text(encoding="utf-8")
    wf = json.loads(raw)

    assert "nodes" in wf and "connections" in wf
    nomes = [n["name"] for n in wf["nodes"]]
    tipos = {n["type"] for n in wf["nodes"]}

    assert "n8n-nodes-base.webhook" in tipos
    assert "n8n-nodes-base.code" in tipos
    assert "n8n-nodes-base.if" in tipos
    assert "n8n-nodes-base.googleSheets" in tipos
    assert "n8n-nodes-base.respondToWebhook" in tipos
    assert any("LGPD" in n and "SHA-256" in n for n in nomes)
    assert "$env.GOOGLE_SHEETS_SPREADSHEET_ID" in raw
    assert "$env.AGENDA_OPS_WEBHOOK_URL" in raw
    assert wf["meta"]["templateCredsSetupCompleted"] is False


def test_apps_script_seguro_e_sem_hardcode() -> None:
    src = APPS_SCRIPT.read_text(encoding="utf-8")
    assert "function doPost(e)" in src
    assert "LockService.getScriptLock()" in src
    assert "PropertiesService.getScriptProperties()" in src
    assert 'getProperty("SPREADSHEET_ID")' in src
    assert "payload.consentimento_lgpd !== true" in src
    assert "/^[=+\\-@\\t\\r]/" in src
