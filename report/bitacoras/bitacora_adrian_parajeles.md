EL4314 Arquitectura de Computadoras I

# Bitácora individual de aprendizaje (AC3)

Adrián Parajeles, carné 2019042381

Proyecto 2: Arquitecturas paralelas para la multiplicación de matrices en gem5. Experimento a cargo: E2, arquitectura superescalar (ancho de emisión y ROB).

## 1. Registro de actividades

La Tabla 1 resume las acciones, la necesidad que las motivó, el tiempo aproximado, el resultado y la evidencia.

Tabla 1: Registro de actividades

| Fecha | Acción | Necesidad | Tiempo | Resultado | Evidencia |
|---|---|---|---|---|---|
| 23 nov (sem. 4) | Escritura de `run_e2.sh` y `parse_e2.py` y primeras corridas de E2 con O3. Las primeras 24 corridas fallaron en pocos segundos porque gem5 rechazó los parámetros de ancho (`unrecognized arguments`) | Barrer ancho 1, 2, 4 y 8 con ROB 32, 64 y 192 (E2) | 3 h | Se corrigió el script hasta que las corridas terminaron y los anchos y el ROB quedaron aplicados en `config.json` | `scripts/run_e2.sh`, `scripts/parse_e2.py` |
| 24 nov (sem. 4) | 24 corridas O3 (12 configuraciones con N = 64 y N = 128), CSV y gráfico de IPC | Datos del experimento a cargo | 2 h | `e2.csv` con 24 filas y gráfico de IPC por ancho y ROB | `results/e2/e2.csv`, `results/e2/e2_ipc.png` |
| 24 nov (sem. 4) | Control con LQ = 128 (12 corridas con N = 64) | Comprobar si la cola de cargas de 32 entradas limitaba el IPC | 3 h | Con LQ = 128, los anchos 2, 4 y 8 dieron el mismo IPC (0.794) | `results/e2b/` |
| 25 nov (sem. 4) | Limpieza de `run_e2.sh` y `parse_e2.py` y prueba reducida (`OUT=/tmp/prueba ANCHOS=2 ROBS=64 TAMANOS=64`). El primer intento falló por ejecutar el script fuera del contenedor | Dejar el experimento reproducible con un comando, como pide la rúbrica | 2 h | `w2_rob64_n64: OK` en 19 s; el parser genera 24 filas y el gráfico | `scripts/`, rama `e2-adrian` |
| 25 nov (sem. 4) | Fusión de `e2-adrian` en `main` (commit de fusión `c9779db`) y `git push` | El grupo pidió integrar E2 en la rama principal; nunca había hecho un merge en equipo | 1 h | `main` actualizado (`8bec490..c9779db`) sin conflictos | Historial de `main` |
| 25 nov (sem. 4) | Verificación del IPC de w1_rob192 (0.909 con N = 64, mayor que el de los anchos mayores). Revisión de `config.json` y `stats.txt`, comparación con LQ = 128 y revisión de contadores de memoria | Un compañero preguntó si el valor era correcto | 1 h | Valor reproducible y misma cantidad de instrucciones (~1.87 M) en w1 y w8. Descartados ROB, IQ, LQ y memoria como causa de la meseta de ~0.794 (unos 9 ciclos por multiplicación-acumulación en w2 a w8). El 0.909 de w1 aparece solo con LQ = 32 y queda sin explicar | `results/e2/`, `results/e2b/` |
| 26–27 nov (sem. 4) | Diagnóstico de competencias (AC1) y ficha de vigilancia tecnológica (AC2) en LaTeX (Overleaf); contraste de las fuentes con las páginas originales | Cumplir AC1 y AC2 y identificar brechas ligadas a E2 y E6 | 1 h | PDF de 2 páginas| `report/ac1_ac2/` |
| 27 nov (sem. 4) | Redacción de esta bitácora | Registrar el proceso de aprendizaje (AC3) | 1 h | Bitácora completa | `report/bitacoras/` |

## 2. Estrategias de aprendizaje

- **Práctica guiada:** cada script se probó primero con una sola configuración y N pequeño (por ejemplo, ancho 2, ROB 64, N = 64) antes de repetir el barrido completo.
- **Análisis de errores:** los fallos de las primeras corridas (parámetros rechazados por gem5 y ejecución del script fuera del contenedor) se resolvieron leyendo `salida.log` y el mensaje de error.
- **Comprobación de hipótesis con experimentos:** la idea de que la cola de cargas explicaba la meseta de IPC se probó con una corrida de control (LQ = 128) y con contadores de memoria, y se descartó.
- **Consulta de documentación y fuentes:** guía de Arm sobre SVE2, notas de versión de gem5 y la página de RISC-V International para la ficha de vigilancia tecnológica.
- **Uso de IA generativa:** ver la sección 3.

## 3. Uso de IA

Se usó un asistente de IA (Perplexity) para entender los comandos de Git (fusión de ramas y push), interpretar los contadores de `stats.txt` y `config.json`, plantear hipótesis sobre la meseta de IPC. Los niveles de la matriz de AC1 son autoevaluación propia. Los resultados se verificaron con simulaciones y archivos propios: la configuración de cada corrida se revisó en `config.json`, el IPC en `stats.txt` y las fuentes de AC2 se contrastaron con las páginas originales. Esa revisión detectó dos errores del asistente (la versión de gem5 en que apareció SVE2 y una cifra de núcleos RVV que la fuente no respaldaba), que se corrigieron.

## 4. Qué funcionó y qué no

**Funcionó:** revisar `config.json` y `stats.txt` en lugar de suponer que los parámetros se aplicaron; probar una configuración pequeña antes del barrido completo; usar una corrida de control para descartar una hipótesis; contrastar las afirmaciones del asistente con la fuente original antes de entregarlas.

**No funcionó:** ejecutar `run_e2.sh` fuera del contenedor, porque necesita las variables definidas dentro; pasar los parámetros de ancho tal como los sugería el enunciado, que gem5 v26 rechazó; la primera explicación del IPC de E2, basada en la cola de cargas, que el control descartó. Queda pendiente confirmar la causa de la meseta (la hipótesis de una cadena de dependencias en el bucle interno, de unos 9 ciclos por multiplicación-acumulación) con el desensamblado de `gemm_scalar`, explicar el IPC de 0.909 de w1 con LQ = 32 y la reflexión final (AC4).
