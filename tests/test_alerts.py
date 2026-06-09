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
    s = _snap()
    s.anomaly = True
    alerts = evaluate(s)
    assert any("Anomalia" in a.source for a in alerts)
