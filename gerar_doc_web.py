#!/usr/bin/env python3
"""
Gera a documentação web estilo Node.js a partir do DOCS_TEO.md.

Saída: um único arquivo autocontido ~/teo/docs/DOCS_TEO.html
(CSS/JS inline — é só abrir no navegador, sem servidor).
"""

import html
import os
import re
import unicodedata

PASTA = os.path.dirname(os.path.abspath(__file__))
ORIGEM = os.path.join(PASTA, "docs", "DOCS_TEO.md")
DESTINO = os.path.join(PASTA, "docs", "DOCS_TEO.html")

CSS = """
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI",
  "Helvetica Neue", Arial, sans-serif; color: #333; line-height: 1.65;
  background: #fff; }
.topo { background: #333; color: #fff; display: flex; align-items: center;
  justify-content: space-between; padding: 10px 18px; position: sticky;
  top: 0; z-index: 10; }
.logo { display: flex; align-items: center; gap: 10px; font-size: 20px; }
.logo .bola { background: #417e45; color: #fff; width: 34px; height: 34px;
  border-radius: 50%; display: grid; place-items: center; font-weight: bold; }
.logo small { font-size: 12px; background: #555; padding: 2px 8px;
  border-radius: 10px; }
.topo nav a { color: #ddd; text-decoration: none; margin-left: 18px; }
.topo nav a:hover { color: #fff; text-decoration: underline; }
.corpo { display: grid; grid-template-columns: 260px 1fr; max-width: 1300px;
  margin: 0 auto; align-items: start; }
aside { position: sticky; top: 57px; height: calc(100vh - 57px);
  overflow-y: auto; background: #f7f7f7; border-right: 1px solid #ddd;
  padding: 14px 10px 30px; }
aside input { width: 100%; padding: 8px 10px; border: 1px solid #ccc;
  border-radius: 6px; margin-bottom: 10px; font-size: 14px; }
aside a { display: block; color: #333; text-decoration: none;
  padding: 3px 10px; border-radius: 4px; font-size: 14px; }
aside a:hover { background: #e8e8e8; }
aside a.ativo { background: #417e45; color: #fff; }
aside .cat { font-weight: bold; margin-top: 14px; font-size: 12px;
  text-transform: uppercase; color: #888; padding: 0 10px; }
aside .cmd { padding-left: 22px; font-family: ui-monospace, Menlo, monospace;
  font-size: 13px; }
main { padding: 22px 38px 60px; max-width: 880px; width: 100%; }
main > h1:first-child { border: none; }
h1, h2, h3 { color: #417e45; line-height: 1.3; }
h1 { font-size: 30px; border-bottom: 1px solid #e3e3e3; padding-bottom: 8px; }
h2 { font-size: 24px; border-bottom: 1px solid #e3e3e3; padding-bottom: 6px;
  margin-top: 36px; }
h3 { font-size: 19px; margin-top: 28px; }
h2 a.ancora, h3 a.ancora { opacity: 0; text-decoration: none; color: #417e45;
  margin-left: 6px; }
h2:hover a.ancora, h3:hover a.ancora { opacity: 1; }
a { color: #1a5fb4; }
code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  background: #f4f4f4; border: 1px solid #e1e1e1; border-radius: 4px;
  padding: 1px 5px; font-size: 0.92em; }
pre { background: #f8f8f8; border: 1px solid #ddd; border-radius: 6px;
  padding: 14px 16px; overflow-x: auto; position: relative; }
pre code { background: none; border: none; padding: 0; }
.copiar { position: absolute; top: 8px; right: 8px; font-size: 12px;
  background: #fff; border: 1px solid #ccc; border-radius: 4px;
  padding: 3px 8px; cursor: pointer; color: #555; }
.copiar:hover { background: #eee; }
blockquote { background: #f0f7ee; border-left: 4px solid #417e45;
  margin: 16px 0; padding: 10px 16px; }
blockquote p { margin: 4px 0; }
.caixa { border: 1px solid #ddd; background: #fafafa; border-radius: 6px;
  padding: 12px 16px; margin: 16px 0; }
.caixa .titulo { font-weight: bold; margin-bottom: 6px; color: #417e45; }
.caixa a { display: block; padding: 2px 0; }
ul.ficha li { margin: 4px 0; }
hr { border: none; border-top: 1px solid #e3e3e3; margin: 28px 0; }
.rodape-nav { display: flex; justify-content: space-between; gap: 12px;
  border-top: 1px solid #e3e3e3; margin-top: 40px; padding-top: 16px; }
.rodape-nav a { text-decoration: none; }
@media (max-width: 900px) {
  .corpo { grid-template-columns: 1fr; }
  aside { position: static; height: auto; max-height: 42vh; }
  main { padding: 16px 18px 40px; }
}
"""

