from pathlib import Path
import csv
import math
import re

ROOT = Path(__file__).resolve().parents[1] / "results/e3"
ROWS = []

def leer(caso, n, unidades):
    carpeta = ROOT / f"{caso}_cl128"

    log = (carpeta / "run.log").read_text()
    if not re.search(rf"^N={n}\s+error maximo=.*-> OK$", log, re.M):
        raise ValueError(f"Resultado incorrecto o incompleto: {caso}")

    config = (carpeta / "config.ini").read_text()
    for parametro in ("cache_line_size=128", f"sve_vl_se={unidades}"):
        if not re.search(rf"^{parametro}$", config, re.M):
            raise ValueError(f"Configuracion inesperada: {caso}, {parametro}")

    stats = (carpeta / "stats.txt").read_text()
    patron_inicio = r"^-{5,}\s*Begin Simulation Statistics\s*-{5,}\s*$"
    patron_fin = r"^-{5,}\s*End Simulation Statistics\s*-{5,}\s*$"

    inicio = re.search(patron_inicio, stats, re.M)
    if not inicio:
        raise ValueError(f"No se encontró el inicio de estadísticas: {caso}")

    fin = re.search(patron_fin, stats[inicio.end():], re.M)
    if not fin:
        raise ValueError(f"No se encontró el final de estadísticas: {caso}")

    roi = stats[inicio.end():inicio.end() + fin.start()]

    def valor(clave):
        m = re.search(rf"^{re.escape(clave)}\s+(\d+)", roi, re.M)
        if not m:
            raise ValueError(f"Falta {clave}: {caso}")
        return int(m.group(1))

    return valor("system.cpu.numCycles"), valor("simInsts")


for n in (64, 128):
    ciclos_base, inst_base = leer(f"scalar_n{n}", n, 1)

    for vl in (128, 256, 512, 1024):
        ciclos, instrucciones = leer(
            f"sve_n{n}_vl{vl}", n, vl // 128
        )
        ROWS.append({
            "N": n,
            "VL_bits": vl,
            "ciclos_escalar": ciclos_base,
            "ciclos_sve": ciclos,
            "inst_escalar": inst_base,
            "inst_sve": instrucciones,
            "speedup": round(ciclos_base / ciclos, 4),
        })

csv_path = ROOT / "e3_cl128.csv"

with csv_path.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(ROWS[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(ROWS)

print("\nRESULTADOS E3 - CACHE LINE 128 BYTES")
print(f"{'N':<5}{'VL':<8}{'Ciclos escalar':<18}"
      f"{'Ciclos SVE':<16}{'Inst. SVE':<16}{'Speedup'}")

for r in ROWS:
    print(f"{r['N']:<5}{r['VL_bits']:<8}"
          f"{r['ciclos_escalar']:<18}"
          f"{r['ciclos_sve']:<16}"
          f"{r['inst_sve']:<16}"
          f"{r['speedup']:.3f}x")

# Grafico SVG sin dependencias externas.
vls = [128, 256, 512, 1024]
xs = [150, 345, 540, 735]
top, bottom = 75, 430
ymax = max(2, math.ceil(max(r["speedup"] for r in ROWS) * 1.15))

def ycoord(s):
    return bottom - s / ymax * (bottom - top)

svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="560" viewBox="0 0 880 560">',
    '<rect width="880" height="560" fill="white"/>',
    '<text x="440" y="35" text-anchor="middle" font-family="sans-serif" font-size="22" font-weight="bold">E3 - Aceleracion de GEMM con ARM SVE</text>',
    '<text x="440" y="57" text-anchor="middle" font-family="sans-serif" font-size="13" fill="#555">gem5 v26 | ArmTimingSimpleCPU | linea de cache: 128 bytes</text>',
    '<line x1="100" y1="75" x2="100" y2="430" stroke="#333" stroke-width="2"/>',
    '<line x1="100" y1="430" x2="790" y2="430" stroke="#333" stroke-width="2"/>'
]

for i in range(6):
    v = ymax * i / 5
    y = ycoord(v)
    svg.append(
        f'<line x1="100" y1="{y:.1f}" x2="790" y2="{y:.1f}" '
        f'stroke="#ddd"/>'
    )
    svg.append(
        f'<text x="88" y="{y+4:.1f}" text-anchor="end" '
        f'font-family="sans-serif" font-size="12">{v:.1f}</text>'
    )

for x, vl in zip(xs, vls):
    svg.append(
        f'<text x="{x}" y="454" text-anchor="middle" '
        f'font-family="sans-serif" font-size="14">{vl}</text>'
    )

for n, color in [(64, "#2463b2"), (128, "#c05b24")]:
    puntos = [(xs[i], ycoord(next(
        r["speedup"] for r in ROWS
        if r["N"] == n and r["VL_bits"] == vl
    ))) for i, vl in enumerate(vls)]

    coords = " ".join(f"{x},{y:.1f}" for x, y in puntos)
    svg.append(
        f'<polyline points="{coords}" fill="none" '
        f'stroke="{color}" stroke-width="3"/>'
    )

    for x, y in puntos:
        svg.append(
            f'<circle cx="{x}" cy="{y:.1f}" r="5" fill="{color}"/>'
        )

    leyenda_x = 285 if n == 64 else 500
    svg.append(
        f'<line x1="{leyenda_x}" y1="513" x2="{leyenda_x+35}" '
        f'y2="513" stroke="{color}" stroke-width="3"/>'
        f'<text x="{leyenda_x+43}" y="518" '
        f'font-family="sans-serif" font-size="14">N = {n}</text>'
    )

svg.extend([
    '<text x="445" y="486" text-anchor="middle" font-family="sans-serif" font-size="15">Longitud vectorial SVE (bits)</text>',
    '<text x="25" y="260" text-anchor="middle" transform="rotate(-90 25 260)" font-family="sans-serif" font-size="15">Speedup (veces)</text>',
    '</svg>'
])

svg_path = ROOT / "e3_speedup_cl128.svg"
svg_path.write_text("\n".join(svg))

print(f"\nCSV generado: {csv_path}")
print(f"Grafico generado: {svg_path}")
