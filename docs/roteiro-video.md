# 🎬 Roteiro do Vídeo — HÉLIOS (máx. 3 min)

**Objetivo:** apresentar a solução com clareza e objetividade, destacando os resultados e
o impacto potencial. Vídeo **não listado** no YouTube, até **3 minutos**.

**Dica de gravação:** rode o cenário com ritmo controlado para a câmera acompanhar a crise:

```bash
python main.py --mode scenario --delay 2 --cycles 24
```

Grave a tela do terminal (OBS, Xbox Game Bar `Win+G`, ou similar). Tela cheia, fonte
grande. Se o tema do terminal não mostrar bem as cores, use um terminal com fundo escuro.

---

## ⏱️ Estrutura (tempo-alvo: ~2:50)

### 1. Abertura — 0:00 a 0:20  · *(tela: slide simples ou rosto)*
> "Olá! Somos o grupo **[nomes]**, da turma 1CC. Este é o **HÉLIOS**, nossa Global Solution
> para a disciplina de Soluções em Energias Renováveis e Sustentáveis. Em missões
> espaciais, a energia é questão de sobrevivência — e ela vem de fontes renováveis: os
> painéis solares. O HÉLIOS é um sistema inteligente que **monitora e protege** essa
> energia."

### 2. O que é + aderência ao tema — 0:20 a 0:45 · *(tela: README, seção 🌱)*
> "A nave é alimentada 100% por energia solar e baterias. O HÉLIOS recebe a telemetria da
> missão — temperatura, comunicação, energia e status dos módulos — gera alertas
> automáticos, **toma decisões para preservar a energia renovável** e mostra tudo num
> painel de controle ao vivo. Ele ainda calcula um **índice de sustentabilidade** da missão."

### 3. Arquitetura em 10 segundos — 0:45 a 1:00 · *(tela: estrutura de pastas `helios/`)*
> "O código é modular: cada arquivo tem uma responsabilidade — simulação, análise com IA,
> alertas, decisão e visualização — e tudo é coberto por **25 testes automatizados**."

*(opcional: rodar `python -m pytest -q` e mostrar "25 passed")*

### 4. ⭐ DEMONSTRAÇÃO — a crise — 1:00 a 2:15 · *(tela: `python main.py --mode scenario`)*

Inicie o comando e **narre conforme o painel evolui**:

- **(operação normal)**
  > "Aqui a missão opera normal: os painéis geram energia, os módulos estão online."
- **(entra o eclipse — geração solar cai a 0, bateria descendo)**
  > "Agora a nave entra em **eclipse**: sem sol, a geração zera e a missão passa a viver da
  > bateria. Veja a carga caindo."
- **(bateria < 30% → alerta ATENÇÃO + modo economia)**
  > "O HÉLIOS detecta a carga baixa, dispara o **alerta** e age **sozinho**: entra em **modo
  > economia** e desliga o Laboratório Científico, que não é essencial, para preservar
  > energia para os módulos vitais."
- **(superaquecimento 63°C + perda de comunicação)**
  > "No meio da crise, ainda detecta **superaquecimento** e **perda de comunicação** — e
  > reage: prioriza o controle térmico e aciona a antena reserva."
- **(bateria < 15% → CRÍTICO + previsão)**
  > "A bateria chega ao nível **crítico**. Repare na **previsão por IA**: o sistema estima
  > quantos minutos faltam até o esgotamento, permitindo ação preventiva."
- **(o sol retorna → recarrega → religa o módulo → volta a Normal)**
  > "Quando o sol volta, a energia renovável recarrega a bateria, o HÉLIOS sai do modo
  > economia e **religa o laboratório automaticamente**. Missão estabilizada."

### 5. Inteligência e resultados — 2:15 a 2:35 · *(tela: gráfico `output/bateria.png`)*
> "Este gráfico resume a missão: o sistema **detectou** a queda, **agiu** e a bateria
> **se recuperou**. Por trás disso há IA introdutória — detecção de anomalias por
> z-score e previsão de bateria por regressão linear."

### 6. Impacto e fechamento — 2:35 a 2:50 · *(tela: slide final)*
> "O HÉLIOS mostra como **monitoramento inteligente** torna missões espaciais mais
> **seguras e sustentáveis**, aproveitando ao máximo a energia renovável disponível. O
> código e a documentação completa estão no nosso GitHub. Obrigado!"

---

## ✅ Checklist antes de publicar
- [ ] Duração ≤ 3:00
- [ ] Vídeo definido como **Não listado** no YouTube
- [ ] Áudio claro e telas legíveis (fonte grande)
- [ ] Mostrou: monitoramento, alerta, decisão automática e recuperação
- [ ] Citou a aderência ao tema (energia renovável/sustentabilidade)
- [ ] Nomes do grupo na abertura
