#!/usr/bin/env python3
"""
Gera os pacotes do TEO CODE para cada sistema (só stdlib; makepkg se houver):

    dist/TeoCode                 executável único (zipapp) — Linux/macOS genérico
    dist/Teo-Windows.zip         Windows: TeoCode.pyz + TeoCode.bat (dois cliques)
    dist/TeoCode-Arch.pkg.tar.zst  pacote Arch Linux (via makepkg, se disponível)
    dist/TeoCode-Ubuntu-Mint.deb pacote Debian/Ubuntu/Mint (montado à mão, formato .deb)
    dist/TeoCode-macOS.zip       app bundle macOS (.app) com o zipapp dentro

Uso:  python3 criar_executaveis.py
"""
from __future__ import annotations

import hashlib
import io
import os
import shutil
import stat
import subprocess
import tarfile
import tempfile
import zipapp
import zipfile

RAIZ = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(RAIZ, "dist")
VERSAO = "1.3.0"

MODULOS = ["teo.py", "mod_auto.py", "mod_debug.py", "mod_iot.py",
           "mod_plataforma.py", "mod_serv.py", "mod_ui.py"]

MAIN_TEOC = '''import sys

if len(sys.argv) > 1 and sys.argv[1] == "--teo-run":
    # Rodar um programa .teo pelo próprio executável (botão Rodar do TEO CODE).
    import teo
    raise SystemExit(teo.main([sys.argv[0]] + sys.argv[2:]))

import teo_code
teo_code.main()
'''


def _palco_zipapp(arquivos, main_code):
    palco = tempfile.mkdtemp(prefix="teo_build_")
    for arq in arquivos:
        shutil.copy(os.path.join(RAIZ, arq), os.path.join(palco, arq))
    with open(os.path.join(palco, "__main__.py"), "w", encoding="utf-8") as f:
        f.write(main_code)
    return palco


def montar_zipapp(nome, arquivos, main_code):
    palco = _palco_zipapp(arquivos, main_code)
    try:
        os.makedirs(DIST, exist_ok=True)
        alvo = os.path.join(DIST, nome)
        if os.path.exists(alvo):
            os.remove(alvo)
        zipapp.create_archive(palco, alvo, interpreter="/usr/bin/env python3",
                              compressed=True)
        os.chmod(alvo, os.stat(alvo).st_mode | stat.S_IEXEC
                 | stat.S_IXGRP | stat.S_IXOTH)
        print(f"{nome:28s} -> {alvo} ({os.path.getsize(alvo) / 1024:.0f} KB)")
        return alvo
    finally:
        shutil.rmtree(palco, ignore_errors=True)


def montar_windows():
    """Windows: .pyz puro + .bat de dois cliques num .zip só."""
    pasta = os.path.join(RAIZ, "dist-windows")
    os.makedirs(pasta, exist_ok=True)
    palco = _palco_zipapp(MODULOS + ["teo_code.py"], MAIN_TEOC)
    try:
        alvo = os.path.join(pasta, "TeoCode.pyz")
        if os.path.exists(alvo):
            os.remove(alvo)
        zipapp.create_archive(palco, alvo, compressed=True)  # .pyz puro (Windows)
    finally:
        shutil.rmtree(palco, ignore_errors=True)
    for arq in ("TeoCode.bat", "LEIA-ME-Windows.txt"):
        shutil.copy(os.path.join(RAIZ, "windows", arq), os.path.join(pasta, arq))
    os.makedirs(DIST, exist_ok=True)
    zipalvo = os.path.join(DIST, "Teo-Windows.zip")
    if os.path.exists(zipalvo):
        os.remove(zipalvo)
    with zipfile.ZipFile(zipalvo, "w", zipfile.ZIP_DEFLATED) as z:
        for arq in sorted(os.listdir(pasta)):
            z.write(os.path.join(pasta, arq), arq)
    print(f"{'Teo-Windows.zip':28s} -> {zipalvo} "
          f"({os.path.getsize(zipalvo) / 1024:.0f} KB)")


