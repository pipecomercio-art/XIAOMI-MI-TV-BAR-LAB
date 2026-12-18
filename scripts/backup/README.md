# scripts/backup

Vacío a propósito. Los respaldos de particiones requieren root o consola UART (niveles 4–6 de `docs/bootloader/BOOTLOADER.md`) y se escribirán **después** del primer reporte ADB, cuando se conozcan:

- nombres reales de particiones (`by-name`),
- si existe doble sistema,
- método de acceso disponible.

Diseño previsto: lectura con `dd` → `adb pull` (o `exec-out`) → `firmware/original/<fecha>/` → `hash_tree.py --write`. Nunca escribirá en el dispositivo.
