from helios.engine import MissionEngine


def test_engine_step_returns_full_state():
    eng = MissionEngine(seed=7)
    snap, alerts, decision = eng.step()
    assert snap.tick == 0
    assert isinstance(alerts, list)
    assert decision is not None
    assert len(eng.history) == 1


def test_engine_history_grows_and_is_bounded():
    eng = MissionEngine(seed=7, max_history=10)
    for _ in range(25):
        eng.step()
    assert len(eng.history) == 10
