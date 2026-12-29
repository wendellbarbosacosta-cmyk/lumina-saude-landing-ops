"""Gerador determinístico de dados sintéticos de conversão (30 dias) — Lumina Saúde Integrada."""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from src.contracts import ESPECIALIDADES_VALIDAS, validar_lead_payload

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SALT = "lumina-demo-local-salt"

CANAIS_BASE: tuple[dict[str, Any], ...] = (
    {
        "utm_source": "instagram",
        "utm_medium": "stories",
        "utm_campaign": "avaliacao_bem_estar",
        "visitas": 540,
        "cliques_whatsapp": 86,
        "leads": 48,
    },
    {
        "utm_source": "google_ads",
        "utm_medium": "cpc",
        "utm_campaign": "clinica_integrada_df",
        "visitas": 360,
        "cliques_whatsapp": 62,
        "leads": 34,
    },
    {
        "utm_source": "organico",
        "utm_medium": "busca",
        "utm_campaign": "seo_local",
        "visitas": 240,
        "cliques_whatsapp": 32,
        "leads": 20,
    },
    {
        "utm_source": "direto",
        "utm_medium": "direto",
        "utm_campaign": "institucional",
        "visitas": 140,
        "cliques_whatsapp": 16,
        "leads": 10,
    },
)

NOMES_SINTETICOS: tuple[str, ...] = (
    "Ana Clara Demo",
    "Bruno Martins Demo",
    "Camila Ribeiro Demo",
    "Daniel Costa Demo",
    "Eduarda Lima Demo",
    "Felipe Rocha Demo",
    "Gabriela Alves Demo",
    "Henrique Melo Demo",
    "Isabela Nunes Demo",
    "João Pedro Demo",
    "Karina Souza Demo",
    "Lucas Ferreira Demo",
    "Mariana Dias Demo",
    "Nicolas Prado Demo",
    "Olivia Ramos Demo",
    "Paulo Henrique Demo",
)

MENSAGENS_EXEMPLO: tuple[str, ...] = (
    "Gostaria de saber horários no período da manhã.",
    "Tenho interesse em primeira avaliação nesta semana.",
    "Prefiro atendimento no final da tarde.",
    "Pode informar opções de consulta e duração?",
    "Quero começar com acompanhamento mensal.",
)


