# HÉLIOS Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir o sistema HÉLIOS de monitoramento energético de uma missão espacial sustentável, em Python, com simulação de telemetria, IA introdutória, motor de alertas/decisão e painel ao vivo.

**Architecture:** Pacote `helios/` com módulos de responsabilidade única (config, models, simulator, analytics, alerts, decision, dashboard, charts) orquestrados por `main.py`. Núcleo determinístico testado com pytest; UI separada da lógica.

**Tech Stack:** Python 3.12, rich, matplotlib, pytest.

---

### Task 1: Scaffold do projeto e dependências

**Files:**
- Create: `requirements.txt`, `.gitignore`, `helios/__init__.py`, `tests/__init__.py`

- [ ] **Step 1: Criar `requirements.txt`**

```
rich>=13.0
matplotlib>=3.8
pytest>=8.0
```

- [ ] **Step 2: Criar `.gitignore`**

```
__pycache__/
*.pyc
.venv/
venv/
output/
.pytest_cache/
```

- [ ] **Step 3: Criar pacotes vazios** `helios/__init__.py` e `tests/__init__.py` (conteúdo vazio).

- [ ] **Step 4: Instalar deps** `pip install -r requirements.txt` — esperado: instala sem erro.

- [ ] **Step 5: Commit** `git add -A && git commit -m "chore: scaffold do projeto HÉLIOS"`

---

### Task 2: Modelos de dados (`helios/models.py`)

**Files:**
- Create: `helios/models.py`, `tests/test_models.py`

- [ ] **Step 1: Teste falhando** (`tests/test_models.py`): cria um `Snapshot` e verifica defaults/campos.

```python
from helios.models import Snapshot, ModuleState, Alert, Severity

def test_snapshot_holds_fields():
    m = ModuleState(name="Lab", power_w=50.0, critical=False, online=True, temperature_c=20.0)
    s = Snapshot(tick=1, solar_w=100.0, battery_pct=80.0, signal_pct=90.0,
                 hull_temp_c=22.0, modules=[m])
    assert s.tick == 1
    assert s.modules[0].name == "Lab"
    assert s.consumption_w == 50.0  # propriedade soma consumo dos módulos online

def test_offline_module_not_counted():
    on = ModuleState(name="A", power_w=30.0, critical=True, online=True, temperature_c=20.0)
    off = ModuleState(name="B", power_w=70.0, critical=False, online=False, temperature_c=20.0)
    s = Snapshot(tick=0, solar_w=0, battery_pct=50, signal_pct=50, hull_temp_c=20, modules=[on, off])
    assert s.consumption_w == 30.0

def test_alert_and_severity():
    a = Alert(severity=Severity.CRITICAL, source="Bateria", message="Carga crítica")
    assert a.severity is Severity.CRITICAL
    assert str(a.severity) == "CRÍTICO"
```

- [ ] **Step 2: Rodar e ver falhar** `pytest tests/test_models.py -q` → ImportError.

- [ ] **Step 3: Implementar `helios/models.py`**

```python
"""Estruturas de dados do domínio HÉLIOS."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum


class Severity(Enum):
    INFO = "INFO"
    WARNING = "ATENÇÃO"
    CRITICAL = "CRÍTICO"

    def __str__(self) -> str:
        return self.value


@dataclass
class ModuleState:
    name: str
    power_w: float          # consumo nominal em watts
    critical: bool          # módulo essencial à sobrevivência da missão
    online: bool
    temperature_c: float


@dataclass
class Alert:
    severity: Severity
    source: str
    message: str


@dataclass
class Snapshot:
    tick: int
    solar_w: float          # geração solar (renovável) no ciclo
    battery_pct: float      # carga da bateria (0-100)
    signal_pct: float       # qualidade do sinal de comunicação (0-100)
    hull_temp_c: float      # temperatura externa da nave
    modules: list[ModuleState] = field(default_factory=list)
    # campos enriquecidos por analytics (preenchidos depois):
    anomaly: bool = False
    battery_minutes_left: float | None = None
    sustainability_index: float = 0.0

    @property
    def consumption_w(self) -> float:
        return sum(m.power_w for m in self.modules if m.online)

    @property
    def net_w(self) -> float:
        return self.solar_w - self.consumption_w
```

- [ ] **Step 4: Rodar e ver passar** `pytest tests/test_models.py -q` → PASS.

- [ ] **Step 5: Commit** `git add -A && git commit -m "feat: modelos de dados do domínio"`

---

### Task 3: Configuração (`helios/config.py`)

**Files:**
- Create: `helios/config.py`, `tests/test_config.py`

- [ ] **Step 1: Teste falhando**

