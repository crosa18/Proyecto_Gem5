# Arquitecturas paralelas para GEMM en gem5

Proyecto 2 — Arquitectura de Computadoras (TEC).

## Estructura

| Carpeta | Contenido |
|---|---|
| `src/` | Benchmarks en C: gemm_scalar, gemm_sve, gemm_omp, false_sharing |
| `configs/` | Configuraciones de gem5 |
| `scripts/` | run_e1.sh ... run_e6.sh, parse_stats.py |
| `results/` | Salidas de gem5 por corrida + CSV |
| `report/` | Informe IEEE |
| `docker/` | Dockerfile del entorno |

## Entorno

- gem5 **v26.0.0.0** (rama `stable`), modo SE, ISA ARM
- `build/ARM_MESI/gem5.opt` (MESI_Two_Level) y `build/ARM_MOESI/gem5.opt` (MOESI_CMP_directory)
- Compilador cruzado: `aarch64-linux-gnu-gcc` 15.2 (Ubuntu 26.04, WSL2)
- CPUs: `ArmTimingSimpleCPU`, `ArmMinorCPU`, `ArmO3CPU`

### Compilación de gem5 (v26 usa Kconfig)

    scons defconfig build/ARM_MESI build_opts/ARM
    scons setconfig build/ARM_MESI RUBY_PROTOCOL_MESI_Two_Level=y PROTOCOL=MESI_Two_Level
    scons build/ARM_MESI/gem5.opt -j8

    scons defconfig build/ARM_MOESI build_opts/ARM
    scons setconfig build/ARM_MOESI RUBY_PROTOCOL_MOESI_CMP_directory=y PROTOCOL=MOESI_CMP_directory
    scons build/ARM_MOESI/gem5.opt -j8

## Reproducción

(pendiente)
- Commit de gem5: `fed0e07e93`
