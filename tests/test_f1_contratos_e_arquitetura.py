"""Testes da Fase 1: arquitetura em grafos, contratos de dados, LGPD, anti-XSS e higiene."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.contracts import (
    ESPECIALIDADES_VALIDAS,
    EVENTOS_VALIDOS,
    anonimizar_contato_sha256,
    mascarar_whatsapp,
    normalizar_utm,
    sanitizar_texto,
    validar_lead_payload,
    validar_tracking_event,
)

ROOT = Path(__file__).resolve().parent.parent
TEST_SALT = "salt-de-teste-f1"


def test_documentacao_f1_possui_grafos_mermaid_e_contratos() -> None:
    arq_grafo = ROOT / "docs" / "F1_ARQUITETURA_E_GRAFO.md"
    arq_contratos = ROOT / "docs" / "F1_CONTRATOS_DADOS_E_SEGURANCA.md"

    assert arq_grafo.exists()
    assert arq_contratos.exists()

    texto_grafo = arq_grafo.read_text(encoding="utf-8")
    assert texto_grafo.count("```mermaid") >= 2
    assert "Lumina Saúde Integrada" in texto_grafo
    for especialidade in ESPECIALIDADES_VALIDAS:
        assert especialidade in texto_grafo

    texto_contratos = arq_contratos.read_text(encoding="utf-8")
    assert "LeadPayload" in texto_contratos
    assert "TrackingEvent" in texto_contratos
    assert "consentimento_lgpd" in texto_contratos
    assert "innerHTML" in texto_contratos
    assert "CSP" in texto_contratos
    for evento in EVENTOS_VALIDOS:
        assert evento in texto_contratos


def test_paridade_variaveis_env_example_com_docs() -> None:
    env_example = (ROOT / ".env.example").read_text(encoding="utf-8")
    texto_grafo = (ROOT / "docs" / "F1_ARQUITETURA_E_GRAFO.md").read_text(encoding="utf-8")

    chaves = []
    for linha in env_example.splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        chave = linha.split("=", 1)[0].strip()
        chaves.append(chave)

    assert len(chaves) == 8
    for chave in chaves:
        assert chave in texto_grafo, f"Variável {chave} ausente em F1_ARQUITETURA_E_GRAFO.md"


def test_validar_lead_payload_valido_sem_telefone_bruto() -> None:
    bruto = "(61) 98765-4321"
    resultado = validar_lead_payload(
        {
            "nome": "  Ana  Souza ",
            "whatsapp": bruto,
            "especialidade": "Nutrição",
            "mensagem": "Quero agendar primeira avaliação.",
            "consentimento_lgpd": True,
            "utm": {
                "utm_source": "Instagram",
                "utm_medium": "Reels!",
                "utm_campaign": "Campanha Janeiro 2027",
            },
        },
        salt=TEST_SALT,
    )

    assert resultado["nome"] == "Ana Souza"
    assert resultado["whatsapp_mascarado"] == "(61) *****-4321"
    assert resultado["contato_hash_sha256"] == anonimizar_contato_sha256(bruto, TEST_SALT)
    assert len(resultado["contato_hash_sha256"]) == 64
    assert resultado["consentimento_lgpd"] is True
    assert resultado["utm_source"] == "instagram"
    assert resultado["utm_medium"] == "reels"
    assert resultado["utm_campaign"] == "campanha_janeiro_2027"
    assert "987654321" not in str(resultado)
    assert "98765-4321" not in str(resultado)


def test_validar_lead_payload_rejeita_sem_lgpd() -> None:
    for valor_invalido in (False, None, "true", 1):
        with pytest.raises(ValueError, match="LGPD"):
            validar_lead_payload(
                {
                    "nome": "João Teste",
                    "whatsapp": "(61) 90000-0002",
                    "especialidade": "Fisioterapia",
                    "consentimento_lgpd": valor_invalido,
                },
                salt=TEST_SALT,
            )


def test_validar_lead_payload_rejeita_especialidade_invalida() -> None:
    with pytest.raises(ValueError, match="Especialidade"):
        validar_lead_payload(
            {
                "nome": "João Teste",
                "whatsapp": "(61) 90000-0002",
                "especialidade": "Cardiologia",
                "consentimento_lgpd": True,
            },
            salt=TEST_SALT,
        )


def test_validar_lead_payload_rejeita_telefone_invalido() -> None:
    with pytest.raises(ValueError, match="Telefone"):
        validar_lead_payload(
            {
                "nome": "João Teste",
                "whatsapp": "12345",
                "especialidade": "Pilates",
                "consentimento_lgpd": True,
            },
            salt=TEST_SALT,
        )


def test_validar_lead_payload_neutraliza_xss() -> None:
    resultado = validar_lead_payload(
        {
            "nome": "<script>alert(1)</script><b>Carlos</b>",
            "whatsapp": "5561900000003",
            "especialidade": "Psicologia",
            "mensagem": "Olá <img src=x onerror=alert(2)> preciso de horário",
            "consentimento_lgpd": True,
        },
        salt=TEST_SALT,
    )

    assert "<script" not in resultado["nome"].lower()
    assert "alert(1)" not in resultado["nome"]
    assert resultado["nome"] == "Carlos"
    assert "<img" not in resultado["mensagem"].lower()
    assert "onerror" not in resultado["mensagem"].lower()
    assert resultado["whatsapp_mascarado"] == "(61) *****-0003"


def test_mascarar_whatsapp_fixo_e_celular() -> None:
    assert mascarar_whatsapp("(61) 3333-4444") == "(61) ****-4444"
    assert mascarar_whatsapp("5561900000099") == "(61) *****-0099"


def test_sanitizar_texto_rejeita_tipo_nao_string() -> None:
    with pytest.raises(ValueError):
        sanitizar_texto(123)  # type: ignore[arg-type]


def test_normalizar_utm_defaults() -> None:
    assert normalizar_utm(None) == {
        "utm_source": "direto",
        "utm_medium": "organico",
        "utm_campaign": "institucional",
    }


def test_validar_tracking_event_valido_e_invalido() -> None:
    evento = validar_tracking_event(
        {
            "event_name": "cta_whatsapp_click",
            "page_path": "/",
            "section": "hero",
            "utm_source": "Google Ads",
            "metadata": {"especialidade": "<b>Pilates</b>"},
        }
    )
    assert evento["event_name"] == "cta_whatsapp_click"
    assert evento["utm_source"] == "google_ads"
    assert evento["utm_medium"] == "organico"
    assert evento["metadata"]["especialidade"] == "Pilates"

    with pytest.raises(ValueError, match="event_name"):
        validar_tracking_event({"event_name": "clique_nao_permitido"})

    with pytest.raises(ValueError, match="page_path"):
        validar_tracking_event({"event_name": "page_view", "page_path": "sem-barra"})


def test_higiene_privacidade_no_repositorio() -> None:
    termos_proibidos = (
        "996" + "88",
        "Bach" + "arelado",
        "PR" + "AF",
        "sk" + "-",
        "ghp" + "_",
    )
    extensoes = {
        ".md",
        ".py",
        ".yml",
        ".yaml",
        ".toml",
        ".example",
        ".html",
        ".js",
        ".css",
        ".json",
        ".gs",
    }
    ignorar_dirs = {".git", ".pytest_cache", ".ruff_cache", "__pycache__", ".venv"}

    for caminho in ROOT.rglob("*"):
        if not caminho.is_file():
            continue
        if any(parte in ignorar_dirs for parte in caminho.parts):
            continue
        if caminho.suffix not in extensoes and caminho.name not in {".env.example", ".gitignore"}:
            continue
        conteudo = caminho.read_text(encoding="utf-8", errors="ignore")
        for termo in termos_proibidos:
            rel = caminho.relative_to(ROOT)
            assert termo not in conteudo, f"Termo proibido encontrado em {rel}"
