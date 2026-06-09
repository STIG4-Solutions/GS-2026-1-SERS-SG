from helios.decision import decide, OperatingMode
from helios.models import Snapshot, ModuleState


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
