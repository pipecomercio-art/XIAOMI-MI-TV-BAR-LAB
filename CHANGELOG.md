# CHANGELOG

Formato: fecha · tipo (DOC / SCRIPT / DIAG / MOD / REVERT) · descripción · reversión.
Toda entrada MOD debe tener su REVERT documentado.

## 2026-12-17

- DIAG · Primer diagnóstico ADB por Wi-Fi (192.168.1.50), solo lectura, 51 comandos. Reporte `diagnostics/reports/20261217-062142_-1-50-5555`.
- DIAG · Confirmado doble sistema, Android 5.1.1, MIUI TV 7.6.9.1426, rastros de KingRoot en /system/xbin.
- SCRIPT · Fix compatibilidad Python 3.10 en summary.py.
- DIAG · (autorizado) `su -c id` → uid=0, contexto init. Root KingRoot funcional, sin prompt. `ku.sud` activo.
- BACKUP · (autorizado) `scripts/backup/backup_partitions.py`: respaldo por bloques verificados con SHA-256 vía RAM temporal (/dev, tmpfs; sin escribir eMMC). Completadas 15/23: RTPM, misc, MPOOL, kernelog, MBOOT, boot, boot1, persist, tee, tee1, tvdatabase, tvinfo, recovery, tvcustomer, tvcustomer1 → `firmware/original/20261217/`. Pendientes: tvconfig(1), cache, tvservice(1), system, system1, userdata. Limitación: la red del VM de Cowork da <1 MB/s; continuar desde Windows nativo o pendrive.
- Sin modificaciones en el dispositivo (solo archivos temporales en RAM, ya borrados).
- MOD · DEBLOAT-01: 21 apps deshabilitadas con `pm disable-user` (publicidad, telemetría, ACR Kuyun, push, OTA, Mi Home, contenido chino). Lista: `experiments/applications/debloat-01.txt`.
- REVERT · `experiments/applications/revert-debloat-01.ps1` (pm enable de la misma lista).
- MOD · Instalados TV Launcher 1.6.3 (F-Droid, sha256 ec6ed936…) y SmartTube 32.68 armeabi-v7a (GitHub, sha256 2130b23b…). APKs en `experiments/*/apks/`. La Xiaomi pide confirmación en pantalla por cada instalación (no se marcó "Apply to all").
- MOD · Launcher chino `com.mitv.tvhome` deshabilitado (agregado a debloat-01.txt) → Home abre TV Launcher. RAM libre 167 MB → 388 MB. REVERT: script de revert o `pm enable com.mitv.tvhome`; desinstalar launcher con `pm uninstall com.tvlauncher`.
- DIAG · Modo audio dedicado: `am start -n com.xiaomi.mitv.tvplayer/.AuxActivity` abre pantalla "Aux" con botón de apagar pantalla. También existen ExternalSourceActivity y spdifin.SpdifinActivity (por investigar).

## 2026-12-16

- DOC · Creación del repositorio MI-TV-BAR-LAB (estructura, README, INVENTORY, ROADMAP, CLAUDE.md).
- DOC · Investigación inicial: ficha oficial del 小米电视主机 (conectores: AV-in ×1, HDMI-in ×3, MI PORT→HDMI, line-out 2,5 mm; sin S/PDIF listado).
- DOC · Separación de líneas: `docs/audio/` (integración Samsung) vs. resto del LAB.
- SCRIPT · `scripts/discovery/adb_discovery.py` con guardia de solo lectura, reportes con SHA-256.
- SCRIPT · `scripts/analysis/verify_report.py`, `scripts/analysis/av_sync_measure.py`, `scripts/recovery/hash_tree.py`.
- SCRIPT · `make_sync_test_video.sh` + `assets/av-sync-test-60fps.mp4`; `av_sync_measure.py` validado con desfases sintéticos (0 ms y +80 ms medidos exactos).
- SCRIPT · `tests/test_discovery.py` (86 comprobaciones: guardia rechaza 23 comandos peligrosos, flujo completo con adb simulado, detección de alteraciones).
- DOC · Fotos de conectores: confirmado AV Input (jack único), sin S/PDIF; etiqueta confirma MDZ-18-DA 19V 3,42A.
- Sin intervenciones sobre el dispositivo.

## 2026-12-17/18 — Audio funcionando + modo parlante
- Causa de "solo suena el subwoofer": SOUND > Speakers estaba en "Mi Port". Cambiado a 自带音响 (parlantes propios). Detectado comparando user_setting.db con el respaldo de tvdatabase.
- Samsung: salida Óptica + PCM. DNS cambiado a AdGuard 94.140.14.14 (revertir: Ajuste DNS > Obtener en forma automática). Smart Hub/Multi View autoarranque apagados; info de visualización y anuncios por interés sin aceptar.
- Xiaomi: Go to sleep = Never; stay_on_while_plugged_in=3 (revertir: settings put global stay_on_while_plugged_in 0).
- tvhome desactivado otra vez (su -c pm disable-user com.mitv.tvhome); com.tvlauncher reactivado.
- Nueva app experiments/auxhome/ParlanteAux.apk (cl.mitvbar.auxhome): Home y arranque abren AuxActivity. Fijada como Home "Siempre". Revertir: pm uninstall cl.mitvbar.auxhome (o elegir TV Launcher en el selector de inicio).

