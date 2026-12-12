"""
Detecção de plataforma/distribuição para mensagens de instalação.

Usado por teo.py, mod_ui.py e mod_auto.py para mostrar o comando certo
de cada distro Linux (pacman/apt/dnf/zypper/xbps/apk) em vez de só pacman.
"""

from __future__ import annotations

import os
import shutil

# Nome do pacote por gerenciador, para cada chave lógica.
PACOTES = {
    "tk": {"pacman": "tk", "apt": "python3-tk", "dnf": "python3-tkinter",
           "zypper": "python3-tk", "xbps": "python3-tkinter",
           "apk": "py3-tkinter"},
    "pillow": {"pacman": "python-pillow", "apt": "python3-pil",
               "dnf": "python3-pillow", "zypper": "python3-pillow",
               "xbps": "python3-Pillow", "apk": "py3-pillow"},
    "mpv": {"pacman": "mpv", "apt": "mpv", "dnf": "mpv", "zypper": "mpv",
            "xbps": "mpv", "apk": "mpv"},
    "libnotify": {"pacman": "libnotify", "apt": "libnotify-bin",
                  "dnf": "libnotify", "zypper": "libnotify-tools",
                  "xbps": "libnotify", "apk": "libnotify"},
    "xdotool": {"pacman": "xdotool", "apt": "xdotool", "dnf": "xdotool",
                "zypper": "xdotool", "xbps": "xdotool", "apk": "xdotool"},
    "scrot": {"pacman": "scrot", "apt": "scrot", "dnf": "scrot",
              "zypper": "scrot", "xbps": "scrot", "apk": "scrot"},
    "ffmpeg": {"pacman": "ffmpeg", "apt": "ffmpeg", "dnf": "ffmpeg",
               "zypper": "ffmpeg", "xbps": "ffmpeg", "apk": "ffmpeg"},
    "python": {"pacman": "python", "apt": "python3 python3-venv",
               "dnf": "python3 python3-pip", "zypper": "python3",
               "xbps": "python3 python3-pip", "apk": "python3 py3-pip"},
}

_ORDEM = [
    ("pacman", "sudo pacman -S {pacotes}"),
    ("apt-get", "sudo apt-get install -y {pacotes}"),
    ("dnf", "sudo dnf install -y {pacotes}"),
    ("zypper", "sudo zypper install -y {pacotes}"),
    ("xbps-install", "sudo xbps-install -y {pacotes}"),
    ("apk", "sudo apk add {pacotes}"),
]


def gerenciador() -> str:
    """Nome do gerenciador de pacotes desta distro ('pacman', 'apt', ...)."""
    if os.name == "nt":
        return "windows"
    for binario, _template in _ORDEM:
        if shutil.which(binario):
            return "apt" if binario == "apt-get" else binario.replace("-install", "")
    return "desconhecido"


def comando_instalar(chaves) -> str:
    """Comando completo p/ instalar pacotes lógicos (ex.: ['tk', 'mpv'])."""
    if isinstance(chaves, str):
        chaves = [chaves]
    gerente = gerenciador()
    if gerente == "windows":
        return "pip install pillow"
    template = next((t for b, t in _ORDEM if b.startswith(
        {"apt": "apt-get", "xbps": "xbps-install"}.get(gerente, gerente))), None)
    if template is None:
        return "sudo pacman -S " + " ".join(chaves)
    nomes = []
    for chave in chaves:
        mapa = PACOTES.get(chave, {})
        nomes.append(mapa.get(gerente, chave))
    return template.format(pacotes=" ".join(nomes))


def distro() -> str:
    """ID da distro ('arch', 'debian', ...) pelo /etc/os-release, se houver."""
    if os.name == "nt":
        return "windows"
    try:
        with open("/etc/os-release", encoding="utf-8") as arq:
            for linha in arq:
                if linha.startswith("ID="):
                    return linha.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    return gerenciador()
