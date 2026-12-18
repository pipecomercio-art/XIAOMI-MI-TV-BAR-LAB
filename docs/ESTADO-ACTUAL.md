# Estado actual del proyecto (18-12-2026) — punto de partida para Claude Code

## Equipos
- Barra/host: Xiaomi TV Host / Mi TV Bar MDZ-18-DA. Se reporta como MiTV3 "inception", MStar 6A928, Android 5.1.1, MIUI TV build 1426. Root KingRoot (`su -c` funciona; en adb usar `adb shell "su -c '...'"`). IP 192.168.1.50, ADB por Wi-Fi en :5555. Pantalla lógica 1920x1080.
- Tele: Samsung The Frame 2021 QN55LS03AAGXZS, 192.168.1.60, por cable, One Connect. API Tizen: REST en :8001 y teclas por wss :8002. El token está en `.secrets/samsung_token`, que no se versiona.
- PS5 en el HDMI 4 del Samsung. Salida de audio HDMI (TV), tipo TV.
- Cámara USB EMEET apuntando a la tele (app Cámara de Windows) y micrófono (Grabadora de voz). Sirven para ver la pantalla y medir si suena.

## Cadena de audio (funciona)
Samsung salida Óptica + PCM → DAC (con su transformador 5 V original) → RCA → AV in de la barra (jack 3,5 mm) → modo Aux. Parlantes: 自带音响, NO "Mi Port". Volumen del subwoofer: 6.

## Configuración aplicada (ver CHANGELOG con su forma de revertir)
- Barra:
  - Go to sleep = Never.
  - stay_on_while_plugged_in=3.
  - boot_auto_play=1.
  - Debloat-01: 21 apps deshabilitadas.
  - com.mitv.tvhome deshabilitado.
  - TV Launcher y SmartTube instalados.
  - ParlanteAux (cl.mitvbar.auxhome) como Home: abre Aux y lanza cecbar.
- Samsung:
  - DNS AdGuard 94.140.14.14.
  - Autoarranque de Smart Hub y Multi View apagado.
  - Info de visualización y anuncios por interés sin aceptar.
  - eARC en Automático (cambio de hoy, necesario para el CEC).
- Respaldos de particiones: 15 de 23 en `firmware/original/20261217/` (no versionados, solo hashes). Faltan tvconfig(1), cache, tvservice(1), system, system1 y userdata.

## Control único (Samsung) para el volumen
Ver `docs/cec/CEC-IMPOSTOR.md`. Funcionó: el volumen de la barra pasó de 26 a 50 con el control del Samsung. Falta asegurar que sobreviva a los reinicios.

## Problemas abiertos (prioridad)
1. ADB tras reiniciar — causa VERIFICADA con REA (18-12): `MiTVSettings2.apk`, `com.xiaomi.mitv.settings.SettingsUtil.checkInitSettings()` corre en cada arranque y, si `ro.debuggable!=1` y no hay CTS, llama `setADBEnable(0)` → `persist.sys.usb.netadb.config=0` (init baja adbd a ~35-43 s, `init.inception.usb.rc:527`) y marca `sys.set_adb_disabled=true` (no persistente, por eso se repite en cada arranque). Arreglo: `experiments/cecbar/cecbar-wrapper.sh` (instalado como `/data/local/tmp/cecbar`, root:root) espera esa marca y vuelve a poner `persist.sys.usb.netadb.config=1`, luego `exec cecbar.bin`. VERIFICADO 18-12 en 2 reinicios: init mata adbd a ~45 s y vuelve a ~46 s; ADB sigue activo después. Un candado en `/dev/cecbar.lock` evita dos cecbar a la vez (ParlanteAux lo relanzaba mientras el envoltorio esperaba).
- Menú SOUND de la barra (abrir: `am start -n com.xiaomi.mitv.settings/.entry.MainActivity`, derecha, OK): Button sounds, 开机广告音 (sonido de arranque), Speakers = 自带音响 (parlantes propios), Subwoofer volume = 6, 截止频率 (corte del subwoofer) = 110 Hz. No hay ecualizador.
- Idioma: en/US desde 18-12 (antes es/US: las apps Xiaomi no traen español y caían a chino). Zona horaria America/Santiago.
- Respaldo 18-12: system y system1 en el pendrive (`MITVLAB-20261218`, hash del dispositivo = hash del pendrive); tvconfig(1), tvservice(1), cache en `<carpeta local de respaldos>`. userdata copiado en caliente (no consistente).
2. RESUELTO 18-12 — cecbar arranca solo al encender (verificado en varios reinicios).
3. Con el Home fijado en ParlanteAux, cuesta llegar a Configuración desde el control Xiaomi. Salida verificada sin ADB (18-12): `http://192.168.1.50:6095/controller?action=startapp&type=packagename&packagename=com.android.settings` abre Configuración, y las flechas por `controller?action=keyevent&keycode=up|down|left|right` mueven el foco (OK solo con el control). Para poner la Samsung en la barra: API wss :8002, `KEY_SOURCE` → elegir "Dispositivo externo". Falta agregar una forma de llegar, por ejemplo una pulsación larga o una app/atajo a `com.android.settings` o al TV Launcher.
4. La barra a veces se duerme por Standby CEC. cecbar ignora el 0x36, pero tvos podría actuar si recupera el RX.
5. El usuario quiere cambiar el sistema operativo de la barra (le carga MIUI TV chino). Regla dura: solo con firmware que coincida exactamente con MDZ-18-DA, con todos los respaldos completos y un recovery probado. Ver `ROADMAP.md` L7–L9 y `docs/firmware`.

## No hacer
- Nada de HDCP: no extraer claves ni saltarse la protección.
- No publicar MAC ni número de serie. Los `diagnostics/reports` y las fotos de la etiqueta no se versionan.
- No marcar "Apply to all" en los diálogos de instalación de Xiaomi. En el aviso de Google Play Protect, elegir Rechazar.
- No flashear ni escribir particiones sin autorización explícita.
