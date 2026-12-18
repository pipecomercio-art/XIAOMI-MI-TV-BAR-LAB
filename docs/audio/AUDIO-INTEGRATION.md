# Integración de audio: Samsung The Frame → Xiaomi MDZ-18-DA

Línea de trabajo **independiente** del LAB de firmware. No requiere root ni modificar la Xiaomi.

## 1. Problema

Hoy: `Samsung The Frame → Bluetooth → Xiaomi`. El desfase imagen/sonido es esperable: Bluetooth A2DP suele agregar del orden de 100–250 ms según códec y buffers, y la Xiaomi (BT 4.1, 2015) no soporta códecs de baja latencia.

Meta: audio estable, sincronizado, sin Bluetooth, usando los parlantes de la Xiaomi.

## 2. Lo que ya sabemos (y lo que no)

| Punto | Estado | Fuente |
|---|---|---|
| Xiaomi tiene **entrada AV** ×1, jack único (probable 3,5 mm 4 polos: video + L + R + GND) | Foto 2026-12-16; pinout por verificar | fotos + ficha |
| Xiaomi tiene **3 entradas HDMI** | Oficial | mi.com/tvzj/specs |
| Xiaomi tiene **salida HDMI vía MI PORT** (requiere adaptador) | Oficial | mi.com/tvzj/specs |
| Salida de audio Xiaomi = line-out **2,5 mm** para subwoofer | Oficial | mi.com/tvzj/specs |
| Xiaomi tiene S/PDIF | **No tiene** (confirmado por fotos) | fotos |
| Xiaomi no tiene entrada óptica | Oficial (no listada) | — |
| Samsung The Frame + One Connect tiene salida óptica | Ficha Samsung la lista en Frame 2022–2025 | samsung.com |
| Latencia de la entrada AV de la Xiaomi | **Desconocida** — hay que medirla | — |
| Cómo cambiar la Xiaomi a fuente AV sin pantalla | **Desconocido** | — |

## 3. Arquitecturas candidatas

### A. Óptico → DAC → AV-in (candidata principal)

```
Samsung One Connect [OPTICAL OUT] → Toslink → DAC óptico→analógico → [RCA o 3,5 mm] → Xiaomi [AV IN] → parlantes
```

- Pros: barato, latencia del DAC despreciable, independiente de HDMI-CEC/ARC.
- Riesgos:
  1. **Latencia del pipeline AV de la Xiaomi.** Un SoC de TV puede retrasar el audio de una entrada AV para sincronizarlo con *su propio* procesamiento de video. Como aquí el video lo muestra el Samsung, ese retraso sería desfase neto. Medir antes de dar por buena la solución.
  2. **La Xiaomi debe quedar en fuente AV** permanentemente y encender/despertar sin pantalla. Investigar: arranque en última fuente, cambio de fuente por ADB, comportamiento en standby.
  3. **Volumen:** la salida óptica del Samsung suele ser nivel fijo → el volumen se controlaría con el control de la Xiaomi. Investigar si el Samsung ofrece salida óptica con volumen variable en su modelo.
  4. **Problema conocido:** usuarios reportan cortes intermitentes por óptico desde la One Connect Box (más frecuente con DACs de chip ESS Sabre). Ajustes que reportan como solución: formato de salida digital en **PCM**, Dolby Atmos off, salida óptica simultánea off.
- Si el Samsung adelanta la imagen respecto al audio no hay arreglo en el Samsung; si el audio llega **antes**, el Samsung permite retrasar la salida digital (ajuste de retardo de audio digital, verificar en su menú).

### B. Xiaomi como hub HDMI (alternativa, cubre solo fuentes externas)

```
Fuente (consola, Chromecast, deco) → Xiaomi [HDMI IN] → Xiaomi [MI PORT→HDMI] → Samsung [HDMI IN]
```

- La Xiaomi reproduce el audio en sus parlantes y gestiona el lip-sync internamente.
- No sirve para las apps internas del Samsung. Requiere el adaptador MI PORT→HDMI (verificar si existe en la caja/accesorios). Resolución y latencia de video de la salida MI PORT: desconocidas. Pasa video por un SoC de 2015 (posible límite 4K60/HDR).
- Útil como complemento, no como solución general.

### C. HDMI ARC/eARC → extractor de audio → AV-in

- Equivale a A cambiando el óptico por un extractor ARC. Solo si el Samsung no tuviera óptico o si el óptico presentara cortes. **No asumir que la Xiaomi entiende ARC**: no hay evidencia de que sus HDMI IN acepten ARC.

