# Arquitecturas paralelas para GEMM en gem5

Proyecto 2 de Arquitectura de Computadoras I (EL4314, TEC).

Repositorio: https://github.com/crosa18/Proyecto_Gem5

Se evalúan en gem5 (modo SE, ARMv8 + SVE) núcleos superescalares, extensiones vectoriales, multiprocesadores y protocolos de coherencia para la multiplicación de matrices densas C = A x B en precisión simple. La pregunta central es qué combinación de núcleos, ancho superescalar, longitud vectorial y protocolo de coherencia minimiza el tiempo de ejecución de GEMM con un presupuesto de 32 unidades de costo.

    Costo = N_nucleos x (W_issue / 2 + VL / 128)

> [!CAUTION]
> **🔴 AVISO PARA EL PROFESOR: INCORPORACIÓN DE CRISTIAN ROSA RODAS A ESTE GRUPO**
>
> **Cristian Rosa Rodas es el cuarto integrante de este grupo y trabajó con nosotros durante todo el proyecto. No pertenece a su grupo anterior.**
>
> Al inicio el grupo estaba formado por tres integrantes (Adrian Parajeles, Jose Julian Rojas y Sebastián Rojas). Cristian estaba trabajando solo, así que lo incorporamos al grupo. Su trabajo previo (el entorno Docker con gem5 v26, este repositorio y el experimento E1) pasó a ser la base común de los cuatro. Por eso el repositorio está a nombre de su cuenta (`crosa18`).
>
> Su aporte y su coevaluación están en este repositorio, igual que los del resto del grupo (ver "Documentación entregada").

## Integrantes

| Integrante | Experimento a cargo |
|---|---|
| Adrian Enrique Parajeles Alvarado | E2 |
| Jose Julian Rojas Hernandez | E3 |
| Cristian Rosa Rodas | E4 |
| Sebastián Rojas Arias | E5 |

E1 y E6 se realizaron en conjunto.

## Resultado principal

La configuración recomendada es **8 núcleos O3, ancho 4 y VL de 256 bits (costo 32)**: ejecuta GEMM con N = 128 en 63.3 µs (66.2 GFLOP/s). El detalle está en `report/e6_analisis_resultados.md`.

## Documentación entregada

| Entregable | Ubicación |
|---|---|
| Informe técnico (formato IEEE) | [`informe/informe_gem5_gemm.pdf`](informe/informe_gem5_gemm.pdf) |
| Video del proyecto (YouTube, no listado) | https://youtu.be/wkUaQshNPd0 |
| Análisis de cada experimento (E1 a E6) | `report/e1_analisis_resultados.md` ... `report/e6_analisis_resultados.md` |
| Planes de aprendizaje y fichas de vigilancia (AC1/AC2) | [`report/ac1_ac2/`](report/ac1_ac2/) |
| Bitácoras individuales (AC3) | [`report/ac3 bitacoras/`](report/ac3%20bitacoras/) |
| Reflexiones individuales (AC4) | [`report/ac4 Reflexiones/`](report/ac4%20Reflexiones/) |
| Coevaluaciones individuales | [`report/coevaluacion/`](report/coevaluacion/) |

Archivos por integrante:

| Integrante | Bitácora | Reflexión AC4 | Coevaluación |
|---|---|---|---|
| Adrian Parajeles | [bitacora_adrian_parajeles.md](report/ac3%20bitacoras/bitacora_adrian_parajeles.md) | [AC4_Reflexion_Adrian_Parajeles.pdf](report/ac4%20Reflexiones/AC4_Reflexion_Adrian_Parajeles.pdf) | [Coevaluacion_Adrian_Parajeles.md](report/coevaluacion/Coevaluacion_Adrian_Parajeles.md) |
| Jose Julian Rojas | [bitacora_jose_julian.md](report/ac3%20bitacoras/bitacora_jose_julian.md) | [AC4_Reflexion_Jose_Julian.md](report/ac4%20Reflexiones/AC4_Reflexion_Jose_Julian.md) | [Coevaluacion_Jose_Julian.md](report/coevaluacion/Coevaluacion_Jose_Julian.md) |
| Cristian Rosa | [bitacora_cristian_rosa.md](report/ac3%20bitacoras/bitacora_cristian_rosa.md) | [AC4_Reflexion_Cristian_Rosa.md](report/ac4%20Reflexiones/AC4_Reflexion_Cristian_Rosa.md) | [Coevaluacion_Cristian_Rosa.md](report/coevaluacion/Coevaluacion_Cristian_Rosa.md) |
| Sebastián Rojas | [bitacora_sebastian_rojas.md](report/ac3%20bitacoras/bitacora_sebastian_rojas.md) | [AC4_Reflexion_Sebastian_Rojas.md](report/ac4%20Reflexiones/AC4_Reflexion_Sebastian_Rojas.md) | [Coevaluacion_Sebastian_Rojas.md](report/coevaluacion/Coevaluacion_Sebastian_Rojas.md) |

