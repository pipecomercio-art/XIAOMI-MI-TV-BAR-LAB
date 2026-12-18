# HDMI-CEC: la barra Xiaomi como "Audio System" (control del Samsung → volumen)

Objetivo: usar un solo control (el del Samsung) para el volumen de la barra, que recibe el audio por óptico → DAC → AV in.

## Por qué hacía falta
- La salida óptica del Samsung es de volumen fijo. El Samsung solo manda volumen por CEC cuando detecta un sistema de audio (dirección lógica 5) con ARC/eARC.
- Ambos controles son Bluetooth y el receptor IR de la barra solo decodifica `[other] [rc-5]`, así que la vía IR quedó descartada.
- La API Java/MStar (`CecManager`) no permite mandar tramas crudas, así que se fue directo a los registros.
- Precedente: kcghost/cec_to_sonos (Raspberry Pi en el eARC con el óptico funcionando). El plan B, si esto falla, es una Raspberry Pi Zero 2 W con libcec.

## Hechos verificados (18-12-2026)
- Conexión: el Mi Port de la barra va al HDMI 3 (eARC) del Samsung. Modo eARC del Samsung: Automático. Salida de sonido del Samsung: Óptica.
- tvos (`/applications/bin/tvos`) maneja el CEC con `/tvservice/mslib/utopia/libapiCEC.so`. Su `.bss` se leyó desde `/proc/<pid>/mem`: banco CEC 0x0600, RIU físico 0x1F000000 (en tvos va por `/dev/miomap`; nosotros usamos `/dev/mem` como root), IRQ 0x8B.
- Offset de un registro en bytes: `a = 0x0600 + reg; off = (a<<1) - (a&1)`.

| Registro | Uso |
|---|---|
| 0x1102 | habilitar (0x80) |
| 0x1104 | nibble alto = mi dirección lógica (original 3 = Tuner, valor 0x37) |
| 0x1100 | inicia TX: n+1 (0 = poll) |
| 0x1130 | cabecera TX (init<<4 \| dest) |
| 0x1131 | opcode TX |
| 0x1132+i | operandos TX |
| 0x1123 | bit0 RX recibido; bits 1-3 estado TX |
| 0x1125 | 0x0e→0 limpia TX; 0x11→0 limpia RX (y 0xff en 0x1122) |
| 0x1108 | (&0x1f)+1 = largo RX |
| 0x1140+i | bytes RX |
| 0x1126 | máscara de interrupciones: 0x1e normal, 0x1f todo enmascarado (le quitamos el RX a tvos) |

- Sniff pasivo con LA 3: no llegó tráfico. El volumen solo va dirigido a LA 5.
- Con `cecbar` activo (LA 5) el Samsung muestra "Receptor HDMI" y envía `05 44 41` (vol+), `05 44 42` (vol-) y `05 45` (soltar). Responde a 0x71 con 0x7A.
- Inyectar teclas en `/dev/input/event4` (XIAOMI Smart TV Keypad) NO cambia el volumen. En `event1` (XIAOMI Smart TV IR Receiver) SÍ: STREAM_MUSIC speaker pasó de 26 a 50 (máximo 50) con el control del Samsung.

## Programa `experiments/cecbar/cecbar.c`
- Compilar: `python3 -m ziglang cc -target arm-linux-musleabi -mcpu=cortex_a7 -static -O2 -s -o cecbar cecbar.c`
- Uso: `su -c '/data/local/tmp/cecbar <segundos|0=siempre> [PA hex=3000] [pasos=3]'`.
- Al partir: máscara 0x1f, LA 5, poll a la TV, anuncia 0x84 (PA, tipo 5), 0x87, 0x72 [1] y 0xC0 (Initiate ARC).
- Responde 0x44/0x71/0x7D/0x70/0xC3/0xC4/0x83/0x46/0x8F/0x9F/0x8C/0xA4. Ignora Standby 0x36. Al resto le contesta con Feature Abort. Repite el anuncio cada 60 s.
- El dispositivo de teclas se elige buscando el nombre "IR Receiver" en `/sys/class/input/event*/device/name`.
- Si se corre con segundos > 0, al salir restaura la máscara 0x1e y LA 3. Con 0 (modo permanente) NO restaura.
- `cecpeek.c`: lector y sniffer de solo lectura.

## Arranque automático
- ParlanteAux v1.1 (`experiments/auxhome`, clase `CecStart`) lanza cecbar cada vez que se abre Aux o Home, y desde BootReceiver (8 s después de BOOT_COMPLETED), solo si no está corriendo.
- KingRoot pidió permiso root para "Parlante (Aux)" y se permitió con la opción de recordar. Log en `/data/local/tmp/cecbar.log` (solo lo lee root).

## Problemas abiertos
1. Después de reiniciar la barra, ADB por Wi-Fi queda cerrado (Connection refused). Pasa siempre después de un reinicio. Arreglo manual: Cuenta y seguridad > Depuración ADB, apagar y prender. Hipótesis: un servicio Xiaomi o el ajuste persistente resetea `adb_enabled` o el puerto TCP 5555 al arrancar. Pendiente: forzar `setprop service.adb.tcp.port 5555` + reiniciar adbd desde cecbar o la app (root) al arrancar.
2. No se verificó si cecbar arranca solo tras el reinicio. El usuario reporta que después del reinicio el volumen no sube.
3. Puerto 6095 (servicio de control remoto Xiaomi): `request?action=isAlive` responde. `controller?action=keyevent&keycode=up|down|left|right|back` devuelve success, pero las otras teclas dan error. Pide autorización en pantalla (diálogo 安全提醒, botón 允许) y, si se cancela varias veces, se bloquea unos minutos ("Too many times to cancel certification").
4. Volver atrás: matar cecbar, luego `cecbar 1` (restaura máscara 0x1e y LA 3), o reiniciar la barra. Para quitar el arranque automático, reinstalar ParlanteAux v1.0 o desinstalar `cl.mitvbar.auxhome`.
