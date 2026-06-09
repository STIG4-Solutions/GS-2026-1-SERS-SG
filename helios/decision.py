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
