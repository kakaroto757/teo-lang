#!/usr/bin/env python3
"""
Gera o site de documentação da Téo a partir do DOCS_TEO.md.

Uso:
    python gerar_site_docs.py
    python teo.py exemplos/site_docs.teo   (abre http://localhost:8084)
"""

import html
import os
import re
import unicodedata

PASTA = os.path.dirname(os.path.abspath(__file__))
ORIGEM = os.path.join(PASTA, "docs", "DOCS_TEO.md")
DESTINO = os.path.join(PASTA, "exemplos", "site_docs.teo")

CSS = (
    "main{width:min(940px,95vw);align-items:stretch}"
    "h2{color:#c678dd;border-bottom:1px solid #30363d;padding-bottom:6px}"
    "h3{color:#56b6c2;margin-top:22px}"
    "code{background:#0d1117;padding:1px 6px;border-radius:6px;color:#e5c07b}"
    "pre{background:#0d1117;padding:12px;border-radius:10px;overflow-x:auto}"
    "pre code{background:none;padding:0;color:#cdd6f4}"
    "nav{display:flex;flex-wrap:wrap;gap:6px}"
    "nav a{color:#9da7b3;text-decoration:none;border:1px solid #30363d;"
    "padding:4px 10px;border-radius:999px;font-size:.85rem}"
    "nav a:hover{color:#fff;border-color:#2ea043}"
    ".ficha{margin:2px 0;color:#c9d4e3}"
    "blockquote{border-left:3px solid #e5c07b;margin:0;padding-left:12px}"
)


def slug(texto):
    texto = unicodedata.normalize("NFKD", texto)
    texto = texto.encode("ascii", "ignore").decode()
    texto = re.sub(r"[^a-zA-Z0-9]+", "-", texto.lower()).strip("-")
    return texto or "secao"


def inline(texto):
    """Markdown simples (**negrito** e `codigo`) para HTML escapado."""
    texto = html.escape(texto.strip())
    texto = re.sub(r"`([^`]+)`", r"<code>\1</code>", texto)
    texto = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", texto)
    return texto


def titulo_limpo(texto):
    return texto.replace("`", "").strip()


def converter(linhas):
    """Retorna (html_linhas, indice) — indice = [(slug, titulo_nivel2)] p/ nav."""
    corpo = []
    indice = []
    paragrafo = []
    codigo = []
    em_codigo = False

    def fechar_paragrafo():
        if paragrafo:
            corpo.append(f"html: <p>{inline(' '.join(paragrafo))}</p>")
            paragrafo.clear()

    for linha in linhas:
        if linha.startswith("```"):
            if em_codigo:
                corpo.append(
                    "html: <pre><code>"
                    + html.escape("\n".join(codigo)) + "</code></pre>"
                )
                codigo = []
            em_codigo = not em_codigo
            continue
        if em_codigo:
            codigo.append(linha)
            continue

        if not linha.strip():
            fechar_paragrafo()
            continue

        m = re.match(r"^(#{1,3})\s+(.*)$", linha)
        if m:
            fechar_paragrafo()
            nivel, titulo = len(m.group(1)), titulo_limpo(m.group(2))
            if nivel == 1:
                if titulo.upper().startswith("PARTE"):
                    corpo.append(
                        'html: <h2 id="%s">%s</h2>' % (slug(titulo), html.escape(titulo))
                    )
                    indice.append((slug(titulo), titulo))
                continue
            tag = "h2" if nivel == 2 else "h3"
            corpo.append(
                f'html: <{tag} id="{slug(titulo)}">{html.escape(titulo)}</{tag}>'
            )
            if nivel == 2:
                indice.append((slug(titulo), titulo))
            continue

        if linha.startswith("> "):
            fechar_paragrafo()
            corpo.append(f"html: <blockquote>{inline(linha[2:])}</blockquote>")
            continue

        if linha.startswith("- **"):
            fechar_paragrafo()
            corpo.append(f'html: <p class="ficha">{inline(linha[2:])}</p>')
            continue

        if linha.strip() == "---":
            fechar_paragrafo()
            continue

        paragrafo.append(linha.strip())

    fechar_paragrafo()
    return corpo, indice


def main():
    with open(ORIGEM, encoding="utf-8") as arquivo:
        linhas = arquivo.read().splitlines()

    inicio = next(
        i for i, linha in enumerate(linhas) if linha.startswith("# PARTE 1")
    )
    corpo, indice = converter(linhas[inicio:])

    nav = "".join(
        f'<a href="#{s}">{html.escape(t)}</a>' for s, t in indice
    )

    saida = [
        "Site de documentação da linguagem Téo",
        "Gerado a partir do DOCS_TEO.md por gerar_site_docs.py - nao editar a mao.",
        "",
        'site: "Documentação Téo" porta=8084',
        "",
        "front:",
        '    titulo: "Documentação da Linguagem Téo"',
        '    texto: "Guia completo da Téo. Use o menu abaixo ou Ctrl+F para buscar um comando."',
        f"    html: <style>{CSS}</style>",
        f"    html: <nav>{nav}</nav>",
        '    botao: "Que horas são no servidor?" -> ver_horas',
    ]
    saida += ["    " + linha for linha in corpo]
    saida += [
        "fim",
        "",
        "back:",
        "    func: ver_horas",
        "        horas: -> agora",
        '        responder: "Agora são {agora} no servidor."',
        "    fim",
        "fim",
        "",
    ]

    with open(DESTINO, "w", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(saida))
    print(f"Gerado: {DESTINO} ({len(saida)} linhas)")


if __name__ == "__main__":
    main()
