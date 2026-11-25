#!/usr/bin/env python3
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
CSV = RAIZ / "results/e5/e5.csv"
SALIDA = RAIZ / "results/e5"

PROTOCOLOS = [("mesi", "MESI_Two_Level"), ("moesi", "MOESI_CMP_directory")]
COLORES = {"mesi": "#4C72B0", "moesi": "#DD8452"}
NUCLEOS = [2, 4, 8]

filas = {}
with open(CSV) as f:
    for r in csv.DictReader(f):
        filas[(r["programa"], r["protocolo"], int(r["nucleos"]), r["relleno"])] = r


def dato(programa, proto, n, relleno, campo):
    return float(filas[(programa, proto, n, relleno)][campo])


def estilo(ax, xlabel, ylabel, titulo):
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(titulo, fontsize=10)
    ax.set_xticks(NUCLEOS)
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)


def guardar(fig, nombre):
    fig.tight_layout()
    fig.savefig(SALIDA / nombre, dpi=200)
    print(f"Grafico guardado en {(SALIDA / nombre).relative_to(RAIZ)}")


# Falso compartido: tiempo con y sin relleno, y costo relativo.
# Con relleno ambos protocolos dan el mismo tiempo y las curvas se superponen
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.2))
for proto, nombre in PROTOCOLOS:
    for relleno, ls, mk in (("nopad", "-", "o"), ("pad", "--", "s")):
        y = [dato("fs", proto, n, relleno, "sim_ticks") / 1e9 for n in NUCLEOS]
        a.plot(NUCLEOS, y, ls, marker=mk, color=COLORES[proto], linewidth=2,
               label=f"{nombre}, {'sin' if relleno == 'nopad' else 'con'} relleno")
    razon = [dato("fs", proto, n, "nopad", "sim_ticks") /
             dato("fs", proto, n, "pad", "sim_ticks") for n in NUCLEOS]
    b.plot(NUCLEOS, razon, "-o", color=COLORES[proto], linewidth=2, label=nombre)
    for n, v in zip(NUCLEOS, razon):
        b.annotate(f"{v:.1f}x", (n, v), textcoords="offset points",
                   xytext=(0, 7 if proto == "mesi" else -14), ha="center", fontsize=8)
estilo(a, "Núcleos (hilos)", "Tiempo simulado (ms)", "Tiempo de falso compartido")
estilo(b, "Núcleos (hilos)", "Tiempo sin relleno / con relleno", "Costo del falso compartido")
a.legend(fontsize=8)
b.legend(fontsize=8)
b.set_ylim(0, max(b.get_ylim()[1], 12))
guardar(fig, "e5_falso_compartido.png")

# Trafico y latencia sin relleno
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.2))
for proto, nombre in PROTOCOLOS:
    a.plot(NUCLEOS, [dato("fs", proto, n, "nopad", "mensajes_por_inst") for n in NUCLEOS],
           "-o", color=COLORES[proto], linewidth=2, label=nombre)
    b.plot(NUCLEOS, [dato("fs", proto, n, "nopad", "latencia_fallo_media") for n in NUCLEOS],
           "-o", color=COLORES[proto], linewidth=2, label=nombre)
estilo(a, "Núcleos (hilos)", "Mensajes por instrucción", "Tráfico de la red (sin relleno)")
estilo(b, "Núcleos (hilos)", "Latencia media de fallo (unidades de Ruby)", "Latencia de fallo (sin relleno)")
a.set_ylim(0, 2.4)
a.legend(fontsize=8)
b.legend(fontsize=8)
guardar(fig, "e5_trafico.png")

# Solicitudes reenviadas entre L1 en falso compartido sin relleno
fig, ax = plt.subplots(figsize=(6, 4.2))
ancho = 0.2
series = [("mesi", "fwd_getx", "MESI Fwd_GETX", "#4C72B0", None),
          ("moesi", "fwd_getx", "MOESI Fwd_GETX", "#DD8452", None),
          ("moesi", "fwd_gets", "MOESI Fwd_GETS", "#DD8452", "//")]
for i, (proto, campo, etiqueta, color, trama) in enumerate(series):
    pos = [k + (i - 1) * ancho for k in range(len(NUCLEOS))]
    ax.bar(pos, [dato("fs", proto, n, "nopad", campo) for n in NUCLEOS], ancho,
           color=color, hatch=trama, label=etiqueta, edgecolor="white")
ax.set_xticks(range(len(NUCLEOS)))
ax.set_xticklabels(NUCLEOS)
ax.set_xlabel("Núcleos (hilos)")
ax.set_ylabel("Eventos en las L1")
ax.set_title("Solicitudes reenviadas (sin relleno)", fontsize=10)
ax.grid(axis="y", alpha=0.3)
ax.set_axisbelow(True)
for lado in ("top", "right"):
    ax.spines[lado].set_visible(False)
ax.legend(fontsize=8)
guardar(fig, "e5_fwd.png")

# GEMM paralelo: speedup y mensajes
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.2))
a.plot(NUCLEOS, [n / 2 for n in NUCLEOS], ":", color="gray", label="Ideal")
for proto, nombre in PROTOCOLOS:
    t2 = dato("gemm", proto, 2, "", "sim_ticks")
    a.plot(NUCLEOS, [t2 / dato("gemm", proto, n, "", "sim_ticks") for n in NUCLEOS],
           "-o", color=COLORES[proto], linewidth=2, label=nombre)
    b.plot(NUCLEOS, [dato("gemm", proto, n, "", "mensajes_total") / 1e3 for n in NUCLEOS],
           "-o", color=COLORES[proto], linewidth=2, label=nombre)
estilo(a, "Núcleos", "Speedup respecto a 2 núcleos", "GEMM paralelo, N = 128")
estilo(b, "Núcleos", "Mensajes en la red (miles)", "Tráfico de coherencia en GEMM")
b.set_ylim(bottom=0)
a.legend(fontsize=8)
b.legend(fontsize=8)
guardar(fig, "e5_gemm.png")
