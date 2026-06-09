from helios.dashboard import build_panel
from helios.decision import decide
from helios.alerts import evaluate
from helios.models import Snapshot, ModuleState


def test_build_panel_runs():
    s = Snapshot(tick=3, solar_w=120, battery_pct=64, signal_pct=88, hull_temp_c=30,
                 modules=[ModuleState("Suporte de Vida", 60, True, True, 21)])
    s.sustainability_index = 72.0
    panel = build_panel(s, evaluate(s), decide(s))
    assert panel is not None


def test_build_panel_with_headline():
    s = Snapshot(tick=3, solar_w=0, battery_pct=14, signal_pct=88, hull_temp_c=30,
                 modules=[ModuleState("Suporte de Vida", 60, True, True, 21)])
    panel = build_panel(s, evaluate(s), decide(s), headline="FASE 3 · CRISE",
                        headline_style="bold white on red")
    assert panel is not None
