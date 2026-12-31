#!/data/data/com.termux/files/usr/bin/bash

cd ~/proyecto-monetizado

while true; do
    echo "========================================"
    echo "Iniciando ciclo: $(date)"
    
    python generador.py
    
    git add .
    git commit -m "Nuevo articulo: $(date '+%Y-%m-%d %H:%M')"
    git push origin main
    
    echo "Ciclo completado. Esperando 3 horas..."
    sleep 10800
done
