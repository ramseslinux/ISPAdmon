#!/bin/bash

LOG="/var/log/isp-verificar-vencidos.log"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Ejecutando verificación..." >> "$LOG"

curl -sS --max-time 30 \
  -X POST \
  http://127.0.0.1:8000/pagos/verificar-vencidos \
  >> "$LOG" 2>&1

echo "" >> "$LOG"