```python
from helios.config import THRESHOLDS, default_modules

def test_thresholds_present():
    for k in ("battery_warn", "battery_crit", "temp_warn", "temp_crit",
              "signal_warn", "signal_crit"):
        assert k in THRESHOLDS

def test_default_modules_have_critical_and_noncritical():
    mods = default_modules()
    assert any(m.critical for m in mods)
    assert any(not m.critical for m in mods)
    assert all(m.power_w >= 0 for m in mods)
```

- [ ] **Step 2: Rodar e ver falhar** `pytest tests/test_config.py -q`.

- [ ] **Step 3: Implementar `helios/config.py`**

```python
"""Parâmetros da simulação, limites de alerta e módulos da missão."""
from helios.models import ModuleState

# Limites de alerta (parametrizáveis)
THRESHOLDS = {
    "battery_warn": 30.0,
    "battery_crit": 15.0,
    "temp_warn": 45.0,
    "temp_crit": 60.0,
    "signal_warn": 40.0,
    "signal_crit": 10.0,
    "battery_minutes_crit": 20.0,   # previsão: minutos restantes para alerta preventivo
    "anomaly_z": 3.0,               # limiar de z-score para anomalia
}

# Parâmetros do modelo energético
SOLAR_PEAK_W = 240.0        # geração máxima dos painéis em plena luz
BATTERY_CAPACITY_WH = 500.0 # capacidade do banco de baterias
ORBIT_PERIOD = 24           # ciclos por órbita completa
ECLIPSE_FRACTION = 0.35     # fração da órbita em eclipse (sem sol)
TICK_SECONDS = 60           # cada ciclo representa 1 minuto de missão


def default_modules() -> list[ModuleState]:
    """Módulos da missão com consumo (W), criticidade e estado inicial."""
    return [
        ModuleState("Suporte de Vida", 60.0, critical=True, online=True, temperature_c=21.0),
        ModuleState("Comunicações", 35.0, critical=True, online=True, temperature_c=24.0),
        ModuleState("Navegação", 30.0, critical=True, online=True, temperature_c=22.0),
        ModuleState("Controle Térmico", 45.0, critical=False, online=True, temperature_c=26.0),
        ModuleState("Laboratório Científico", 55.0, critical=False, online=True, temperature_c=23.0),
    ]
```

- [ ] **Step 4: Rodar e ver passar** `pytest tests/test_config.py -q`.

- [ ] **Step 5: Commit** `git add -A && git commit -m "feat: configuração e definição dos módulos"`

---

### Task 4: Simulador de telemetria (`helios/simulator.py`)

**Files:**
- Create: `helios/simulator.py`, `tests/test_simulator.py`

- [ ] **Step 1: Teste falhando**

```python
from helios.simulator import Simulator

def test_invariants_with_seed():
    sim = Simulator(seed=42)
    for _ in range(100):
        s = sim.next()
        assert 0.0 <= s.battery_pct <= 100.0
        assert s.solar_w >= 0.0
        assert 0.0 <= s.signal_pct <= 100.0
        assert len(s.modules) >= 1

def test_eclipse_produces_zero_solar():
    sim = Simulator(seed=1)
    seen_zero = any(sim.next().solar_w == 0.0 for _ in range(48))
    assert seen_zero  # em algum momento da órbita há eclipse

def test_ticks_increment():
    sim = Simulator(seed=0)
    assert sim.next().tick == 0
    assert sim.next().tick == 1
```

- [ ] **Step 2: Rodar e ver falhar** `pytest tests/test_simulator.py -q`.

- [ ] **Step 3: Implementar `helios/simulator.py`**

