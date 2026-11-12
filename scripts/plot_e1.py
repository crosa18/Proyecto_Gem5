#!/usr/bin/env python3
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
CSV = RAIZ / "results/e1/e1.csv"
PNG = RAIZ / "results/e1/e1_ipc.png"

CPUS = [("timingsimple", "TimingSimple"), ("minor", "Minor"), ("o3", "O3")]
TAMANOS = [64, 128]
COLORES = {64: "#4C72B0", 128: "#DD8452"}


# ---------- Lectura del CSV ----------

ipc = {}
with open(CSV) as f:
    for fila in csv.DictReader(f):
        ipc[fila["corrida"]] = float(fila["ipc"])


# ---------- Grafico de barras agrupadas ----------

fig, ax = plt.subplots(figsize=(7, 4.5))
ancho = 0.35
x = range(len(CPUS))

for i, n in enumerate(TAMANOS):
    valores = [ipc[f"{clave}_n{n}"] for clave, _ in CPUS]
    posiciones = [p + (i - 0.5) * ancho for p in x]
    barras = ax.bar(posiciones, valores, ancho, label=f"N = {n}", color=COLORES[n])
    ax.bar_label(barras, fmt="%.3f", padding=3, fontsize=9)

ax.set_xticks(list(x))
ax.set_xticklabels([nombre for _, nombre in CPUS])
ax.set_xlabel("Modelo de CPU (1 núcleo, GEMM escalar)")
ax.set_ylabel("IPC (instrucciones por ciclo)")
ax.set_title("E1: IPC por modelo de CPU")
ax.set_ylim(0, max(ipc.values()) * 1.2)
ax.legend()
ax.grid(axis="y", alpha=0.3)
ax.set_axisbelow(True)

fig.tight_layout()
fig.savefig(PNG, dpi=200)
print(f"Grafico guardado en {PNG.relative_to(RAIZ)}")
