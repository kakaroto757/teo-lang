"""
Automação de desktop, navegador e bots do Téo.

Nada aqui é importado no início do programa: pyautogui, Pillow etc. só são
carregados quando o comando correspondente aparece. Se faltar alguma coisa,
o programa mostra um aviso ensinando o pacman e continua vivo.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import urllib.parse
import urllib.request
import webbrowser


def _pyautogui():
    """Importa pyautogui só na hora do uso (pode não estar instalado)."""
    try:
        import pyautogui
    except ImportError:
        return None
    return pyautogui


class Falta(RuntimeError):
    """Dependência opcional ausente: o Téo avisa e continua."""


def _faltou(comando: str, precisa: str, pacman: str):
    import os
    if os.name == "nt":
        dica = "No Windows instale com: pip install pyautogui"
    else:
        import mod_plataforma
        if "xdotool" in pacman:
            dica = ("instale com: "
                    + mod_plataforma.comando_instalar("xdotool")
                    + " (e pip install pyautogui, se preferir)")
        else:
            dica = f"instale com: {mod_plataforma.comando_instalar(pacman)}"
    raise Falta(
        f"o comando '{comando}' precisa de {precisa}. {dica}"
    )


# ---------------------------------------------------------------------------
# Mouse e teclado
# ---------------------------------------------------------------------------

def mover(x: int, y: int):
    pag = _pyautogui()
    if pag:
        pag.moveTo(x, y)
        return
    if shutil.which("xdotool"):
        subprocess.run(["xdotool", "mousemove", str(x), str(y)], check=False)
        return
    _faltou("mov:", "pyautogui ou xdotool", "xdotool python-pyautogui")


def clicar(x=None, y=None):
    pag = _pyautogui()
    if pag:
        pag.click(x, y) if x is not None else pag.click()
        return
    if shutil.which("xdotool"):
        comando = ["xdotool", "click", "1"]
        if x is not None:
            comando = [
                "xdotool", "mousemove", str(x), str(y),
                "click", "1",
            ]
        subprocess.run(comando, check=False)
        return
    _faltou("cli:", "pyautogui ou xdotool", "xdotool python-pyautogui")


def digitar(texto: str):
    pag = _pyautogui()
    if pag:
        pag.write(texto, interval=0.02)
        return
    if shutil.which("xdotool"):
        subprocess.run(
            ["xdotool", "type", "--clearmodifiers", "--", texto], check=False
        )
        return
    _faltou("dig:", "pyautogui ou xdotool", "xdotool python-pyautogui")


def tecla(combinacao: str):
    pag = _pyautogui()
    if pag:
        teclas = [parte.strip() for parte in combinacao.split("+") if parte.strip()]
        if len(teclas) == 1:
            pag.press(teclas[0])
        else:
            pag.hotkey(*teclas)
        return
    if shutil.which("xdotool"):
        subprocess.run(
            ["xdotool", "key", "--clearmodifiers", combinacao], check=False
        )
        return
    _faltou("tec:", "pyautogui ou xdotool", "xdotool python-pyautogui")


# ---------------------------------------------------------------------------
# Tela e navegador
# ---------------------------------------------------------------------------

def capturar(caminho: str):
    """Tenta Pillow, depois scrot/gnome-screenshot/ImageMagick."""
    try:
        from PIL import ImageGrab
        ImageGrab.grab().save(caminho)
        return
    except Exception:
        pass

    tentativas = [
        ["scrot", caminho],
        ["gnome-screenshot", "-f", caminho],
        ["import", "-window", "root", caminho],
    ]
    # Último recurso no Linux/X11: ffmpeg capturando a tela.
    import os as _os
    if _os.environ.get("DISPLAY") and shutil.which("ffmpeg"):
        tentativas.append([
            "ffmpeg", "-y", "-f", "x11grab", "-i",
            _os.environ["DISPLAY"], "-frames:v", "1", caminho,
        ])
    for comando in tentativas:
        if shutil.which(comando[0]):
            subprocess.run(comando, check=True)
            return

    _faltou("cap:", "scrot, gnome-screenshot ou Pillow", "scrot")


def abrir_navegador(url: str):
    if not webbrowser.open(url):
        raise RuntimeError(f"não consegui abrir o navegador em {url}")


# ---------------------------------------------------------------------------
# Webhook e Telegram
# ---------------------------------------------------------------------------

def webhook(url: str, texto):
    dados = json.dumps({"content": str(texto)}).encode("utf-8")
    pedido = urllib.request.Request(
        url,
        data=dados,
        headers={"Content-Type": "application/json", "User-Agent": "Teo/1.0"},
    )
    try:
        with urllib.request.urlopen(pedido, timeout=20) as resposta:
            return resposta.read().decode("utf-8", errors="replace")
    except Exception as exc:
        raise RuntimeError(f"falha ao enviar webhook: {exc}") from exc


def telegram_atualizacoes(token: str, offset=None):
    parametros = {"timeout": 25}
    if offset is not None:
        parametros["offset"] = offset
    url = (
        f"https://api.telegram.org/bot{token}/getUpdates?"
        + urllib.parse.urlencode(parametros)
    )
    try:
        with urllib.request.urlopen(url, timeout=40) as resposta:
            dados = json.loads(resposta.read().decode("utf-8"))
    except Exception as exc:
        raise RuntimeError(f"falha no Telegram: {exc}") from exc
    return dados.get("result", [])


def telegram_enviar(token: str, chat_id, texto: str):
    dados = urllib.parse.urlencode(
        {"chat_id": chat_id, "text": str(texto)}
    ).encode("utf-8")
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        with urllib.request.urlopen(url, data=dados, timeout=20):
            pass
    except Exception as exc:
        raise RuntimeError(f"falha ao responder no Telegram: {exc}") from exc
