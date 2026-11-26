#!/usr/bin/env python3
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
DIR = RAIZ / "results/e6"
N = 128
FLOP = 2 * N**3


# ---------- Lectura y metricas ----------

filas = []
with open(DIR / "e6.csv") as f:
    for r in csv.DictReader(f):
        p, w, vl = (int(x[2:]) if x.startswith("vl") else int(x[1:])
                    for x in r["corrida"].split("_"))
        costo = p * (w / 2 + vl / 128)
        t = float(r["sim_ticks"]) / 1e12
        gflops = FLOP / t / 1e9
        filas.append({"configuracion": f"{p}n W{w} VL{vl}", "nucleos": p,
                      "ancho": w, "vl_bits": vl, "costo": int(costo),
                      "tiempo_us": round(t * 1e6, 2), "gflops": round(gflops, 2),
                      "gflops_por_costo": round(gflops / costo, 3),
                      "l2_misses": r["l2_misses"]})

filas.sort(key=lambda x: x["tiempo_us"])
with open(DIR / "e6_tabla.csv", "w", newline="") as f:
    esc = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
    esc.writeheader()
    esc.writerows(filas)

mejor_t = min(filas, key=lambda x: x["tiempo_us"])
mejor_rc = max(filas, key=lambda x: x["gflops_por_costo"])


# ---------- Graficos ----------

plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white"})
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
nombres = [f"{x['configuracion']}\n(costo {x['costo']})" for x in filas]
y = range(len(filas))

# Tiempo (la ganadora resaltada)
col = ["#DD8452" if x is mejor_t else "#4C72B0" for x in filas]
b = ax1.barh(y, [x["tiempo_us"] for x in filas], color=col)
ax1.bar_label(b, fmt="%.1f", padding=3, fontsize=8)
ax1.set_yticks(list(y))
ax1.set_yticklabels(nombres, fontsize=8)
ax1.invert_yaxis()
ax1.set_xlim(0, max(x["tiempo_us"] for x in filas) * 1.12)
ax1.set_xlabel("Tiempo de GEMM, N = 128 (µs)")
ax1.set_title("Tiempo de ejecución (menor es mejor)")
ax1.grid(axis="x", alpha=0.3)
ax1.set_axisbelow(True)

# Rendimiento / costo
col = ["#DD8452" if x is mejor_rc else "#4C72B0" for x in filas]
b = ax2.barh(y, [x["gflops_por_costo"] for x in filas], color=col)
ax2.bar_label(b, fmt="%.2f", padding=3, fontsize=8)
ax2.set_yticks(list(y))
ax2.set_yticklabels(nombres, fontsize=8)
ax2.invert_yaxis()
ax2.set_xlim(0, max(x["gflops_por_costo"] for x in filas) * 1.12)
ax2.set_xlabel("GFLOP/s por unidad de costo")
ax2.set_title("Rendimiento / costo (mayor es mejor)")
ax2.grid(axis="x", alpha=0.3)
ax2.set_axisbelow(True)

fig.tight_layout()
fig.savefig(DIR / "e6_resultados.pdf")
fig.savefig(DIR / "e6_resultados.png", dpi=200)


# ---------- Resumen en pantalla ----------

print(f"{'configuracion':16s} {'costo':>5} {'t (us)':>8} {'GFLOP/s':>8} {'GFLOP/s/costo':>13}")
for x in filas:
    print(f"{x['configuracion']:16s} {x['costo']:>5} {x['tiempo_us']:>8.1f} "
          f"{x['gflops']:>8.2f} {x['gflops_por_costo']:>13.3f}")
print(f"\nMejor por tiempo:            {mejor_t['configuracion']} (costo {mejor_t['costo']})")
print(f"Mejor por rendimiento/costo: {mejor_rc['configuracion']} (costo {mejor_rc['costo']})")
p16 = [x for x in filas if x["costo"] <= 16]
print(f"Presupuesto 16, por tiempo:  {min(p16, key=lambda x: x['tiempo_us'])['configuracion']}")
print("Archivos: results/e6/e6_resultados.pdf, e6_resultados.png, e6_tabla.csv")
