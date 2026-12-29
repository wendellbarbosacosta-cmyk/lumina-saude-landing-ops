/**
 * Template Google Apps Script — Captação de Leads Lumina Saúde Integrada (F3)
 *
 * Configuração obrigatória nas Propriedades do Script (Project Settings > Script Properties):
 *   - SPREADSHEET_ID: ID da planilha Google Sheets do cliente (NUNCA hardcode no código).
 *   - SHEET_NAME (opcional): padrão "Leads_Lumina".
 *
 * Zero credenciais ou dados pessoais embutidos neste template.
 */

var ESPECIALIDADES_VALIDAS = ["Nutrição", "Psicologia", "Fisioterapia", "Pilates"];
var CABECALHO_PADRAO = [
  "lead_id",
  "timestamp_iso",
  "nome",
  "whatsapp_mascarado",
  "contato_hash_sha256",
  "especialidade",
  "mensagem",
  "consentimento_lgpd",
  "utm_source",
  "utm_medium",
  "utm_campaign",
  "modo_envio"
];

/**
 * Mitiga Formula Injection em planilhas (valores iniciando com =, +, -, @) e remove tags HTML.
 */
function sanitizarCelula(valor, maxLen) {
  var limite = typeof maxLen === "number" ? maxLen : 500;
  var texto = String(valor || "")
    .replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, limite);

  if (/^[=+\-@\t\r]/.test(texto)) {
    return "'" + texto;
  }
  return texto;
}

function responderJson(statusObj) {
  return ContentService.createTextOutput(JSON.stringify(statusObj))
    .setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(10000)) {
    return responderJson({ ok: false, error: "Servidor ocupado. Tente novamente." });
  }

  try {
    if (!e || !e.postData || !e.postData.contents) {
      return responderJson({ ok: false, error: "Corpo JSON ausente." });
    }

    var payload = JSON.parse(e.postData.contents);
    if (payload.consentimento_lgpd !== true) {
      return responderJson({ ok: false, error: "Consentimento LGPD obrigatório." });
    }

    var especialidade = sanitizarCelula(payload.especialidade, 40);
    if (ESPECIALIDADES_VALIDAS.indexOf(especialidade) === -1) {
      return responderJson({ ok: false, error: "Especialidade inválida." });
    }

    var props = PropertiesService.getScriptProperties();
    var spreadsheetId = props.getProperty("SPREADSHEET_ID");
    var sheetName = props.getProperty("SHEET_NAME") || "Leads_Lumina";
    if (!spreadsheetId) {
      return responderJson({ ok: false, error: "SPREADSHEET_ID não configurado." });
    }

    var ss = SpreadsheetApp.openById(spreadsheetId);
    var sheet = ss.getSheetByName(sheetName) || ss.insertSheet(sheetName);
    if (sheet.getLastRow() === 0) {
      sheet.appendRow(CABECALHO_PADRAO);
    }

    var leadId = sanitizarCelula(payload.lead_id || "LUM-" + Date.now(), 40);
    var linha = [
      leadId,
      sanitizarCelula(payload.timestamp_iso || new Date().toISOString(), 40),
      sanitizarCelula(payload.nome, 100),
      sanitizarCelula(payload.whatsapp_mascarado, 30),
      sanitizarCelula(payload.contato_hash_sha256, 80),
      especialidade,
      sanitizarCelula(payload.mensagem, 500),
      true,
      sanitizarCelula(payload.utm_source || "direto", 64),
      sanitizarCelula(payload.utm_medium || "organico", 64),
      sanitizarCelula(payload.utm_campaign || "institucional", 64),
      sanitizarCelula(payload.modo_envio || "webhook_ok", 30)
    ];

    sheet.appendRow(linha);
    return responderJson({ ok: true, lead_id: leadId });
  } catch (err) {
    return responderJson({ ok: false, error: "Falha ao processar lead." });
  } finally {
    lock.releaseLock();
  }
}
