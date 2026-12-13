#!/bin/bash
# Instalador do Téo para Linux — Arch, Debian/Ubuntu, Fedora, openSUSE, Void e Alpine.
# Instala Python e os pacotes opcionais (GUI, som, automação) da sua distro.
set -e
cd "$(dirname "$0")"

instalar_opcionais() {
    # Pacotes opcionais (GUI, som, automação) com o nome certo de cada distro.
    if command -v pacman >/dev/null; then
        sudo pacman -S --needed tk python-pillow mpv libnotify xdotool scrot ffmpeg || true
    elif command -v apt-get >/dev/null; then
        sudo apt-get install -y python3-tk python3-pil mpv libnotify-bin xdotool scrot ffmpeg || true
    elif command -v dnf >/dev/null; then
        sudo dnf install -y python3-tkinter python3-pillow mpv libnotify xdotool scrot ffmpeg || true
    elif command -v zypper >/dev/null; then
        sudo zypper install -y python3-tk python3-pillow mpv libnotify-tools xdotool scrot ffmpeg || true
    elif command -v xbps-install >/dev/null; then
        sudo xbps-install -y python3-tkinter python3-Pillow mpv libnotify xdotool scrot ffmpeg || true
    elif command -v apk >/dev/null; then
        sudo apk add py3-tkinter py3-pillow mpv libnotify xdotool scrot ffmpeg || true
    else
        echo "Gerenciador de pacotes não reconhecido; instale Python 3 + venv manualmente."
    fi
}

if ! command -v python3 >/dev/null; then
    echo "Python 3 não encontrado, instalando..."
    if command -v pacman >/dev/null; then sudo pacman -S --needed python
    elif command -v apt-get >/dev/null; then sudo apt-get install -y python3 python3-venv python3-pip
    elif command -v dnf >/dev/null; then sudo dnf install -y python3 python3-pip
    elif command -v zypper >/dev/null; then sudo zypper install -y python3
    elif command -v xbps-install >/dev/null; then sudo xbps-install -y python3 python3-pip
    elif command -v apk >/dev/null; then sudo apk add python3 py3-pip
    else echo "Instale o Python 3 pelo gerenciador da sua distro e rode de novo."; exit 1; fi
fi

instalar_opcionais

echo
echo "Téo pronto! Rode:"
echo "  python3 teo.py exemplos/debug.teo"
