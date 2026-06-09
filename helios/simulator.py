"""Gera telemetria simulada da missão, ciclo a ciclo."""
import math
import random
from copy import deepcopy

from helios import config
from helios.models import Snapshot


class Simulator:
    def __init__(self, seed: int | None = None, start_battery: float | None = None):
        self._rng = random.Random(seed)
        self._tick = 0
        self._battery = config.START_BATTERY_PCT if start_battery is None else start_battery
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
