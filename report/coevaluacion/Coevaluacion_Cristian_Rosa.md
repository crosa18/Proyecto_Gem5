# Coevaluación del grupo

**Evaluador:** Cristian David Rosa Rodas · Carné 2023086218\
**Curso:** EL4314 — Arquitectura de Computadoras I\
**Proyecto 2:** Arquitecturas paralelas para la multiplicación de matrices en gem5

**Escala:** 1 = deficiente; 2 = insuficiente; 3 = aceptable; 4 = bueno; 5 = excelente.

## 1. Calificaciones

| Criterio | Adrián Parajeles | José Julián Rojas | Sebastián Rojas |
|---|:---:|:---:|:---:|
| Aporte técnico en su experimento | 4 | 5 | 5 |
| Participación en E1 y E6 (trabajo de todos) | 5 | 5 | 5 |
| Trabajo en equipo y comunicación | 5 | 5 | 5 |
| Calidad y reproducibilidad de lo entregado (scripts, bitácora, análisis) | 5 | 5 | 5 |
| Cumplimiento de plazos | 5 | 5 | 5 |
| **Calificación global** | **5** | **5** | **5** |

## 2. Justificación

**Adrián Parajeles (E2).** Escribió `run_e2.sh` y `parse_e2.py` y corrió el barrido completo de ancho y ROB (24 corridas). Identificó cómo el recurso que se llena pasa del ROB a la cola de cargas y luego a la cola de emisión, y agregó una corrida de control con LQ = 128 que descartó su primera hipótesis. Integró su rama en `main` y entregó su AC1/AC2 y su bitácora.

**José Julián Rojas (E3).** Escribió `gemm_sve.c` con intrínsecos SVE y confirmó la vectorización con el desensamblado. Resolvió la falla de VL = 1024 repitiendo las pruebas con líneas de 128 B en igualdad de condiciones, y dejó el análisis de speedup con sus límites. Entregó su AC1/AC2, su bitácora y su AC4.

**Sebastián Rojas (E5 y E1).** Hizo E5 completo: el microbenchmark de falso compartido, las 18 corridas con Ruby, los gráficos y el análisis. Leyendo el código de MOESI encontró los estados `M_W` y `MM_W` que explican por qué hace menos fallos que MESI. También reprodujo E1 para validar el entorno y migró su trabajo al entorno común del grupo. Entregó su AC1/AC2, su bitácora, su AC4 y su coevaluación.

## 3. Mi propio aporte

Compilé gem5 v26 para MESI y MOESI, publiqué la imagen de Docker `crosa21/gem5-arqui:v26`, armé el repositorio que usa el grupo y escribí la guía de instalación. Hice E1 y E4 (OpenMP, 1 a 8 núcleos y fracción serial con Amdahl), verifiqué el valor atípico de E2 con una corrida de control (LQ = 16) y desarrollé E6 (`gemm_omp_sve.c`, `run_e6.sh`, 11 configuraciones). También preparé la plantilla del AC1/AC2 y participé en el informe IEEE, la presentación y el guion del video.

**Calificación global de mi aporte:** 5

## 4. Comentarios

Los tres compañeros cumplieron con su experimento y sus entregables, y respondieron cuando el grupo los necesitó. Trabajar con un entorno y un repositorio comunes facilitó integrar los resultados en E6 y en el informe.
