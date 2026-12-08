#!/usr/bin/env bash
# Compila os benchmarks e roda as 8 simulacoes (2 programas x 4 configuracoes).
# Uso (dentro da pasta do gem5, depois de make_configs.sh):
#   bash /caminho/para/scripts/run_all.sh /caminho/para/benchmarks /caminho/para/saida
set -euo pipefail

BENCH_DIR="${1:?informe a pasta benchmarks}"
OUT_DIR="${2:?informe a pasta de saida}"
GEM5="build/X86/gem5.opt"

mkdir -p "$OUT_DIR/bin"
gcc "$BENCH_DIR/insertion.c" -o "$OUT_DIR/bin/insertion" -static
g++ -std=c++11 "$BENCH_DIR/fft.cpp" -o "$OUT_DIR/bin/fft" -static

for prog in insertion fft; do
  for cfg in comum l1_64kb l1_4vias l2_2mb; do
    echo "=== $prog / $cfg"
    "$GEM5" -d "$OUT_DIR/${prog}_${cfg}" \
      "configs/cfg_${cfg}/single_thread_sim.py" -c "$OUT_DIR/bin/$prog"
  done
done
