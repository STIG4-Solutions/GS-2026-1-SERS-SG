# 🎬 Roteiro do Vídeo — HÉLIOS (≤ 3 min · SEM narração e SEM legendas)

**Conceito:** apenas **gravação de tela** do app rodando. Nada de voz, nada de legenda
sobreposta. O próprio aplicativo se explica: ele exibe um **letreiro de FASE** no topo do
painel e os blocos **Alertas** e **Decisões Automatizadas** mostram frases em português
descrevendo o que está acontecendo. Você só grava e sobe. Duração-alvo: **~2:40**.

> Para o vídeo ficar legível sem palavras, o app tem um **banner de fase** que só aparece
> no modo `scenario` (Eclipse → Energia baixa → Crise → Recuperação). É parte da interface
> do programa — não é legenda de vídeo.

---

## ⚙️ Preparação (antes de gravar)

1. **Windows Terminal maximizado**, tema **escuro**, fonte grande (`Ctrl` + `+` até o painel
   preencher a tela). Largura ≥ **95 colunas** para o painel não quebrar linha.
2. Pré-gere os gráficos **uma vez** (para a pasta `output/` já existir):
   `python main.py --mode report`
3. Deixe o **README.md aberto** numa aba do editor (ou a página do GitHub).
4. Gravador de tela grátis: **`Win` + `G`** (Xbox Game Bar) ou **OBS Studio**. 1080p.
5. **Sem edição obrigatória.** Se quiser, no fim só corte as pontas. (Opcional: uma trilha
   instrumental suave para não ficar 100% mudo — mas não é necessário.)

---

## 🎞️ Sequência de cenas (grave nesta ordem, em uma tomada só)

### CENA 1 — O que é o projeto · 0:00 – 0:18
Mostre na tela o **topo do README**: o título *"HÉLIOS — Monitoramento Energético de
Missão Espacial Sustentável"* e a seção **"🌱 Aderência ao tema"**. Role devagar até a
tabela **"Requisitos técnicos atendidos"**.
→ *Sem dizer nada, o leitor entende o tema (energia renovável) e o escopo.*

### CENA 2 — Código testado · 0:18 – 0:30
No terminal, rode: `python -m pytest -q`
Deixe **`26 passed`** visível por ~3 segundos.
→ *Mostra organização e qualidade técnica.*

### CENA 3 — A missão entra em crise (o coração do vídeo) · 0:30 – 2:05
Rode: `python main.py --mode scenario --delay 3`

O painel se atualiza sozinho. **Não toque em nada** — apenas deixe rodar até o fim (~24
ciclos × 3s ≈ 70s). O letreiro de FASE no topo guia o espectador. O que vai aparecer:

| O letreiro mostra… | O que se vê no painel (sem precisar explicar) |
|---|---|
| **FASE 1 · ECLIPSE** *(azul)* | Geração solar **0 W**, **Balanço negativo**, a barra da **Bateria encolhe** ciclo a ciclo. A **Previsão (IA)** estima os minutos até o nível crítico. |
| **FASE 2 · ENERGIA BAIXA** *(amarelo)* | Alerta **ATENÇÃO**, o **Modo** vira **"Economia de Energia"** e o **Laboratório Científico** fica **DESLIGADO** — os vitais seguem **ONLINE**. |
| **FASE 3 · CRISE** *(vermelho)* | Alertas **CRÍTICO** de Comunicação (sinal perdido) e Temperatura (superaquecimento); o bloco **Decisões Automatizadas** lista as respostas (antena reserva, priorizar Controle Térmico). |
| **FASE 4 · RECUPERAÇÃO** *(verde)* | A **Geração solar volta**, a **Bateria sobe**, o **Modo volta a "Normal"** e o **Laboratório Científico religa sozinho**. |

→ *Os quatro requisitos do desafio aparecem ao vivo: monitoramento, alertas, decisão
automatizada e visualização — tudo amarrado à gestão de energia renovável.*

### CENA 4 — Análise dos dados · 2:05 – 2:35
Abra as imagens da pasta **`output/`**:
- **`bateria.png`** — a crise em formato de **"V"** com as linhas de Atenção (30%) e
  Crítico (15%): o sistema detectou, agiu e **recuperou**.
- **`energia.png`** — **geração solar (renovável) × consumo** ao longo da missão.

Deixe ~12s em cada imagem.

### CENA 5 — Fecho · 2:35 – 2:50
Volte ao README na tabela **"📊 Mapa dos critérios de avaliação"** (Técnica / Inovação /
Usabilidade) e segure a imagem por alguns segundos. Fim.

---

## ✅ Tudo que precisa aparecer na tela (exigências do desafio)
- [ ] **Monitoramento** (temperatura, comunicação, energia, status dos módulos) → painel
- [ ] **Alertas** automáticos coloridos (ATENÇÃO/CRÍTICO) → Fases 2–3
- [ ] **Decisão automatizada** (modo economia, módulo desligado e religado) → Fases 2–4
- [ ] **Visualização** clara (painel ao vivo + gráficos) → Cenas 3–4
- [ ] **Aderência ao tema** (energia renovável / sustentabilidade) → Cenas 1, 4

## 🔁 Reprodutível
O cenário usa `--seed 7` e é **determinístico**: roda igual toda vez. Pode regravar quantas
vezes quiser que os eventos caem sempre nos mesmos ciclos.

## 🧾 Comandos do vídeo (cola rápida)
```bash
python main.py --mode report                 # rodar ANTES (gera output/*.png)
python -m pytest -q                          # Cena 2  → 26 passed
python main.py --mode scenario --delay 3     # Cena 3  → crise + recuperação
```

## 📌 Depois de gravar
- [ ] Confirmar duração **≤ 3:00**.
- [ ] Subir no **YouTube como "Não listado"**.
- [ ] Colar o link no arquivo **`.txt`** de entrega (com nomes/RMs + link do GitHub).
