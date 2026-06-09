# HÉLIOS — Monitoramento Energético de Missão Espacial Sustentável

**Disciplina:** Soluções em Energias Renováveis e Sustentáveis (SERS) — Global Solution 2026.1
**Curso/Turma:** Ciência da Computação / 1CC
**Data:** 2026-06-09

## 1. Visão geral

HÉLIOS é um sistema inteligente de monitoramento para o controle básico de uma
missão espacial experimental **alimentada por energia renovável** (painéis solares +
bancos de bateria). O sistema recebe, interpreta e exibe dados simulados das condições
operacionais da missão — temperatura, comunicação, energia e status dos módulos —
gerando alertas automáticos, tomando decisões automatizadas diante de situações
críticas e apresentando tudo em um painel claro.

A aderência ao tema da disciplina é central: o foco do monitoramento é a **gestão
sustentável da energia** — quanta energia renovável é gerada, quanto cada módulo
consome, o estado das baterias e um **índice de sustentabilidade** que orienta as
decisões automáticas de preservação de energia.

## 2. Objetivo

Analisar dados simulados de sistemas energéticos de uma missão espacial experimental,
aplicando conceitos de energia, potência, energias renováveis e sustentabilidade na
interpretação e monitoramento dos módulos da operação.

## 3. Requisitos atendidos (do enunciado)

| Requisito mínimo | Como é atendido |
|---|---|
| Monitoramento de dados simulados | `simulator.py` gera temperatura, comunicação, energia (geração solar e consumo), bateria e status por módulo a cada ciclo |
| Geração de alertas | `alerts.py` avalia limites e emite alertas com severidade (INFO / ATENÇÃO / CRÍTICO) |
| Tomada de decisão básica | `decision.py` aplica respostas automatizadas a condições críticas |
| Visualização dos dados | `dashboard.py` (painel ao vivo no terminal) + `charts.py` (gráficos PNG) |

## 4. Critérios de avaliação → decisões de design

- **Técnica (60):** arquitetura modular com responsabilidade única por arquivo, código
  limpo e comentado, alertas claros e bem categorizados, testes automatizados do núcleo.
- **Inovação (30):** módulo `analytics.py` com IA introdutória — detecção estatística de
  anomalias (z-score sobre janela móvel), **previsão de esgotamento da bateria** por
  regressão linear ("tempo estimado até nível crítico") e índice de sustentabilidade;
  motor de decisão que reage automaticamente.
- **Usabilidade (10):** painel legível com cores por severidade, medidores, feed de
  alertas e README com instruções de execução e prints.

## 5. Arquitetura

Pacote Python `helios/`, sem estado global, cada módulo com uma responsabilidade:

| Arquivo | Responsabilidade | Depende de |
|---|---|---|
| `main.py` | Ponto de entrada: menu (live / cenário de crise / gerar gráficos) e loop principal | todos os módulos `helios` |
| `helios/config.py` | Constantes: limites de alerta, definição dos módulos da missão, parâmetros da simulação | — |
| `helios/models.py` | Estruturas de dados (`dataclass`): `Snapshot`, `ModuleState`, `Alert` | — |
| `helios/simulator.py` | Gera um `Snapshot` por ciclo com variação realista (ciclo dia/eclipse na geração solar, ruído, injeção de anomalias) | `config`, `models` |
| `helios/analytics.py` | Detecção de anomalias (z-score), previsão de bateria (regressão linear), índice de sustentabilidade | `models` |
| `helios/alerts.py` | Avalia o snapshot e o histórico → lista de `Alert` | `config`, `models` |
| `helios/decision.py` | Mapeia condições críticas → ações automatizadas e modo operacional | `config`, `models` |
| `helios/dashboard.py` | Renderiza o painel ao vivo (biblioteca `rich`) | `models` |
| `helios/charts.py` | Gera gráficos matplotlib (geração×consumo, bateria, temperatura) em PNG | `models` |

### Fluxo de dados (um ciclo)