## Estructura del repositorio

```
Proyecto_Gem5/
├─ docker/       Dockerfile de la imagen (gem5 con MESI y MOESI, libm5 y compilador cruzado)
├─ src/          gemm_scalar.c, gemm_sve.c, gemm_omp.c, gemm_omp_sve.c, false_sharing.c
├─ configs/      configuraciones de gem5
├─ scripts/      gem5docker.sh, run_e1.sh ... run_e6.sh, parse_stats.py y scripts de gráficos
├─ results/      salidas de gem5 por corrida (stats.txt, config.ini, salida.log) + CSV y gráficos
├─ informe/      informe IEEE en PDF
└─ report/       análisis por experimento, AC1/AC2, bitácoras e informe IEEE
   ├─ e1_analisis_resultados.md ... e6_analisis_resultados.md
   ├─ ac1_ac2/              planes de aprendizaje y fichas de vigilancia
   ├─ ac3 bitacoras/        bitácoras individuales
   ├─ ac4 Reflexiones/      reflexiones individuales
   └─ coevaluacion/         coevaluaciones individuales
```

Contenido de `results/`:

| Carpeta | Contenido |
|---|---|
| `e1/` | 6 corridas (TimingSimple, Minor y O3 con N = 64 y 128) y `e1.csv` |
| `e2/` | 24 corridas (ancho 1, 2, 4 y 8, ROB de 32, 64 y 192, N = 64 y 128) y `e2.csv` |
| `e2b/` | corridas adicionales de E2 con N = 64 y su `e2.csv` |
| `e2_check/`, `e2_lq16/` | pruebas de verificación de E2 (una corrida de control y cola de cargas de 16 entradas) |
| `e3/` | escalar y SVE de 128 a 1024 bits con N = 64 y 128, `e3_cl128.csv` |
| `e4/` | 1, 2, 4 y 8 núcleos con N = 64 y 128, `e4.csv` y `e4_resumen.csv` |
| `e5/fs/` | microbenchmark de falsa compartición, MESI y MOESI, 2, 4 y 8 hilos, con y sin relleno |
| `e5/gemm/` | GEMM con MESI y MOESI, 2, 4 y 8 núcleos |
| `e5/` | `e5.csv` y `e5_ruby_detalle.csv` (mensajes y transiciones de Ruby) |
| `e6/` | 11 configuraciones bajo el presupuesto de 32, `e6.csv` y `e6_tabla.csv` |

## Versión de gem5

gem5 v26.0.0.0 (rama `stable`), commit `fed0e07e93`. Todo el grupo usa esta versión a través de la imagen de Docker.

## Entorno de trabajo (Docker)

Todo se ejecuta dentro de la imagen `crosa21/gem5-arqui:v26`, que trae gem5 compilado para ARM con los dos protocolos de coherencia, libm5 y el compilador cruzado. Nadie tiene que compilar gem5. La imagen se construye con `docker/Dockerfile`, que copia un gem5 ya compilado a `/opt/gem5`.

Variables definidas dentro del contenedor:

| Variable | Valor |
|---|---|
| `GEM5_MESI` | `/opt/gem5/build/ARM_MESI/gem5.opt` (MESI_Two_Level) |
| `GEM5_MOESI` | `/opt/gem5/build/ARM_MOESI/gem5.opt` (MOESI_CMP_directory) |
| `SE` | `/opt/gem5/configs/deprecated/example/se.py` |
| `M5INC` | `/opt/gem5/include` |
| `M5LIB` | `/opt/gem5/util/m5/build/arm64/out` (aquí está `libm5.a`) |

Otros datos del entorno:

- Compilador cruzado: `aarch64-linux-gnu-gcc` 15.2 (Ubuntu 26.04)
- CPUs: `ArmTimingSimpleCPU`, `ArmMinorCPU`, `ArmO3CPU`
- Cachés por defecto de `se.py`: L1D de 64 KB y L2 compartida de 2 MB, líneas de 64 B
- Incluye `python3-pandas` y `python3-matplotlib` para los scripts de análisis

### 1. Instalar Docker

En Ubuntu o WSL:

```bash
sudo apt update
sudo apt install -y docker.io
sudo usermod -aG docker $USER
```

