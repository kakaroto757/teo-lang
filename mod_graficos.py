"""
Gráficos para a linguagem Téo (v1.4.0) — só biblioteca padrão.

Desenha gráficos de linhas, barras e pizza em ASCII no terminal (sempre
funciona, sem dependências) e, com `grafico_janela:`, uma janela Tkinter
interativa: passe o mouse por cima das barras/pontos/fatias para ver o
valor de cada um. Sem tela disponível, a janela cai para o ASCII.

    lista: nums = [3, 7, 2, 9]
    grafico_linha: nums, "Vendas"
    barras: 3, 7, 2, 9
    pizza: nums, "Gastos"
    grafico_janela: nums, "Vendas", "barras"
"""
from __future__ import annotations

import math
import os

_CORES = ["#58a6ff", "#3fb950", "#d29922", "#f778ba", "#79c0ff", "#ffa657"]
_CHARS_PIZZA = ["#", "@", "%", "*", "+", "=", "░", "▒", "▓"]


def _floats(dados):
    valores = []
    for item in dados:
        try:
            valores.append(float(item))
        except (TypeError, ValueError):
            valores.append(0.0)
    return valores


def grafico_linha(dados, titulo: str = "") -> str:
    """Gráfico de linha ASCII (62×15) com escala min/max nas laterais."""
    vals = _floats(dados)
    if not vals:
        return "(sem dados para o gráfico)"
    larg, alt = 62, 15
    mn, mx = min(vals), max(vals)
    span = (mx - mn) or 1.0
    grade = [[" "] * larg for _ in range(alt)]
    for col in range(larg):
        if len(vals) == 1:
            v = vals[0]
        else:
            pos = col * (len(vals) - 1) / (larg - 1)
            i = int(pos)
            frac = pos - i
            v = vals[i] * (1 - frac) + vals[min(i + 1, len(vals) - 1)] * frac
        y = int(round((mx - v) / span * (alt - 1)))
        grade[y][col] = "*"
    linhas = []
    if titulo:
        linhas.append(str(titulo))
    for r, linha in enumerate(grade):
        if r == 0:
            rotulo = f"{mx:>7.1f} "
        elif r == alt - 1:
            rotulo = f"{mn:>7.1f} "
        else:
            rotulo = " " * 8
        linhas.append(rotulo + "".join(linha))
    linhas.append(" " * 8 + "+" + "-" * larg)
    return "\n".join(linhas)


def grafico_barras(dados, titulo: str = "") -> str:
    """Gráfico de barras verticais ASCII com os valores embaixo."""
    vals = _floats(dados)
    if not vals:
        return "(sem dados para o gráfico)"
    mx = max(vals) or 1.0
    alt = 12
    linhas = []
    if titulo:
        linhas.append(str(titulo))
    for nivel in range(alt, 0, -1):
        linha = "".join("███" if v / mx * alt >= nivel else "   " for v in vals)
        linhas.append(linha.rstrip())
    linhas.append("─" * (3 * len(vals)))
    linhas.append("".join(f"{int(v):<3}"[:3] for v in vals))
    return "\n".join(linhas)


def grafico_pizza(dados, titulo: str = "") -> str:
    """Pizza ASCII rasterizada + legenda com valores e percentuais."""
    vals = [max(0.0, v) for v in _floats(dados)]
    total = sum(vals)
    if not vals or total <= 0:
        return "(sem dados para o gráfico)"
    larg, alt = 45, 21
    cx, cy, rx, ry = (larg - 1) / 2, (alt - 1) / 2, 20.0, 9.0
    limites, acc = [], 0.0
    for v in vals:
        acc += v / total
        limites.append(acc)
    linhas = []
    if titulo:
        linhas.append(str(titulo))
    for y in range(alt):
        linha = ""
        for x in range(larg):
            dx, dy = (x - cx) / rx, (y - cy) / ry
            if dx * dx + dy * dy > 1:
                linha += " "
                continue
            ang = math.atan2(dy, dx) + math.pi / 2  # começa no topo
            if ang < 0:
                ang += 2 * math.pi
            frac = ang / (2 * math.pi)
            setor = next(i for i, lim in enumerate(limites) if frac <= lim)
            linha += _CHARS_PIZZA[setor % len(_CHARS_PIZZA)]
        linhas.append(linha.rstrip())
    for i, v in enumerate(vals):
        linhas.append(f"{_CHARS_PIZZA[i % len(_CHARS_PIZZA)]} {i + 1}: "
                      f"{v:g} ({v / total * 100:.1f}%)")
    return "\n".join(linhas)


