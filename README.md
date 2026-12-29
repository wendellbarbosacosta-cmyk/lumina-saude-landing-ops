# Lumina Saúde Integrada — Landing Page Comercial, Captação & Painel de Conversão

> Projeto autoral de portfólio **100% com dados sintéticos** para a clínica fictícia **Lumina Saúde Integrada** (Saúde & Bem-Estar). Conecta-se diretamente ao ecossistema do [`AgendaOps AI`](https://github.com/wendellbarbosacosta-cmyk/agenda-ops-ai-n8n) como camada de aquisição de pacientes.

## Demonstração Ao Vivo

- **Landing Page (GitHub Pages):** https://wendellbarbosacosta-cmyk.github.io/lumina-saude-landing-ops/
- **Painel de Conversão (GitHub Pages):** https://wendellbarbosacosta-cmyk.github.io/lumina-saude-landing-ops/painel_conversao.html
- **Design editável complementar (Canva):** https://canva.link/rqefzzkxmlg8ico

## Indicadores Sintéticos Verificados (30 dias, `seed=42`)

| Indicador | Valor |
|-----------|-------|
| Visitas (`page_view`) | **1.280** |
| Leads com consentimento LGPD | **112** |
| Taxa de conversão | **8,8%** |
| Cliques no WhatsApp (`cta_whatsapp_click`) | **196** |
| Telefones brutos expostos em BI | **0** *(máscara + SHA-256)* |

## Objetivo

Demonstrar como uma **Landing Page comercial para pequenos negócios** vai além de um HTML estático:

1. **Conversão mobile-first** com visual editorial claro (`#0F766E`, `#FAF8F5`, `#FFFFFF`, `#0F172A`, `#D97706`), SEO semântico, `JSON-LD` (`MedicalClinic`), acessibilidade e CTA direto para WhatsApp.
2. **Captação rastreável** de leads com **UTMs**, eventos desacoplados (`dataLayer`/GA4 e Meta Pixel condicional), consentimento explícito **LGPD**, sanitização anti-XSS, hash **SHA-256** e templates exportáveis (**Google Sheets Apps Script** e **n8n** sem credenciais embutidas).
3. **Painel de conversão do gestor** (`site/painel_conversao.html`) com barras nativas `<progress>` compatíveis com **CSP estrita (`style-src 'self'`)**, filtro por canal UTM e **modo demo ao vivo** em `localStorage`.

## Estratégia Híbrida de Design (Canva + Código Limpo)

- **Canva + Arte Editorial:** banner editável criado no Canva (`DAHfE8603pk`), imagem editorial Hero (`1152×864` PNG) e capa de portfólio `1280×769`.
- **HTML5 / CSS / JS modular puro:** garante rastreamento real de UTMs, proteção anti-XSS, webhooks Sheets/n8n, LGPD, hospedagem gratuita no GitHub Pages e testes automatizados ponta a ponta.

## Status das Fases (F1–F5 — Concluídas)

- **F1:** Arquitetura em grafos textuais (Mermaid), contratos JSON/segurança/LGPD, `src/contracts.py`, testes e CI.
- **F2:** Landing Page comercial com 9 seções (`site/index.html`), Design System claro, SEO/CSP e design Canva.
- **F3:** Tracker de UTMs/eventos (`tracker.js`), formulário LGPD/SHA-256 (`lead_form.js`) e templates exportáveis (`integrations/`).
- **F4:** Gerador sintético reprodutível (`src/synthetic_analytics.py`), Painel de Conversão (`painel_conversao.html`) e capa `1280×769` (`src/generate_cover.py`).
- **F5:** Testes E2E ponta a ponta (JS + navegador real), auditoria independente e deploy automático via GitHub Pages (`.github/workflows/pages.yml`).

## Documentação e Templates

- [Arquitetura e Engenharia de Grafos (F1)](docs/F1_ARQUITETURA_E_GRAFO.md)
- [Contratos de Dados, Segurança e LGPD (F1)](docs/F1_CONTRATOS_DADOS_E_SEGURANCA.md)
- [Guia de Integrações Google Sheets / n8n / Make](integrations/README_INTEGRACOES.md)

## Como executar lint e testes

```bash
ruff check src tests
python -m pytest -v
```

## Privacidade & Uso de Dados

- Nenhum dado pessoal real é armazenado neste repositório.
- O número de WhatsApp padrão (`5561900000000`) é exclusivamente fictício.
- Segredos e webhooks reais ficam fora do Git via `.env` (consulte `.env.example`).

---

**Autor:** Wendell Barbosa Costa · Tecnólogo em Ciência de Dados e Inteligência Artificial (Instituto Infnet)
