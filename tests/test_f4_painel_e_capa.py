"""Testes da Fase 4: base sintética, painel de conversão (CSP/zero innerHTML) e capa 1280x769."""

from __future__ import annotations

import json
import re
import struct
from pathlib import Path

from src.contracts import ESPECIALIDADES_VALIDAS
from src.synthetic_analytics import gerar_base_sintetica

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
PANEL_HTML = SITE_DIR / "painel_conversao.html"
SYNTH_JS = SITE_DIR / "assets" / "js" / "synthetic_data.js"
DASH_JS = SITE_DIR / "assets" / "js" / "dashboard.js"
RESUMO_JSON = ROOT / "outputs" / "lumina_conversao_resumo.json"
COVER_PNG = ROOT / "outputs" / "capa_lumina_saude_1280x769.png"


def test_gerador_sintetico_deterministico_e_lgpd() -> None:
    d1 = gerar_base_sintetica(seed=42)
    d2 = gerar_base_sintetica(seed=42)
    assert d1 == d2

    kpis = d1["kpis"]
    assert kpis["visitas"] == 1280
    assert kpis["cliques_whatsapp"] == 196
    assert kpis["leads_lgpd"] == 112
    assert kpis["telefones_brutos_expostos"] == 0
    assert sum(d1["por_especialidade"].values()) == 112

    for esp in ESPECIALIDADES_VALIDAS:
        assert d1["por_especialidade"][esp] > 0

    for canal in d1["canais"]:
        assert sum(canal["por_especialidade"].values()) == canal["leads"]

    for lead in d1["leads_recentes"]:
        assert lead["consentimento_lgpd"] is True
        assert len(lead["contato_hash_sha256"]) == 64
        assert "*****" in lead["whatsapp_mascarado"]
        assert "90000-" not in str(lead)


def test_arquivos_f4_existem() -> None:
    for arq in (PANEL_HTML, SYNTH_JS, DASH_JS, RESUMO_JSON, COVER_PNG):
        assert arq.exists(), f"Arquivo ausente: {arq.relative_to(ROOT)}"


def test_resumo_json_valido() -> None:
    dados = json.loads(RESUMO_JSON.read_text(encoding="utf-8"))
    assert dados["kpis"]["visitas"] == 1280
    assert dados["kpis"]["leads_lgpd"] == 112
    assert dados["kpis"]["telefones_brutos_expostos"] == 0


def test_painel_html_csp_landmarks_e_scripts() -> None:
    html = PANEL_HTML.read_text(encoding="utf-8")
    assert "Content-Security-Policy" in html
    assert "default-src 'self'" in html
    assert "style-src 'self'" in html
    assert "script-src 'self'" in html
    assert "<header" in html and "<main" in html and "<footer" in html
    assert 'href="index.html"' in html
    assert "style=" not in html.lower()

    scripts = re.findall(r'<script\s+src="([^"]+)"\s*></script>', html)
    assert scripts == [
        "assets/js/config.js",
        "assets/js/synthetic_data.js",
        "assets/js/dashboard.js",
    ]


def test_dashboard_js_usa_dom_seguro_e_progress() -> None:
    src = DASH_JS.read_text(encoding="utf-8")
    assert "createElement" in src
    assert "textContent" in src
    assert "progress" in src
    assert ".style." not in src
    assert "lumina_demo_leads_v1" in src
    assert "lumina_demo_events_v1" in src


def test_capa_png_exata_1280x769() -> None:
    raw = COVER_PNG.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    largura, altura = struct.unpack(">II", raw[16:24])
    assert (largura, altura) == (1280, 769)
    assert len(raw) > 30_000
