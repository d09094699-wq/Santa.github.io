#!/data/data/com.termux/files/usr/bin/bash

cd ~/proyecto-monetizado

while true; do
    echo "========================================"
    echo "Iniciando ciclo: $(date)"
    
    python generador.py
    
    git add .
    git commit -m "Nuevo articulo: $(date '+%Y-%m-%d %H:%M')"
    git push origin main
    
    echo "Esperando 45s a que GitHub publique el enlace..."
    sleep 45
    python telegram_sender.py
    
    echo "Ciclo completado. Esperando 3 horas..."
    sleep 10800
done
