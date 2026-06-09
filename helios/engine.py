"""Orquestra um ciclo da missão: simulação -> analytics -> alertas -> decisão."""
from collections import deque

from helios import config, analytics
from helios.alerts import evaluate
from helios.decision import decide, Decision
from helios.models import Snapshot
from helios.simulator import Simulator


class MissionEngine:
    def __init__(self, seed=None, max_history=120, start_battery=None):
        self.sim = Simulator(seed=seed, start_battery=start_battery)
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