```python
"""Gera telemetria simulada da missão, ciclo a ciclo."""
import math
import random
from copy import deepcopy

from helios import config
from helios.models import Snapshot


class Simulator:
    def __init__(self, seed: int | None = None):
        self._rng = random.Random(seed)
        self._tick = 0
        self._battery = 85.0
        self._modules = config.default_modules()
        self._forced = {}  # injeções de cenário: {campo: valor}

    def force(self, **kwargs) -> None:
        """Força condições para o próximo snapshot (usado nos cenários de demo)."""
        self._forced.update(kwargs)

    def set_modules(self, modules) -> None:
        self._modules = modules

    def _solar(self) -> float:
        """Geração solar segundo a posição na órbita (eclipse = 0)."""
        phase = (self._tick % config.ORBIT_PERIOD) / config.ORBIT_PERIOD
        if phase < config.ECLIPSE_FRACTION:
            return 0.0
        # curva senoidal na fase iluminada
        lit = (phase - config.ECLIPSE_FRACTION) / (1 - config.ECLIPSE_FRACTION)
        base = math.sin(lit * math.pi) * config.SOLAR_PEAK_W
        noise = self._rng.uniform(-8, 8)
        return max(0.0, base + noise)

    def next(self) -> Snapshot:
        solar = self._forced.pop("solar_w", None)
        if solar is None:
            solar = self._solar()

        modules = deepcopy(self._modules)
        for m in modules:
            m.temperature_c += self._rng.uniform(-1.5, 1.5)
        consumption = sum(m.power_w for m in modules if m.online)

        # atualiza bateria pelo balanço energético (W * h -> %)
        net_wh = (solar - consumption) * (config.TICK_SECONDS / 3600.0)
        self._battery += (net_wh / config.BATTERY_CAPACITY_WH) * 100.0
        self._battery = max(0.0, min(100.0, self._battery))
        battery = self._forced.pop("battery_pct", self._battery)

        signal = self._forced.pop("signal_pct", max(0.0, min(100.0,
                  90.0 + self._rng.uniform(-10, 8))))
        hull = self._forced.pop("hull_temp_c", 30.0 + self._rng.uniform(-5, 12))

        snap = Snapshot(tick=self._tick, solar_w=solar, battery_pct=battery,
                        signal_pct=signal, hull_temp_c=hull, modules=modules)
        self._tick += 1
        return snap
```

- [ ] **Step 4: Rodar e ver passar** `pytest tests/test_simulator.py -q`.

- [ ] **Step 5: Commit** `git add -A && git commit -m "feat: simulador de telemetria com ciclo orbital"`

---

### Task 5: Analytics / IA introdutória (`helios/analytics.py`)

**Files:**
- Create: `helios/analytics.py`, `tests/test_analytics.py`

- [ ] **Step 1: Teste falhando**

```python
from helios.analytics import detect_anomaly, forecast_battery_minutes, sustainability_index
from helios.models import Snapshot, ModuleState

def _snap(tick, battery, solar=100, cons_mod=None):
    mods = cons_mod or [ModuleState("A", 50.0, True, True, 20.0)]
    return Snapshot(tick=tick, solar_w=solar, battery_pct=battery,
                    signal_pct=90, hull_temp_c=25, modules=mods)

def test_anomaly_on_outlier():
    history = [25.0, 24.0, 26.0, 25.5, 24.5, 25.0]
    assert detect_anomaly(80.0, history, z=3.0) is True
    assert detect_anomaly(25.2, history, z=3.0) is False

def test_anomaly_needs_history():
    assert detect_anomaly(100.0, [25.0], z=3.0) is False  # amostra insuficiente

def test_forecast_decreasing_battery():
    # bateria caindo 2%/ciclo, ciclo = 60s -> de 50% restam 25 ciclos = 25 min
    series = [60, 58, 56, 54, 52, 50]
    minutes = forecast_battery_minutes(series, tick_seconds=60)
    assert 20 <= minutes <= 30

def test_forecast_stable_battery_is_none():
    assert forecast_battery_minutes([50, 50, 50, 50], tick_seconds=60) is None

def test_sustainability_index_bounds():
    good = sustainability_index(_snap(0, battery=90, solar=300, cons_mod=[ModuleState("A",50,True,True,20)]))
    bad = sustainability_index(_snap(0, battery=10, solar=0, cons_mod=[ModuleState("A",200,True,True,20)]))
    assert 0.0 <= bad < good <= 100.0
```

- [ ] **Step 2: Rodar e ver falhar** `pytest tests/test_analytics.py -q`.

- [ ] **Step 3: Implementar `helios/analytics.py`**

