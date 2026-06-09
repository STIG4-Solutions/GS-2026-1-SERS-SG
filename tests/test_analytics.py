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
    good = sustainability_index(_snap(0, battery=90, solar=300, cons_mod=[ModuleState("A", 50, True, True, 20)]))
    bad = sustainability_index(_snap(0, battery=10, solar=0, cons_mod=[ModuleState("A", 200, True, True, 20)]))
    assert 0.0 <= bad < good <= 100.0
