"""Gera gráficos do relatório da missão a partir do histórico de snapshots."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from helios.models import Snapshot


def save_report_charts(history: list[Snapshot], out_dir: str = "output") -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    ticks = [s.tick for s in history]
    paths = []

    # 1) Energia: geração x consumo
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(ticks, [s.solar_w for s in history], label="Geração solar (renovável)", color="orange")
    ax.plot(ticks, [s.consumption_w for s in history], label="Consumo", color="steelblue")
    ax.fill_between(ticks, [s.solar_w for s in history], alpha=0.15, color="orange")
    ax.set_title("Energia: geração renovável x consumo")
    ax.set_xlabel("Ciclo"); ax.set_ylabel("Watts"); ax.legend(); ax.grid(alpha=0.3)
    p = os.path.join(out_dir, "energia.png"); fig.tight_layout(); fig.savefig(p); plt.close(fig)
    paths.append(p)

    # 2) Bateria
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(ticks, [s.battery_pct for s in history], color="green")
    ax.axhline(30, color="orange", ls="--", label="Atenção (30%)")
    ax.axhline(15, color="red", ls="--", label="Crítico (15%)")
    ax.set_title("Carga da bateria ao longo da missão")
    ax.set_xlabel("Ciclo"); ax.set_ylabel("%"); ax.set_ylim(0, 100); ax.legend(); ax.grid(alpha=0.3)
    p = os.path.join(out_dir, "bateria.png"); fig.tight_layout(); fig.savefig(p); plt.close(fig)
    paths.append(p)

    # 3) Temperatura
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(ticks, [s.hull_temp_c for s in history], color="firebrick")
    ax.axhline(60, color="red", ls="--", label="Crítico (60°C)")
    ax.set_title("Temperatura do casco")
    ax.set_xlabel("Ciclo"); ax.set_ylabel("°C"); ax.legend(); ax.grid(alpha=0.3)
    p = os.path.join(out_dir, "temperatura.png"); fig.tight_layout(); fig.savefig(p); plt.close(fig)
    paths.append(p)

    return paths
