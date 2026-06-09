from helios.config import THRESHOLDS, default_modules


def test_thresholds_present():
    for k in ("battery_warn", "battery_crit", "temp_warn", "temp_crit",
              "signal_warn", "signal_crit"):
        assert k in THRESHOLDS


def test_default_modules_have_critical_and_noncritical():
    mods = default_modules()
    assert any(m.critical for m in mods)
    assert any(not m.critical for m in mods)
    assert all(m.power_w >= 0 for m in mods)
