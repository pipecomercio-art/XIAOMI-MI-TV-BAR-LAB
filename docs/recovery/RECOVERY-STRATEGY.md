# Estrategia de recuperación

Principio: **no se modifica nada que no se pueda restaurar con un procedimiento ya probado.**

## Capas de recuperación (a confirmar en orden)

| Capa | Mecanismo | Cubre | Estado |
|---|---|---|---|
| R0 | Reactivar apps deshabilitadas (`pm enable`) | Debloat | Disponible al tener ADB |
| R1 | Restablecer de fábrica desde menú | Datos/config de usuario | Verificar existencia |
| R2 | Recovery stock (combinación de botones / `adb reboot recovery`) | Wipe, posible cambio de sistema | PENDIENTE |
| R3 | Segundo sistema (si hay doble sistema) | Arranque con el slot sano | PENDIENTE |
| R4 | Actualización por USB desde MBoot | Reinstalación completa | PENDIENTE + requiere paquete exacto |
| R5 | Consola MBoot por UART + imágenes propias | Restaurar particiones respaldadas | PENDIENTE |

## Respaldo mínimo antes de cualquier escritura

1. Reporte de discovery completo (`diagnostics/reports/`).
2. Lista de paquetes y estados (`pm list packages -f`, `-d`).
3. Imágenes de particiones críticas (boot, recovery, system, misc, tee, sboot/mboot, env) — requiere root o UART.
4. SHA-256 de cada imagen en `firmware/checksums/` (`scripts/recovery/hash_tree.py`).
5. Copia fuera del PC (disco externo / nube) de `firmware/original/`.

## Pruebas de integridad

- `python3 scripts/recovery/hash_tree.py firmware/original --verify firmware/checksums/original.sha256` debe pasar antes y después de cada sesión.
- `python3 scripts/analysis/verify_report.py <reporte>` valida que un reporte no fue alterado.
