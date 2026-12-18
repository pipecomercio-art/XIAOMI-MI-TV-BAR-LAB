# XIAOMI - MI TV BAR LAB (MDZ-18-DA)

Laboratorio de ingeniería inversa, recuperación y modernización de una unidad **Xiaomi TV Host (小米电视主机), modelo MDZ-18-DA**, con un objetivo práctico inmediato: reemplazar el audio Bluetooth (con desfase) entre un **Samsung The Frame 55"** y los parlantes de la Xiaomi por una conexión cableada sincronizada.

## Dos líneas de trabajo separadas

| Línea | Objetivo | Documento principal |
|---|---|---|
| **AUDIO** (prioridad 1) | Samsung → cable → Xiaomi → parlantes, sin Bluetooth y sin desfase | [docs/audio/AUDIO-INTEGRATION.md](docs/audio/AUDIO-INTEGRATION.md) |
| **LAB** (prioridad 2) | Diagnóstico, acceso, firmware, root, modernización y recovery | [ROADMAP.md](ROADMAP.md) |

La línea de audio **no depende** de root ni de firmware: se resuelve con hardware y configuración. La línea LAB no debe bloquear a la de audio.

## Estado actual

- **Audio funcionando** (óptico → DAC → AV in → Aux) y **volumen con el control del Samsung vía HDMI-CEC**.
- Estado completo y problemas abiertos: [docs/ESTADO-ACTUAL.md](docs/ESTADO-ACTUAL.md). CEC: [docs/cec/CEC-IMPOSTOR.md](docs/cec/CEC-IMPOSTOR.md).
- Nivel autorizado: **EXPERIMENTAL**, pero con diagnóstico de solo lectura primero.
- Ver [INVENTORY.md](INVENTORY.md) para hechos verificados vs. hipótesis.
- Ver [docs/PENDIENTES.md](docs/PENDIENTES.md) para lo que falta del usuario.

## Inicio rápido (diagnóstico solo lectura)

Requisitos en el computador: Python 3.8+ y Android Platform Tools (`adb`).

1. En la Xiaomi: *Ajustes → Acerca de → Modelo de producto*, pulsar OK repetidamente (5–7 veces) hasta activar modo desarrollador. Luego *Cuenta y seguridad → Depuración ADB → Permitir*. (Ruta típica de MIUI TV; verificar en esta unidad.)
2. Anotar la IP de la Xiaomi (Ajustes de red).
3. Ejecutar:

```bash
# Linux / macOS
./scripts/discovery/run_discovery.sh 192.168.1.50

# Windows (PowerShell)
.\scripts\discovery\run_discovery.ps1 192.168.1.50

# Directo con Python (cualquier SO)
python3 scripts/discovery/adb_discovery.py --connect 192.168.1.50
```

4. Aceptar el diálogo de autorización ADB en la pantalla de la Xiaomi.
5. El reporte queda en `diagnostics/reports/<fecha>_<serial>/` con `SUMMARY.md`, salidas crudas y `MANIFEST.json` con hashes SHA-256.

`--dry-run` muestra los comandos sin ejecutar nada. El script **rechaza** cualquier comando que escriba, borre, reinicie o cambie configuración (ver `scripts/discovery/readonly_guard.py`).

## Estructura

```
docs/          Documentación técnica por área (audio separado del resto)
diagnostics/   Reportes generados (adb, hardware, red)
firmware/      original/ (intocable), extracted/, modified/, checksums/
scripts/       discovery/, analysis/, backup/, recovery/
experiments/   launcher/, applications/, root/, custom-rom/
recovery/      procedures/, known-good/
tests/         Pruebas de los scripts con un adb simulado
assets/        Video de prueba de sincronía A/V
```

Pruebas: `python3 tests/test_discovery.py`

## Reglas (resumen de CLAUDE.md)

1. Nunca asumir compatibilidad de firmware por similitud de modelo (MDZ-18-**DA** ≠ MDZ-18-**AA**).
2. Nada se escribe en particiones sin mecanismo de recuperación probado.
3. Ningún flasheo sin autorización explícita.
4. Solo lectura primero. Respaldos originales inalterados, con hash.
5. Hechos verificados, hipótesis y preguntas siempre separados.
6. Cada modificación con procedimiento de reversión.
7. No comprar hardware hasta confirmar interfaces.
