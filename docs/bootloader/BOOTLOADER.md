# Acceso, bootloader y root — MDZ-18-DA

## Escalera de acceso (de menos a más invasivo)

| Nivel | Acción | Riesgo | Autorización |
|---|---|---|---|
| 0 | Navegar menús, leer "Acerca de" | Nulo | Libre |
| 1 | ADB por red, comandos de solo lectura (`scripts/discovery`) | Nulo | Libre |
| 2 | `pm disable-user` de apps (reversible con `pm enable`) | Bajo | Explícita por app |
| 3 | `adb root` si `ro.debuggable=1` | Bajo | Explícita |
| 4 | Root por exploit de época (Android antiguo) | Medio | Explícita + respaldo previo |
| 5 | Consola MBoot por UART (solo lectura: `printenv`, `mmc part`) | Medio (eléctrico) | Explícita + voltajes medidos |
| 6 | Respaldo completo de particiones por `dd` o MBoot | Bajo si es lectura | Explícita |
| 7 | Escribir particiones / flashear | **Alto** | Explícita + recovery probado |

No se sube de nivel sin cerrar el anterior y documentarlo.

## Notas técnicas

- Fastboot: en MStar normalmente **no existe** el modo fastboot de Android; el equivalente es la consola MBoot (U-Boot). Verificar con `adb reboot bootloader` **solo** cuando se autorice (es un reinicio, no lectura).
- El concepto "bootloader desbloqueado" de los teléfonos no aplica igual: hay que ver si MBoot verifica firmas (SECURE_BOOT, `SECURITY=ON/OFF` en logs de arranque).
- Root de época: herramientas como KingRoot circularon para TVs Xiaomi Android 4.x/5.x. Son binarios cerrados de origen dudoso: **no usar**. Preferir: `ro.debuggable`, consola UART, o análisis propio.
- Doble sistema (si existe): permite rootear un slot y mantener el otro original → base de un recovery seguro. Confirmar antes de planificar.

## Restricciones de seguridad a documentar tras el diagnóstico

`ro.secure`, `ro.debuggable`, `ro.adb.secure`, `ro.build.type`, `ro.build.tags`, SELinux (`getenforce`), dm-verity (`ro.boot.veritymode`), presencia de `su`.