## 2026-12-18 — Control único: el control del Samsung maneja el volumen de la barra (HDMI-CEC)
- DIAG · Ingeniería inversa de libapiCEC.so y de la .bss de tvos: banco CEC 0x0600 en RIU 0x1F000000. Mapa de registros en docs/cec/CEC-IMPOSTOR.md.
- MOD · Mi Port conectado al HDMI 3 (eARC) del Samsung. Modo eARC del Samsung: Apagado → Automático. REVERT: volver a Apagado.
- MOD · experiments/cecbar/cecbar (binario estático ARM) en /data/local/tmp. Hace que la barra se presente como Audio System (LA 5) y traduce el volumen CEC a teclas en el receptor IR (event1). Verificado: volumen de 26 a 50 con el control del Samsung; el Samsung muestra "Receptor HDMI". REVERT: matar el proceso y correr `cecbar 1` (restaura máscara 0x1e y LA 3), o reiniciar.
- MOD · ParlanteAux v1.1: CecStart lanza cecbar al abrir Home/Aux y al arrancar (su; permiso root de KingRoot recordado). REVERT: reinstalar v1.0 o `pm uninstall cl.mitvbar.auxhome`.
- DIAG · Después del reinicio de prueba, ADB por Wi-Fi quedó cerrado otra vez (pasa siempre). Pendiente verificar que cecbar arranque solo.
- DIAG · Puerto 6095 (control remoto Xiaomi): solo flechas y atrás. Pide autorización en pantalla. `controller?action=startapp&type=packagename&packagename=com.android.settings` abre Configuración.
- DIAG · (REA/JADX sobre `MiTVSettings2.apk`) causa real del ADB cerrado: `SettingsUtil.checkInitSettings()` pone `persist.sys.usb.netadb.config=0` en cada arranque si el build no es debuggable.
- MOD · `cecbar-wrapper.sh` v2: espera `sys.set_adb_disabled=true` y vuelve a poner `persist.sys.usb.netadb.config=1`; archivos `cecbar`/`cecbar.bin` pasan a root:root. REVERT: el mismo `mv cecbar.bin cecbar`.
- MOD · (autorizado) Idioma de la barra `persist.sys.language`/`country` de es/US a en/US: las apps Xiaomi no traen español y caían a chino. Zona horaria ya era America/Santiago (sin cambio). Se aplica al reiniciar. REVERT: `su -c "setprop persist.sys.language es"` y reiniciar.
- MOD · `cecbar-wrapper.sh` v3: candado `/dev/cecbar.lock` (una sola instancia). Verificado en 2 reinicios: ADB vuelve solo y corre un único cecbar.
- BACKUP · Pendrive en la barra: system y system1 (hash dispositivo = pendrive), userdata en 2 partes (en caliente, no consistente).
- SETUP · PC: Node 24.22.3, REA 7.2.0, Ghidra 12.2, JDK 25, jadx-headless-mcp 0.8.0 (hashes verificados).
- BACKUP · system, system1, tvservice(1), tvconfig(1), cache → `<carpeta local de respaldos>\` (fuera de Documentos: Windows bloquea escritura de scripts ahí). userdata pendiente.
- DIAG · Causa del ADB cerrado: en `init.inception.usb.rc` el bloque `mtp,adb` tiene `# start adbd` comentado; adbd sube por `sys.usb.netadb.config=1` y init lo mata a ~35-43 s (`dmesg`). Puerto 5555 y `persist.sys.usb.netadb.config=1` ya estaban persistidos. cecbar sí arranca solo.
- MOD · `/data/local/tmp/cecbar` reemplazado por `experiments/cecbar/cecbar-wrapper.sh` (si adbd no corre: `start adbd`; luego `exec cecbar.bin`). Binario movido a `cecbar.bin`. ParlanteAux sin cambios. Con reintento a 60 s funcionó en 2 reinicios; sin él, falló en el 3.º. REVERT: `adb shell su -c "mv /data/local/tmp/cecbar.bin /data/local/tmp/cecbar"`.
- DIAG · Cerrar a la fuerza com.xiaomi.mitv.settings y luego com.xiaomi.mitv.tvplayer dejó la barra sin audio ni volumen. Se arregla reiniciando la barra. No usar force-stop en apps de Xiaomi.