```python
"""IA introdutória: anomalias (z-score), previsão (regressão linear) e sustentabilidade."""
from __future__ import annotations
import statistics

from helios.models import Snapshot


def detect_anomaly(value: float, history: list[float], z: float = 3.0) -> bool:
    """Anomalia se o valor está a mais de `z` desvios-padrão da média recente."""
    if len(history) < 5:
        return False
    mean = statistics.fmean(history)
    sd = statistics.pstdev(history)
    if sd == 0:
        return value != mean
    return abs(value - mean) / sd > z


def forecast_battery_minutes(series: list[float], tick_seconds: int) -> float | None:
    """Estima minutos até a bateria zerar via regressão linear (mínimos quadrados).

    Retorna None se a bateria está estável ou subindo.
    """
    n = len(series)
    if n < 3:
        return None
    xs = list(range(n))
    mean_x = statistics.fmean(xs)
    mean_y = statistics.fmean(series)
    denom = sum((x - mean_x) ** 2 for x in xs)
    if denom == 0:
        return None
    slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, series)) / denom
    if slope >= -1e-6:           # estável ou carregando
        return None
    current = series[-1]
    ticks_left = current / (-slope)
    return ticks_left * (tick_seconds / 60.0)


def sustainability_index(snapshot: Snapshot) -> float:
    """Índice 0-100: combina balanço energético, carga da bateria e cobertura renovável."""
    cons = snapshot.consumption_w
    # cobertura: fração do consumo atendida pela geração renovável (cap 1.0)
    coverage = 1.0 if cons == 0 else min(1.0, snapshot.solar_w / cons)
    balance = 1.0 if snapshot.net_w >= 0 else max(0.0, 1.0 + snapshot.net_w / max(cons, 1.0))
    battery = snapshot.battery_pct / 100.0
    score = (0.4 * coverage + 0.3 * balance + 0.3 * battery) * 100.0
    return round(max(0.0, min(100.0, score)), 1)


def analyze(snapshot: Snapshot, batt_history: list[float], temp_history: list[float],
            *, z: float, tick_seconds: int) -> None:
    """Enriquece o snapshot in-place com anomalia, previsão e sustentabilidade."""
    snapshot.anomaly = detect_anomaly(snapshot.hull_temp_c, temp_history, z=z)
    snapshot.battery_minutes_left = forecast_battery_minutes(
        batt_history + [snapshot.battery_pct], tick_seconds=tick_seconds)
    snapshot.sustainability_index = sustainability_index(snapshot)
```

- [ ] **Step 4: Rodar e ver passar** `pytest tests/test_analytics.py -q`.

- [ ] **Step 5: Commit** `git add -A && git commit -m "feat: analytics com anomalias, previsão e sustentabilidade"`

---

### Task 6: Motor de alertas (`helios/alerts.py`)

**Files:**
- Create: `helios/alerts.py`, `tests/test_alerts.py`

- [ ] **Step 1: Teste falhando**

```python
from helios.alerts import evaluate
from helios.models import Snapshot, ModuleState, Severity

def _snap(**kw):
    base = dict(tick=0, solar_w=100, battery_pct=80, signal_pct=90, hull_temp_c=25,
                modules=[ModuleState("A", 50, True, True, 20)])
    base.update(kw)
    return Snapshot(**base)

def test_battery_critical_alert():
    alerts = evaluate(_snap(battery_pct=10))
    assert any(a.severity is Severity.CRITICAL and "Bateria" in a.source for a in alerts)

def test_battery_warning_alert():
    alerts = evaluate(_snap(battery_pct=25))
    assert any(a.severity is Severity.WARNING and "Bateria" in a.source for a in alerts)

def test_temp_and_signal_alerts():
    alerts = evaluate(_snap(hull_temp_c=65, signal_pct=5))
    sev = {(a.source, a.severity) for a in alerts}
    assert ("Temperatura", Severity.CRITICAL) in sev
    assert ("Comunicação", Severity.CRITICAL) in sev

def test_no_alert_when_nominal():
    assert evaluate(_snap()) == []

def test_anomaly_generates_alert():
    s = _snap(); s.anomaly = True
    alerts = evaluate(s)
    assert any("Anomalia" in a.source for a in alerts)
```

- [ ] **Step 2: Rodar e ver falhar** `pytest tests/test_alerts.py -q`.

- [ ] **Step 3: Implementar `helios/alerts.py`**

```python
"""Motor de alertas: avalia um snapshot e devolve a lista de alertas."""
from helios.config import THRESHOLDS
from helios.models import Snapshot, Alert, Severity


def evaluate(snapshot: Snapshot) -> list[Alert]:
    alerts: list[Alert] = []
    t = THRESHOLDS

    if snapshot.battery_pct <= t["battery_crit"]:
        alerts.append(Alert(Severity.CRITICAL, "Bateria",
                            f"Carga crítica: {snapshot.battery_pct:.0f}%"))
    elif snapshot.battery_pct <= t["battery_warn"]:
        alerts.append(Alert(Severity.WARNING, "Bateria",
                            f"Carga baixa: {snapshot.battery_pct:.0f}%"))

    if snapshot.hull_temp_c >= t["temp_crit"]:
        alerts.append(Alert(Severity.CRITICAL, "Temperatura",
                            f"Superaquecimento: {snapshot.hull_temp_c:.0f}°C"))
    elif snapshot.hull_temp_c >= t["temp_warn"]:
        alerts.append(Alert(Severity.WARNING, "Temperatura",
                            f"Temperatura elevada: {snapshot.hull_temp_c:.0f}°C"))

    if snapshot.signal_pct <= t["signal_crit"]:
        alerts.append(Alert(Severity.CRITICAL, "Comunicação",
                            f"Sinal perdido: {snapshot.signal_pct:.0f}%"))
    elif snapshot.signal_pct <= t["signal_warn"]:
        alerts.append(Alert(Severity.WARNING, "Comunicação",
                            f"Sinal fraco: {snapshot.signal_pct:.0f}%"))

    if snapshot.net_w < 0 and snapshot.battery_pct <= t["battery_warn"]:
        alerts.append(Alert(Severity.WARNING, "Energia",
                            f"Déficit energético: {snapshot.net_w:.0f} W"))

    if (snapshot.battery_minutes_left is not None
            and snapshot.battery_minutes_left <= t["battery_minutes_crit"]):
        alerts.append(Alert(Severity.WARNING, "Previsão",
                            f"Bateria zera em ~{snapshot.battery_minutes_left:.0f} min"))

    if snapshot.anomaly:
        alerts.append(Alert(Severity.WARNING, "Anomalia",
                            "Leitura anômala detectada (IA)"))

    return alerts
```

