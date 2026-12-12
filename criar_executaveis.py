#!/usr/bin/env python3
"""
Gera os executáveis únicos da Téo (arquivo único, só stdlib via zipapp):

    dist/TeoCode    TEO CODE completo (editor + interpretador Téo embutido).
                    Dê dois cliques (ou rode no terminal) e ele abre a IDE;
                    os programas são rodados pelo próprio executável
                    (modo interno `--teo-run`, usado pelo botão Rodar).

    dist/TeoESP32   um ESP32 virtual que roda Téo: servidor HTTP na porta
                    8080 falando o protocolo do firmware-ponte, com OLED e
                    matriz ASCII no terminal. Conecte do programa Téo com
                    `placa: "127.0.0.1:8080"`.

Uso:  python3 criar_executaveis.py

Requer apenas Python 3.10+ instalado na máquina de destino (mesma regra do
núcleo da Téo).
"""
from __future__ import annotations

import os
import shutil
import stat
import tempfile
import zipapp

RAIZ = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(RAIZ, "dist")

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

MAIN_ESP32 = '''import esp32_virtual

esp32_virtual.main()
'''


def montar(nome: str, arquivos: list[str], main_code: str) -> str:
    """Empacota `arquivos` + __main__.py num único executável zipapp."""
    palco = tempfile.mkdtemp(prefix="teo_build_")
    try:
        for arq in arquivos:
            shutil.copy(os.path.join(RAIZ, arq), os.path.join(palco, arq))
        with open(os.path.join(palco, "__main__.py"), "w", encoding="utf-8") as f:
            f.write(main_code)
        os.makedirs(DIST, exist_ok=True)
        alvo = os.path.join(DIST, nome)
        if os.path.exists(alvo):
            os.remove(alvo)
        zipapp.create_archive(palco, alvo, interpreter="/usr/bin/env python3",
                              compressed=True)
        os.chmod(alvo, os.stat(alvo).st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
        print(f"{nome:12s} -> {alvo} ({os.path.getsize(alvo) / 1024:.0f} KB)")
        return alvo
    finally:
        shutil.rmtree(palco, ignore_errors=True)


def main():
    montar("TeoCode", MODULOS + ["teo_code.py"], MAIN_TEOC)
    montar("TeoESP32", ["mod_iot.py", "esp32_virtual.py"], MAIN_ESP32)
    print()
    print("Pronto! Rode:  ./dist/TeoCode   e   ./dist/TeoESP32 --porta=8080")


if __name__ == "__main__":
    main()
