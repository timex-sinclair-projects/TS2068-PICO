# Use a base image with necessary build tools
FROM ubuntu:22.04

# Set up dependencies and environment
RUN apt-get update && apt-get install -y \
    git \
    build-essential \
    cmake \
    gcc-arm-none-eabi \
    libnewlib-arm-none-eabi \
    python3 \
    && rm -rf /var/lib/apt/lists/*

# Clone MicroPython repository
RUN git clone --depth 1 --branch v1.20.0 https://github.com/micropython/micropython.git

# Copy a .py file to submodules (replace yourfile.py with your actual file's name)
COPY src/mpconfig_upg.h /micropython/py/mpconfig.h
COPY src/upgrade.py /micropython/ports/rp2/modules/tspico.py
COPY src/sdcard.py /micropython/ports/rp2/modules/sdcard.py

# Build mpy-cross
WORKDIR /micropython
RUN make -C mpy-cross 

# Build MicroPython with submodules
WORKDIR /micropython/ports/rp2
RUN make submodules && make clean && make