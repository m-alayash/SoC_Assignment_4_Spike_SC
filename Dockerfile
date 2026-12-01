
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    ca-certificates \
    autoconf \
    automake \
    libtool \
    pkg-config \
    device-tree-compiler \
    libboost-regex-dev \
    libboost-system-dev \
    libboost-filesystem-dev \
    libsystemc-dev \
    gcc-riscv64-linux-gnu \
    g++-riscv64-linux-gnu \
    binutils-riscv64-linux-gnu \
    python3 \
    python3-numpy \
    python3-matplotlib \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt

RUN git clone https://github.com/riscv-software-src/riscv-isa-sim.git \
    && cd riscv-isa-sim \
    && git checkout 7df94dc089650d157b48cfb2f6bf935166fc6124 \
    && git submodule update --init --recursive

RUN git clone https://github.com/riscv-software-src/riscv-pk.git \
    && cd riscv-pk \
    && git checkout 9c61d29846d8521d9487a57739330f9682d5b542

WORKDIR /app

COPY patches/ /app/patches/
COPY src/ /app/src/
COPY benchmarks/ /app/benchmarks/
COPY scripts/ /app/scripts/

# SystemC integration modifications
RUN cd /opt/riscv-isa-sim \
    && git apply /app/patches/spike_systemc.patch \
    && git apply /app/patches/spike_cache_logger.patch \
    && git apply /app/patches/spike_entrypoint.patch

# Build Spike with the SystemC integration enabled
WORKDIR /opt/riscv-isa-sim

RUN mkdir build \
    && cd build \
    && ../configure --prefix=/usr/local \
    && make -j4 libriscv.so spike.o \
       CXXFLAGS="-O0 -g -fPIC -DSYSTEMC_INTEGRATION"

# Build RISC-V Proxy Kernel
WORKDIR /opt/riscv-pk

RUN mkdir build \
    && cd build \
    && ../configure \
       --host=riscv64-linux-gnu \
       --prefix=/opt/riscv-pk-install \
       --with-arch=rv64gc \
       --with-abi=lp64d \
    && make -j4 \
    && make install

# Build the MESS-derived RISC-V-64 workload
WORKDIR /app/benchmarks/mess

RUN riscv64-linux-gnu-g++ \
    -std=c++17 -O0 -static \
    -march=rv64gc -mabi=lp64d \
    -DARRAY_ELEMS=1024 \
    -DITERS=100 \
    -DCACHE_LINE=64 \
    ptr_chase_spike.cpp -o ptr_chase_rv64

# Link Spike and SystemC into one executable.
WORKDIR /app

RUN g++ -std=c++17 -O0 -g -rdynamic \
    src/main.cpp \
    src/systemc_bridge.cpp \
    src/cache_logger.cpp \
    /opt/riscv-isa-sim/build/spike.o \
    -L/opt/riscv-isa-sim/build \
    -Wl,-rpath,/opt/riscv-isa-sim/build \
    -Wl,--start-group \
    -lriscv -lfesvr -ldisasm -lsoftfloat -lfdt \
    -Wl,--end-group \
    -lsystemc -lboost_regex -lboost_system \
    -lboost_filesystem -lpthread -ldl \
    -o spike_systemc

COPY scripts/run.sh /app/scripts/run.sh

RUN chmod +x /app/scripts/run.sh

CMD ["/app/scripts/run.sh"]
