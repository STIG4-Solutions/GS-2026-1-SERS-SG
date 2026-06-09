"""HÉLIOS — ponto de entrada da aplicação."""
import argparse
import sys
import time

# Garante saída UTF-8 (terminais Windows legados usam cp1252 e quebrariam os
# caracteres de barra/acentos do painel).
try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

from rich.console import Console
from rich.live import Live

from helios.engine import MissionEngine
from helios.dashboard import build_panel
from helios.charts import save_report_charts

console = Console()


def run_live(cycles: int, delay: float, seed=None, scenario=False):
    start_battery = 60.0 if scenario else None
    eng = MissionEngine(seed=seed, start_battery=start_battery)
    with Live(console=console, refresh_per_second=8, screen=False) as live:
        for i in range(cycles):
            headline = headline_style = None
            if scenario:
                _inject_scenario(eng, i)
                headline, headline_style = _scenario_headline(i)
            snap, alerts, decision = eng.step()
            if headline:
                live.update(build_panel(snap, alerts, decision, headline, headline_style))
            else:
                live.update(build_panel(snap, alerts, decision))
            time.sleep(delay)
    return eng


def _inject_scenario(eng: MissionEngine, i: int):
    """Cenário roteirado para o vídeo: eclipse prolongado leva a bateria ao nível
    crítico (dispara modo economia), com falha de comunicação e superaquecimento."""
    if 1 <= i <= 14:
        eng.sim.force(solar_w=0.0)              # eclipse prolongado -> bateria cai
    if 8 <= i <= 10:
        eng.sim.force(signal_pct=5.0)           # perda de comunicação
    if 11 <= i <= 13:
        eng.sim.force(hull_temp_c=63.0)         # superaquecimento


def _scenario_headline(i: int):
    """Letreiro de fase exibido no painel durante o cenário — torna o vídeo
    autoexplicativo sem narração nem legendas."""
    if i <= 6:
        return ("FASE 1 · ECLIPSE — sem geração solar, a missão vive das baterias",
                "bold black on cyan")
    if i <= 10:
        return ("FASE 2 · ENERGIA BAIXA — modo economia preserva os módulos vitais",
                "bold black on yellow")
    if i <= 14:
        return ("FASE 3 · CRISE — bateria crítica + perda de sinal + superaquecimento",
                "bold white on red")
    return ("FASE 4 · RECUPERAÇÃO — o sol retorna, recarrega e religa os módulos",
            "bold black on green")


def run_report(cycles: int, seed=7):
    """Roda o cenário de crise (eclipse + falhas) e salva os gráficos de análise."""
    eng = MissionEngine(seed=seed, start_battery=60.0)
    for i in range(cycles):
        _inject_scenario(eng, i)
        eng.step()
    paths = save_report_charts(list(eng.history))
    console.print(f"[green]Gráficos salvos:[/green] {', '.join(paths)}")


def main():
    p = argparse.ArgumentParser(description="HÉLIOS — Monitoramento de Missão Espacial Sustentável")
    p.add_argument("--mode", choices=["live", "scenario", "report"], default="live")
    p.add_argument("--cycles", type=int, default=60)
    p.add_argument("--delay", type=float, default=0.4)
    p.add_argument("--seed", type=int, default=None)
    args = p.parse_args()

    if args.mode == "report":
        run_report(max(args.cycles, 24), seed=args.seed or 7)
    elif args.mode == "scenario":
        run_live(max(args.cycles, 25), args.delay, seed=args.seed or 7, scenario=True)
    else:
        run_live(args.cycles, args.delay, seed=args.seed)


if __name__ == "__main__":
    main()
