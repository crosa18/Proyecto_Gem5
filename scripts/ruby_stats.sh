#!/usr/bin/env bash
# Muestra las estadisticas de Ruby de una corrida (primer bloque de stats.txt)
# para elegir los nombres que usa parse_e5.py. Uso: scripts/ruby_stats.sh <carpeta>
f="$1/stats.txt"
awk '/End Simulation Statistics/{exit} {print}' "$f" \
  | grep -iE "msg_count|L1Cache_Controller|latency|Inv" \
  | awk '$2 != 0' | head -${LINEAS:-80}
