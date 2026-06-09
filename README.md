# 🛰️ HÉLIOS — Monitoramento Energético de Missão Espacial Sustentável

> **Global Solution 2026.1 — Soluções em Energias Renováveis e Sustentáveis (SERS)**
> Ciência da Computação · Turma 1CC

HÉLIOS é um **sistema inteligente de monitoramento** para o controle básico de uma
missão espacial experimental **alimentada exclusivamente por energia renovável**
(painéis solares + bancos de bateria). O sistema recebe, interpreta e exibe dados
simulados das condições operacionais — **temperatura, comunicação, energia e status
dos módulos** — gera **alertas automáticos**, toma **decisões automatizadas** diante de
situações críticas e apresenta tudo em um **painel de controle ao vivo**.

## 🌱 Aderência ao tema (Energias Renováveis e Sustentáveis)

A energia é o **centro** da solução, não um detalhe. A nave depende da geração solar
captada ao longo da órbita; durante o **eclipse** (sem sol) ela vive das baterias. O
HÉLIOS monitora e otimiza esse balanço com foco em sustentabilidade:

- **Geração 100% renovável** (solar) modelada por um ciclo orbital realista (fase
  iluminada × eclipse).
- **Balanço energético** geração − consumo a cada ciclo, alimentando a carga das baterias.
- **Índice de Sustentabilidade (0–100)** que combina cobertura renovável do consumo,
  balanço energético e autonomia da bateria.
- **Decisões de preservação de energia**: em déficit, o sistema **corta cargas
  não-essenciais** (ex.: Laboratório Científico) para manter os módulos vitais com a
  energia renovável armazenada — e **religa** tudo quando o sol retorna.

## 🚀 Demonstração

### Momento de crise (eclipse + superaquecimento + déficit) — modo `scenario`

```
┌──────────────── HÉLIOS · Controle de Missão Espacial Sustentável ────────────────┐
│ ┌───────────────────────────────── Telemetria ─────────────────────────────────┐ │
│ │            Ciclo  12                                                          │ │
│ │    Geração solar     0.0 W  (renovável)                                       │ │
│ │          Consumo   170.0 W                                                    │ │
│ │          Balanço  -170.0 W                                                    │ │
│ │          Bateria  ███░░░░░░░░░░░░░░░░░  15.8%                                  │ │
│ │            Sinal  ██████████████████░░  88.1%                                 │ │
│ │      Temp. casco   63.0 °C                                                    │ │
│ │ Sustentabilidade    4.8/100                                                   │ │
│ │ Previsão bateria  ~23 min até crítico                                         │ │
│ │             Modo  Economia de Energia                                         │ │
│ └───────────────────────────────────────────────────────────────────────────────┘ │
│   Módulos: Laboratório Científico DESLIGADO (preservação) · vitais ONLINE          │
│   Alertas: ATENÇÃO Bateria · CRÍTICO Temperatura · ATENÇÃO Energia                 │
│   Decisões: Modo economia ativado · Priorizando Controle Térmico                   │
└────────────────────────────────────────────────────────────────────────────────────┘
```

### Gráficos de análise (gerados em `output/`)

| Bateria (a crise em "V") | Energia: geração × consumo |
|---|---|
| ![Bateria](output/bateria.png) | ![Energia](output/energia.png) |

A curva da bateria mostra o sistema **detectando a queda**, **agindo** (corte de carga) e
**recuperando** quando a geração solar retorna.

## ✅ Requisitos técnicos atendidos