def _instalar_arquivos(stage_data: str):
    """Layout /usr/lib/teo-lang + /usr/bin/teocode usado por .pkg e .deb."""
    lib = os.path.join(stage_data, "usr", "lib", "teo-lang")
    os.makedirs(lib, exist_ok=True)
    for arq in MODULOS + ["teo_code.py"]:
        shutil.copy(os.path.join(RAIZ, arq), os.path.join(lib, arq))
    binpasta = os.path.join(stage_data, "usr", "bin")
    os.makedirs(binpasta, exist_ok=True)
    shutil.copy(os.path.join(RAIZ, "pacotes", "compartilhado", "teocode"),
                os.path.join(binpasta, "teocode"))
    os.chmod(os.path.join(binpasta, "teocode"), 0o755)
    apps = os.path.join(stage_data, "usr", "share", "applications")
    os.makedirs(apps, exist_ok=True)
    shutil.copy(os.path.join(RAIZ, "pacotes", "compartilhado", "teocode.desktop"),
                os.path.join(apps, "teocode.desktop"))
    pix = os.path.join(stage_data, "usr", "share", "pixmaps")
    os.makedirs(pix, exist_ok=True)
    shutil.copy(os.path.join(RAIZ, "imagens", "teo-logo.png"),
                os.path.join(pix, "teocode.png"))


def montar_arch():
    """Arch Linux: chama o makepkg do PKGBUILD em pacotes/arch, se houver."""
    if not shutil.which("makepkg"):
        print("Arch: makepkg não encontrado — pulei (rode `makepkg -si` em pacotes/arch)")
        return
    pasta_pkg = os.path.join(RAIZ, "pacotes", "arch")
    for antigo in _glob(os.path.join(pasta_pkg, "teo-lang-*.pkg.tar.zst")):
        os.remove(antigo)
    r = subprocess.run(["makepkg", "--noconfirm", "--skipinteg"],
                       cwd=pasta_pkg, capture_output=True, text=True)
    if r.returncode != 0:
        print("Arch: makepkg falhou:\n" + (r.stdout + r.stderr)[-800:])
        return
    achados = _glob(os.path.join(pasta_pkg, "teo-lang-*.pkg.tar.zst"))
    if achados:
        os.makedirs(DIST, exist_ok=True)
        destino = os.path.join(DIST, "TeoCode-Arch.pkg.tar.zst")
        shutil.copy(achados[0], destino)
        print(f"{'TeoCode-Arch.pkg.tar.zst':28s} -> {destino} "
              f"({os.path.getsize(destino) / 1024:.0f} KB)")
    for antigo in achados:
        os.remove(antigo)


def _glob(padrao):
    import glob as _g
    return sorted(_g.glob(padrao))


def _tar_gz_bytes(stage_data: str) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for raiz, _subpastas, arquivos in os.walk(stage_data):
            for nome in arquivos:
                caminho = os.path.join(raiz, nome)
                tar.add(caminho, arcname=os.path.relpath(caminho, stage_data),
                        recursive=False)
    return buf.getvalue()


def montar_deb():
    """Debian/Ubuntu/Mint: monta o .deb na mão (ar + control.tar.gz + data.tar.gz)."""
    palco = tempfile.mkdtemp(prefix="teo_deb_")
    try:
        data = os.path.join(palco, "data")
        _instalar_arquivos(data)
        docpasta = os.path.join(data, "usr", "share", "doc", "teo-lang")
        os.makedirs(docpasta, exist_ok=True)
        shutil.copy(os.path.join(RAIZ, "README.md"),
                    os.path.join(docpasta, "README.md"))
        shutil.copy(os.path.join(RAIZ, "LICENSE"),
                    os.path.join(docpasta, "copyright"))

        md5s = []
        for raiz, _s, arquivos in os.walk(data):
            for nome in sorted(arquivos):
                caminho = os.path.join(raiz, nome)
                rel = os.path.relpath(caminho, data)
                md5s.append(f"{hashlib.md5(open(caminho, 'rb').read()).hexdigest()}"
                            f"  ./usr/{rel}\n" if rel.startswith("usr/") is False
                            else f"{hashlib.md5(open(caminho, 'rb').read()).hexdigest()}"
                                 f"  ./{rel}\n")
        controle = (
            "Package: teo-lang\n"
            f"Version: {VERSAO}\n"
            "Section: interpreters\n"
            "Priority: optional\n"
            "Architecture: all\n"
            "Maintainer: kakaroto757\n"
            "Depends: python3 (>= 3.10), python3-tk\n"
            "Installed-Size: 1024\n"
            "Homepage: https://github.com/kakaroto757/teo-lang\n"
            "Description: Linguagem Téo + TEO CODE (IDE)\n"
            " Linguagem de programação direta (comando: argumento) com\n"
            " editor próprio, web full-stack, automação e IoT/ESP32.\n"
        )
        buf_c = io.BytesIO()
        with tarfile.open(fileobj=buf_c, mode="w:gz") as tar:
            for nome, conteudo in (("control", controle),
                                   ("md5sums", "".join(md5s))):
                info = tarfile.TarInfo("./" + nome)
                dados = conteudo.encode("utf-8")
                info.size = len(dados)
                info.mtime = 0
                tar.addfile(info, io.BytesIO(dados))

        membros = [("debian-binary", b"2.0\n"),
                   ("control.tar.gz", buf_c.getvalue()),
                   ("data.tar.gz", _tar_gz_bytes(data))]
        os.makedirs(DIST, exist_ok=True)
        alvo = os.path.join(DIST, "TeoCode-Ubuntu-Mint.deb")
        with open(alvo, "wb") as f:
            f.write(b"!<arch>\n")
            for nome, dados in membros:
                cab = (f"{nome:<16}{0:<12}{0:<6}{0:<6}{'100644':<8}{len(dados):<10}`\n")
                f.write(cab.encode("ascii"))
                f.write(dados)
                if len(dados) % 2:
                    f.write(b"\n")
        print(f"{'TeoCode-Ubuntu-Mint.deb':28s} -> {alvo} "
              f"({os.path.getsize(alvo) / 1024:.0f} KB)")
    finally:
        shutil.rmtree(palco, ignore_errors=True)


