# F1 — Arquitetura, Engenharia de Grafos & Design System

Projeto: **`lumina-saude-landing-ops`** (*Clínica fictícia **Lumina Saúde Integrada** — Saúde & Bem-Estar*)

A arquitetura foi definida em **grafos textuais (Mermaid)** e contratos explícitos antes de qualquer implementação visual, eliminando ambiguidade entre camadas e garantindo consistência entre a Landing Page, a captação de leads e o painel de conversão.

---

## 1. Grafo de Jornada, Captação & Dados

```mermaid
flowchart LR
    V["Visitante (Instagram / Google Ads / Organico / Direto)"] --> LP["Landing Page Comercial (Mobile-First + SEO + LGPD)"]
    LP --> UTM["Tracker de UTMs e Eventos (GA4 / Meta Pixel desacoplados)"]
    LP --> CTA_W["Botao WhatsApp (Mensagem Pre-preenchida + UTM)"]
    LP --> FORM["Formulario Curto de Lead (Validacao + Consentimento LGPD)"]
    CTA_W --> DEMO["Fallback Modo Demo (localStorage)"]
    FORM --> HOOK["Webhook Desacoplado (Google Sheets / n8n / Make)"]
    FORM --> DEMO
    HOOK --> OPS["AgendaOps AI (Atendimento WhatsApp + Google Calendar)"]
    UTM --> DASH["Painel de Conversao (Leads, Cliques WhatsApp e Canal)"]
    DEMO --> DASH
```

---

## 2. Grafo de Módulos e Dependências de Arquivos

```mermaid
flowchart TD
    INDEX["site/index.html"] --> CSS["site/assets/css/styles.css"]
    INDEX --> CFG["site/assets/js/config.js"]
    INDEX --> TRK["site/assets/js/tracker.js"]
    INDEX --> LFRM["site/assets/js/lead_form.js"]
    INDEX --> UI["site/assets/js/ui.js"]
    PANEL["site/painel_conversao.html"] --> CSS
    PANEL --> CFG
    PANEL --> SYNDATA["site/assets/js/synthetic_data.js"]
    PANEL --> DASHJS["site/assets/js/dashboard.js"]
    LFRM --> TRK
    LFRM --> CFG
    LFRM --> INT_GS["integrations/google_sheets_apps_script.gs"]
    LFRM --> INT_N8N["integrations/n8n_lead_capture_workflow.json"]
    PY_CONTRACTS["src/contracts.py"] --> TESTS["tests/test_f1_contratos_e_arquitetura.py"]
    DOCS1["docs/F1_ARQUITETURA_E_GRAFO.md"] --> TESTS
    DOCS2["docs/F1_CONTRATOS_DADOS_E_SEGURANCA.md"] --> TESTS
    ENV[".env.example"] --> TESTS
```

### Princípios de desacoplamento
- `config.js` concentra apenas parâmetros públicos de demonstração (`SITE_ENV`, `BRAND_NAME`, `WHATSAPP_DEMO_NUMBER`, URLs vazias de webhook e IDs opcionais de GA4/Pixel). Nenhum segredo reside no frontend.
- `tracker.js` captura UTMs da query string, mantém fallback seguro (`direto` / `organico` / `institucional`) e envia eventos apenas se os IDs de rastreamento estiverem configurados.
- `lead_form.js` aplica validação de entrada e consentimento LGPD antes de disparar o webhook. Em `SITE_ENV=demo` (ou sem URL de webhook), grava localmente em `localStorage` com telefone mascarado e hash SHA-256 para alimentar o painel ao vivo.
- `dashboard.js` lê dados sintéticos + registros do modo demo sem expor dados sensíveis em texto puro.

---

## 3. Wireframe das 9 Seções da Landing Page

