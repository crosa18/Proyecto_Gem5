# Coevaluación del grupo

**Evaluador:** Sebastián Rojas Arias · Carné 2023215890\
**Curso:** EL4314 — Arquitectura de Computadoras I\
**Proyecto 2:** Arquitecturas paralelas para la multiplicación de matrices en gem5



## 1. Calificaciones

| Criterio | Adrián Parajeles | José Julián Rojas | Cristian Rosa |
|---|:---:|:---:|:---:|
| Aporte técnico en su experimento | 5 | 5 | 5 |
| Participación en E1 y E6 (trabajo de todos) | 5 | 5 | 5 |
| Trabajo en equipo y comunicación | 5 | 5 | 5 |
| Calidad y reproducibilidad de lo entregado (scripts, bitácora, análisis) | 5 | 5 | 5 |
| Cumplimiento de plazos | 5 | 5 | 5 |
| **Calificación global** | **5** | **5** | **5** |

## 2. Justificación

**Adrián Parajeles (E2).** Escribió `run_e2.sh` y `parse_e2.py`, corrió las 24 corridas del barrido de ancho y ROB y agregó una corrida de control con la cola de cargas en 128 para descartar su primera hipótesis. Integró su rama en `main` y entregó su AC1/AC2 y su bitácora.

**José Julián Rojas (E3).** Escribió la versión vectorial con intrínsecos SVE, confirmó la vectorización con el desensamblado, resolvió la falla de VL 1024 con líneas de 128 B y dejó el análisis de speedup completo. Ya entregó su reflexión AC4.

**Cristian Rosa (E4 y base del grupo).** Compiló gem5 v26, publicó la imagen de Docker y el repositorio que usa todo el grupo, hizo E1, E4 y buena parte de E6 (`gemm_omp_sve.c`, `run_e6.sh`), y verificó el valor atípico de E2 con una corrida de control.

## 3. Mi propio aporte

Armé el primer entorno con Docker y el repositorio con el tablero de tareas, y luego migré al entorno del grupo. Reproduje E1, hice E5 completo (microbenchmark de falso compartido, 18 corridas, gráficos y análisis con la lectura del protocolo MOESI) y participé en E6, en el informe y en el video.

**Calificación global de mi aporte:** 5

## 4. Comentarios

Los tres compañeros cumplieron con lo que les tocaba y ayudaron cuando se les pidió.
