#!/usr/bin/env python3
"""Gera o logo oficial da linguagem Téo (`teo-logo.png`).

Composição: um **T** grande, **dois pontos** ao lado (o `T:` da sintaxe)
e, embaixo, um letreiro em formato de placa escrito **teo**.

    python3 gerar_logo.py        # requer Pillow (PIL)

Saída: `teo-logo.png` (1200×1200, fundo escuro arredondado).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SAIDA = Path(__file__).resolve().parent / "teo-logo.png"
FONTE_BOLD = "/usr/share/fonts/liberation/LiberationSans-Bold.ttf"
FONTE_ALT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

FUNDO = (13, 17, 23, 255)        # #0d1117 (tema escuro do GitHub)
BORDA = (48, 54, 61, 255)        # #30363d
PLACA = (22, 27, 34, 255)        # #161b22
BRANCO = (230, 237, 243, 255)    # #e6edf3
AZUL = (88, 166, 255, 255)       # #58a6ff


def fonte(tamanho):
    for caminho in (FONTE_BOLD, FONTE_ALT):
        try:
            return ImageFont.truetype(caminho, tamanho)
        except OSError:
            continue
    return ImageFont.load_default()


def main():
    tam = 1200
    img = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([10, 10, tam - 10, tam - 10], radius=210,
                        fill=FUNDO, outline=BORDA, width=7)

    # --- T grande + dois pontos ao lado (o "T:" da sintaxe)
    fonte_t = fonte(540)
    caixa_t = d.textbbox((0, 0), "T", font=fonte_t)
    larg_t, alt_t = caixa_t[2] - caixa_t[0], caixa_t[3] - caixa_t[1]
    tx = tam // 2 - larg_t // 2 - 95 - caixa_t[0]
    ty = 405 - alt_t // 2 - caixa_t[1]
    d.text((tx, ty), "T", font=fonte_t, fill=BRANCO)

    raio_ponto = 54
    px = tx + caixa_t[0] + larg_t + 80
    for fracao in (0.30, 0.74):
        py = ty + caixa_t[1] + alt_t * fracao
        d.ellipse([px - raio_ponto, py - raio_ponto,
                   px + raio_ponto, py + raio_ponto], fill=AZUL)

    # --- letreiro "teo" numa placa arredondada
    larg_p, alt_p, y_p = 580, 210, 790
    x_p = (tam - larg_p) // 2
    d.rounded_rectangle([x_p, y_p, x_p + larg_p, y_p + alt_p], radius=105,
                        fill=PLACA, outline=AZUL, width=9)
    fonte_teo = fonte(178)
    caixa_teo = d.textbbox((0, 0), "teo", font=fonte_teo)
    larg_teo, alt_teo = caixa_teo[2] - caixa_teo[0], caixa_teo[3] - caixa_teo[1]
    d.text((x_p + (larg_p - larg_teo) // 2 - caixa_teo[0],
            y_p + (alt_p - alt_teo) // 2 - caixa_teo[1]),
           "teo", font=fonte_teo, fill=AZUL)

    img.save(SAIDA)
    print("logo salvo em", SAIDA, img.size)
    gerar_social()


def gerar_social():
    """Versão 1280×640 (foto/social preview do repositório no GitHub)."""
    larg, alt = 1280, 640
    img = Image.new("RGBA", (larg, alt), FUNDO)
    d = ImageDraw.Draw(img)

    fonte_t = fonte(330)
    caixa_t = d.textbbox((0, 0), "T", font=fonte_t)
    larg_t, alt_t = caixa_t[2] - caixa_t[0], caixa_t[3] - caixa_t[1]
    tx = 235 - caixa_t[0]
    ty = alt // 2 - alt_t // 2 - 30 - caixa_t[1]
    d.text((tx, ty), "T", font=fonte_t, fill=BRANCO)

    raio_ponto = 34
    px = tx + caixa_t[0] + larg_t + 52
    for fracao in (0.30, 0.74):
        py = ty + caixa_t[1] + alt_t * fracao
        d.ellipse([px - raio_ponto, py - raio_ponto,
                   px + raio_ponto, py + raio_ponto], fill=AZUL)

    fonte_teo = fonte(230)
    caixa_teo = d.textbbox((0, 0), "teo", font=fonte_teo)
    d.text((px + 105 - caixa_teo[0], alt // 2 - 110 - caixa_teo[1]),
           "teo", font=fonte_teo, fill=BRANCO)

    fonte_sub = fonte(42)
    d.text((px + 112, alt // 2 + 128), "linguagem de programação direta",
           font=fonte_sub, fill=(139, 148, 158, 255))

    saida = Path(__file__).resolve().parent / "teo-social-preview.png"
    img.save(saida)
    print("social preview salvo em", saida, img.size)


if __name__ == "__main__":
    main()
