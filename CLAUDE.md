MI-TV-BAR-LAB - instrucciones para agentes (Claude Code / Codex)

Contexto
Proyecto de ingenieria inversa sobre una Xiaomi TV Host MDZ-18-DA (MStar 6A928, MIUI TV antiguo). Dos lineas separadas: AUDIO (prioridad 1, integrar Samsung The Frame por cable, ver docs/audio) y LAB (diagnostico, acceso, firmware, recovery, modernizacion, ver ROADMAP.md).

Nivel autorizado
EXPERIMENTAL, pero con diagnostico de solo lectura primero.

Reglas duras
1. Nunca asumir compatibilidad de firmware por similitud de modelo. MDZ-18-DA no es MDZ-18-AA. Un paquete es candidato solo si coincide con ro.product.device, ro.product.model y fingerprint de nuestra unidad.
2. No escribir particiones sin un mecanismo de recuperacion ya probado (docs/recovery).
3. No flashear, reiniciar al bootloader, desinstalar, deshabilitar ni cambiar settings sin autorizacion explicita del usuario en el chat.
4. Todo diagnostico nuevo va por scripts/discovery y debe pasar readonly_guard.py. Si un comando no pasa la guardia, no se fuerza: se pide autorizacion.
5. firmware/original es intocable. Se trabaja sobre copias en firmware/extracted. Cada archivo con SHA-256 en firmware/checksums.
6. Firmware descargado es no confiable: analizar en carpeta aislada, nunca ejecutar sus binarios.
7. En toda documentacion separar: hecho verificado (con reporte citado), hipotesis (con fuente) y pregunta pendiente. Usar las etiquetas de INVENTORY.md.
8. Cada modificacion se registra en CHANGELOG.md con su procedimiento de reversion.
9. No recomendar compras hasta confirmar interfaces con fotos o reportes.
10. No publicar MAC ni numero de serie en el repo.

Flujo de trabajo
Al recibir un reporte nuevo en diagnostics/reports: leer SUMMARY.md, actualizar INVENTORY.md (pasar PENDIENTE a V-UNIDAD citando la carpeta del reporte), actualizar docs del modulo y CHANGELOG.md.

Leer primero
docs/ESTADO-ACTUAL.md (estado y problemas abiertos), docs/cec/CEC-IMPOSTOR.md, CHANGELOG.md.

Reglas adicionales
11. Nada de HDCP (ni extraer claves ni saltarse la proteccion).
12. Secretos en .secrets (token del Samsung, keystore): nunca se versionan ni se muestran.
13. En los dialogos de instalacion de Xiaomi no marcar Apply to all; en Google Play Protect elegir Rechazar.
14. Tras reiniciar la barra, ADB vuelve solo a ~45 s (experiments/cecbar/cecbar-wrapper.sh). Si no vuelve: abrir Configuracion por el puerto 6095 (ver docs/ESTADO-ACTUAL.md) y Cuenta y seguridad > Depuracion ADB.
15. Responder al usuario siempre en espanol.

Comandos utiles
Compilar cecbar: python3 -m ziglang cc -target arm-linux-musleabi -mcpu=cortex_a7 -static -O2 -s -o cecbar cecbar.c
Root en la barra: adb shell "su -c '...'"
python3 scripts/discovery/adb_discovery.py --connect IP
python3 scripts/discovery/adb_discovery.py --dry-run
python3 scripts/analysis/verify_report.py diagnostics/reports/CARPETA
python3 scripts/recovery/hash_tree.py firmware/original --write firmware/checksums/original.sha256
python3 tests/test_discovery.py