def gerar_base_sintetica(seed: int = 42, salt: str = DEFAULT_SALT) -> dict[str, Any]:
    """Gera base sintética determinística (1.280 visitas, 196 cliques WhatsApp, 112 leads LGPD)."""
    rng = random.Random(seed)
    base_dt = datetime(2026, 12, 28, 18, 0, tzinfo=timezone.utc)

    # Distribuir 112 leads de forma realista pelas 4 especialidades
    pool_especialidades: list[str] = (
        ["Nutrição"] * 34
        + ["Psicologia"] * 28
        + ["Fisioterapia"] * 26
        + ["Pilates"] * 24
    )
    rng.shuffle(pool_especialidades)

    leads_anonimizados: list[dict[str, Any]] = []
    idx_global = 0
    for canal in CANAIS_BASE:
        for _ in range(int(canal["leads"])):
            idx_global += 1
            especialidade = pool_especialidades[idx_global - 1]
            nome = NOMES_SINTETICOS[(idx_global - 1) % len(NOMES_SINTETICOS)]
            sufixo_fake = f"{1000 + idx_global:04d}"
            telefone_ficticio = f"(61) 90000-{sufixo_fake}"
            dias_atras = rng.randint(0, 29)
            minutos_atras = rng.randint(0, 720)
            ts = (base_dt - timedelta(days=dias_atras, minutes=minutos_atras)).isoformat()

            validado = validar_lead_payload(
                {
                    "nome": nome,
                    "whatsapp": telefone_ficticio,
                    "especialidade": especialidade,
                    "mensagem": MENSAGENS_EXEMPLO[(idx_global - 1) % len(MENSAGENS_EXEMPLO)],
                    "consentimento_lgpd": True,
                    "utm": {
                        "utm_source": canal["utm_source"],
                        "utm_medium": canal["utm_medium"],
                        "utm_campaign": canal["utm_campaign"],
                    },
                },
                salt=salt,
            )

            leads_anonimizados.append(
                {
                    "lead_id": f"LUM-SYN-{idx_global:04d}",
                    "timestamp_iso": ts,
                    "modo_envio": "sintetico",
                    **validado,
                }
            )

    leads_anonimizados.sort(key=lambda item: item["timestamp_iso"], reverse=True)

    total_visitas = sum(int(c["visitas"]) for c in CANAIS_BASE)
    total_cliques = sum(int(c["cliques_whatsapp"]) for c in CANAIS_BASE)
    total_leads = len(leads_anonimizados)
    taxa_conversao = round((total_leads / total_visitas) * 100, 1) if total_visitas else 0.0

    por_especialidade = {
        esp: sum(1 for lead in leads_anonimizados if lead["especialidade"] == esp)
        for esp in ESPECIALIDADES_VALIDAS
    }

    canais = [
        {
            "utm_source": c["utm_source"],
            "utm_medium": c["utm_medium"],
            "utm_campaign": c["utm_campaign"],
            "visitas": int(c["visitas"]),
            "cliques_whatsapp": int(c["cliques_whatsapp"]),
            "leads": int(c["leads"]),
            "taxa_conversao_pct": round((int(c["leads"]) / int(c["visitas"])) * 100, 1),
            "por_especialidade": {
                esp: sum(
                    1
                    for lead in leads_anonimizados
                    if lead["utm_source"] == c["utm_source"]
                    and lead["especialidade"] == esp
                )
                for esp in ESPECIALIDADES_VALIDAS
            },
        }
        for c in CANAIS_BASE
    ]

    return {
        "marca": "Lumina Saúde Integrada",
        "periodo_dias": 30,
        "seed": seed,
        "aviso_dados": "Dados 100% sintéticos de demonstração — zero telefones brutos.",
        "kpis": {
            "visitas": total_visitas,
            "cliques_whatsapp": total_cliques,
            "leads_lgpd": total_leads,
            "taxa_conversao_pct": taxa_conversao,
            "telefones_brutos_expostos": 0,
        },
        "canais": canais,
        "por_especialidade": por_especialidade,
        "leads_recentes": leads_anonimizados[:24],
    }


def salvar_saidas(dados: dict[str, Any]) -> tuple[Path, Path]:
    """Salva o bundle JS (sem CORS em file://) e o JSON de resumo em outputs/."""
    js_path = ROOT / "site" / "assets" / "js" / "synthetic_data.js"
    json_path = ROOT / "outputs" / "lumina_conversao_resumo.json"
    js_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)

    payload_json = json.dumps(dados, ensure_ascii=False, indent=2)
    js_content = (
        "/* Base sintética reprodutível (seed="
        + str(dados["seed"])
        + ") — gerada por src/synthetic_analytics.py */\n"
        "window.LUMINA_SYNTHETIC_DATA = Object.freeze("
        + payload_json
        + ");\n"
    )
    js_path.write_text(js_content, encoding="utf-8")
    json_path.write_text(payload_json + "\n", encoding="utf-8")
    return js_path, json_path


def main() -> None:
    dados = gerar_base_sintetica(seed=42)
    js_path, json_path = salvar_saidas(dados)
    kpis = dados["kpis"]
    print(f"JS={js_path.relative_to(ROOT)}")
    print(f"JSON={json_path.relative_to(ROOT)}")
    print(
        f"KPIS visitas={kpis['visitas']} cliques={kpis['cliques_whatsapp']} "
        f"leads={kpis['leads_lgpd']} conv={kpis['taxa_conversao_pct']}%"
    )


if __name__ == "__main__":
    main()