def _ascii_por_tipo(tipo: str, dados, titulo: str) -> str:
    if tipo == "barras":
        return grafico_barras(dados, titulo)
    if tipo == "pizza":
        return grafico_pizza(dados, titulo)
    return grafico_linha(dados, titulo)


def grafico_janela(dados, titulo: str = "", tipo: str = "barras") -> str | None:
    """Janela interativa (Tkinter): passe o mouse e veja cada valor.

    Sem tela (ou com TEO_GRAFICO_ASCII=1), devolve o gráfico ASCII.
    """
    vals = _floats(dados)
    if not vals:
        return "(sem dados para o gráfico)"
    if os.environ.get("TEO_GRAFICO_ASCII") or not os.environ.get("DISPLAY"):
        return _ascii_por_tipo(tipo, vals, titulo)
    try:
        import tkinter as tk
    except ImportError:
        return _ascii_por_tipo(tipo, vals, titulo)

    total = sum(max(0.0, v) for v in vals) or 1.0
    mx = max(vals) or 1.0
    raiz = tk.Tk()
    raiz.title(titulo or "Gráfico Téo")
    raiz.configure(background="#0d1117")
    tela = tk.Canvas(raiz, width=640, height=400, background="#0d1117",
                     highlightthickness=0)
    tela.pack(padx=10, pady=(10, 0))
    info = tk.Label(raiz, text="passe o mouse sobre o gráfico",
                    background="#0d1117", foreground="#e6edf3",
                    font=("DejaVu Sans", 11))
    info.pack(pady=(4, 10))

    def mostrar(indice):
        v = vals[indice]
        extra = f" ({v / total * 100:.1f}%)" if tipo == "pizza" else ""
        info.config(text=f"índice {indice + 1}: {v:g}{extra}")

    marg_inf, base_y = 50, 340
    if tipo == "pizza":
        inicio = 90.0  # começa no topo
        for i, v in enumerate(vals):
            ext = max(0.0, v) / total * 360
            cor = _CORES[i % len(_CORES)]
            tela.create_arc(120, 20, 520, 340, start=inicio, extent=-ext,
                            fill=cor, outline="#0d1117", width=2,
                            tags=f"fatia{i}")
            tela.tag_bind(f"fatia{i}", "<Motion>",
                          lambda _e, i=i: mostrar(i))
            inicio -= ext
    elif tipo == "linha":
        pontos = []
        for i, v in enumerate(vals):
            x = 50 + i * (540 / max(1, len(vals) - 1))
            y = base_y - (v / mx) * 270
            pontos += [x, y]
        if len(pontos) >= 4:
            tela.create_line(pontos, fill="#58a6ff", width=3)
        for i, v in enumerate(vals):
            x, y = pontos[2 * i], pontos[2 * i + 1]
            oval = tela.create_oval(x - 6, y - 6, x + 6, y + 6,
                                    fill=_CORES[i % len(_CORES)],
                                    outline="#0d1117", tags=f"pt{i}")
            tela.tag_bind(oval, "<Motion>", lambda _e, i=i: mostrar(i))
            tela.create_text(x, y - 14, text=f"{v:g}", fill="#e6edf3",
                             font=("DejaVu Sans", 9))
    else:  # barras
        larg_barra = 540 / len(vals)
        for i, v in enumerate(vals):
            x0 = 50 + i * larg_barra + 4
            x1 = 50 + (i + 1) * larg_barra - 4
            y0 = base_y - (v / mx) * 270
            ret = tela.create_rectangle(x0, y0, x1, base_y,
                                        fill=_CORES[i % len(_CORES)],
                                        outline="#0d1117", tags=f"bar{i}")
            tela.tag_bind(ret, "<Motion>", lambda _e, i=i: mostrar(i))
            tela.create_text((x0 + x1) / 2, y0 - 12, text=f"{v:g}",
                             fill="#e6edf3", font=("DejaVu Sans", 9))
    tela.create_line(50, base_y, 590, base_y, fill="#58a6ff", width=2)
    raiz.mainloop()
    return None