Después ejecutar `exit`, en PowerShell `wsl --shutdown` y volver a abrir Ubuntu. En Windows sin WSL o en Mac se puede usar Docker Desktop (en Mac con chip Apple la imagen corre emulada y es mucho más lenta).

Probar que funciona:

```bash
docker run hello-world
```

Debe aparecer "Hello from Docker!". Si dice que no se puede conectar al daemon, ejecutar `sudo service docker start` y repetir.

### 2. Descargar la imagen

```bash
docker pull crosa21/gem5-arqui:v26
```

### 3. Entrar al contenedor

Desde la raíz del repositorio:

```bash
./scripts/gem5docker.sh
```

El script monta el repositorio en `/work` y ejecuta el contenedor con el usuario propio, de modo que los archivos generados no quedan a nombre de `root`. El prompt cambia a algo como `ubuntu@abc123:/work$`. Para salir: `exit`.

También se puede ejecutar un comando sin entrar al contenedor:

```bash
./scripts/gem5docker.sh bash scripts/run_e1.sh
```

Para usar otra imagen se define `GEM5_IMAGE` antes de llamar al script.

## Verificar la instalación

Pruebas dentro del contenedor.

### A. Versión y herramientas

```bash
$GEM5_MESI --version
ls -lh $GEM5_MESI $GEM5_MOESI
ls $M5LIB
aarch64-linux-gnu-gcc --version
```

Debe mostrar `gem5 version 26.0.0.0`, los dos binarios `gem5.opt`, `libm5.a` y la versión del compilador.

### B. Nombres de CPU

```bash
$GEM5_MESI $SE --list-cpu-types
```

Debe listar `ArmTimingSimpleCPU`, `ArmMinorCPU` y `ArmO3CPU`.

### C. Un programa en modo SE

```bash
aarch64-linux-gnu-gcc -O2 -static -I$M5INC src/gemm_scalar.c -o src/gemm_scalar -L$M5LIB -lm5 -lm
$GEM5_MESI -d /tmp/prueba_se $SE --cpu-type=ArmTimingSimpleCPU --caches -c src/gemm_scalar -o 16
grep -E "simSeconds|simInsts" /tmp/prueba_se/stats.txt
```

Debe imprimir `-> OK`, el mensaje `Exiting @ tick ... because exiting with last active thread context` y los valores de `simSeconds` y `simInsts`.

### D. Ruby con los dos protocolos

```bash
$GEM5_MESI -d /tmp/prueba_mesi $SE -n 2 --ruby --cpu-type=ArmTimingSimpleCPU -c src/gemm_scalar -o 16
$GEM5_MOESI -d /tmp/prueba_moesi $SE -n 2 --ruby --cpu-type=ArmTimingSimpleCPU -c src/gemm_scalar -o 16
```

Cada una debe terminar con el mismo mensaje final.

## Compilación de los programas

Todos se compilan de forma estática para AArch64 y se enlazan con libm5, que delimita la región de interés (ROI) con `m5_reset_stats()` y `m5_dump_stats()`. Las estadísticas que se analizan son solo las del primer bloque de `stats.txt` (la ROI).

| Programa | Uso | Compilación |
|---|---|---|
| `gemm_scalar.c` | E1, E2 | `-O2 -fno-tree-vectorize` |
| `gemm_sve.c` | E3 | `-O3 -march=armv8-a+sve` |
| `gemm_omp.c` | E4, E5 | `-O2 -fno-tree-vectorize -fopenmp` |
| `gemm_omp_sve.c` | E6 | `-O3 -march=armv8-a+sve -fopenmp` |
| `false_sharing.c` | E5 | `-O2 -pthread` |

Ejemplo:

```bash
aarch64-linux-gnu-gcc -O2 -fno-tree-vectorize -static -I$M5INC src/gemm_scalar.c -o src/gemm_scalar -L$M5LIB -lm5 -lm
$GEM5_MESI -d results/<carpeta> $SE --cpu-type=ArmO3CPU --caches --l2cache -c src/gemm_scalar -o 128
```

Argumentos de los programas: `gemm_scalar` y `gemm_sve` reciben `N`; `gemm_omp` y `gemm_omp_sve` reciben `"N HILOS"`; `false_sharing` recibe `"HILOS pad|nopad [iteraciones]"`.

Para comprobar el resultado en el equipo nativo (sin gem5) se compila con `-DNATIVE`:

```bash
gcc -O2 -fopenmp -DNATIVE src/gemm_omp.c -o /tmp/gemm_native -lm
/tmp/gemm_native 16 4
```

