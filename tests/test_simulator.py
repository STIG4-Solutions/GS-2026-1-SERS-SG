from helios.simulator import Simulator


def test_invariants_with_seed():
    sim = Simulator(seed=42)
    for _ in range(100):
        s = sim.next()
        assert 0.0 <= s.battery_pct <= 100.0
        assert s.solar_w >= 0.0
        assert 0.0 <= s.signal_pct <= 100.0
        assert len(s.modules) >= 1


def test_eclipse_produces_zero_solar():
    sim = Simulator(seed=1)
    seen_zero = any(sim.next().solar_w == 0.0 for _ in range(48))
    assert seen_zero  # em algum momento da órbita há eclipse


def test_ticks_increment():
    sim = Simulator(seed=0)
    assert sim.next().tick == 0
    assert sim.next().tick == 1
