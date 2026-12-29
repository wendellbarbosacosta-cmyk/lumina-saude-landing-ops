"""Gerador da capa de portfólio 1280x769 — Lumina Saúde Integrada (via Chrome headless)."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HERO_IMG = ROOT / "site" / "assets" / "img" / "hero-lumina-clinica.png"
OUTPUT_COVER = ROOT / "outputs" / "capa_lumina_saude_1280x769.png"
DOWNLOADS_COPY = Path.home() / "Downloads" / "capa_lumina_saude_1280x769.png"

COVER_WIDTH = 1280
COVER_HEIGHT = 769


def _encontrar_chrome() -> str:
    candidatos = (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    )
    for caminho in candidatos:
        if Path(caminho).exists():
            return caminho
    raise FileNotFoundError("Chrome/Edge não encontrado para gerar a capa.")


def _montar_html_capa(hero_uri: str) -> str:
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <title>Capa — Lumina Saúde Integrada</title>
  <style>
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      width: 1280px;
      height: 769px;
      overflow: hidden;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      background: #FAF8F5;
      color: #0F172A;
    }}
    .canvas {{
      width: 1280px;
      height: 769px;
      padding: 46px 56px;
      display: grid;
      grid-template-columns: 1.05fr 0.95fr;
      gap: 44px;
      align-items: center;
      background: linear-gradient(135deg, #FAF8F5 0%, #F2EFE9 58%, #E6F4F1 100%);
      position: relative;
    }}
    .badge {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 6px 14px;
      border-radius: 999px;
      background: #E6F4F1;
      border: 1px solid #B7E4DA;
      color: #0F766E;
      font-size: 13px;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      margin-bottom: 18px;
    }}
    .badge-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #0F766E;
    }}
    h1 {{
      margin: 0 0 16px;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 56px;
      line-height: 1.06;
      letter-spacing: -0.02em;
      color: #0F172A;
    }}
    h1 span {{
      color: #0F766E;
    }}
    .subtitle {{
      margin: 0 0 28px;
      font-size: 20px;
      line-height: 1.48;
      color: #475569;
      max-width: 520px;
    }}
    .pills {{
      display: flex;
      flex-wrap: nowrap;
      gap: 10px;
      margin-bottom: 34px;
    }}
    .pill {{
      white-space: nowrap;
      padding: 9px 15px;
      border-radius: 999px;
      background: #FFFFFF;
      border: 1px solid #DCE5E2;
      color: #0F172A;
      font-size: 14px;
      font-weight: 600;
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
    }}
    .kpi-strip {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      padding: 16px 18px;
      border-radius: 16px;
      background: #FFFFFF;
      border: 1px solid #E2DDD3;
      box-shadow: 0 12px 28px rgba(15, 23, 42, 0.06);
      margin-bottom: 28px;
    }}
    .kpi {{
      min-width: 0;
    }}
    .kpi strong {{
      display: block;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 24px;
      color: #0F766E;
      white-space: nowrap;
    }}
    .kpi span {{
      display: block;
      font-size: 12px;
      color: #475569;
      white-space: nowrap;
    }}
    .signature {{
      font-size: 14px;
      font-weight: 600;
      color: #334155;
      letter-spacing: 0.01em;
    }}
    .signature span {{
      color: #0F766E;
    }}
    .visual {{
      position: relative;
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .browser-mock {{
      width: 100%;
      border-radius: 20px;
      overflow: hidden;
      background: #FFFFFF;
      border: 1px solid #E2DDD3;
      box-shadow: 0 24px 60px rgba(15, 23, 42, 0.14);
    }}
    .browser-bar {{
      height: 36px;
      padding: 0 16px;
      background: #0F172A;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
    }}
    .dot-r {{ background: #F87171; }}
    .dot-y {{ background: #FBBF24; }}
    .dot-g {{ background: #34D399; }}
    .bar-title {{
      margin-left: 10px;
      font-size: 12px;
      color: #CBD5E1;
      font-weight: 500;
    }}
    .hero-photo {{
      width: 100%;
      height: 410px;
      object-fit: cover;
      display: block;
    }}
    .mock-footer {{
      padding: 18px 22px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: #FFFFFF;
    }}
    .mock-footer strong {{
      display: block;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 19px;
      color: #0F172A;
    }}
    .mock-footer small {{
      display: block;
      font-size: 13px;
      color: #475569;
    }}
    .cta-chip {{
      white-space: nowrap;
      padding: 10px 16px;
      border-radius: 999px;
      background: #0F766E;
      color: #FFFFFF;
      font-size: 13px;
      font-weight: 700;
    }}
  </style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="badge"><span class="badge-dot"></span>Landing Page + Dados + Automação</div>
      <h1>Lumina<br><span>Saúde Integrada</span></h1>
      <p class="subtitle">
        Site comercial mobile-first com captação via WhatsApp, rastreamento UTM, conformidade
        LGPD (SHA-256) e painel gerencial de conversão.
      </p>
      <div class="pills">
        <span class="pill">Landing Page</span>
        <span class="pill">UTMs &amp; GA4</span>
        <span class="pill">Sheets &amp; n8n</span>
        <span class="pill">Painel BI</span>
      </div>
      <div class="kpi-strip">
        <div class="kpi"><strong>1.280</strong><span>Visitas (30d)</span></div>
        <div class="kpi"><strong>112</strong><span>Leads LGPD</span></div>
        <div class="kpi"><strong>8,8%</strong><span>Conversão</span></div>
        <div class="kpi"><strong>0</strong><span>Dados brutos</span></div>
      </div>
      <div class="signature">
        Wendell Barbosa Costa <span>·</span> Dados, BI &amp; Automação com IA
      </div>
    </div>

    <div class="visual">
      <div class="browser-mock">
        <div class="browser-bar">
          <span class="dot dot-r"></span>
          <span class="dot dot-y"></span>
          <span class="dot dot-g"></span>
          <span class="bar-title">Lumina Saúde Integrada · Demo Fictícia</span>
        </div>
        <img class="hero-photo" src="{hero_uri}" alt="Clínica Lumina Saúde Integrada">
        <div class="mock-footer">
          <div>
            <strong>Nutrição · Psicologia · Fisio · Pilates</strong>
            <small>196 cliques no WhatsApp · 4 canais rastreados</small>
          </div>
          <span class="cta-chip">Agendar</span>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""


def gerar_capa() -> Path:
    """Renderiza a capa PNG RGB exata 1280x769 e copia para Downloads."""
    chrome = _encontrar_chrome()
    OUTPUT_COVER.parent.mkdir(parents=True, exist_ok=True)
    hero_uri = HERO_IMG.resolve().as_uri()

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        html_file = tmp_path / "cover.html"
        raw_png = tmp_path / "raw_cover.png"
        profile_dir = tmp_path / "chrome_profile"
        html_file.write_text(_montar_html_capa(hero_uri), encoding="utf-8")

        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                f"--user-data-dir={profile_dir}",
                "--hide-scrollbars",
                f"--window-size={COVER_WIDTH},{COVER_HEIGHT}",
                f"--screenshot={raw_png}",
                html_file.as_uri(),
            ],
            check=True,
        )

        with Image.open(raw_png) as img:
            rgb = img.convert("RGB")
            if rgb.size != (COVER_WIDTH, COVER_HEIGHT):
                rgb = rgb.resize((COVER_WIDTH, COVER_HEIGHT), Image.Resampling.LANCZOS)
            rgb.save(OUTPUT_COVER, "PNG", optimize=True)

    if DOWNLOADS_COPY.parent.exists():
        shutil.copy2(OUTPUT_COVER, DOWNLOADS_COPY)

    return OUTPUT_COVER


if __name__ == "__main__":
    destino = gerar_capa()
    with Image.open(destino) as img:
        print(f"COVER={destino} SIZE={img.size} MODE={img.mode} BYTES={destino.stat().st_size}")
