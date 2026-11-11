#!/usr/bin/env python3
import argparse
import configparser
import csv
import re
import sys
from pathlib import Path

INICIO = "---------- Begin Simulation Statistics ----------"
FIN = "---------- End Simulation Statistics"


# ---------- Lectura de archivos ----------

# Solo se lee el primer bloque de stats.txt (region de interes)
def leer_bloque_roi(ruta_stats):
    stats = {}
    dentro = False
    with open(ruta_stats) as f:
        for linea in f:
            if linea.startswith(INICIO):
                dentro = True
                continue
            if linea.startswith(FIN):
                break
            if not dentro:
                continue
            partes = linea.split()
            if len(partes) < 2:
                continue
            try:
                stats[partes[0]] = float(partes[1])
            except ValueError:
                pass
    return stats


def leer_config(ruta_config):
    info = {"cpu_type": None, "num_cpus": None, "cmd": None}
    if not ruta_config.exists():
        return info
    cfg = configparser.ConfigParser(interpolation=None, strict=False)
    cfg.read(ruta_config)
    cpus = [s for s in cfg.sections() if re.fullmatch(r"system\.cpu\d*", s)]
    if cpus:
        info["num_cpus"] = len(cpus)
        info["cpu_type"] = cfg[cpus[0]].get("type")
        workload = cpus[0] + ".workload"
        if cfg.has_section(workload):
            info["cmd"] = cfg[workload].get("cmd")
    return info


# ---------- Utilidades ----------

# Los patrones aceptan system.cpu (1 nucleo) y system.cpu0..N (varios)
def sumar(stats, patron):
    valores = [v for k, v in stats.items() if re.fullmatch(patron, k)]
    return sum(valores) if valores else None


def maximo(stats, patron):
    valores = [v for k, v in stats.items() if re.fullmatch(patron, k)]
    return max(valores) if valores else None


def dividir(a, b):
    if a is None or b is None or b == 0:
        return None
    return a / b


def formato(valor):
    if valor is None:
        return ""
    if isinstance(valor, float):
        if valor.is_integer() and abs(valor) < 1e15:
            return str(int(valor))
        return f"{valor:.6g}"
    return valor


# ---------- Metricas por corrida ----------

def procesar_corrida(carpeta, base):
    stats = leer_bloque_roi(carpeta / "stats.txt")
    info = leer_config(carpeta / "config.ini")

    insts = stats.get("simInsts")
    ticks = stats.get("simTicks")
    segundos = dividir(ticks, stats.get("simFreq")) or stats.get("simSeconds")

    # Con varios nucleos, el tiempo lo define el que mas ciclos tiene
    ciclos = maximo(stats, r"system\.cpu\d*\.numCycles")

    l1d_acc = sumar(stats, r"system\.cpu\d*\.dcache\.overallAccesses::total")
    l1d_mis = sumar(stats, r"system\.cpu\d*\.dcache\.overallMisses::total")
    l2_acc = sumar(stats, r"system\.l2\.overallAccesses::total")
    l2_mis = sumar(stats, r"system\.l2\.overallMisses::total")

    # gem5 no imprime los fallos cuando son cero
    if l1d_acc is not None and l1d_mis is None:
        l1d_mis = 0.0
    if l2_acc is not None and l2_mis is None:
        l2_mis = 0.0

    return {
        "corrida": str(carpeta.relative_to(base)),
        "cpu_type": info["cpu_type"],
        "num_cpus": info["num_cpus"],
        "cmd": info["cmd"],
        "sim_ticks": ticks,
        "sim_seconds": segundos,
        "sim_insts": insts,
        "num_cycles": ciclos,
        "ipc": dividir(insts, ciclos),
        "cpi": dividir(ciclos, insts),
        "l1d_accesses": l1d_acc,
        "l1d_misses": l1d_mis,
        "l1d_miss_rate": dividir(l1d_mis, l1d_acc),
        "l2_accesses": l2_acc,
        "l2_misses": l2_mis,
        "l2_miss_rate": dividir(l2_mis, l2_acc),
    }


# ---------- Programa principal ----------

def main():
    parser = argparse.ArgumentParser(description="stats.txt de gem5 a CSV")
    parser.add_argument("carpeta")
    parser.add_argument("-o", "--salida")
    args = parser.parse_args()

    base = Path(args.carpeta)
    archivos = sorted(base.rglob("stats.txt"))
    if not archivos:
        sys.exit(f"No se encontro ningun stats.txt dentro de {base}")

    filas = [procesar_corrida(a.parent, base) for a in archivos]

    salida = open(args.salida, "w", newline="") if args.salida else sys.stdout
    escritor = csv.DictWriter(salida, fieldnames=list(filas[0].keys()))
    escritor.writeheader()
    for fila in filas:
        escritor.writerow({k: formato(v) for k, v in fila.items()})
    if args.salida:
        salida.close()
        print(f"{len(filas)} corridas -> {args.salida}", file=sys.stderr)


if __name__ == "__main__":
    main()
