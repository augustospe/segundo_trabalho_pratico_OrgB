#!/usr/bin/env bash
# Extrai as metricas de interesse de cada stats.txt para um CSV.
# Uso: bash scripts/extract_results.sh /caminho/para/saida > results/results.csv
set -euo pipefail

OUT_DIR="${1:?informe a pasta de saida das simulacoes}"

get () { awk -v k="$1" '$1 == k { print $2; exit }' "$2"; }

echo "benchmark,config,ipc,sim_ticks,sim_insts,dcache_miss_rate,l2_miss_rate"
for d in "$OUT_DIR"/*_*/; do
  name="$(basename "$d")"
  prog="${name%%_*}"
  cfg="${name#*_}"
  s="$d/stats.txt"
  [ -f "$s" ] || continue
  echo "$prog,$cfg,$(get system.cpu.ipc "$s"),$(get sim_ticks "$s"),$(get sim_insts "$s"),$(get system.cpu.dcache.overall_miss_rate::total "$s"),$(get system.cpu.l2cache.overall_miss_rate::total "$s")"
done
