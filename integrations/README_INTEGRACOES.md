# Guia de Integrações — Lumina Saúde Integrada (F3)

Todos os templates desta pasta foram desenhados para **entrega limpa ao cliente**: zero credenciais, tokens ou IDs pessoais embutidos.

## 1. Google Sheets via Apps Script (custo zero)

Arquivo: `google_sheets_apps_script.gs`

1. Crie uma planilha no Google Sheets na conta do cliente.
2. Abra **Extensões → Apps Script** e cole o conteúdo de `google_sheets_apps_script.gs`.
3. Em **Configurações do projeto → Propriedades do script**, crie:
   - `SPREADSHEET_ID`: ID da planilha (trecho entre `/d/` e `/edit` na URL).
   - `SHEET_NAME` *(opcional)*: padrão `Leads_Lumina`.
4. Implante como **App da Web** (`Executar como: Eu`, acesso conforme política do cliente) e copie a URL `https://script.google.com/macros/s/.../exec`.
5. Preencha `GOOGLE_SHEETS_WEBHOOK_URL` e altere `SITE_ENV` para `"production"` no ambiente de deploy do cliente (`config.js`).

> O script já inclui `LockService` (evita sobrescrita em envios simultâneos), validação obrigatória de `consentimento_lgpd` e proteção contra **Formula Injection** (`=`, `+`, `-`, `@`).

## 2. n8n (orquestração com Sheets + `AgendaOps AI`)

Arquivo: `n8n_lead_capture_workflow.json`

1. No n8n do cliente, importe `n8n_lead_capture_workflow.json`.
2. Defina as variáveis de ambiente no servidor n8n:
   - `PRIVACY_SALT`: salt aleatório secreto do cliente.
   - `GOOGLE_SHEETS_SPREADSHEET_ID`: ID da planilha de destino.
   - `AGENDA_OPS_WEBHOOK_URL`: endpoint do atendimento/CRM ou do fluxo `AgendaOps AI`.
3. Conecte a credencial OAuth do Google Sheets na própria instância do cliente.
4. Ative o workflow e informe a URL de produção em `N8N_WEBHOOK_URL`.

## 3. Make (Integromat)

Caso o cliente prefira Make, basta apontar `N8N_WEBHOOK_URL` para um módulo **Custom Webhook**, aplicar filtro `consentimento_lgpd == true` e conectar ao módulo **Google Sheets (Add a Row)** e notificação interna.
