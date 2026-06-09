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
