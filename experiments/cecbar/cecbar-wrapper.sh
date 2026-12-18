#!/system/bin/sh
# Se instala como /data/local/tmp/cecbar (el binario real queda en cecbar.bin).
# ParlanteAux lo lanza como root al arrancar (~80 s).
# Causa (REA, MiTVSettings2.apk): SettingsUtil.checkInitSettings() en cada arranque,
# si ro.debuggable!=1, pone persist.sys.usb.netadb.config=0 (init baja adbd) y marca
# sys.set_adb_disabled=true (no persistente). Esperamos esa marca y lo volvemos a 1.
# Una sola instancia: ParlanteAux relanza mientras esperamos. /dev es RAM, se limpia al arrancar.
mkdir /dev/cecbar.lock 2>/dev/null || exit 0
i=0
while [ "$(getprop sys.set_adb_disabled)" != true ] && [ $i -lt 90 ]; do
  sleep 2; i=$((i+1))
done
[ "$(getprop persist.sys.usb.netadb.config)" = 1 ] || setprop persist.sys.usb.netadb.config 1
exec /data/local/tmp/cecbar.bin "$@"