| Requisito do desafio | Onde está | Como funciona |
|---|---|---|
| **Monitoramento de dados simulados** | [`helios/simulator.py`](helios/simulator.py) | Gera, a cada ciclo, temperatura, comunicação, energia (geração/consumo), bateria e status dos módulos |
| **Geração de alertas** | [`helios/alerts.py`](helios/alerts.py) | Avalia limites e emite alertas com severidade **INFO / ATENÇÃO / CRÍTICO** |
| **Tomada de decisão básica** | [`helios/decision.py`](helios/decision.py) | Respostas automatizadas: modo economia, corte/religamento de cargas, antena reserva |
| **Visualização dos dados** | [`helios/dashboard.py`](helios/dashboard.py) · [`helios/charts.py`](helios/charts.py) | Painel ao vivo (rich) + gráficos PNG (matplotlib) |

## 🤖 Inteligência Artificial introdutória (diferencial de inovação)

Em [`helios/analytics.py`](helios/analytics.py):

- **Detecção de anomalias** por *z-score* sobre janela móvel — sinaliza leituras fora do
  padrão estatístico recente (ex.: pico anômalo de temperatura).
- **Previsão de esgotamento da bateria** por **regressão linear** (mínimos quadrados)
  sobre a tendência recente → estima *"~N min até o nível crítico"*, permitindo ação
  **preventiva**.
- **Índice de sustentabilidade** que sintetiza a saúde energética da missão em um número.

## 🏗️ Arquitetura

Cada módulo tem **uma responsabilidade**, a lógica é separada da interface, e o núcleo é
coberto por testes automatizados.

```
main.py                 → ponto de entrada e modos de execução (CLI)
helios/
  ├─ config.py          → limites de alerta, módulos da missão, parâmetros físicos
  ├─ models.py          → estruturas de dados (Snapshot, ModuleState, Alert, Severity)
  ├─ simulator.py       → telemetria simulada com ciclo orbital (sol/eclipse)
  ├─ analytics.py       → IA: anomalias, previsão de bateria, sustentabilidade
  ├─ alerts.py          → motor de alertas automáticos
  ├─ decision.py        → motor de decisão (respostas automatizadas)
  ├─ engine.py          → orquestra um ciclo: simular → analisar → alertar → decidir
  ├─ dashboard.py       → painel de controle ao vivo (rich)
  └─ charts.py          → gráficos de análise (matplotlib)
tests/                  → 25 testes (pytest) cobrindo o núcleo determinístico
```

**Fluxo de um ciclo:** `simulator` produz um `Snapshot` → `analytics` o enriquece
(anomalia, previsão, sustentabilidade) → `alerts` avalia limites → `decision` aplica
respostas → `dashboard` exibe. O histórico é mantido em memória para gráficos e previsão.

## ▶️ Como executar

Requer **Python 3.12+**.

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2a. Simulação ao vivo (operação contínua)
python main.py --mode live

# 2b. Cenário de crise (eclipse + falha de comunicação + superaquecimento) — ideal p/ demo
python main.py --mode scenario

# 2c. Gerar gráficos de análise em output/
python main.py --mode report
```

Parâmetros opcionais: `--cycles N` (nº de ciclos), `--delay S` (segundos entre ciclos),
`--seed N` (semente para reprodutibilidade).

## 🧪 Testes

```bash
python -m pytest -q
```

> 25 testes cobrindo simulação, analytics (IA), alertas, decisão, painel e gráficos.

## 📊 Mapa dos critérios de avaliação

| Critério | Pontos | Como a solução atende |
|---|---|---|
| **Técnica** | 60 | Arquitetura modular, código limpo e comentado, alertas claros por severidade, **25 testes automatizados** |
| **Inovação** | 30 | IA introdutória (anomalias, **previsão** de bateria), motor de **decisão automatizada** bidirecional (economia ↔ normal) |
| **Usabilidade** | 10 | Painel legível com cores por severidade, medidores, feed de alertas, gráficos e este README |

## 👥 Integrantes

<!-- Preencha com os nomes completos do grupo -->
- Nome Completo 1 — RM00000
- Nome Completo 2 — RM00000
- Nome Completo 3 — RM00000

---

🤖 Desenvolvido com apoio do [Claude Code](https://claude.com/claude-code).