JS = """
// Botões "copiar" dos blocos de código
document.querySelectorAll('.copiar').forEach(function (botao) {
  botao.addEventListener('click', function () {
    var codigo = botao.parentElement.querySelector('code');
    navigator.clipboard.writeText(codigo.innerText).then(function () {
      var antes = botao.textContent;
      botao.textContent = 'Copiado!';
      setTimeout(function () { botao.textContent = antes; }, 1500);
    });
  });
});

// Busca: filtra a navegação lateral
var busca = document.getElementById('busca');
busca.addEventListener('input', function () {
  var termo = busca.value.trim().toLowerCase();
  document.querySelectorAll('#indice a').forEach(function (link) {
    var achou = link.textContent.toLowerCase().indexOf(termo) !== -1;
    link.style.display = achou ? '' : 'none';
  });
});

// Scrollspy: marca a seção atual na barra lateral
var observador = new IntersectionObserver(function (entradas) {
  entradas.forEach(function (e) {
    if (e.isIntersecting) {
      document.querySelectorAll('#indice a.ativo')
        .forEach(function (a) { a.classList.remove('ativo'); });
      var link = document.querySelector(
        '#indice a[href="#' + e.target.id + '"]');
      if (link) link.classList.add('ativo');
    }
  });
}, { rootMargin: '-20% 0px -70% 0px' });
document.querySelectorAll('main h2[id], main h3[id]')
  .forEach(function (h) { observador.observe(h); });
"""


def slug(texto):
    texto = unicodedata.normalize("NFKD", texto)
    texto = texto.encode("ascii", "ignore").decode()
    return re.sub(r"[^a-zA-Z0-9]+", "-", texto.lower()).strip("-") or "secao"


def inline(texto):
    texto = html.escape(texto.strip())
    texto = re.sub(r"`([^`]+)`", r"<code>\1</code>", texto)
    texto = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", texto)
    return texto


def titulo_limpo(texto):
    return texto.replace("`", "").strip()


