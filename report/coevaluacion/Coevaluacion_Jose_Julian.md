# Coevaluación del grupo

**Evaluador:** José Julián Rojas Hernández · Carné 2022437754\
**Curso:** EL4314 — Arquitectura de Computadoras I\
**Proyecto 2:** Arquitecturas paralelas para la multiplicación de matrices en gem5

**Escala:** 1 = deficiente; 2 = insuficiente; 3 = aceptable; 4 = bueno; 5 = excelente.

## 1. Calificaciones

| Criterio | Adrián Parajeles | Cristian Rosa | Sebastián Rojas |
|---|:---:|:---:|:---:|
| Aporte técnico en su experimento | 5 | 5 | 5 |
| Participación en E1 y E6 (trabajo de todos) | 5 | 5 | 5 |
| Trabajo en equipo y comunicación | 5 | 5 | 5 |
| Calidad y reproducibilidad de lo entregado (scripts, bitácora, análisis) | 5 | 5 | 5 |
| Cumplimiento de plazos | 5 | 5 | 5 |
| **Calificación global** | **5** | **5** | **5** |

## 2. Justificación

**Adrián Parajeles (E2).** Desarrolló los scripts `run_e2.sh` y `parse_e2.py`, realizó el barrido de ancho de emisión y tamaño del ROB y analizó los factores que limitaban el IPC. También hizo corridas de control para comprobar sus hipótesis y documentó los resultados. Su trabajo aportó información para seleccionar las configuraciones del experimento integrado E6, y mantuvo sus entregables organizados en el repositorio.

**Cristian Rosa (E1, E4, E6 e infraestructura).** Preparó el entorno común de gem5 v26 y Docker, así como la guía de instalación, lo que facilitó que el grupo trabajara bajo condiciones consistentes. Desarrolló la línea base E1, el experimento de multiprocesamiento E4 y la integración E6 con once configuraciones. Además, colaboró con la organización del repositorio, la verificación de resultados y la preparación del informe y la presentación.

**Sebastián Rojas (E5 y apoyo en E1).** Implementó y evaluó el microbenchmark de falso compartido, realizó dieciocho corridas con Ruby y comparó los protocolos MESI y MOESI. Su análisis incluyó la revisión de estados internos del protocolo para interpretar las diferencias observadas. También reprodujo pruebas de E1 para validar el entorno y aportó resultados de coherencia útiles para la decisión de arquitectura de E6.

## 3. Mi propio aporte

Mi responsabilidad principal fue el experimento E3, dedicado a las extensiones vectoriales ARM SVE. Implementé `gemm_sve.c` con intrínsecos SVE y verifiqué las instrucciones generadas mediante desensamblado. Preparé `run_e3.sh` para automatizar las simulaciones y `analizar_e3.py` para procesar las métricas y generar comparaciones. Durante las pruebas resolví un problema de configuración de caché y repetí las corridas bajo condiciones uniformes. Documenté aceleraciones máximas de 14.802 veces para N = 64 y 8.731 veces para N = 128, y compartí los resultados para la integración del análisis grupal. También completé AC1, AC2, AC3 y AC4 y participé en la preparación de la exposición de E3 y E6.

**Calificación global de mi aporte:** 5

## 4. Comentarios

Considero que los tres compañeros cumplieron con sus responsabilidades y contribuyeron a que el proyecto avanzara de forma coordinada. La distribución de experimentos permitió profundizar en temas distintos, mientras que el entorno compartido, la documentación y las revisiones de resultados facilitaron la integración. Por estas razones considero justa una calificación global de 5 para cada uno.
