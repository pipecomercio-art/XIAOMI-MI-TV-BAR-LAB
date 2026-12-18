"""Guardia de solo lectura para comandos `adb shell`.

Un comando solo se ejecuta si:
  1. Empieza con un prefijo de la lista blanca, y
  2. No contiene ningún token u operador de la lista negra.

Ante la duda, se rechaza. Para ejecutar algo fuera de esta guardia hace falta
autorización explícita del usuario y otro script (no este).
"""

import re
import shlex

# Prefijos permitidos (comando base + subcomando de lectura).
ALLOWED_PREFIXES = (
    "getprop",
    "uname",
    "id",
    "whoami",
    "date",
    "uptime",
    "cat /proc/",
    "cat /sys/",
    "cat /system/build.prop",
    "cat /default.prop",
    "ls ",
    "df",
    "mount",          # sin argumentos = listar (ver chequeo especial)
    "ps",
    "service list",
    "pm list ",
    "pm path ",
    "dumpsys ",
    "settings list ",
    "settings get ",
    "getenforce",
    "logcat -d",
    "dmesg",
    "ip addr",
    "ip route",
    "netcfg",
    "ifconfig",
    "which ",
    "wm size",
    "wm density",
    "cmd package list ",
    "echo ",
)

# Tokens que nunca pueden aparecer como palabra.
FORBIDDEN_WORDS = {
    "rm", "rmdir", "mv", "cp", "dd", "mkfs", "format", "flash", "fastboot",
    "reboot", "shutdown", "setprop", "stop", "start", "kill", "killall",
    "install", "uninstall", "disable", "disable-user", "enable", "clear",
    "hide", "unhide", "suspend", "grant", "revoke", "put", "delete", "reset",
    "chmod", "chown", "chcon", "ln", "touch", "mkdir", "remount", "su",
    "am", "input", "svc", "wipe", "sendevent", "tee", "truncate", "sed",
    "write", "push", "pull", "restorecon", "setenforce", "insmod", "rmmod",
    "-o", "rw", "-c",
}

# Operadores de shell que permitirían encadenar o redirigir.
FORBIDDEN_CHARS = (";", "&", "|", ">", "<", "`", "$(", "\n")


class ReadOnlyViolation(ValueError):
    pass


def check(cmd: str) -> str:
    """Devuelve el comando si es seguro; si no, lanza ReadOnlyViolation."""
    c = cmd.strip()
    if not c:
        raise ReadOnlyViolation("comando vacío")
    for ch in FORBIDDEN_CHARS:
        if ch in c:
            raise ReadOnlyViolation(f"operador prohibido {ch!r} en: {c}")
    if not any(c == p.strip() or c.startswith(p) for p in ALLOWED_PREFIXES):
        raise ReadOnlyViolation(f"no está en la lista blanca: {c}")
    try:
        words = shlex.split(c)
    except ValueError as e:
        raise ReadOnlyViolation(f"no se pudo analizar: {c} ({e})")
    bad = [w for w in words if w in FORBIDDEN_WORDS]
    # 'settings get', 'pm list', 'dumpsys' son de lectura; sus argumentos no
    # pueden traer verbos de escritura (ya cubiertos por FORBIDDEN_WORDS).
    if bad:
        raise ReadOnlyViolation(f"palabra prohibida {bad} en: {c}")
    # 'mount' solo sin argumentos (listar).
    if words[0] == "mount" and len(words) > 1:
        raise ReadOnlyViolation(f"mount con argumentos no permitido: {c}")
    # 'echo' solo para marcadores simples (sin variables).
    if words[0] == "echo" and re.search(r"[\$\\]", c):
        raise ReadOnlyViolation(f"echo con expansión no permitido: {c}")
    return c
