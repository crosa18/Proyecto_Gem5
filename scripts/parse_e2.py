#!/usr/bin/env python3
import csv, os, re, sys

BASE = sys.argv[1] if len(sys.argv) > 1 else "results/e2"
SALIDA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, "e2.csv")

CLAVES = {
    "cycles": "system.cpu.numCycles",
    "ipc": "system.cpu.ipc",
    "dispatched": "system.cpu.iew.dispatchedInsts",
    "iq_full": "system.cpu.rename.IQFullEvents",
    "rob_full": "system.cpu.rename.ROBFullEvents",
    "rename_blocked": "system.cpu.rename.status::Blocked",
    "mispred": "system.cpu.branchPred.mispredicted_0::total",
    "lq_full": "system.cpu.rename.LQFullEvents",
    "sq_full": "system.cpu.rename.SQFullEvents",
}

OPCIONALES = {"rob_full", "rename_blocked", "iq_full", "lq_full", "sq_full"}




def primer_bloque(ruta):
    vals = {}
    with open(ruta) as f:
        for linea in f:
            if "End Simulation Statistics" in linea:
                break
            partes = linea.split()
            if len(partes) >= 2 and not linea.startswith("-"):
                try:
                    vals[partes[0]] = float(partes[1])
                except ValueError:
                    pass
    return vals

filas = []
for d in sorted(os.listdir(BASE)):
    m = re.fullmatch(r"w(\d+)_rob(\d+)_n(\d+)", d)
    ruta = os.path.join(BASE, d, "stats.txt")
    if not m or not os.path.exists(ruta):
        continue
    v = primer_bloque(ruta)
    faltan = [k for k in ("cycles", "ipc", "mispred") if CLAVES[k] not in v]
    if faltan:
        print(f"AVISO {d}: faltan {faltan}", file=sys.stderr)
        continue
    r = {k: v.get(n, 0.0) for k, n in CLAVES.items()}
    insts = r["ipc"] * r["cycles"]
    filas.append({
        "ancho": int(m[1]), "rob": int(m[2]), "N": int(m[3]),
        "ciclos": int(r["cycles"]), "ipc": round(r["ipc"], 4),
        "instrucciones": int(round(insts)),
        "rob_full_por_kciclo": round(1000 * r["rob_full"] / r["cycles"], 2),
        "iq_full_por_kciclo": round(1000 * r["iq_full"] / r["cycles"], 2),
        "lq_full_por_kciclo": round(1000 * r["lq_full"] / r["cycles"], 2),
        "sq_full_por_kciclo": round(1000 * r["sq_full"] / r["cycles"], 2),
        "rename_bloqueado_pct": round(100 * r["rename_blocked"] / r["cycles"], 2),
        "fallos_pred": int(r["mispred"]),
        "mpki": round(1000 * r["mispred"] / insts, 3),
    })

filas.sort(key=lambda x: (x["N"], x["ancho"], x["rob"]))
if not filas:
    sys.exit("No se encontraron corridas")
with open(SALIDA, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0]))
    w.writeheader(); w.writerows(filas)
print(f"{len(filas)} filas -> {SALIDA}")

try:
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    sys.exit("matplotlib no esta instalado: ejecuta este script en el host para el grafico")

fig, ejes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, n in zip(ejes, sorted({f["N"] for f in filas})):
    for rob in sorted({f["rob"] for f in filas}):
        pts = [f for f in filas if f["N"] == n and f["rob"] == rob]
        ax.plot([p["ancho"] for p in pts], [p["ipc"] for p in pts], "o-", label=f"ROB {rob}")
    ax.set_xscale("log", base=2); ax.set_xticks([1, 2, 4, 8]); ax.set_xticklabels([1, 2, 4, 8])
    ax.set_title(f"GEMM N={n}"); ax.set_xlabel("Ancho superescalar"); ax.grid(alpha=.3)
ejes[0].set_ylabel("IPC"); ejes[0].legend()
fig.tight_layout()
png = os.path.join(BASE, "e2_ipc.png"); fig.savefig(png, dpi=150)
print("grafico ->", png)