def _icns_de_png(png_bytes: bytes) -> bytes:
    """Monta um .icns mínimo com uma única imagem PNG (512x512 = 'ic09')."""
    entrada = b"ic09" + (len(png_bytes) + 8).to_bytes(4, "big") + png_bytes
    total = 8 + len(entrada)
    return b"icns" + total.to_bytes(4, "big") + entrada


def montar_macos(zipapp_path: str):
    """macOS: TeoCode.app (bundle) com o mesmo zipapp dentro, zipado."""
    palco = tempfile.mkdtemp(prefix="teo_mac_")
    try:
        app = os.path.join(palco, "TeoCode.app")
        macos = os.path.join(app, "Contents", "MacOS")
        recursos = os.path.join(app, "Contents", "Resources")
        os.makedirs(macos)
        os.makedirs(recursos)
        shutil.copy(zipapp_path, os.path.join(macos, "TeoCode"))
        os.chmod(os.path.join(macos, "TeoCode"), 0o755)
        plist = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key><string>TeoCode</string>
    <key>CFBundleDisplayName</key><string>TEO CODE</string>
    <key>CFBundleIdentifier</key><string>ai.teo.code</string>
    <key>CFBundleExecutable</key><string>TeoCode</string>
    <key>CFBundleIconFile</key><string>teocode.icns</string>
    <key>CFBundlePackageType</key><string>APPL</string>
    <key>CFBundleShortVersionString</key><string>{VERSAO}</string>
    <key>CFBundleVersion</key><string>{VERSAO}</string>
    <key>NSHighResolutionCapable</key><true/>
</dict>
</plist>
'''
        with open(os.path.join(app, "Contents", "Info.plist"), "w",
                  encoding="utf-8") as f:
            f.write(plist)
        try:
            from PIL import Image
            logo = Image.open(os.path.join(RAIZ, "imagens", "teo-logo.png"))
            logo512 = io.BytesIO()
            logo.convert("RGBA").resize((512, 512)).save(logo512, format="PNG")
            with open(os.path.join(recursos, "teocode.icns"), "wb") as f:
                f.write(_icns_de_png(logo512.getvalue()))
        except ImportError:
            pass
        os.makedirs(DIST, exist_ok=True)
        alvo = os.path.join(DIST, "TeoCode-macOS.zip")
        if os.path.exists(alvo):
            os.remove(alvo)
        with zipfile.ZipFile(alvo, "w", zipfile.ZIP_DEFLATED) as z:
            for raiz_w, _s, arquivos in os.walk(app):
                for nome in arquivos:
                    caminho = os.path.join(raiz_w, nome)
                    z.write(caminho, os.path.relpath(caminho, palco))
        print(f"{'TeoCode-macOS.zip':28s} -> {alvo} "
              f"({os.path.getsize(alvo) / 1024:.0f} KB)")
    finally:
        shutil.rmtree(palco, ignore_errors=True)


def main():
    alvo = montar_zipapp("TeoCode", MODULOS + ["teo_code.py"], MAIN_TEOC)
    montar_windows()
    montar_arch()
    montar_deb()
    montar_macos(alvo)
    print()
    print("Pronto! Linux/macOS genérico: ./dist/TeoCode")
    print("Windows: descompacte dist/Teo-Windows.zip e dê dois cliques no .bat")


if __name__ == "__main__":
    main()
