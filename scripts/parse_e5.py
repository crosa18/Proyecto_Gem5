#!/usr/bin/env python3
# Resume las corridas de E5 (Ruby). Reutiliza el lector de la region de interes
# de parse_stats.py. Los nombres de las estadisticas se validaron con
# scripts/ruby_stats.sh sobre corridas reales de gem5 v26 (MESI y MOESI).
import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_stats import leer_bloque_roi, leer_config, maximo, dividir, formato

# Mensajes de la red de Ruby (MESI: Control, Request_Control, Response_*;
# MOESI: Forwarded_Control, Invalidate_Control, Unblock_Control, ...)
MENSAJES = re.compile(r"system\.ruby\.network\.msg_count\..+")
MENSAJES_INV = re.compile(r"system\.ruby\.network\.msg_count\..*inv.*", re.IGNORECASE)
# Eventos de los controladores L1 (totales sumados sobre los nucleos)
L1 = "system.ruby.L1Cache_Controller."
ESTADO_O = re.compile(r"system\.ruby\.L1Cache_Controller\.O\.[A-Za-z_]+::total")
FALLOS = "system.ruby.m_missLatencyHistSeqr::samples"
LAT_FALLO = "system.ruby.m_missLatencyHistSeqr::mean"
# Solo se vuelcan al CSV largo las estadisticas de Ruby con valor distinto de 0
VOLCADO = re.compile(r".*(msg_count|L1Cache_Controller|latency).*", re.IGNORECASE)


def suma(stats, patron):
    return sum(v for k, v in stats.items() if patron.fullmatch(k))


def evento(stats, nombre):
    return stats.get(f"{L1}{nombre}::total", 0)


def tiempo_real(carpeta):
    f = carpeta / "tiempo.txt"
    return int(f.read_text().strip()) if f.exists() else None


def descomponer(carpeta):
    # fs/mesi_n4_nopad  ->  (fs, mesi, 4, nopad);  gemm/moesi_n8  ->  (gemm, moesi, 8, "")
    programa = carpeta.parent.name
    partes = carpeta.name.split("_")
    proto = partes[0]
    nucleos = int(partes[1][1:])
    relleno = partes[2] if len(partes) > 2 else ""
    return programa, proto, nucleos, relleno


def procesar(carpeta, base):
    stats = leer_bloque_roi(carpeta / "stats.txt")
    info = leer_config(carpeta / "config.ini")
    programa, proto, nucleos, relleno = descomponer(carpeta)

    insts = stats.get("simInsts")
    fila = {
        "corrida": str(carpeta.relative_to(base)),
        "programa": programa,
        "protocolo": proto,
        "nucleos": nucleos,
        "relleno": relleno,
        "cpu_type": info["cpu_type"],
        "sim_seconds": stats.get("simSeconds"),
        "sim_ticks": stats.get("simTicks"),
        "sim_insts": insts,
        "num_cycles": maximo(stats, r"system\.cpu\d*\.numCycles"),
        "mensajes_total": suma(stats, MENSAJES),
        "mensajes_inv": suma(stats, MENSAJES_INV),
        "fwd_getx": evento(stats, "Fwd_GETX"),
        "fwd_gets": evento(stats, "Fwd_GETS"),
        "inv_l1": evento(stats, "Inv"),
        "accesos_estado_o": suma(stats, ESTADO_O),
        "fallos_ruby": stats.get(FALLOS),
        "latencia_fallo_media": stats.get(LAT_FALLO),
        "tiempo_real_s": tiempo_real(carpeta),
    }
    fila["mensajes_por_inst"] = dividir(fila["mensajes_total"], insts)
    return fila, stats


def main():
    ap = argparse.ArgumentParser(description="E5: stats.txt de Ruby a CSV")
    ap.add_argument("carpeta")
    ap.add_argument("-o", "--salida", required=True)
    args = ap.parse_args()

    base = Path(args.carpeta)
    archivos = sorted(base.rglob("stats.txt"))
    if not archivos:
        sys.exit(f"No se encontro ningun stats.txt dentro de {base}")

    filas, largo = [], []
    for a in archivos:
        fila, stats = procesar(a.parent, base)
        filas.append(fila)
        for k, v in stats.items():
            if VOLCADO.fullmatch(k) and v != 0:
                largo.append({"corrida": fila["corrida"], "stat": k, "valor": formato(v)})

    with open(args.salida, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        for fila in filas:
            w.writerow({k: formato(v) for k, v in fila.items()})
    detalle = Path(args.salida).with_name("e5_ruby_detalle.csv")
    with open(detalle, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["corrida", "stat", "valor"])
        w.writeheader()
        w.writerows(largo)
    print(f"{len(filas)} corridas -> {args.salida} y {detalle}", file=sys.stderr)


if __name__ == "__main__":
    main()