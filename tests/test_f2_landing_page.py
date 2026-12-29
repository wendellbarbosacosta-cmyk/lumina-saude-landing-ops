"""Testes da Fase 2: HTML semântico, SEO, CSP, LGPD, acessibilidade, JS seguro e imagem hero."""

from __future__ import annotations

import json
import re
import struct
from html.parser import HTMLParser
from pathlib import Path

from src.contracts import ESPECIALIDADES_VALIDAS

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
INDEX_HTML = SITE_DIR / "index.html"
CSS_FILE = SITE_DIR / "assets" / "css" / "styles.css"
CONFIG_JS = SITE_DIR / "assets" / "js" / "config.js"
UI_JS = SITE_DIR / "assets" / "js" / "ui.js"
HERO_IMG = SITE_DIR / "assets" / "img" / "hero-lumina-clinica.png"


class _PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tags: list[str] = []
        self.ids: set[str] = set()
        self.labels_for: set[str] = set()
        self.inputs: list[dict[str, str]] = []
        self.options: list[str] = []
        self.blank_links: list[dict[str, str]] = []
        self.metas: list[dict[str, str]] = []
        self._in_jsonld = False
        self.jsonld_blocks: list[str] = []
        self._current_jsonld: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags.append(tag)
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if "id" in attr_map and attr_map["id"]:
            self.ids.add(attr_map["id"])
        if tag == "label" and attr_map.get("for"):
            self.labels_for.add(attr_map["for"])
        if tag in {"input", "select", "textarea"}:
            self.inputs.append(attr_map)
        if tag == "option" and attr_map.get("value"):
            self.options.append(attr_map["value"])
        if tag == "a" and attr_map.get("target") == "_blank":
            self.blank_links.append(attr_map)
        if tag == "meta":
            self.metas.append(attr_map)
        if tag == "script" and attr_map.get("type") == "application/ld+json":
            self._in_jsonld = True
            self._current_jsonld = []

    def handle_data(self, data: str) -> None:
        if self._in_jsonld:
            self._current_jsonld.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._in_jsonld:
            self.jsonld_blocks.append("".join(self._current_jsonld))
            self._in_jsonld = False
            self._current_jsonld = []


def _parse_index() -> _PageInspector:
    inspector = _PageInspector()
    inspector.feed(INDEX_HTML.read_text(encoding="utf-8"))
    return inspector


def test_arquivos_f2_existem() -> None:
    for arquivo in (INDEX_HTML, CSS_FILE, CONFIG_JS, UI_JS, HERO_IMG):
        assert arquivo.exists(), f"Arquivo ausente: {arquivo.relative_to(ROOT)}"


def test_estrutura_semantica_e_secoes_f1() -> None:
    insp = _parse_index()
    for tag in ("header", "main", "footer", "nav", "form"):
        assert tag in insp.tags, f"Tag semântica ausente: <{tag}>"
    for secao_id in ("servicos", "como-funciona", "depoimentos", "faq", "agendar"):
        assert secao_id in insp.ids, f"Seção obrigatória ausente: #{secao_id}"


def test_seo_csp_e_jsonld() -> None:
    insp = _parse_index()
    meta_names = {m.get("name", "").lower() for m in insp.metas}
    meta_props = {m.get("property", "").lower() for m in insp.metas}
    meta_equiv = {m.get("http-equiv", "").lower(): m.get("content", "") for m in insp.metas}

    assert "description" in meta_names
    assert "og:title" in meta_props
    assert "og:description" in meta_props
    assert "content-security-policy" in meta_equiv
    csp = meta_equiv["content-security-policy"]
    assert "default-src 'self'" in csp
    assert "script-src 'self'" in csp

    assert len(insp.jsonld_blocks) >= 1
    schema = json.loads(insp.jsonld_blocks[0])
    assert schema["@type"] == "MedicalClinic"
    assert schema["name"] == "Lumina Saúde Integrada"


def test_formulario_lgpd_labels_e_especialidades() -> None:
    insp = _parse_index()
    for especialidade in ESPECIALIDADES_VALIDAS:
        assert especialidade in insp.options, f"Especialidade ausente no select: {especialidade}"

    lgpd_inputs = [i for i in insp.inputs if i.get("name") == "consentimento_lgpd"]
    assert len(lgpd_inputs) == 1
    assert lgpd_inputs[0].get("type") == "checkbox"
    assert "required" in lgpd_inputs[0]

    for campo in insp.inputs:
        campo_id = campo.get("id", "")
        assert campo_id, f"Campo sem id: {campo}"
        assert campo_id in insp.labels_for, f"Campo #{campo_id} sem <label for>"


def test_links_externos_seguros() -> None:
    insp = _parse_index()
    assert len(insp.blank_links) >= 1
    for link in insp.blank_links:
        rel_tokens = set(link.get("rel", "").lower().split())
        assert "noopener" in rel_tokens, f"Falta noopener em {link.get('href')}"
        assert "noreferrer" in rel_tokens, f"Falta noreferrer em {link.get('href')}"


def test_js_sem_innerhtml_ou_eval() -> None:
    padroes = (
        re.compile(r"\.inner" + r"HTML\b"),
        re.compile(r"\bouter" + r"HTML\b"),
        re.compile(r"\bev" + r"al\s*\("),
    )
    for js_file in (SITE_DIR / "assets" / "js").glob("*.js"):
        conteudo = js_file.read_text(encoding="utf-8")
        for padrao in padroes:
            assert not padrao.search(conteudo), f"Padrão inseguro em {js_file.name}"


def test_hero_png_valida_e_alta_resolucao() -> None:
    data = HERO_IMG.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "Hero não é um PNG válido"
    largura, altura = struct.unpack(">II", data[16:24])
    assert largura >= 800, f"Largura insuficiente da hero: {largura}px"
    assert altura >= 500, f"Altura insuficiente da hero: {altura}px"


def test_css_define_design_system_e_breakpoints() -> None:
    css = CSS_FILE.read_text(encoding="utf-8").lower()
    for token in ("#0f766e", "#faf8f5", "#ffffff", "#0f172a", "#d97706"):
        assert token in css, f"Token de cor ausente no CSS: {token}"
    assert "@media (min-width: 768px)" in css
    assert "@media (min-width: 1024px)" in css