```
simulator.next() ─► Snapshot
        │
        ▼
analytics.analyze(snapshot, history) ─► enriquece (anomalias, previsão, sustentabilidade)
        │
        ▼
alerts.evaluate(snapshot, history) ─► [Alert...]
        │
        ▼
decision.decide(snapshot, alerts) ─► ações automáticas + modo operacional (aplicadas ao próximo ciclo)
        │
        ▼
dashboard.render(snapshot, alerts, decisions)   (history: deque com N ciclos para gráficos/analytics)
```

## 6. Modelo do domínio energético

- **Geração solar (W):** segue um ciclo orbital — fase de luz (painéis gerando, com
  ruído) e fase de **eclipse** (geração ≈ 0). Energia 100% renovável.
- **Módulos da missão** (cada um com consumo em W e criticidade):
  Suporte de Vida (crítico), Comunicações (crítico), Navegação (crítico),
  Controle Térmico (alto), Laboratório Científico (não-crítico),
  Sistema de Painéis Solares (infraestrutura).
- **Bateria:** carga em %; varia conforme `geração − consumo` por ciclo.
- **Comunicação:** qualidade do sinal (%), sujeita a quedas simuladas.
- **Temperatura:** °C por módulo/nave, com risco de superaquecimento.
- **Índice de sustentabilidade:** combina balanço energético (geração ≥ consumo),
  autonomia da bateria e fração de carga atendida por energia renovável.

## 7. Regras de alerta (exemplos, parametrizadas em `config.py`)

- Bateria < 30% → ATENÇÃO; < 15% → CRÍTICO.
- Temperatura > limite alto → ATENÇÃO; > limite crítico → CRÍTICO.
- Sinal de comunicação < 40% → ATENÇÃO; perda total → CRÍTICO.
- Consumo > geração + reserva por vários ciclos → ATENÇÃO (déficit energético).
- Anomalia estatística detectada (z-score além do limiar) → ATENÇÃO.

## 8. Motor de decisão (respostas automatizadas)

- **Bateria crítica / déficit energético:** ativar **Modo Economia** → desligar módulos
  não-críticos (ex.: Laboratório Científico) para preservar energia renovável armazenada.
- **Superaquecimento:** reduzir carga / priorizar Controle Térmico.
- **Perda de comunicação:** acionar antena reserva (recuperação simulada).
- **Previsão de esgotamento da bateria abaixo de X minutos:** alerta preventivo + economia.
- Quando as condições normalizam, retornar ao **Modo Normal** e religar módulos.

## 9. Modos de execução (`main.py`)

1. **Simulação ao vivo:** loop contínuo atualizando o painel (intervalo configurável).
2. **Cenário de crise (demo):** sequência roteirada (eclipse + falha de comunicação +
   superaquecimento) que dispara alertas e decisões — ideal para o vídeo de até 3 min.
3. **Gerar relatório:** roda N ciclos e salva os gráficos PNG em `output/`.

## 10. Estratégia de testes

`pytest` cobrindo o núcleo determinístico (sem aleatoriedade na UI):
- `analytics`: z-score detecta anomalia injetada; regressão prevê esgotamento corretamente
  em série decrescente conhecida; índice de sustentabilidade nos casos limite.
- `alerts`: cada regra dispara na severidade correta para snapshots construídos à mão.
- `decision`: bateria crítica desliga módulos não-críticos; normalização religa.
- `simulator`: snapshots respeitam invariantes (bateria 0–100%, geração ≥ 0, etc.) usando
  semente fixa.

## 11. Stack e dependências

- Python 3.12
- `rich` (painel de terminal), `matplotlib` (gráficos), `pytest` (testes).
- `requirements.txt` para instalação reprodutível.

## 12. Entregáveis

- Repositório GitHub com o código e **README** completo (descrição, aderência ao tema,
  como executar, prints, mapa dos critérios atendidos, integrantes).
- (Apoio, fora desta spec de código) roteiro de vídeo e modelo do `.txt` de entrega —
  produzidos sob demanda.

## 13. Fora de escopo (YAGNI)

- Persistência em banco de dados, autenticação, telemetria de hardware real,
  dashboard web, internacionalização. O histórico vive em memória durante a execução.