def converter(linhas):
    """Markdown -> HTML. Devolve (partes_html, titulos[(nivel, slug, texto)])."""
    partes, titulos = [], []
    paragrafo, lista, codigo = [], [], []
    em_codigo = False

    def fechar_paragrafo():
        if paragrafo:
            partes.append(f"<p>{inline(' '.join(paragrafo))}</p>")
            paragrafo.clear()

    def fechar_lista():
        if lista:
            itens = "".join(f"<li>{inline(i)}</li>" for i in lista)
            partes.append(f'<ul class="ficha">{itens}</ul>')
            lista.clear()

    for linha in linhas:
        if linha.startswith("```"):
            if em_codigo:
                bloco = html.escape("\n".join(codigo))
                partes.append(
                    '<pre><button class="copiar" type="button">copiar</button>'
                    f"<code>{bloco}</code></pre>")
                codigo = []
            else:
                fechar_paragrafo(); fechar_lista()
            em_codigo = not em_codigo
            continue
        if em_codigo:
            codigo.append(linha)
            continue
        if not linha.strip():
            fechar_paragrafo(); fechar_lista()
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", linha)
        if m:
            fechar_paragrafo(); fechar_lista()
            nivel = len(m.group(1))
            titulo = titulo_limpo(m.group(2))
            if nivel == 1 and titulo.upper().startswith("TÉO V"):
                partes.append(f"<h1>{html.escape(titulo)}</h1>")
                continue
            ident = slug(titulo)
            titulos.append((nivel, ident, titulo))
            partes.append(
                f'<h{nivel} id="{ident}">{html.escape(titulo)}'
                f'<a class="ancora" href="#{ident}">#</a></h{nivel}>')
            continue
        if linha.startswith("> "):
            fechar_paragrafo(); fechar_lista()
            partes.append(f"<blockquote><p>{inline(linha[2:])}</p></blockquote>")
            continue
        if linha.startswith("- "):
            fechar_paragrafo()
            lista.append(linha[2:])
            continue
        if linha.strip() == "---":
            fechar_paragrafo(); fechar_lista()
            partes.append("<hr>")
            continue
        fechar_lista()
        paragrafo.append(linha.strip())

    fechar_paragrafo(); fechar_lista()
    return partes, titulos


def montar_nav(titulos):
    itens = []
    for nivel, ident, titulo in titulos:
        if nivel == 2:
            itens.append(f'<div class="cat">{html.escape(titulo)}</div>')
        else:
            itens.append(
                f'<a class="cmd" href="#{ident}">{html.escape(titulo)}</a>')
    return "\n".join(itens)


def montar_toc(titulos):
    links = [
        f'<a href="#{ident}">{html.escape(titulo)}</a>'
        for nivel, ident, titulo in titulos if nivel == 2
    ]
    return "\n".join(links)


def main():
    with open(ORIGEM, encoding="utf-8") as arquivo:
        linhas = arquivo.read().splitlines()
    # Pula o sumário em markdown (a página tem o seu próprio).
    inicio = next(i for i, l in enumerate(linhas) if l.startswith("# PARTE 1"))
    corpo, titulos = converter(linhas[inicio:])

    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Téo v1.0.1 Documentation</title>
<style>{CSS}</style>
</head>
<body>
<header class="topo">
  <div class="logo"><span class="bola">T</span> Téo
    <small>v1.2.0</small></div>
  <nav>
    <a href="#parte-1-sobre-a-teo-visao-geral-e-arquitetura">Visão geral</a>
    <a href="#parte-2-biblioteca-padrao-catalogo-completo-por-tipo-de-comando">Biblioteca padrão</a>
    <a href="v1.0.1.html">Novidades v1.0.1</a>
  </nav>
</header>
<div class="corpo">
  <aside>
    <input id="busca" type="search" placeholder="Buscar comando...">
    <nav id="indice">
{montar_nav(titulos)}
    </nav>
  </aside>
  <main>
    <div class="caixa">
      <div class="titulo">Téo v1.0.1 — Documentação</div>
      Linguagem de programação modular em Python, direta: <code>comando: argumento</code>.
      <br>Opções: <a href="DOCS_TEO.md">ver como Markdown</a>
      <a href="#" onclick="window.print(); return false;">imprimir</a>
    </div>
    <div class="caixa">
      <div class="titulo">Table of contents</div>
{montar_toc(titulos)}
    </div>
{chr(10).join(corpo)}
    <div class="rodape-nav">
      <a href="#parte-1-sobre-a-teo-visao-geral-e-arquitetura">← Visão geral e arquitetura</a>
      <a href="#12-listas-erros-e-json">Listas, erros e JSON →</a>
    </div>
  </main>
</div>
<script>{JS}</script>
</body>
</html>
"""
    with open(DESTINO, "w", encoding="utf-8") as arquivo:
        arquivo.write(pagina)
    print(f"Gerado: {DESTINO} ({len(pagina)} bytes, {len(titulos)} títulos)")


if __name__ == "__main__":
    main()