Al compilar con OpenMP estático aparece un aviso sobre `dlopen` en `libgomp.a`; es normal y no afecta.

## Parámetros de gem5 v26 utilizados

| Parámetro | Uso |
|---|---|
| `--param "system.cpu[:].issueWidth=W"` (y `fetch`, `decode`, `rename`, `dispatch`, `wb`, `commit`, `squash`) | Ancho del núcleo O3, igual en todas las etapas |
| `--param "system.cpu[:].numROBEntries=R"` | Tamaño del ROB (E2) |
| `--param "system.cpu[:].LQEntries=L"` | Tamaño de la cola de cargas (pruebas de E2) |
| `--param "system.cpu[:].isa[:].sve_vl_se=K"` | Longitud vectorial SVE = K x 128 bits |
| `--param "system.cpu[:].forwardComSize=16"` y `backComSize=16` | Colas internas del simulador; evitan el aborto por `TimeBuffer` con anchos pequeños. No modifican la microarquitectura |
| `-n P` | Número de núcleos |

## Cómo reproducir los experimentos

Cada experimento tiene su script. Todos se ejecutan desde la raíz del repositorio, verifican el resultado de cada corrida y escriben en `results/eX/`.

| Exp. | Comando | Genera |
|---|---|---|
| E1 | `./scripts/gem5docker.sh bash scripts/run_e1.sh` | 6 corridas, `e1.csv`, `e1_ipc.png` |
| E2 | `./scripts/gem5docker.sh bash scripts/run_e2.sh` y luego `./scripts/gem5docker.sh python3 scripts/parse_e2.py` | 24 corridas, `e2.csv`, `e2_ipc.png` |
| E3 | `./scripts/gem5docker.sh bash scripts/run_e3.sh 64`, lo mismo con `128`, y luego `./scripts/gem5docker.sh python3 scripts/analizar_e3.py` | Escalar + SVE de 128 a 1024 bits, `e3_cl128.csv`, `e3_speedup_cl128.svg` |
| E4 | `./scripts/gem5docker.sh bash scripts/run_e4.sh` | 8 corridas, `e4.csv`, `e4_resumen.csv`, `e4_speedup.pdf` |
| E5 | `./scripts/gem5docker.sh bash scripts/run_e5.sh` y luego `./scripts/gem5docker.sh python3 scripts/plot_e5.py` | 18 corridas, `e5.csv`, gráficos |
| E6 | `./scripts/gem5docker.sh bash scripts/run_e6.sh` | 11 configuraciones, `e6.csv`, `e6_tabla.csv`, `e6_resultados.pdf` |

Notas:

- `run_e2.sh` acepta variables para correr un subconjunto, por ejemplo: `./scripts/gem5docker.sh env OUT=results/e2_lq16 LQ=16 ANCHOS="1 2 8" ROBS="192" TAMANOS="64" bash scripts/run_e2.sh`. Así se generaron las pruebas de verificación `results/e2_check/` y `results/e2_lq16/`.
- E3 usa `ArmTimingSimpleCPU`, sin L2 y con líneas de 128 B (ver `report/e3_analisis_resultados.md`); sus resultados no se comparan directamente con los de O3.
- `scripts/parse_stats.py` convierte los `stats.txt` en CSV tomando solo el bloque de la ROI. `scripts/parse_e5.py` y `scripts/ruby_stats.sh` hacen lo mismo para E5 y extraen los contadores de Ruby.
- Los gráficos de E1, E4 y E6 se regeneran con `scripts/plot_e1.py`, `scripts/plot_e4.py` y `scripts/plot_e6.py`.
- gem5 es determinista: repetir un script produce los mismos ciclos.

## Análisis de resultados

| Experimento | Documento |
|---|---|
| E1: línea base de un núcleo | `report/e1_analisis_resultados.md` |
| E2: arquitectura superescalar | `report/e2_analisis_resultados.md` |
| E3: extensiones vectoriales SVE | `report/e3_analisis_resultados.md` |
| E4: multiprocesador | `report/e4_analisis_resultados.md` |
| E5: coherencia de memoria | `report/e5_analisis_resultados.md` |
| E6: exploración bajo presupuesto | `report/e6_analisis_resultados.md` |

Aprendizaje continuo: `report/ac1_ac2/` (planes de aprendizaje y fichas de vigilancia) y `report/ac3 bitacoras/` (bitácoras individuales).

El resumen de todo el trabajo está en el informe (`informe/informe_gem5_gemm.pdf`) y en el video: https://youtu.be/wkUaQshNPd0