- [ ] **Step 4: Rodar e ver passar** `pytest tests/test_alerts.py -q`.

- [ ] **Step 5: Commit** `git add -A && git commit -m "feat: motor de alertas automáticos"`

---

### Task 7: Motor de decisão (`helios/decision.py`)

**Files:**
- Create: `helios/decision.py`, `tests/test_decision.py`

- [ ] **Step 1: Teste falhando**

```python
from helios.decision import decide, OperatingMode
from helios.models import Snapshot, ModuleState, Alert, Severity

def _snap(battery=80, temp=25, signal=90):
    mods = [ModuleState("Suporte de Vida", 60, True, True, 20),
            ModuleState("Laboratório Científico", 55, False, True, 23)]
    return Snapshot(tick=0, solar_w=100, battery_pct=battery, signal_pct=signal,
                    hull_temp_c=temp, modules=mods)

def test_low_battery_enters_power_saving_and_shuts_noncritical():
    s = _snap(battery=12)
    result = decide(s)
    assert result.mode is OperatingMode.POWER_SAVING
    lab = next(m for m in s.modules if not m.critical)
    assert lab.online is False
    crit = next(m for m in s.modules if m.critical)
    assert crit.online is True  # críticos nunca desligam
    assert any("economia" in a.lower() for a in result.actions)

def test_nominal_keeps_normal_mode():
    s = _snap()
    result = decide(s)
    assert result.mode is OperatingMode.NORMAL
    assert all(m.online for m in s.modules)

def test_comms_loss_triggers_backup_action():
    s = _snap(signal=5)
    result = decide(s)
    assert any("antena" in a.lower() for a in result.actions)
```

- [ ] **Step 2: Rodar e ver falhar** `pytest tests/test_decision.py -q`.

- [ ] **Step 3: Implementar `helios/decision.py`**

```python
"""Motor de decisão: respostas automatizadas a condições críticas."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum

from helios.config import THRESHOLDS
from helios.models import Snapshot


class OperatingMode(Enum):
    NORMAL = "Normal"
    POWER_SAVING = "Economia de Energia"

    def __str__(self) -> str:
        return self.value


@dataclass
class Decision:
    mode: OperatingMode
    actions: list[str] = field(default_factory=list)


def decide(snapshot: Snapshot) -> Decision:
    """Aplica respostas in-place ao snapshot e retorna o modo + ações tomadas."""
    t = THRESHOLDS
    actions: list[str] = []
    mode = OperatingMode.NORMAL

    low_power = (snapshot.battery_pct <= t["battery_crit"]
                 or (snapshot.net_w < 0 and snapshot.battery_pct <= t["battery_warn"]))

    if low_power:
        mode = OperatingMode.POWER_SAVING
        for m in snapshot.modules:
            if not m.critical and m.online:
                m.online = False
                actions.append(f"Modo economia: desligado '{m.name}' para preservar energia renovável")
        if not actions:
            actions.append("Modo economia ativado")
    else:
        for m in snapshot.modules:
            if not m.critical and not m.online:
                m.online = True
                actions.append(f"Religado '{m.name}' (condições normalizadas)")

    if snapshot.hull_temp_c >= t["temp_crit"]:
        actions.append("Superaquecimento: priorizando Controle Térmico e reduzindo carga")

    if snapshot.signal_pct <= t["signal_crit"]:
        actions.append("Comunicação: acionando antena reserva para restabelecer sinal")

    return Decision(mode=mode, actions=actions)
```

- [ ] **Step 4: Rodar e ver passar** `pytest tests/test_decision.py -q`.

- [ ] **Step 5: Commit** `git add -A && git commit -m "feat: motor de decisão automatizada"`

---

### Task 8: Painel ao vivo (`helios/dashboard.py`)

**Files:**
- Create: `helios/dashboard.py`, `tests/test_dashboard.py`

