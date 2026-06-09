"""Renderização do painel de controle ao vivo com rich."""
from rich.table import Table
from rich.panel import Panel
from rich.console import Group
from rich.text import Text

from helios.models import Snapshot, Alert, Severity
from helios.decision import Decision

_SEV_STYLE = {Severity.INFO: "cyan", Severity.WARNING: "yellow", Severity.CRITICAL: "bold red"}


def _bar(pct: float, width: int = 20) -> str:
    filled = int(round(pct / 100 * width))
    return "█" * filled + "░" * (width - filled)


def build_panel(snapshot: Snapshot, alerts: list[Alert], decision: Decision,
                headline: str | None = None, headline_style: str = "bold cyan"):
    # Telemetria geral
    overview = Table.grid(padding=(0, 2))
    overview.add_column(justify="right", style="bold")
    overview.add_column()
    overview.add_row("Ciclo", str(snapshot.tick))
    overview.add_row("Geração solar", f"{snapshot.solar_w:6.1f} W  (renovável)")
    overview.add_row("Consumo", f"{snapshot.consumption_w:6.1f} W")
    overview.add_row("Balanço", f"{snapshot.net_w:+6.1f} W")
    overview.add_row("Bateria", f"{_bar(snapshot.battery_pct)} {snapshot.battery_pct:5.1f}%")
    overview.add_row("Sinal", f"{_bar(snapshot.signal_pct)} {snapshot.signal_pct:5.1f}%")
    overview.add_row("Temp. casco", f"{snapshot.hull_temp_c:5.1f} °C")
    overview.add_row("Sustentabilidade", f"{snapshot.sustainability_index:5.1f}/100")
    if snapshot.battery_minutes_left is not None:
        overview.add_row("Previsão bateria", f"~{snapshot.battery_minutes_left:.0f} min até crítico")
    overview.add_row("Modo", str(decision.mode))

    # Módulos
    mtable = Table(title="Módulos da Missão", expand=True)
    mtable.add_column("Módulo")
    mtable.add_column("Consumo", justify="right")
    mtable.add_column("Crítico", justify="center")
    mtable.add_column("Status", justify="center")
    for m in snapshot.modules:
        status = Text("ONLINE", style="green") if m.online else Text("DESLIGADO", style="red")
        mtable.add_row(m.name, f"{m.power_w:.0f} W", "sim" if m.critical else "não", status)

    # Alertas
    if alerts:
        atable = Table(expand=True)
        atable.add_column("Sev.")
        atable.add_column("Fonte")
        atable.add_column("Mensagem")
        for a in alerts:
            atable.add_row(Text(str(a.severity), style=_SEV_STYLE[a.severity]), a.source, a.message)
        alerts_block = atable
    else:
        alerts_block = Text("Sem alertas — operação nominal", style="green")

    # Ações automatizadas
    if decision.actions:
        actions_block = Text("\n".join(f"• {a}" for a in decision.actions), style="magenta")
    else:
        actions_block = Text("Nenhuma ação automática necessária", style="dim")

    blocks = []
    if headline:
        blocks.append(Panel(Text(headline, style=headline_style, justify="center")))
    blocks += [
        Panel(overview, title="Telemetria"),
        mtable,
        Panel(alerts_block, title="Alertas"),
        Panel(actions_block, title="Decisões Automatizadas"),
    ]
    return Panel(Group(*blocks), title="HÉLIOS · Controle de Missão Espacial Sustentável",
                 border_style="blue")
