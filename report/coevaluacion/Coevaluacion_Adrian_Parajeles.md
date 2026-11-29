# Coevaluación del grupo

**Evaluador:** Adrián Parajeles · Carné 2019042381\
**Curso:** EL4314 — Arquitectura de Computadoras I\
**Proyecto 2:** Arquitecturas paralelas para la multiplicación de matrices en gem5

**Escala:** 1 = deficiente; 2 = insuficiente; 3 = aceptable; 4 = bueno; 5 = excelente.

## 1. Calificaciones

| Criterio | José Julián Rojas | Sebastián Rojas | Cristian Rosa |
|---|:---:|:---:|:---:|
| Aporte técnico en su experimento | 5 | 5 | 5 |
| Participación en E1 y E6 (trabajo de todos) | 5 | 5 | 5 |
| Trabajo en equipo y comunicación | 5 | 5 | 5 |
| Calidad y reproducibilidad de lo entregado (scripts, bitácora, análisis) | 5 | 5 | 5 |
| Cumplimiento de plazos | 5 | 5 | 5 |
| **Calificación global** | **5** | **5** | **5** |

## 2. Justificación

**José Julián Rojas (E3).** Escribió `gemm_sve.c` con intrínsecos SVE y confirmó la vectorización con el desensamblado. Resolvió la falla de VL = 1024 repitiendo las pruebas con líneas de caché de 128 B para compararlas en igualdad de condiciones, y automatizó las corridas y el análisis (`run_e3.sh` y `analizar_e3.py`). Reportó speedups de 14.802× con N = 64 y de 8.731× con N = 128. Entregó su AC1/AC2, su bitácora y su AC4.

**Sebastián Rojas (E5 y E1).** Hizo E5 completo: el microbenchmark de falso compartido, las 18 corridas con Ruby, los gráficos y el análisis. Leyendo el código de MOESI encontró los estados `M_W` y `MM_W`, que explican por qué hace menos fallos que MESI. También reprodujo E1 para validar el entorno y migró su trabajo al entorno común del grupo. Entregó su AC1/AC2, su bitácora y su AC4.

**Cristian Rosa (E4 y base del grupo).** Compiló gem5 v26, publicó la imagen de Docker `crosa21/gem5-arqui:v26` y el repositorio que usa todo el grupo, y escribió la guía de instalación. Hizo E1, E4 (speedup de 7.98× con 8 núcleos) y E6 (11 configuraciones), y verificó el valor atípico de E2 con una corrida de control (LQ = 16). Entregó su AC1/AC2, su bitácora y su AC4.

## 3. Mi propio aporte

Escribí `run_e2.sh` y `parse_e2.py`, corrí el barrido completo de E2 (ancho 1, 2, 4 y 8 con ROB de 32, 64 y 192; 24 corridas) y agregué una corrida de control con LQ = 128 (12 corridas) que descartó mi primera hipótesis sobre la meseta de IPC. Verifiqué el valor de `w1_rob192` con los contadores de ROB, IQ, LQ y memoria, integré mi rama en `main` y entregué mi AC1/AC2, mi bitácora y mi AC4.

**Calificación global de mi aporte:** 5

## 4. Comentarios

Los tres compañeros cumplieron con su experimento y sus entregables, y respondieron cuando el grupo los necesitó. Trabajar con un entorno y un repositorio comunes facilitó integrar los resultados en E6 y en el informe.