- [ ] **Step 1: Teste falhando** (testa que renderiza um objeto rich sem lançar exceção, sem checar visual)

```python
from helios.dashboard import build_panel
from helios.decision import decide
from helios.alerts import evaluate
from helios.models import Snapshot, ModuleState

def test_build_panel_runs():
    s = Snapshot(tick=3, solar_w=120, battery_pct=64, signal_pct=88, hull_temp_c=30,
                 modules=[ModuleState("Suporte de Vida", 60, True, True, 21)])
    s.sustainability_index = 72.0
    panel = build_panel(s, evaluate(s), decide(s))
    # rich renderables têm __rich_console__ ou são agrupáveis; só garantimos que não é None
    assert panel is not None
```

- [ ] **Step 2: Rodar e ver falhar** `pytest tests/test_dashboard.py -q`.

- [ ] **Step 3: Implementar `helios/dashboard.py`**

```python
"""Renderização do painel de controle ao vivo com rich."""
from rich.table import Table
from rich.panel import Panel
from rich.console import Group
from rich.text import Text

from helios.models import Snapshot, Alert, Severity
from helios.decision import Decision

_SEV_STYLE = {Severity.INFO: "cyan", Severity.WARNING: "yellow", Severity.CRITICAL: "bold red"}


def _bar(pct: float, width: int = 20) -> str:
    filled = int(round(pct / 100 * width))
    return "█" * filled + "░" * (width - filled)


def build_panel(snapshot: Snapshot, alerts: list[Alert], decision: Decision):
    # Telemetria geral
    overview = Table.grid(padding=(0, 2))
    overview.add_column(justify="right", style="bold")
    overview.add_column()
    overview.add_row("Ciclo", str(snapshot.tick))
    overview.add_row("Geração solar", f"{snapshot.solar_w:6.1f} W  (renovável)")
    overview.add_row("Consumo", f"{snapshot.consumption_w:6.1f} W")
    overview.add_row("Balanço", f"{snapshot.net_w:+6.1f} W")
    overview.add_row("Bateria", f"{_bar(snapshot.battery_pct)} {snapshot.battery_pct:5.1f}%")
    overview.add_row("Sinal", f"{_bar(snapshot.signal_pct)} {snapshot.signal_pct:5.1f}%")
    overview.add_row("Temp. casco", f"{snapshot.hull_temp_c:5.1f} °C")
    overview.add_row("Sustentabilidade", f"{snapshot.sustainability_index:5.1f}/100")
    if snapshot.battery_minutes_left is not None:
        overview.add_row("Previsão bateria", f"~{snapshot.battery_minutes_left:.0f} min até crítico")
    overview.add_row("Modo", str(decision.mode))

    # Módulos
    mtable = Table(title="Módulos da Missão", expand=True)
    mtable.add_column("Módulo")
    mtable.add_column("Consumo", justify="right")
    mtable.add_column("Crítico", justify="center")
    mtable.add_column("Status", justify="center")
    for m in snapshot.modules:
        status = Text("ONLINE", style="green") if m.online else Text("DESLIGADO", style="red")
        mtable.add_row(m.name, f"{m.power_w:.0f} W", "sim" if m.critical else "não", status)

    # Alertas
    if alerts:
        atable = Table(title="Alertas", expand=True)
        atable.add_column("Sev.")
        atable.add_column("Fonte")
        atable.add_column("Mensagem")
        for a in alerts:
            atable.add_row(Text(str(a.severity), style=_SEV_STYLE[a.severity]), a.source, a.message)
        alerts_block = atable
    else:
        alerts_block = Text("Sem alertas — operação nominal", style="green")

    # Ações automatizadas
    if decision.actions:
        actions_block = Text("\n".join(f"• {a}" for a in decision.actions), style="magenta")
    else:
        actions_block = Text("Nenhuma ação automática necessária", style="dim")

    body = Group(
        Panel(overview, title="Telemetria"),
        mtable,
        Panel(alerts_block, title="Alertas"),
        Panel(actions_block, title="Decisões Automatizadas"),
    )
    return Panel(body, title="HÉLIOS · Controle de Missão Espacial Sustentável",
                 border_style="blue")
```

- [ ] **Step 4: Rodar e ver passar** `pytest tests/test_dashboard.py -q`.

- [ ] **Step 5: Commit** `git add -A && git commit -m "feat: painel de controle ao vivo (rich)"`

---

### Task 9: Gráficos (`helios/charts.py`)

**Files:**
- Create: `helios/charts.py`, `tests/test_charts.py`

- [ ] **Step 1: Teste falhando**

