# INVENTORY — Xiaomi MDZ-18-DA

Convención de etiquetas:
- **[V-ETIQUETA]** verificado en la etiqueta física de nuestra unidad.
- **[V-UNIDAD]** verificado por diagnóstico sobre nuestra unidad (reporte citado).
- **[OFICIAL]** ficha oficial de Xiaomi del producto "小米电视主机". Aún no confirmado en nuestra unidad.
- **[COMUNIDAD]** foros/blogs. Hipótesis.
- **[PENDIENTE]** sin dato.

## 1. Identificación

| Campo | Valor | Fuente |
|---|---|---|
| Fabricante | Beijing Xiaomi Electronics | V-ETIQUETA |
| Producto | Xiaomi TV Host (小米电视主机) | V-ETIQUETA |
| Modelo | MDZ-18-DA | V-ETIQUETA |
| Alimentación | 19 V – 3,42 A (≈65 W) | V-ETIQUETA |
| MAC / N° serie / MN | En etiqueta (no publicar en el repo) | V-ETIQUETA |
| Revisión de hardware | — | PENDIENTE |

Coherencia: la ficha oficial indica potencia de 65 W con fuente+adaptador; 19 V × 3,42 A = 65 W. Consistente con la etiqueta.

**No confundir** con MDZ-18-AA (Mi Box 3 Enhanced / 增强版, otro producto). El sufijo `DA` corresponde al TV Host que acompañaba al Mi TV 3 (55/60/70") y Mi TV 3S 65" curvo.

## 2. Hardware (ficha oficial mi.com/tvzj/specs)

| Componente | Valor oficial | En nuestra unidad |
|---|---|---|
| SoC | MStar 6A928 | PENDIENTE (`/proc/cpuinfo`, `ro.board.platform`) |
| CPU | 4× Cortex-A17 @ 1,4 GHz | PENDIENTE |
| GPU | Mali-760 MP4 | PENDIENTE |
| RAM | 2 GB DDR3 | PENDIENTE (`/proc/meminfo`) |
| Almacenamiento | 8 GB eMMC 5.0 | PENDIENTE (`/proc/partitions`) |
| Wi-Fi | 2,4/5 GHz 802.11ac, 2×2 MIMO | PENDIENTE |
| Bluetooth | 4.1 / BLE | PENDIENTE |
| Peso | 3,9 kg (malla perforada + aluminio) | — |
| Subwoofer | Opcional, por line-out 2,5 mm | PENDIENTE |

## 3. Conectores (ficha oficial — CRÍTICO para audio)

**Verificado en fotos (2026-12-16, `docs/hardware/photos/`)** [V-UNIDAD, visual]:
- Lado 1: VGA "Computer Input" · MI PORT · USB 2.0 · USB 3.0 · HDMI Input 3 · HDMI Input 2 · HDMI Input 1.
- Lado 2: DC (19 V) · Antenna (RF) · **Audio Output To Woofer** (jack, con cable conectado) · **AV Input** (jack único pequeño, probablemente 3,5 mm de 4 polos — falta medir) · Network (RJ45) · Computer Input (VGA).
- **No hay S/PDIF ni óptico** (confirmado). La hipótesis de salida S/PDIF queda descartada.
- Etiqueta: 小米电视主机 · 输入 19V⎓3,42A · 型号 MDZ-18-DA · Beijing Xiaomi Electronics · CCC · fabricado en China. SN/MN/MAC presentes (no se publican).

**Entradas oficiales:** HDMI 2.0 ×3 · VGA ×1 · **AV ×1** · RF analógico/DTMB ×1 · USB 2.0 ×1 · USB 3.0 ×1 · Ethernet ×1 · DC IN ×1.

**Salidas oficiales:** MI PORT (convertible a HDMI) ×1 · **Salida de audio ×1 (line-out 2,5 mm para subwoofer)**.

Observaciones importantes:
- La ficha oficial **no lista S/PDIF** ni entrada óptica. La hipótesis previa de "salida S/PDIF" queda **sin respaldo oficial**: verificar con fotos.
- La salida de audio oficial es un **jack de 2,5 mm** (no 3,5 mm) pensado para el subwoofer.
- La entrada **AV** es el candidato para recibir audio analógico. Formato físico (RCA, jack 3,5 mm de 4 polos, etc.) **PENDIENTE de foto**.
- La Xiaomi tiene **3 entradas HDMI y salida HDMI (vía MI PORT)**: abre una arquitectura alternativa (ver docs/audio).
- Posible UART en pines 12 y 15 del VGA (patrón común en TVs MStar, según comunidad). **Hipótesis no verificada; no conectar nada sin medir voltajes.**

## 4. Software

| Campo | Valor | Fuente |
|---|---|---|
| SO | MIUI TV (base Android antigua) | OFICIAL (sin versión) |
| Versión Android | — | PENDIENTE (`ro.build.version.release`) |
| Kernel | — | PENDIENTE |
| Bootloader | MBoot (MStar, U-Boot + SBoot) | COMUNIDAD, típico de MStar |
| Doble sistema (system1/system2) | Reportado en TVs Xiaomi de la época | COMUNIDAD |
| Estado ADB | — | PENDIENTE |
| Estado root | — | PENDIENTE |
| SELinux | — | PENDIENTE |

## 5. Entorno

| Elemento | Valor | Estado |
|---|---|---|
| TV | Samsung The Frame 55" | Código de producto PENDIENTE |
| One Connect Box | Probable (según año) | PENDIENTE |
| Salida óptica en Samsung | Todas las generaciones Frame con One Connect revisadas en ficha Samsung la incluyen | Verificar en su modelo |
| Computador de trabajo | — | PENDIENTE (SO) |
| Red local / HDMI / control remoto | — | PENDIENTE |

## 5b. Diagnóstico ADB 2026-12-17 [V-UNIDAD, diagnostics/reports/20261217-062142_-1-50-5555]

| Campo | Valor |
|---|---|
| Modelo / device | MiTV3 / `inception` (fabricante Xiaomi) |
| Plataforma | `monaco` (MStar), 4× ARMv7 (CPU part 0xc0d = Cortex-A17), máx 1,388 GHz |
| RAM visible | 1082 MB (2 GB físicos con reserva para video, por confirmar) |
| eMMC | 7456 MB |
| Android | 5.1.1 (SDK 22), build LMY47V, MIUI TV 7.6.9.1426 (9-jun-2017) |
| Fingerprint | `Xiaomi/inception/inception:5.1.1/LMY47V/1426:user/release-keys` |
| Kernel | 3.10.23 SMP PREEMPT (9-jun-2017) |
| Build | user / release-keys; `ro.secure=1`, `ro.debuggable=0`, `ro.adb.secure=1` |
| SELinux | Enforcing (aunque `ro.boot.selinux=permissive`) |
| Consola | `ro.boot.console=ttyS0` → kernel con consola serie activa (UART probable) |
| Panel | `ro.boot.mi.panel_buildin=false`, resolución configurada 3840×2160 |
| **Doble sistema** | **Confirmado**: system/system1, boot/boot1, tee/tee1, tvservice/tvservice1, tvconfig/tvconfig1, tvcustomer/tvcustomer1. Arranca del slot `ro.boot.system=0` |
| Ruta particiones | `/dev/block/platform/mstar_mci.0/by-name/` (coincide con patrón MStar) |
| Apps | 121 (111 sistema, 10 terceros, 6 deshabilitadas) |
| Audio ALSA | Tarjeta única "MStar MAD No.00". La entrada AV no aparece como dispositivo de audio Android (la gestiona tvservice de MStar) |

### ⚠️ Rastros de root previo (KingRoot/Kingo)
En `/system/xbin`: `su`, `ku.sud`, `krdem`, `supolicy`, `start_kusud.sh` (fechados 2016-10-26) y un symlink `su` creado el 2022-06-26. Son componentes típicos de KingRoot/KingUser, herramienta cerrada con historial de telemetría. **No se ha ejecutado `su`.** Estado funcional del root: **FUNCIONA** [V-UNIDAD 2026-12-17]: `su -c id` → `uid=0(root) gid=0(root) context=u:r:init:s0`, sin aviso en pantalla. Demonio `ku.sud` corriendo (PIDs 324/327). Root silencioso para cualquier app con acceso a `su` → riesgo de seguridad a resolver.

## 6. Historial de verificaciones

| Fecha | Qué se verificó | Reporte |
|---|---|---|
| 2026-12-17 | Identidad, build, particiones, seguridad, apps, audio | `diagnostics/reports/20261217-062142_-1-50-5555` |
