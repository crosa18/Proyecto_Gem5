#!/usr/bin/env python3
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
DIR = RAIZ / "results/e4"
TAMANOS = [64, 128]
NUCLEOS = [1, 2, 4, 8]
COLORES = {64: "#4C72B0", 128: "#DD8452"}


# ---------- Lectura del CSV ----------

tiempo = {}
l2_misses = {}
with open(DIR / "e4.csv") as f:
    for fila in csv.DictReader(f):
        n, p = fila["corrida"].replace("n", "").split("_p")
        tiempo[int(n), int(p)] = float(fila["sim_ticks"])
        l2_misses[int(n), int(p)] = fila["l2_misses"]


# ---------- Speedup, eficiencia y fraccion serial ----------

# Fraccion serial de Amdahl despejada del speedup medido (Karp-Flatt)
def fraccion_serial(S, p):
    return (1 / S - 1 / p) / (1 - 1 / p)

resumen = []
f_media = {}
for n in TAMANOS:
    fs = []
    for p in NUCLEOS:
        S = tiempo[n, 1] / tiempo[n, p]
        E = S / p
        f = fraccion_serial(S, p) if p > 1 else None
        if f is not None:
            fs.append(f)
        resumen.append({"N": n, "nucleos": p, "sim_ticks": int(tiempo[n, p]),
                        "speedup": round(S, 4), "eficiencia": round(E, 4),
                        "fraccion_serial": "" if f is None else f"{f:.6f}",
                        "l2_misses": l2_misses[n, p]})
    f_media[n] = sum(fs) / len(fs)

with open(DIR / "e4_resumen.csv", "w", newline="") as f:
    escritor = csv.DictWriter(f, fieldnames=list(resumen[0].keys()))
    escritor.writeheader()
    escritor.writerows(resumen)


# ---------- Graficos ----------

plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white"})
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))

# Speedup medido vs ideal y vs Amdahl con la f estimada
p_cont = [x / 10 for x in range(10, 81)]
ax1.plot(NUCLEOS, NUCLEOS, "k--", label="Ideal (S = p)")
for n in TAMANOS:
    S = [tiempo[n, 1] / tiempo[n, p] for p in NUCLEOS]
    f = f_media[n]
    amdahl = [1 / (f + (1 - f) / p) for p in p_cont]
    ax1.plot(p_cont, amdahl, color=COLORES[n], alpha=0.4, linewidth=1)
    ax1.plot(NUCLEOS, S, "o-", color=COLORES[n],
             label=f"N = {n}  (f = {f * 100:.2f} %)")
ax1.set_xticks(NUCLEOS)
ax1.set_xlabel("Número de núcleos O3 (ancho 2)")
ax1.set_ylabel("Speedup  T(1) / T(p)")
ax1.set_title("Speedup de GEMM paralelo")
ax1.legend()
ax1.grid(alpha=0.3)

# Eficiencia
ancho = 0.35
for i, n in enumerate(TAMANOS):
    E = [100 * tiempo[n, 1] / tiempo[n, p] / p for p in NUCLEOS]
    pos = [k + (i - 0.5) * ancho for k in range(len(NUCLEOS))]
    barras = ax2.bar(pos, E, ancho, color=COLORES[n], label=f"N = {n}")
    ax2.bar_label(barras, fmt="%.1f", padding=2, fontsize=8)
ax2.set_xticks(range(len(NUCLEOS)))
ax2.set_xticklabels(NUCLEOS)
ax2.set_xlabel("Número de núcleos O3 (ancho 2)")
ax2.set_ylabel("Eficiencia  S / p  (%)")
ax2.set_title("Eficiencia paralela")
ax2.set_ylim(90, 103)
ax2.legend(loc="upper center", ncol=2, fontsize=9)
ax2.grid(axis="y", alpha=0.3)
ax2.set_axisbelow(True)

fig.tight_layout()
fig.savefig(DIR / "e4_speedup.pdf")
fig.savefig(DIR / "e4_speedup.png", dpi=200)


# ---------- Resumen en pantalla ----------

print(f"{'N':>4} {'p':>3} {'speedup':>9} {'eficiencia':>11} {'f serial':>10}")
for r in resumen:
    f = r["fraccion_serial"] and f"{float(r['fraccion_serial']) * 100:.3f} %"
    print(f"{r['N']:>4} {r['nucleos']:>3} {r['speedup']:>9.3f} "
          f"{r['eficiencia'] * 100:>10.2f}% {f or '-':>10}")
for n in TAMANOS:
    print(f"N = {n}: f media = {f_media[n] * 100:.3f} %   S maximo (1/f) = {1 / f_media[n]:.0f}")
print("Archivos: results/e4/e4_speedup.pdf, e4_speedup.png, e4_resumen.csv")
