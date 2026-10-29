FROM ubuntu:26.04
ENV DEBIAN_FRONTEND=noninteractive

# Librerias que gem5.opt necesita en tiempo de ejecucion + herramientas del proyecto
RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 libpython3-dev zlib1g-dev libzstd-dev libprotobuf-dev \
      libgoogle-perftools-dev libhdf5-dev libpng-dev libelf-dev libcapstone-dev \
      build-essential gcc-aarch64-linux-gnu g++-aarch64-linux-gnu \
      python3-pandas python3-matplotlib git file \
    && rm -rf /var/lib/apt/lists/*

COPY gem5 /opt/gem5

ENV GEM5=/opt/gem5 \
    GEM5_MESI=/opt/gem5/build/ARM_MESI/gem5.opt \
    GEM5_MOESI=/opt/gem5/build/ARM_MOESI/gem5.opt \
    SE=/opt/gem5/configs/deprecated/example/se.py \
    M5INC=/opt/gem5/include \
    M5LIB=/opt/gem5/util/m5/build/arm64/out

WORKDIR /work
CMD ["bash"]