| # | Seção | Objetivo de Conversão | Elementos Principais |
|---|-------|-----------------------|----------------------|
| 1 | **Header / Navegação** | Orientar e oferecer ação imediata | Logotipo `Lumina Saúde Integrada`, âncoras curtas (`Serviços`, `Diferenciais`, `FAQ`, `Agendar`), botão WhatsApp |
| 2 | **Hero** | Proposta de valor em até 5 s | Título claro, subtítulo de acolhimento, 2 CTAs (`Agendar pelo WhatsApp` + `Receber orientação`), arte editorial criada/refinada no Canva |
| 3 | **Prova Social / Indicadores** | Reduzir fricção inicial | Faixa editorial com métricas **fictícias de demonstração** (ex.: 4 especialidades, atendimento humanizado, agendamento sem espera) |
| 4 | **Especialidades & Serviços** | Conectar com o `AgendaOps AI` | 4 cards: **Nutrição**, **Psicologia**, **Fisioterapia** e **Pilates** (cada card com benefício + CTA pré-preenchido) |
| 5 | **Diferenciais / Como Funciona** | Mostrar processo simples em 3 passos | Passo 1 (Contato) → Passo 2 (Triagem/Horário) → Passo 3 (Consulta confirmada); destaque de atendimento integrado |
| 6 | **Depoimentos (Fictícios)** | Demonstrar bloco de confiança | 3 depoimentos explicitamente sinalizados como conteúdo demonstrativo/fictício de portfólio |
| 7 | **FAQ (Acordeão acessível)** | Quebrar objeções antes do clique | Dúvidas de convênio/particular, duração, cancelamento, primeira consulta e horário de atendimento |
| 8 | **Formulário Curto de Lead + WhatsApp** | Capturar lead rastreável (LGPD) | Nome, WhatsApp, Especialidade (`select`), Observação opcional, **checkbox LGPD obrigatório**, envio para Sheets/n8n ou modo demo |
| 9 | **Rodapé LGPD & Links** | Transparência e conformidade | Aviso de projeto fictício de portfólio, resumo de privacidade LGPD, link para `painel_conversao.html` |

---

## 4. Design System Editorial (Paleta Clara)

Criado para dar contraste visual no portfólio ao lado dos dashboards escuros (`FrotaLead Ops` e `AgendaOps AI`), transmitindo calma, confiança e profissionalismo em saúde:

- **Sálvia Principal (`--color-primary`):** `#0F766E` (CTAs, destaques, ícones)
- **Areia Editorial (`--color-bg`):** `#FAF8F5` (fundo principal quente e acolhedor)
- **Branco Puro (`--color-surface`):** `#FFFFFF` (cards, formulário, acordeão)
- **Grafite (`--color-ink`):** `#0F172A` (títulos e texto de alto contraste)
- **Âmbar Acento (`--color-accent`):** `#D97706` (badges sutis, estrelas/indicadores de atenção)
- **Tipografia:** serif editorial para títulos de destaque (fallback `Georgia, serif`) + sans limpa para corpo/UI (`Inter` / `system-ui`).
- **Breakpoints obrigatórios:** `375px` (mobile), `768px` (tablet) e `1440px` (desktop).
- **Uso planejado do Canva (F2/F4):** geração/refinamento das ilustrações editoriais do Hero/seção de serviços e da capa de portfólio `1280×769`, integradas ao código HTML/CSS/JS limpo.

---

## 5. Variáveis de Configuração (`.env.example`)

- `SITE_ENV` (`demo` ou `production`)
- `BRAND_NAME` (`Lumina Saude Integrada`)
- `WHATSAPP_DEMO_NUMBER` (somente fictício no repositório: `5561900000000`)
- `GOOGLE_SHEETS_WEBHOOK_URL` (endpoint do Apps Script)
- `N8N_WEBHOOK_URL` (webhook para captura no n8n / Make)
- `GA4_MEASUREMENT_ID` (opcional)
- `META_PIXEL_ID` (opcional)
- `PRIVACY_SALT` (salt secreto para hash SHA-256 em produção)
