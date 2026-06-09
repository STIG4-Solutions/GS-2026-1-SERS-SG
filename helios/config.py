"""Parâmetros da simulação, limites de alerta e módulos da missão."""
from helios.models import ModuleState

# Limites de alerta (parametrizáveis)
THRESHOLDS = {
    "battery_warn": 30.0,
    "battery_crit": 15.0,
    "temp_warn": 45.0,
    "temp_crit": 60.0,
    "signal_warn": 40.0,
    "signal_crit": 10.0,
    "battery_minutes_crit": 20.0,   # previsão: minutos restantes para alerta preventivo
    "anomaly_z": 3.0,               # limiar de z-score para anomalia
}

# Parâmetros do modelo energético
# Pico solar dimensionado para que a média orbital supere o consumo nominal
# (~225 W): a missão se mantém com energia renovável, recarregando no sol e
# drenando a bateria durante o eclipse — comportamento "dente de serra" realista.
SOLAR_PEAK_W = 600.0        # geração máxima dos painéis em plena luz
BATTERY_CAPACITY_WH = 500.0 # capacidade do banco de baterias
ORBIT_PERIOD = 24           # ciclos por órbita completa
ECLIPSE_FRACTION = 0.35     # fração da órbita em eclipse (sem sol)
TICK_SECONDS = 300          # cada ciclo representa 5 minutos de missão
START_BATTERY_PCT = 85.0    # carga inicial da bateria


def default_modules() -> list[ModuleState]:
    """Módulos da missão com consumo (W), criticidade e estado inicial."""
    return [
        ModuleState("Suporte de Vida", 60.0, critical=True, online=True, temperature_c=21.0),
        ModuleState("Comunicações", 35.0, critical=True, online=True, temperature_c=24.0),
        ModuleState("Navegação", 30.0, critical=True, online=True, temperature_c=22.0),
        ModuleState("Controle Térmico", 45.0, critical=True, online=True, temperature_c=26.0),
        ModuleState("Laboratório Científico", 55.0, critical=False, online=True, temperature_c=23.0),
    ]
