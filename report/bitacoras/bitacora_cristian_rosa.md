EL4314 Arquitectura de Computadoras I

# Bitácora individual de aprendizaje (AC3)

Cristian David Rosa Rodas, carné 2023086218

Proyecto 2: Arquitecturas paralelas para la multiplicación de matrices en gem5. Experimento a cargo: E4, multiprocesador. Participación en E1, en la verificación de E2 y en E6.

## 1. Registro de actividades

La Tabla 1 resume las acciones, la necesidad que las motivó, el tiempo aproximado, el resultado y la evidencia.

Tabla 1: Registro de actividades

| Fecha | Acción | Necesidad | Tiempo | Resultado | Evidencia |
|---|---|---|---|---|---|
| 24 oct (sem. 1) | Instalación de Ubuntu en WSL, dependencias y compilación de gem5 v26.0.0.0 para ARM con MESI_Two_Level y MOESI_CMP_directory | No conocía gem5 ni lo tenía instalado | 4 h | Dos binarios funcionando. La sintaxis del enunciado (`PROTOCOL=...`) no aplica en v26; se resolvió con Kconfig (`scons setconfig`) | README (versión y commit `fed0e07e93`) |
| 24 oct (sem. 1) | Prueba "hola mundo" en modo SE, compilador cruzado AArch64, `libm5.a` y verificación de modelos de CPU | Comprobar el entorno antes de escribir benchmarks | 1 h | "hola gem5" ejecutado; CPU identificadas como `ArmTimingSimpleCPU`, `ArmMinorCPU` y `ArmO3CPU` | README |
| 28–29 oct (sem. 1) | Creación del repositorio en GitHub, imagen Docker con gem5 compilado y script `gem5docker.sh` con usuario propio | Que el grupo trabajara con el mismo entorno sin recompilar | 3 h | Repositorio `crosa18/Proyecto_Gem5`, imagen `crosa21/gem5-arqui:v26` publicada | `docker/Dockerfile`, `scripts/gem5docker.sh` |
| 29 oct (sem. 1) | Guía de instalación (Docker y Git) para el grupo | Que los compañeros configuraran el entorno desde cero | 1 h | Guía en PDF enviada al grupo | Guía en PDF |
| 10–11 nov (sem. 2) | `gemm_scalar.c` con ROI, `parse_stats.py`, `run_e1.sh`, corridas de E1 y gráfico de IPC | Línea base de un núcleo y automatizar la extracción de métricas | 3 h | 6 corridas correctas; O3 solo 15 % más rápido que Minor por la cola de cargas llena | `results/e1/`, `report/e1_analisis_resultados.md` |
| 18–21 nov (sem. 3) | `gemm_omp.c`, `run_e4.sh` y `plot_e4.py`; corridas con 1, 2, 4 y 8 núcleos O3 de ancho 2 | Experimento a cargo (E4) | 3.5 h | Speedup de 7.98 con 8 núcleos; fracción serial de 0.03 % (N = 128). Se resolvió el aborto de gem5 por `TimeBuffer` aumentando `forwardComSize` y `backComSize` | `results/e4/`, `report/e4_analisis_resultados.md` |
| 22 nov (sem. 3) | Diagnóstico de competencias (AC1) y ficha de vigilancia tecnológica (AC2); plantilla para el grupo | Identificar brechas y tecnologías relacionadas | 2 h | PDF de 2 páginas y plantilla LaTeX común | `report/ac1_ac2/` |
| 25 nov (sem. 4) | Revisión del repositorio completo (E1–E5) contra el enunciado | Saber qué faltaba para E6 | 1 h | Estado de cada experimento identificado | — |
| 25 nov (sem. 4) | Verificación del IPC anómalo de E2 (ancho 1, ROB 192): repetición y prueba con LQ = 16 | Comprobar si el valor era un error o un efecto real | 1 h | Resultado reproducible (2 059 645 ciclos); la hipótesis de congestión en la LQ se descartó | `results/e2_check/`, `results/e2_lq16/` |
| 25–26 nov (sem. 4) | `gemm_omp_sve.c` (OpenMP + SVE), prueba de línea de caché con VL = 1024, `run_e6.sh`, `plot_e6.py` y análisis | Explorar configuraciones bajo el presupuesto de costo | 4 h | 11 configuraciones; ganadora 8 núcleos, ancho 4, VL 256 (63.3 µs). VL = 1024 funciona con líneas de 64 B en O3 | `results/e6/`, `report/e6_analisis_resultados.md` |

## 2. Estrategias de aprendizaje

- **Consulta de documentación:** *Learning gem5*, material del gem5 Bootcamp y videos del canal oficial en YouTube.
- **Práctica con casos pequeños:** cada benchmark se validó con N = 16 en nativo y en gem5 antes de las corridas completas, y cada script se probó con pocas configuraciones.
- **Análisis de errores:** sintaxis de compilación de gem5 v26, aborto por `TimeBuffer` con ancho 2, archivos `core` generados por las corridas fallidas y estadísticas de caché que gem5 omite cuando valen cero.
- **Comprobación de hipótesis con experimentos:** la explicación propuesta para el IPC anómalo de E2 se probó con un experimento controlado (LQ = 16) y se descartó; en E6, la falla de VL = 1024 reportada en E3 se probó en O3 antes de diseñar las corridas.
- **Uso de IA generativa:** ver la sección 3.

## 3. Uso de IA

Se usó un asistente de IA (Claude) para resolver errores de instalación de gem5 v26 y de Docker, explicar conceptos (región de interés, OpenMP, ley de Amdahl, estadísticas de O3) y generar primeras versiones de los programas, los scripts y los borradores de los análisis. Los niveles de la matriz de AC1 son autoevaluación propia. Todos los resultados se verificaron con simulaciones propias: cada programa se validó contra una versión de referencia y cada dato de los análisis se contrastó con los archivos `stats.txt` y `config.ini`.

## 4. Qué funcionó y qué no

**Funcionó:** validar con N pequeño antes de las corridas completas; empaquetar el entorno en Docker para que el grupo usara la misma versión; agregar verificaciones automáticas en cada script (resultado correcto, número de hilos, ancho y VL aplicados); revisar las estadísticas de gem5 para explicar los resultados en lugar de suponer la causa.

**No funcionó:** seguir los comandos del enunciado tal cual, porque varios no aplican a gem5 v26; suponer que un parámetro se aplicó sin revisarlo en `config.ini`; la primera explicación del IPC anómalo de E2, que el experimento de comprobación descartó.