### D. Bluetooth (estado actual) — línea base para comparar latencias.

### Descartado
- Line-out 2,5 mm de la Xiaomi: es **salida**.
- Conectar óptico directo a la Xiaomi: no tiene entrada óptica.

## 4. Plan de verificación (orden)

1. **Fotos** de todos los conectores de la Xiaomi (de frente, nítidas, con rotulado visible). → define formato del AV-in.
2. **Código exacto del Samsung** (p. ej. QN55LS03xxx) → confirmar óptico, retardo de audio digital, opciones PCM.
3. **Prueba sin comprar nada (si es posible):** cualquier fuente analógica (celular con jack o adaptador) → AV-in de la Xiaomi. Confirma que la entrada AV reproduce audio en los parlantes y cómo se selecciona la fuente.
4. **Medir latencia AV-in** con el protocolo de la sección 5, usando el celular como fuente (flash + beep).
5. Solo si 3 y 4 salen bien: comprar DAC + cables según el conector real.
6. Configurar Samsung: salida de audio → Óptico; formato → PCM; Atmos off.
7. Medir A/V extremo a extremo y ajustar retardo si corresponde.

## 5. Protocolo de medición de sincronía

Método relativo (cancela el desfase propio del celular que graba):

1. Reproducir en el Samsung, desde un pendrive, `assets/av-sync-test-60fps.mp4` (destello blanco + beep 1 kHz simultáneos, uno por segundo, 60 s; generado con `scripts/analysis/make_sync_test_video.sh`).
2. Grabar con el celular en video **normal a 60 fps con audio** (no cámara lenta: muchos teléfonos estiran o eliminan el audio en ese modo), apuntando a la pantalla, a ~1 m de la fuente de audio. Mínimo 10 destellos por prueba.
3. **Referencia:** parlantes internos del Samsung. **Pruebas:** Bluetooth actual, arquitectura A.
4. Analizar cada video con:
   ```bash
   python3 scripts/analysis/av_sync_measure.py grabacion.mp4
   ```
   (requiere ffmpeg). Reporta el desfase medio destello→beep.
5. Desfase neto = prueba − referencia. Umbrales orientativos (ITU-R BT.1359): perceptible si el audio se atrasa más de ~125 ms o se adelanta más de ~45 ms; objetivo práctico: |Δ| < 40 ms.

Registrar cada medición en `diagnostics/hardware/av-sync-log.md`.

## 5b. Nota sobre el jack AV de 4 polos

Los jacks AV de 4 polos no tienen un orden de pines estándar (video/L/R/GND cambian entre fabricantes). Un plug estéreo de 3 polos puede funcionar o salir mudo/un solo canal. Por eso la prueba A3 con el celular va antes de comprar: si suena bien en ambos canales, sirve un cable 3,5 mm estéreo normal; si no, hace falta el cable AV correcto (3,5 mm 4 polos → 3 RCA) o un adaptador.

## 6. Lista de compra condicional (NO comprar aún)

Se define tras las fotos y el código del Samsung:
- Cable Toslink.
- DAC óptico→analógico con salida RCA y/o 3,5 mm (preferir uno simple; evitar asumir que "más caro = mejor" dado el reporte de cortes con algunos DAC).
- Cable de salida del DAC al formato real del AV-in de la Xiaomi.

## 6b. Hallazgo 2026-12-17: modo AUX nativo [V-UNIDAD]

`com.xiaomi.mitv.tvplayer/.AuxActivity` es un modo de solo audio (pantalla "Aux", botón para apagar la pantalla). Se abre con `adb shell am start -n com.xiaomi.mitv.tvplayer/.AuxActivity`. Es el modo objetivo para la arquitectura A. Falta: confirmar que corresponde al jack AV Input, medir latencia y automatizar al arranque.

## 7. Configuración pendiente de investigar en la Xiaomi (vía ADB, solo lectura primero)

- `dumpsys audio`, `dumpsys media.audio_flinger`, `dumpsys media.audio_policy` → dispositivos de audio y rutas.
- Paquetes de TV/fuentes de MStar (p. ej. `com.mstar.*`, `com.xiaomi.mitv.*`) → cómo se cambia de fuente y si existe un intent invocable por ADB.
- Ajustes de lip-sync/retardo de audio por fuente en el menú de la Xiaomi.
