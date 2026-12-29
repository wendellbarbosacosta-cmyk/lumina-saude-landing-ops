# F1 — Contratos de Dados, Segurança, LGPD & Critérios de Aceite

Projeto: **`lumina-saude-landing-ops`** (*Clínica fictícia **Lumina Saúde Integrada***)

Este documento define os contratos determinísticos que serão implementados no backend/testes (`src/contracts.py`) e espelhados no frontend JavaScript (`site/assets/js/`).

---

## 1. Contrato `LeadPayload`

### Entrada esperada (formulário curto)
```json
{
  "nome": "Maria Exemplo",
  "whatsapp": "(61) 90000-0001",
  "especialidade": "Nutrição",
  "mensagem": "Gostaria de saber horários disponíveis.",
  "consentimento_lgpd": true,
  "utm": {
    "utm_source": "instagram",
    "utm_medium": "stories",
    "utm_campaign": "avaliacao_nutricao"
  }
}
```

### Regras obrigatórias de validação
- `nome`: string não vazia após sanitização (mín. 2 e máx. 100 caracteres), sem tags HTML ou scripts.
- `whatsapp`: somente dígitos extraídos; deve conter **10 ou 11 dígitos** (DDD + telefone BR) ou **12–13 dígitos iniciando em `55`**.
- `especialidade`: deve pertencer estritamente à lista `("Nutrição", "Psicologia", "Fisioterapia", "Pilates")`.
- `mensagem`: opcional; sanitizada e truncada em até 500 caracteres.
- `consentimento_lgpd`: deve ser estritamente booleano **`true`**. Ausência, `false` ou strings truthy são rejeitadas.
- `utm`: normalizado com valores padrão seguros (`utm_source="direto"`, `utm_medium="organico"`, `utm_campaign="institucional"`).

### Saída analítica anonimizada (para BI / `painel_conversao.html`)
```json
{
  "nome": "Maria Exemplo",
  "whatsapp_mascarado": "(61) *****-0001",
  "contato_hash_sha256": "<64 hex chars>",
  "especialidade": "Nutrição",
  "mensagem": "Gostaria de saber horários disponíveis.",
  "consentimento_lgpd": true,
  "utm_source": "instagram",
  "utm_medium": "stories",
  "utm_campaign": "avaliacao_nutricao"
}
```
> **Regra de ouro LGPD:** o número de telefone bruto **nunca** é persistido nas saídas analíticas/BI nem no painel de conversão — apenas o formato mascarado e o hash SHA-256 com `PRIVACY_SALT`.

---

## 2. Contrato `TrackingEvent`

```json
{
  "event_name": "cta_whatsapp_click",
  "page_path": "/",
  "section": "hero",
  "utm_source": "instagram",
  "utm_medium": "stories",
  "utm_campaign": "avaliacao_nutricao",
  "metadata": {
    "especialidade": "Nutrição"
  }
}
```

### Eventos permitidos (`EVENTOS_VALIDOS`)
1. `page_view`
2. `section_view`
3. `cta_whatsapp_click`
4. `form_start`
5. `lead_submit_success`
6. `lead_submit_error`

---

## 3. Contrato do Webhook (Google Sheets / n8n / Make) & Fallback Demo

- **Método:** `POST` com `Content-Type: application/json`.
- **Variáveis de destino:** `GOOGLE_SHEETS_WEBHOOK_URL` e/ou `N8N_WEBHOOK_URL` (definidas fora do Git em `.env` / configuração de deploy).
- **Resiliência:** timeout curto (8 s) e tratamento explícito de falha de rede.
- **Modo Demo (`SITE_ENV=demo` ou webhook vazio):** nenhum erro bloqueia a demonstração ao vivo; o lead validado e anonimizado é salvo localmente em `localStorage` e exibido imediatamente em `site/painel_conversao.html`.

---

## 4. Checklist de Segurança, SEO, Acessibilidade & LGPD

### Segurança Frontend (anti-XSS e superfície mínima)
- **Zero `innerHTML` com dados de usuário:** todo texto vindo da query string (`UTM`), formulário ou `localStorage` deve ser inserido via `textContent` / DOM seguro.
- **Sanitização de texto:** remoção de tags HTML, blocos `<script>` e caracteres de controle antes de validar ou persistir.
- **Content Security Policy (CSP):** meta tag CSP restritiva em `site/index.html` e `site/painel_conversao.html`.
- **Links externos seguros:** sempre usar `target="_blank" rel="noopener noreferrer"`.
- **Sem segredos no repositório:** zero chaves `GA4`/`Pixel`/webhook reais em código ou histórico Git.

### SEO & Acessibilidade
- HTML5 semântico (`header`, `main`, `section`, `article`, `footer`).
- Meta tags `description`, OpenGraph (`og:title`, `og:description`, `og:type`, `og:image`) e `JSON-LD` Schema.org (`MedicalClinic` fictícia).
- `alt` descritivo em imagens, `label` associado a cada input, contraste mínimo WCAG AA e foco visível para teclado.

### Sobre testes dinâmicos de segurança (ex.: Strix)
Ferramentas de pentest multiagente em Docker (como `usestrix/strix`) fazem sentido em aplicações com backend, autenticação, banco e APIs em produção. Para uma **Landing Page estática com webhooks desacoplados**, aplicamos testes determinísticos proporcionais e auditáveis direto no CI (`ruff`, `pytest` anti-XSS, validação LGPD, paridade de `.env.example` e varredura de privacidade).

---

## 5. Critérios Objetivos de Aceite (F1–F5)

| Fase | Critério de Pronto |
|------|--------------------|
| **F1** | Grafos Mermaid em texto, contratos JSON, `src/contracts.py`, `ruff` e `pytest` 100% verdes no CI (PR #1 mergeada) |
| **F2** | `site/index.html` responsivo (`375px` e `1440px`), 9 seções completas, artes Canva integradas, SEO/CSP/LGPD |
| **F3** | `tracker.js` + `lead_form.js` + templates Google Apps Script e n8n sem credenciais + fallback demo funcional |
| **F4** | `site/painel_conversao.html` com métricas sintéticas + leads do modo demo e capa `1280×769` validada |
| **F5** | Testes E2E (desktop/mobile, form, LGPD, UTMs, zero erros console), auditoria independente e GitHub Pages no ar |
