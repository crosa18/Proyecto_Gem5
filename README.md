# Arquitecturas paralelas para GEMM en gem5

Proyecto 2 de Arquitectura de Computadoras (EL4314, TEC).

Se evalúan en gem5 (modo SE, ARMv8 + SVE) núcleos superescalares, extensiones vectoriales, multiprocesadores y protocolos de coherencia para la multiplicación de matrices densas C = A x B en precisión simple. La pregunta central es qué combinación de núcleos, ancho superescalar, longitud vectorial y protocolo de coherencia minimiza el tiempo de ejecución de GEMM con un presupuesto de 32 unidades de costo.

    Costo = N_nucleos x (W_issue / 2 + VL / 128)

## Integrantes

- Adrian Enrique Parajeles Alvarado
- Sebastián Rojas Arias
- Jose Julian Rojas Hernandez
- Cristian Rosa Rodas

## Estructura del repositorio

```
Proyecto_Gem5/
├─ docker/    Dockerfile de la imagen (gem5 con MESI y MOESI, libm5 y compilador cruzado)
├─ src/       programas en C (gemm_scalar.c, gemm_sve.c, gemm_omp.c, false_sharing.c)
├─ configs/   scripts de configuración de gem5
├─ scripts/   gem5docker.sh, run_e1.sh ... run_e6.sh, parse_stats.py, plot_e1.py
├─ results/   salidas de gem5 por corrida + CSV
└─ report/    informe IEEE
```

## Versión de gem5

gem5 v26.0.0.0 (rama `stable`), commit `fed0e07e93`. Todo el grupo usa esta versión a través de la imagen de Docker.

## Entorno de trabajo (Docker)

Todo se ejecuta dentro de la imagen `crosa21/gem5-arqui:v26`, que ya trae gem5 compilado para ARM con los dos protocolos de coherencia, libm5 y el compilador cruzado. Así nadie tiene que compilar gem5. La imagen se construye con `docker/Dockerfile`, que copia un gem5 ya compilado a `/opt/gem5`.

Dentro del contenedor están definidas estas variables:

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
- La imagen incluye `python3-pandas` y `python3-matplotlib` para los scripts de análisis

### 1. Instalar Docker

En Ubuntu o WSL:

```bash
sudo apt update
sudo apt install -y docker.io
sudo usermod -aG docker $USER
```

Después ejecutar `exit`, en PowerShell `wsl --shutdown` y volver a abrir Ubuntu. En Windows sin WSL o en Mac se puede usar Docker Desktop.

Probar que funciona:

```bash
docker run hello-world
```

Debe aparecer "Hello from Docker!". Si dice que no se puede conectar al daemon, ejecutar `sudo service docker start` y repetir la prueba.

### 2. Descargar la imagen

```bash
docker pull crosa21/gem5-arqui:v26
```

### 3. Entrar al contenedor

Desde la raíz del repositorio:

```bash
./scripts/gem5docker.sh
```

El script monta el repositorio en `/work` dentro del contenedor, así que lo que se guarde ahí queda en la carpeta del repo. El prompt cambia a algo como `I have no name!@abc123:/work$`. Para salir: `exit`.

También se puede ejecutar un solo comando sin entrar al contenedor:

```bash
./scripts/gem5docker.sh scripts/run_e1.sh
```

Si se quiere usar otra imagen, se define `GEM5_IMAGE` antes de llamar al script.

## Verificar la instalación

Cada integrante debe hacer estas pruebas dentro del contenedor.

### A. Versión y herramientas

```bash
$GEM5_MESI --version
ls -lh $GEM5_MESI $GEM5_MOESI
ls $M5LIB
aarch64-linux-gnu-gcc --version
```

Debe mostrar algo como `gem5 version 26.0.0.0`, los dos binarios `gem5.opt`, `libm5.a` en la carpeta de libm5 y la versión del compilador.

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

Debe imprimir una línea con `-> OK` (el resultado de GEMM coincide con la referencia), el mensaje final `Exiting @ tick ... because exiting with last active thread context` y los valores de `simSeconds` y `simInsts`.

### D. Ruby con los dos protocolos (lo necesita E5)

```bash
$GEM5_MESI -d /tmp/prueba_mesi $SE -n 2 --ruby --cpu-type=ArmTimingSimpleCPU -c src/gemm_scalar -o 16
$GEM5_MOESI -d /tmp/prueba_moesi $SE -n 2 --ruby --cpu-type=ArmTimingSimpleCPU -c src/gemm_scalar -o 16
```

Cada una debe terminar con el mismo mensaje final (el `-> OK` puede salir dos veces, una por núcleo). Si alguna falla, mandar las últimas líneas del error al grupo.

## Compilar y ejecutar un programa

Dentro del contenedor, los programas se compilan de forma estática para AArch64 y se enlazan con libm5 para delimitar la región de interés con `m5_reset_stats()` y `m5_dump_stats()`:

```bash
aarch64-linux-gnu-gcc -O2 -fno-tree-vectorize -static -I$M5INC src/gemm_scalar.c -o src/gemm_scalar -L$M5LIB -lm5 -lm
$GEM5_MESI -d results/<carpeta> $SE --cpu-type=ArmO3CPU --caches --l2cache -c src/gemm_scalar -o 128
```

Para comprobar el resultado en el equipo nativo (sin gem5) se compila con `-DNATIVE`:

```bash
gcc -O2 -DNATIVE src/gemm_scalar.c -o src/gemm_native -lm
./src/gemm_native 16
```

Los comandos para SVE, OpenMP y false_sharing se documentarán aquí cuando estén validados. Los nombres de los parámetros de gem5 (anchos de emisión, ROB, longitud vectorial SVE, etc.) cambian entre versiones; se verificarán en v26.0.0.0 antes de E2 y E3.

## Cómo reproducir los experimentos

Cada experimento tiene un script `scripts/run_eX.sh` que compila, corre todas las configuraciones y genera el CSV y los gráficos. Por ahora está E1:

```bash
./scripts/gem5docker.sh scripts/run_e1.sh
```

Genera las 6 corridas en `results/e1/` (3 CPU x N = 64 y 128), el CSV `results/e1/e1.csv` y el gráfico `results/e1/e1_ipc.png`. `scripts/parse_stats.py` convierte los `stats.txt` en el CSV tomando solo la región de interés. El resto de los experimentos se agregará a medida que se hagan.

## Respaldo de la imagen (opcional)

```bash
docker save crosa21/gem5-arqui:v26 | gzip > gem5-arqui-v26.tar.gz     # guardar
docker load < gem5-arqui-v26.tar.gz                                    # restaurar
```

Los archivos `.tar.gz` están en el `.gitignore`, no se suben al repositorio.