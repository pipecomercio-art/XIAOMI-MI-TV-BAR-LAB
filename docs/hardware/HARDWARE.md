# LAB-01 — Hardware discovery

## Checklist sin abrir el equipo

- [ ] Foto de cada cara con conectores (rotulados legibles).
- [ ] Formato físico del AV-in (RCA ×3 / jack 3,5 mm 4 polos / propietario).
- [ ] ¿Existe S/PDIF? ¿Óptico o coaxial? ¿Rotulado IN u OUT?
- [ ] MI PORT: forma física, ¿hay adaptador a HDMI?
- [ ] Line-out 2,5 mm (subwoofer).
- [ ] Etiqueta completa (sin publicar MAC/serie).
- [ ] Fuente 19 V 3,42 A: polaridad y estado del conector.
- [ ] Control remoto: Bluetooth o IR.

## Checklist abriendo el equipo (solo con autorización)

- [ ] Fotos de placa principal, ambos lados.
- [ ] Identificar: SoC, eMMC (marca/modelo), DRAM, amplificador de audio, chip Wi-Fi/BT.
- [ ] Buscar pads UART (TX/RX/GND, 3,3 V). Medir con multímetro antes de conectar.
- [ ] Versión de PCB / revisión.

## Interfaces de comunicación candidatas

| Interfaz | Uso | Estado |
|---|---|---|
| ADB por red | Diagnóstico | Por verificar |
| ADB por USB | Diagnóstico | Requiere cable USB A-A, verificar puerto |
| UART (pads o VGA 12/15) | Consola MBoot/kernel | Hipótesis comunidad MStar |
| USB (MBoot upgrade) | Recovery | Por verificar |

## Hardware a comprar (solo tras confirmar)

- Adaptador USB-UART 3,3 V (CP2102/CH340/FT232) — solo si se confirman pads o pines.
