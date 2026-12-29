# Lumina Saúde Integrada — Landing Page Comercial, Captação & Painel de Conversão

> Projeto autoral de portfólio **100% com dados sintéticos** para a clínica fictícia **Lumina Saúde Integrada** (Saúde & Bem-Estar). Conecta-se diretamente ao ecossistema do [`AgendaOps AI`](https://github.com/wendellbarbosacosta-cmyk/agenda-ops-ai-n8n) como camada de aquisição de pacientes.

## Objetivo

Demonstrar como uma **Landing Page comercial para pequenos negócios** vai muito além de um HTML estático:

1. **Conversão mobile-first** com visual editorial claro, SEO semântico, acessibilidade e CTA direto para WhatsApp.
2. **Captação rastreável** de leads com **UTMs**, eventos desacoplados para **GA4 / Meta Pixel**, consentimento explícito **LGPD** e envio via webhook exportável (**Google Sheets**, **n8n** ou **Make**).
3. **Painel de conversão do gestor** (`painel_conversao.html`) exibindo leads, cliques no WhatsApp e desempenho por canal de aquisição — com **fallback em modo demo** para funcionar ao vivo no GitHub Pages sem backend.

## Estratégia Híbrida de Design (Canva + Código Limpo)

- **Canva (F2/F4):** criação de artes visuais, banners editoriais e capa `1280×769` de vitrine.
- **HTML5 / CSS / JS modular puro:** garante rastreamento real de UTMs, validação anti-XSS, webhook Sheets/n8n/Make, LGPD, hospedagem gratuita no GitHub Pages e cobertura por testes automatizados — recursos que exportações puras de site no Canva não oferecem.

## Roadmap em Fases (F1–F5)

- **F1 (Concluída nesta etapa):** Arquitetura em grafos (Mermaid em texto), contratos JSON/segurança/LGPD, módulo `src/contracts.py`, testes automatizados e CI.
- **F2:** Landing Page comercial completa (`375 px` mobile e `1440 px` desktop) + artes visuais geradas/refinadas no Canva + SEO e acessibilidade.
- **F3:** Tracker de UTMs/eventos, formulário LGPD com fallback demo e templates exportáveis (Google Apps Script para Sheets + workflow n8n sem credenciais embutidas).
- **F4:** Mini painel de conversão (`painel_conversao.html`), dados sintéticos e capa `1280×769`.
- **F5:** Testes ponta a ponta (desktop/mobile, envio de lead, LGPD, UTMs, zero erros de console), auditoria final e publicação no GitHub Pages.

## Documentação da F1

- [Arquitetura e Engenharia de Grafos](docs/F1_ARQUITETURA_E_GRAFO.md)
- [Contratos de Dados, Segurança e LGPD](docs/F1_CONTRATOS_DADOS_E_SEGURANCA.md)

## Como executar lint e testes

```bash
ruff check src tests
pytest -v
```

## Privacidade & Uso de Dados

- Nenhum dado pessoal real é armazenado neste repositório.
- O número de WhatsApp padrão (`5561900000000`) é exclusivamente fictício.
- Segredos e webhooks reais ficam fora do Git via `.env` (consulte `.env.example`).

---

**Autor:** Wendell Barbosa Costa · Tecnólogo em Ciência de Dados e Inteligência Artificial (Instituto Infnet)
