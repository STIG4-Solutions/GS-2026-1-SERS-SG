# 🎬 Roteiro do Vídeo — HÉLIOS (≤ 3 min, SEM narração)

Vídeo **silencioso**: apenas a tela do app rodando + **legendas/cartelas de texto**.
As legendas contam a história — você não precisa falar nada. Duração-alvo: **~2:40**
(margem segura sob 3:00).

---

## 0. Preparação (antes de gravar)

**Terminal:** abra o **Windows Terminal** maximizado. Aumente a fonte com `Ctrl` + `+`
até o painel preencher bem a tela (deixe a janela larga, ~100 colunas, para o painel não
quebrar). Use tema **escuro** — as cores dos alertas ficam ótimas.

**Gravar a tela (grátis):** `Win` + `G` (Xbox Game Bar) e botão gravar, **ou** **OBS Studio**.

**Legendas/cartelas (grátis, sem áudio):** **CapCut** ou **DaVinci Resolve**. Você só
adiciona **caixas de texto** sobre o vídeo nos momentos indicados. Opcional: uma **trilha
instrumental** suave para o vídeo não ficar mudo.

**Pacing:** grave o cenário com `--delay 3` para dar tempo de ler cada estado.

---

## 1. Storyboard (cena a cena)

| # | Tempo | Tela | Legenda / cartela (texto na tela) |
|---|-------|------|------------------------------------|
| 1 | 0:00–0:12 | **Cartela** (fundo escuro, só texto) | **HÉLIOS**<br>Monitoramento Energético de Missão Espacial Sustentável<br><sub>Global Solution 2026.1 · Energias Renováveis e Sustentáveis · Turma 1CC</sub> |
| 2 | 0:12–0:24 | **Cartela** (texto) | A nave vive de **energia solar** + baterias.<br>No **eclipse**, sem sol, depende da carga armazenada.<br>O HÉLIOS monitora e **decide sozinho** como preservar energia. |
| 3 | 0:24–0:42 | `python main.py --mode live` (deixe ~5 ciclos) | **Painel de Controle ao vivo** → Telemetria · Módulos · Alertas · Decisões<br>Repare no **Índice de Sustentabilidade** e na **previsão da bateria (IA)** |
| 4 | 0:42–0:50 | **Cartela** de transição | Agora um **cenário de crise**:<br>eclipse prolongado + falha de comunicação + superaquecimento |
| 5 | 0:50–2:05 | `python main.py --mode scenario --delay 3` (até o fim) | _legendas sincronizadas aos eventos — ver Seção 2_ |
| 6 | 2:05–2:25 | `python main.py --mode report` e abra `output/bateria.png` e `output/energia.png` | **Análise da missão** → A bateria em "V": o sistema **detectou, agiu e recuperou** |
| 7 | 2:25–2:40 | **Cartela de encerramento** (texto) | **Inovação:** IA de anomalias + previsão de bateria + decisão automatizada<br>**Técnica:** arquitetura modular + 25 testes automatizados<br>Integrantes: _(seus nomes / RMs)_ |

---

## 2. Legendas sincronizadas ao modo `scenario` (cena 5)

Com `--delay 3`, cada ciclo dura ~3s. Coloque a legenda **quando o evento aparecer no
painel** (o número do **Ciclo** fica no topo). Não precisa cravar o segundo — ancore pelo
que está visível na tela.

| Quando aparecer no painel… | Legenda |
|-----------------------------|---------|
| **Ciclo 0–6** — Geração solar `0 W`, bateria descendo, Modo **Normal** | 🌑 **Eclipse:** geração solar zerada — a missão consome a bateria |
| **Ciclo 7** — Bateria ~30%, alerta **ATENÇÃO** e "Laboratório Científico → DESLIGADO" | ⚠️ Carga baixa → **decisão automática**: corta a carga não-essencial (Laboratório) |
| **Ciclo 8–10** — alerta **CRÍTICO** de Comunicação (sinal 5%) | 📡 **Perda de comunicação** → aciona a antena reserva |
| **Ciclo 11–13** — **CRÍTICO** Temperatura 63°C + "Previsão bateria ~min" | 🔥 **Superaquecimento** + 🔋 a **IA prevê** o esgotamento da bateria |
| **Ciclo 12** (pico) — Sustentabilidade baixíssima, vários alertas | 🚨 Pico da crise: módulos **vitais ONLINE**, energia preservada para o essencial |
| **Ciclo 15** — Geração solar volta (~580 W), Modo volta a **Normal**, Laboratório **ONLINE** | ☀️ **Sol retorna** → recarrega e **religa o módulo sozinho** (volta ao Normal) |
| **Ciclos finais** — bateria subindo, sem alertas | ✅ Missão estabilizada com **energia 100% renovável** |

> O cenário é **determinístico** (`--seed 7`): roda igual toda vez, então você pode
> regravar quantas vezes quiser que os eventos caem sempre nos mesmos ciclos.

---

## 3. Checklist antes de publicar

- [ ] Duração **≤ 3:00**.
- [ ] Mostra: painel ao vivo, **alertas**, **decisão automática** e **recuperação**.
- [ ] Mostra os **gráficos** (`output/`).
- [ ] Cartela final com os **nomes dos integrantes**.
- [ ] Subir no YouTube como **"Não listado"**.
- [ ] Colar o link no arquivo `.txt` de entrega.

---

## 4. Comandos usados no vídeo (cola rápida)

```bash
pip install -r requirements.txt          # uma vez
python main.py --mode live               # cena 3 (painel ao vivo)
python main.py --mode scenario --delay 3 # cena 5 (crise, ritmo de leitura)
python main.py --mode report             # cena 6 (gera output/*.png)
```
