# ROADMAP

Dos carriles en paralelo. **AUDIO** es prioridad 1 y no depende del carril LAB.

## Carril AUDIO

| Paso | Entregable | Bloqueado por |
|---|---|---|
| A1 | Fotos de conectores + código del Samsung | Usuario |
| A2 | Confirmar formato AV-in y salida óptica Samsung | A1 |
| A3 | Prueba AV-in con celular como fuente (sin compras) | A2 |
| A4 | Medición de latencia AV-in (`av_sync_measure.py`) | A3 |
| A5 | Decisión y compra de DAC + cables | A4 |
| A6 | Configuración Samsung (óptico, PCM) + medición final | A5 |
| A7 | Automatizar fuente AV en la Xiaomi (ADB/arranque) | A6 + L2 |

## Carril LAB

| Fase | Módulo | Entregable | Riesgo |
|---|---|---|---|
| L0 | — | Repo, docs, scripts de solo lectura | Nulo ✅ |
| L1 | LAB-01 Hardware | `docs/hardware` completo con fotos | Nulo |
| L2 | LAB-02 Android | Primer reporte ADB + INVENTORY actualizado | Nulo |
| L3 | LAB-03 Acceso | Mapa de seguridad (ro.secure, debuggable, SELinux, su) | Nulo |
| L4 | LAB-06 Recovery | Capas R1–R3 verificadas; plan de respaldo | Bajo |
| L5 | LAB-04 Firmware | Identificación de build exacta; búsqueda de paquete coincidente; análisis offline | Nulo (offline) |
| L6 | LAB-03 Acceso | Root o consola UART (con autorización) | Medio |
| L7 | LAB-06 Recovery | Respaldo completo de particiones + hashes | Bajo |
| L8 | LAB-05 Modernización | Debloat reversible, launcher, apps compatibles | Bajo |
| L9 | LAB-05 Modernización | Modificaciones de sistema / firmware alternativo (solo con compatibilidad demostrada) | Alto |

Puertas de control: L6 requiere L4 cerrado; L9 requiere L7 cerrado y probado.
