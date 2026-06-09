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