```python
import os
from helios.charts import save_report_charts
from helios.models import Snapshot, ModuleState

def _hist(n=30):
    out = []
    for i in range(n):
        out.append(Snapshot(tick=i, solar_w=100 + i, battery_pct=80 - i,
                            signal_pct=90, hull_temp_c=25 + (i % 5),
                            modules=[ModuleState("A", 50, True, True, 20)]))
    return out

def test_charts_written(tmp_path):
    paths = save_report_charts(_hist(), out_dir=str(tmp_path))
    assert len(paths) >= 2
    for p in paths:
        assert os.path.exists(p) and os.path.getsize(p) > 0
```

- [ ] **Step 2: Rodar e ver falhar** `pytest tests/test_charts.py -q`.

- [ ] **Step 3: Implementar `helios/charts.py`** (backend não-interativo `Agg`)

```python
"""Gera gráficos do relatório da missão a partir do histórico de snapshots."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from helios.models import Snapshot


def save_report_charts(history: list[Snapshot], out_dir: str = "output") -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    ticks = [s.tick for s in history]
    paths = []

    # 1) Energia: geração x consumo
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(ticks, [s.solar_w for s in history], label="Geração solar (renovável)", color="orange")
    ax.plot(ticks, [s.consumption_w for s in history], label="Consumo", color="steelblue")
    ax.fill_between(ticks, [s.solar_w for s in history], alpha=0.15, color="orange")
    ax.set_title("Energia: geração renovável x consumo")
    ax.set_xlabel("Ciclo"); ax.set_ylabel("Watts"); ax.legend(); ax.grid(alpha=0.3)
    p = os.path.join(out_dir, "energia.png"); fig.tight_layout(); fig.savefig(p); plt.close(fig)
    paths.append(p)

    # 2) Bateria
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(ticks, [s.battery_pct for s in history], color="green")
    ax.axhline(30, color="orange", ls="--", label="Atenção (30%)")
    ax.axhline(15, color="red", ls="--", label="Crítico (15%)")
    ax.set_title("Carga da bateria ao longo da missão")
    ax.set_xlabel("Ciclo"); ax.set_ylabel("%"); ax.set_ylim(0, 100); ax.legend(); ax.grid(alpha=0.3)
    p = os.path.join(out_dir, "bateria.png"); fig.tight_layout(); fig.savefig(p); plt.close(fig)
    paths.append(p)

    # 3) Temperatura
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(ticks, [s.hull_temp_c for s in history], color="firebrick")
    ax.axhline(60, color="red", ls="--", label="Crítico (60°C)")
    ax.set_title("Temperatura do casco")
    ax.set_xlabel("Ciclo"); ax.set_ylabel("°C"); ax.legend(); ax.grid(alpha=0.3)
    p = os.path.join(out_dir, "temperatura.png"); fig.tight_layout(); fig.savefig(p); plt.close(fig)
    paths.append(p)

    return paths
```

- [ ] **Step 4: Rodar e ver passar** `pytest tests/test_charts.py -q`.

- [ ] **Step 5: Commit** `git add -A && git commit -m "feat: geração de gráficos do relatório"`

---

### Task 10: Orquestração (`main.py`)

**Files:**
- Create: `main.py`, `helios/engine.py`, `tests/test_engine.py`

- [ ] **Step 1: Teste falhando** (`tests/test_engine.py`) — o motor processa um ciclo completo e mantém histórico.

```python
from helios.engine import MissionEngine

def test_engine_step_returns_full_state():
    eng = MissionEngine(seed=7)
    snap, alerts, decision = eng.step()
    assert snap.tick == 0
    assert isinstance(alerts, list)
    assert decision is not None
    assert len(eng.history) == 1

def test_engine_history_grows_and_is_bounded():
    eng = MissionEngine(seed=7, max_history=10)
    for _ in range(25):
        eng.step()
    assert len(eng.history) == 10
```

- [ ] **Step 2: Rodar e ver falhar** `pytest tests/test_engine.py -q`.

- [ ] **Step 3: Implementar `helios/engine.py`**

```python
"""Orquestra um ciclo da missão: simulação -> analytics -> alertas -> decisão."""
from collections import deque

from helios import config, analytics
from helios.alerts import evaluate
from helios.decision import decide, Decision
from helios.models import Snapshot
from helios.simulator import Simulator


class MissionEngine:
    def __init__(self, seed=None, max_history=120):
        self.sim = Simulator(seed=seed)
        self.history: deque[Snapshot] = deque(maxlen=max_history)

    def step(self) -> tuple[Snapshot, list, Decision]:
        snap = self.sim.next()
        batt_hist = [s.battery_pct for s in self.history]
        temp_hist = [s.hull_temp_c for s in self.history]
        analytics.analyze(snap, batt_hist, temp_hist,
                          z=config.THRESHOLDS["anomaly_z"], tick_seconds=config.TICK_SECONDS)
        alerts = evaluate(snap)
        decision = decide(snap)          # pode desligar módulos no snapshot
        # propaga estado dos módulos para os próximos ciclos da simulação
        self.sim.set_modules(snap.modules)
        self.history.append(snap)
        return snap, alerts, decision
```

