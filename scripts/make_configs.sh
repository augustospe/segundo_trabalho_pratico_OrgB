#!/usr/bin/env bash
# Gera as 4 configuracoes usadas no trabalho a partir da configuracao base.
# Uso (dentro da pasta do gem5): bash /caminho/para/scripts/make_configs.sh /caminho/para/configs/base
set -euo pipefail

BASE="${1:?informe a pasta configs/base}"
DEST="configs"   # relativo a raiz do gem5

# Configuracao comum: 3 parametros diferentes da base
#   L1 assoc 4 -> 2 | L2 4MB -> 1MB | ROB 40 -> 64
rm -rf "$DEST/cfg_comum"
cp -r "$BASE" "$DEST/cfg_comum"
sed -i '0,/assoc = 4/s//assoc = 2/'            "$DEST/cfg_comum/O3System.py"
sed -i "s/size = '4MB'/size = '1MB'/"          "$DEST/cfg_comum/O3System.py"
sed -i 's/numROBEntries = 40/numROBEntries = 64/' "$DEST/cfg_comum/O3System.py"

# Variacoes: um parametro por vez a partir da configuracao comum
make_variant () {
    local name="$1" expr="$2"
    rm -rf "$DEST/cfg_$name"
    cp -r "$DEST/cfg_comum" "$DEST/cfg_$name"
    sed -i "$expr" "$DEST/cfg_$name/O3System.py"
}
make_variant l1_64kb  "s/size = '32kB'/size = '64kB'/"   # L1 32 KB -> 64 KB
make_variant l1_4vias '0,/assoc = 2/s//assoc = 4/'       # L1 2 -> 4 vias
make_variant l2_2mb   "s/size = '1MB'/size = '2MB'/"     # L2 1 MB -> 2 MB

grep -nE "size =|assoc =|numROBEntries =" "$DEST"/cfg_*/O3System.py
