# Investigación de firmware — MDZ-18-DA

Línea LAB. Nada de esto toca el dispositivo hasta tener diagnóstico y recovery.

## Hechos y antecedentes

| Tema | Hallazgo | Nivel |
|---|---|---|
| Plataforma | MStar 6A928 (Cortex-A17, Mali-760) | OFICIAL |
| Sistema | MIUI TV, base Android antigua (versión por confirmar) | OFICIAL / PENDIENTE |
| Bootloader | MBoot = SBoot (1ª etapa) + U-Boot modificado por MStar | COMUNIDAD (estándar MStar) |
| Formato de actualización MStar | Paquetes `.bin` con script MBoot + imágenes (p. ej. `MstarUpgrade.bin`, `ctvupgrade.bin`) | COMUNIDAD |
| Herramienta de análisis | `dipcore/mstar-bin-tool` (unpack/pack de .bin MStar, Python 3) | COMUNIDAD |
| Particiones | En MStar con eMMC suelen verse en `/dev/block/platform/mstar_mci.0/by-name/` | COMUNIDAD — verificar |
| Respaldo de particiones | Requiere root (`dd`) o consola MBoot por UART | COMUNIDAD |
| Doble sistema | TVs Xiaomi de la época reportados con system1/system2 conmutables desde Recovery; root en uno, OTA en el otro | COMUNIDAD — verificar en esta unidad |
| Distribución oficial | Históricamente Xiaomi **no publicaba** paquetes de flasheo para TV; circulan colecciones en foros/nubes chinas | COMUNIDAD |
| Recovery por USB | Patrón reportado en TVs Xiaomi: `update.zip`/paquete en USB FAT32 + combinación Home+Menú al encender | COMUNIDAD — NO probado en MDZ-18-DA |

## Reglas específicas

- Un paquete solo se considera candidato si su `ro.product.device` / `ro.product.model` / `ro.build.fingerprint` coincide con lo extraído de **nuestra** unidad (`diagnostics/reports/...`).
- Paquetes de Mi TV 3 (55/60/70) y Mi TV 3S 65" comparten plataforma (6A928) pero **no se asume compatibilidad**: el TV Host suelto puede tener panel/MI PORT/config distinta.
- Nunca usar firmware de MDZ-18-AA, MDZ-16-xx, Mi Box ni Amlogic.
- Todo archivo descargado: guardar en `firmware/original/`, calcular SHA-256 con `scripts/recovery/hash_tree.py`, registrar origen (URL, fecha) en `firmware/checksums/SOURCES.tsv`. Analizar solo copias en `firmware/extracted/`.
- Firmware descargado = no confiable. Analizar con `binwalk`/`mstar-bin-tool` en carpeta aislada; nunca ejecutar binarios de esos paquetes en el PC.

## Preguntas abiertas

1. ¿Versión exacta de MIUI TV y Android? → reporte ADB.
2. ¿Hay `ro.secure=0` o `ro.debuggable=1`? (abriría `adb root`).
3. ¿Existe `su` o un binario de debug de fábrica?
4. ¿Mapa de particiones y nombres by-name?
5. ¿Doble sistema presente? (buscar particiones `system`/`system1`/`system2` o similares).
6. ¿El MBoot acepta actualización desde USB y con qué nombre de archivo?
7. ¿UART accesible (pads en placa o pines VGA 12/15)? Medir voltajes antes de conectar.
8. ¿Firmas en paquetes de actualización? (Determina si un paquete modificado sería aceptado.)