- [ ] **Step 4: Rodar e ver passar** `pytest tests/test_engine.py -q`.

- [ ] **Step 5: Implementar `main.py`** (CLI com 3 modos; loop ao vivo usa `rich.live`)

```python
"""HÉLIOS — ponto de entrada da aplicação."""
import argparse
import time

from rich.console import Console
from rich.live import Live

from helios.engine import MissionEngine
from helios.dashboard import build_panel
from helios.charts import save_report_charts

console = Console()


def run_live(cycles: int, delay: float, seed=None, scenario=False):
    eng = MissionEngine(seed=seed)
    with Live(console=console, refresh_per_second=8, screen=False) as live:
        for i in range(cycles):
            if scenario:
                _inject_scenario(eng, i)
            snap, alerts, decision = eng.step()
            live.update(build_panel(snap, alerts, decision))
            time.sleep(delay)
    return eng


def _inject_scenario(eng: MissionEngine, i: int):
    """Cenário roteirado para o vídeo: eclipse + falha de comunicação + superaquecimento."""
    if 5 <= i < 18:
        eng.sim.force(solar_w=0.0)              # eclipse prolongado -> bateria cai
    if i == 10:
        eng.sim.force(signal_pct=5.0)           # perda de comunicação
    if i == 13:
        eng.sim.force(hull_temp_c=63.0)         # superaquecimento


def run_report(cycles: int, seed=None):
    eng = MissionEngine(seed=seed)
    for _ in range(cycles):
        eng.step()
    paths = save_report_charts(list(eng.history))
    console.print(f"[green]Gráficos salvos:[/green] {', '.join(paths)}")


def main():
    p = argparse.ArgumentParser(description="HÉLIOS — Monitoramento de Missão Espacial Sustentável")
    p.add_argument("--mode", choices=["live", "scenario", "report"], default="live")
    p.add_argument("--cycles", type=int, default=60)
    p.add_argument("--delay", type=float, default=0.4)
    p.add_argument("--seed", type=int, default=None)
    args = p.parse_args()

    if args.mode == "report":
        run_report(args.cycles, seed=args.seed)
    elif args.mode == "scenario":
        run_live(max(args.cycles, 25), args.delay, seed=args.seed or 7, scenario=True)
    else:
        run_live(args.cycles, args.delay, seed=args.seed)


if __name__ == "__main__":
    main()
```

- [ ] **Step 6: Rodar a aplicação** `python main.py --mode report --cycles 40 --seed 7` → esperado: imprime caminhos dos PNGs e cria `output/`.

- [ ] **Step 7: Rodar suíte completa** `pytest -q` → todos passam.

- [ ] **Step 8: Commit** `git add -A && git commit -m "feat: orquestração e CLI (live/scenario/report)"`

---

### Task 11: README e documentação final

**Files:**
- Create: `README.md`

- [ ] **Step 1: Escrever `README.md`** cobrindo: título e tema (aderência a Energias Renováveis e Sustentáveis), descrição da solução, requisitos atendidos, como instalar (`pip install -r requirements.txt`), como executar os 3 modos, prints/gráficos (`output/*.png`), arquitetura (tabela de módulos), mapa dos critérios de avaliação, como rodar os testes, e seção de integrantes (placeholder a preencher).

- [ ] **Step 2: Gerar gráficos para incluir no README** `python main.py --mode report --cycles 48 --seed 7`.

- [ ] **Step 3: Commit** `git add -A && git commit -m "docs: README completo da solução"`

---

## Self-Review

- **Cobertura da spec:** monitoramento (Task 4), alertas (Task 6), decisão (Task 7),
  visualização (Tasks 8–9), IA/inovação (Task 5), modos de execução (Task 10),
  testes (todas), README (Task 11), tema renovável (config/simulator/analytics/charts). ✓
- **Placeholders:** nenhum no código; único placeholder intencional = nomes dos
  integrantes no README (dado do usuário). ✓
- **Consistência de tipos:** `Snapshot`, `ModuleState`, `Alert`, `Severity`, `Decision`,
  `OperatingMode`, `MissionEngine.step()`, `analytics.analyze(...)`, `evaluate(...)`,
  `decide(...)`, `build_panel(...)`, `save_report_charts(...)` usados de forma idêntica
  em todas as tasks. ✓
