# Téo no Linux e no Windows

A linguagem Téo roda nos dois sistemas com o mesmo código `.teo`.
Este guia resume o que foi adaptado e como instalar em cada um.

## Linux (Arch, Debian/Ubuntu, Fedora, openSUSE, Void, Alpine)

```bash
chmod +x instalar_linux.sh && ./instalar_linux.sh
python3 teo.py exemplos/debug.teo
```

O instalador detecta o gerenciador de pacotes da distro (pacman, apt,
dnf, zypper, xbps ou apk) e instala Python + opcionais com os **nomes
certos de cada distro** (ex.: `python3-tk` no Debian, `python3-tkinter`
no Fedora). As mensagens de erro de dependência faltante no código
também mostram o comando da sua distro (`mod_plataforma.py`).

## Windows

1. Instale o Python do [python.org](https://www.python.org/downloads/)
   marcando **"Add python.exe to PATH"** e **tcl/tk and Tk**.
2. Dê dois cliques em **`instalar_windows.bat`** (ele só confere o Python —
   o núcleo não tem dependência obrigatória).
3. Rode com:

```bat
python teo.py exemplos\debug.teo
```

## O que foi portado

- **Terminal integrado do Téo Code**: no Linux usa pseudo-terminal
  (`pty`, para `input`/`getpass`); no Windows usa pipes do processo —
  `ler:`/`ocu:` continuam funcionando, e o botão Parar usa `terminate()`.
- **`som:` no Windows** toca `.wav` com `winsound` e MP3/outros formatos
  pelo `winmm` (MCI) nativo, sem player externo; no Linux tenta
  mpv/ffplay/cvlc/mpg123/paplay/aplay/pw-play, conforme o que a distro tiver.
- **`not:` no Windows** mostra uma caixa de diálogo nativa
  (`MessageBoxW`) em vez do `notify-send`.
- **Automação (`mov:`/`cli:`/...)**: no Windows o caminho é o `pyautogui`
  (`pip install pyautogui`); os avisos de dependência faltante agora
  mostram a dica certa para cada sistema.
- **Saída do console em UTF-8** nos dois sistemas (o Windows usa cp1252
  por padrão e quebraria acentos).
- **Compilador `--build`**: no Linux/macOS gera executável único
  (zipapp com shebang) em `dist/`; no Windows usa PyInstaller para gerar
  `dist/<nome>.exe` — e, se o PyInstaller não estiver instalado, gera
  `<nome>.pyz` + `<nome>.bat` que rodam com o Python já instalado.

## Limitações conhecidas

- O executável gerado com `--build` precisa de Python 3 instalado no
  destino (no Linux é o `python3` do sistema; no Windows, o do python.org).
  Com PyInstaller no Windows, o `.exe` fica independente.
- GUI (`esc jan:` etc.) precisa do Tkinter: no Arch é o pacote `tk`;
  no Windows vem junto do instalador oficial do Python.
