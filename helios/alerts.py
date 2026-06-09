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
