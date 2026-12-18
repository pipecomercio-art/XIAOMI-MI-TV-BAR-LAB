# LAB-02 — Android discovery

Todo se obtiene con `scripts/discovery/adb_discovery.py` (solo lectura). Este documento se completa a partir de los reportes.

## Datos a extraer

| Dato | Comando | Archivo en el reporte |
|---|---|---|
| Versión Android / SDK | `getprop` | `getprop.txt` |
| Build MIUI TV | `getprop ro.build.display.id` / fingerprint | `getprop.txt` |
| Kernel | `cat /proc/version`, `uname -a` | `proc_version.txt`, `uname.txt` |
| CPU / ABI | `cat /proc/cpuinfo`, `ro.product.cpu.abi*` | `cpuinfo.txt` |
| RAM | `cat /proc/meminfo` | `meminfo.txt` |
| Particiones | `cat /proc/partitions`, `ls -l .../by-name` | `partitions.txt`, `by_name_*.txt` |
| Montajes | `cat /proc/mounts`, `df` | `mounts.txt`, `df.txt` |
| Apps | `pm list packages -f/-s/-3/-d` | `packages_*.txt` |
| Servicios | `service list` | `service_list.txt` |
| Audio | `dumpsys audio`, audio_flinger, audio_policy | `dumpsys_audio*.txt` |
| Seguridad | `getenforce`, `id`, búsqueda de `su` | `security_*.txt` |

## Compatibilidad de apps modernas

Depende de `ro.build.version.sdk`. Referencias: Android 4.4 = SDK 19, 5.0 = 21, 5.1 = 22, 6.0 = 23. La mayoría de apps de streaming actuales exigen SDK ≥ 21–24. Evaluar tras el reporte.
