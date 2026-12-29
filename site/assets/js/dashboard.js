/* Painel de Conversão (F4) — DOM seguro (createElement + textContent + <progress>), zero innerHTML */
(function () {
  "use strict";

  const LEADS_STORAGE_KEY = "lumina_demo_leads_v1";
  const EVENTS_STORAGE_KEY = "lumina_demo_events_v1";
  const ESPECIALIDADES = ["Nutrição", "Psicologia", "Fisioterapia", "Pilates"];

  function lerJsonLista(chave) {
    try {
      const bruto = window.localStorage.getItem(chave);
      const parsed = bruto ? JSON.parse(bruto) : [];
      return Array.isArray(parsed) ? parsed : [];
    } catch (_err) {
      return [];
    }
  }

  function formatarNumero(valor) {
    return Number(valor || 0).toLocaleString("pt-BR");
  }

  function formatarPct(valor) {
    return Number(valor || 0).toFixed(1).replace(".", ",") + "%";
  }

  function formatarData(iso) {
    if (!iso || typeof iso !== "string") {
      return "—";
    }
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) {
      return "—";
    }
    return d.toLocaleDateString("pt-BR", {
      day: "2-digit",
      month: "2-digit",
      year: "numeric"
    });
  }

  function limparElemento(el) {
    while (el && el.firstChild) {
      el.removeChild(el.firstChild);
    }
  }

  function criarBarra(rotulo, detalhe, valor, maximo) {
    const row = document.createElement("div");
    row.className = "bar-row";

    const head = document.createElement("div");
    head.className = "bar-head";

    const lbl = document.createElement("strong");
    lbl.textContent = rotulo;

    const meta = document.createElement("span");
    meta.textContent = detalhe;

    head.appendChild(lbl);
    head.appendChild(meta);

    const progress = document.createElement("progress");
    progress.className = "bar-progress";
    progress.max = Math.max(1, Number(maximo) || 1);
    progress.value = Math.max(0, Number(valor) || 0);

    row.appendChild(head);
    row.appendChild(progress);
    return row;
  }

  function consolidarDados(filtroCanal) {
    const base = window.LUMINA_SYNTHETIC_DATA || {
      kpis: { visitas: 0, cliques_whatsapp: 0, leads_lgpd: 0 },
      canais: [],
      por_especialidade: {},
      leads_recentes: []
    };

    const demoLeads = lerJsonLista(LEADS_STORAGE_KEY);
    const demoEvents = lerJsonLista(EVENTS_STORAGE_KEY);

    const mapaCanais = {};
    (base.canais || []).forEach(function (c) {
      mapaCanais[c.utm_source] = {
        utm_source: c.utm_source,
        visitas: Number(c.visitas) || 0,
        cliques_whatsapp: Number(c.cliques_whatsapp) || 0,
        leads: Number(c.leads) || 0
      };
    });

    function garantirCanal(origem) {
      const key = origem || "direto";
      if (!mapaCanais[key]) {
        mapaCanais[key] = { utm_source: key, visitas: 0, cliques_whatsapp: 0, leads: 0 };
      }
      return mapaCanais[key];
    }

    demoEvents.forEach(function (ev) {
      const c = garantirCanal(ev.utm_source);
      if (ev.event_name === "page_view") {
        c.visitas += 1;
      } else if (ev.event_name === "cta_whatsapp_click") {
        c.cliques_whatsapp += 1;
      }
    });

    demoLeads.forEach(function (lead) {
      const c = garantirCanal(lead.utm_source);
      c.leads += 1;
    });

    const listaCanais = Object.keys(mapaCanais).map(function (k) {
      const c = mapaCanais[k];
      return {
        utm_source: c.utm_source,
        visitas: c.visitas,
        cliques_whatsapp: c.cliques_whatsapp,
        leads: c.leads,
        taxa_conversao_pct: c.visitas > 0 ? (c.leads / c.visitas) * 100 : 0
      };
    });
    listaCanais.sort(function (a, b) {
      return b.leads - a.leads;
    });

    const canaisFiltrados =
      filtroCanal === "todos"
        ? listaCanais
        : listaCanais.filter(function (c) {
            return c.utm_source === filtroCanal;
          });

    const visitas = canaisFiltrados.reduce(function (acc, c) {
      return acc + c.visitas;
    }, 0);
    const cliques = canaisFiltrados.reduce(function (acc, c) {
      return acc + c.cliques_whatsapp;
    }, 0);
    const leadsTotal = canaisFiltrados.reduce(function (acc, c) {
      return acc + c.leads;
    }, 0);

    const porEsp = {};
    ESPECIALIDADES.forEach(function (esp) {
      porEsp[esp] = 0;
    });

    const sintLeadsFiltrados = (base.leads_recentes || []).filter(function (l) {
      return filtroCanal === "todos" || l.utm_source === filtroCanal;
    });
    const demoLeadsFiltrados = demoLeads.filter(function (l) {
      return filtroCanal === "todos" || l.utm_source === filtroCanal;
    });

    if (filtroCanal === "todos") {
      ESPECIALIDADES.forEach(function (esp) {
        porEsp[esp] = Number((base.por_especialidade || {})[esp]) || 0;
      });
    } else {
      const canalBase = (base.canais || []).find(function (c) {
        return c.utm_source === filtroCanal;
      });
      if (canalBase && canalBase.por_especialidade) {
        ESPECIALIDADES.forEach(function (esp) {
          porEsp[esp] = Number(canalBase.por_especialidade[esp]) || 0;
        });
      } else {
        sintLeadsFiltrados.forEach(function (l) {
          if (Object.prototype.hasOwnProperty.call(porEsp, l.especialidade)) {
            porEsp[l.especialidade] += 1;
          }
        });
      }
    }

    demoLeadsFiltrados.forEach(function (l) {
      if (Object.prototype.hasOwnProperty.call(porEsp, l.especialidade)) {
        porEsp[l.especialidade] += 1;
      }
    });

    const leadsOrdenados = demoLeadsFiltrados
      .slice()
      .reverse()
      .concat(sintLeadsFiltrados);

    return {
      visitas: visitas,
      cliques: cliques,
      leadsTotal: leadsTotal,
      conversaoPct: visitas > 0 ? (leadsTotal / visitas) * 100 : 0,
      canais: listaCanais,
      porEspecialidade: porEsp,
      leadsTabela: leadsOrdenados,
      demoCount: demoLeads.length + demoEvents.length,
      demoLeadsCount: demoLeads.length
    };
  }

  function renderizar() {
    const select = document.getElementById("filter-canal");
    const filtroCanal = select ? select.value : "todos";
    const dados = consolidarDados(filtroCanal);

    const kpiVisitas = document.getElementById("kpi-visitas");
    const kpiLeads = document.getElementById("kpi-leads");
    const kpiConv = document.getElementById("kpi-conversao");
    const kpiCliques = document.getElementById("kpi-cliques");
    const demoCounter = document.getElementById("demo-counter");
    const tableCount = document.getElementById("table-count");

    if (kpiVisitas) kpiVisitas.textContent = formatarNumero(dados.visitas);
    if (kpiLeads) kpiLeads.textContent = formatarNumero(dados.leadsTotal);
    if (kpiConv) kpiConv.textContent = formatarPct(dados.conversaoPct);
    if (kpiCliques) kpiCliques.textContent = formatarNumero(dados.cliques);
    if (demoCounter) {
      demoCounter.textContent =
        formatarNumero(dados.demoLeadsCount) +
        " lead(s) e " +
        formatarNumero(dados.demoCount - dados.demoLeadsCount) +
        " evento(s) demo";
    }

    const chartCanais = document.getElementById("chart-canais");
    if (chartCanais) {
      limparElemento(chartCanais);
      const maxLeads = Math.max(
        1,
        dados.canais.reduce(function (m, c) {
          return Math.max(m, c.leads);
        }, 0)
      );
      dados.canais.forEach(function (c) {
        const detalhe =
          formatarNumero(c.leads) +
          " leads · " +
          formatarNumero(c.visitas) +
          " visitas · " +
          formatarPct(c.taxa_conversao_pct);
        chartCanais.appendChild(criarBarra(c.utm_source, detalhe, c.leads, maxLeads));
      });
    }

    const chartEsp = document.getElementById("chart-especialidades");
    if (chartEsp) {
      limparElemento(chartEsp);
      const maxEsp = Math.max(
        1,
        ESPECIALIDADES.reduce(function (m, esp) {
          return Math.max(m, Number(dados.porEspecialidade[esp]) || 0);
        }, 0)
      );
      ESPECIALIDADES.forEach(function (esp) {
        const qtd = Number(dados.porEspecialidade[esp]) || 0;
        chartEsp.appendChild(
          criarBarra(esp, formatarNumero(qtd) + " lead(s)", qtd, maxEsp)
        );
      });
    }

    const tbody = document.getElementById("leads-tbody");
    if (tbody) {
      limparElemento(tbody);
      const exibidos = dados.leadsTabela.slice(0, 30);
      if (tableCount) {
        tableCount.textContent = formatarNumero(exibidos.length) + " registro(s) exibido(s)";
      }

      if (exibidos.length === 0) {
        const trVazio = document.createElement("tr");
        const tdVazio = document.createElement("td");
        tdVazio.colSpan = 7;
        tdVazio.className = "table-empty";
        tdVazio.textContent = "Nenhum lead encontrado para este canal.";
        trVazio.appendChild(tdVazio);
        tbody.appendChild(trVazio);
        return;
      }

      exibidos.forEach(function (lead) {
        const tr = document.createElement("tr");
        const ehDemo = lead.modo_envio === "demo_local" || lead.modo_envio === "fallback_local";
        if (ehDemo) {
          tr.className = "row-demo";
        }

        const celulas = [
          lead.lead_id || "—",
          formatarData(lead.timestamp_iso),
          lead.nome || "—",
          lead.whatsapp_mascarado || "—",
          lead.especialidade || "—",
          lead.utm_source || "direto"
        ];

        celulas.forEach(function (texto) {
          const td = document.createElement("td");
          td.textContent = texto;
          tr.appendChild(td);
        });

        const tdModo = document.createElement("td");
        const badge = document.createElement("span");
        badge.className = ehDemo ? "badge-demo" : "badge-sintetico";
        badge.textContent = ehDemo ? "Demo ao vivo" : "Sintético";
        tdModo.appendChild(badge);
        tr.appendChild(tdModo);

        tbody.appendChild(tr);
      });
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    const select = document.getElementById("filter-canal");
    if (select) {
      select.addEventListener("change", renderizar);
    }

    const btnClear = document.getElementById("btn-clear-demo");
    if (btnClear) {
      btnClear.addEventListener("click", function () {
        try {
          window.localStorage.removeItem(LEADS_STORAGE_KEY);
          window.localStorage.removeItem(EVENTS_STORAGE_KEY);
        } catch (_err) {
          /* Ignora se storage estiver bloqueado */
        }
        renderizar();
      });
    }

    renderizar();
  });
})();
