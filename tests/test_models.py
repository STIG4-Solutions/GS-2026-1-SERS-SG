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
