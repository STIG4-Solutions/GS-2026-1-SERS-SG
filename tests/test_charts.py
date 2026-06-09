import os
from helios.charts import save_report_charts
from helios.models import Snapshot, ModuleState


def _hist(n=30):
    out = []
    for i in range(n):
        out.append(Snapshot(tick=i, solar_w=100 + i, battery_pct=80 - i,
                            signal_pct=90, hull_temp_c=25 + (i % 5),
                            modules=[ModuleState("A", 50, True, True, 20)]))
    return out


def test_charts_written(tmp_path):
    paths = save_report_charts(_hist(), out_dir=str(tmp_path))
    assert len(paths) >= 2
    for p in paths:
        assert os.path.exists(p) and os.path.getsize(p) > 0
