#!/usr/bin/env python
#!/usr/bin/env python3
"""
Téo Code - editor/IDE simples para a linguagem Téo.

Visual escuro inspirado no VS Code:
  - barra superior com Novo, Abrir, Salvar e Rodar;
  - explorador de arquivos .teo à esquerda;
  - editor com números de linha e destaque de sintaxe em tempo real;
  - terminal integrado embaixo, com saída ao vivo e entrada de dados.

Abre com:
    python ~/teo/teo_code.py
"""

from __future__ import annotations

import os
import queue

try:
    import pty  # Linux/macOS; no Windows o terminal usa pipes mesmo assim.
except ImportError:
    pty = None
import re
import shutil
import signal
import tempfile
import subprocess
import sys

# Executável único: --teo-run roda o interpretador SEM abrir a IDE e sem
# depender de tkinter (por isso antes do import da GUI, aqui em cima).
if len(sys.argv) > 1 and sys.argv[1] == "--teo-run":
    import teo as _teo_run_mod

    raise SystemExit(_teo_run_mod.main([sys.argv[0]] + sys.argv[2:]))

import threading
import tkinter as tk
from tkinter import filedialog, messagebox

# ---------------------------------------------------------------------------
# Cores e fontes (tema escuro parecido com o VS Code)
# ---------------------------------------------------------------------------

# Tema VS Code Dark Modern (o mesmo do seu VS Code).
FUNDO = "#1e1e1e"
PAINEL = "#252526"
BARRA = "#3c3c3c"
BORDA = "#2b2b2b"
ATIVIDADE = "#333333"
STATUS = "#007acc"
TEXTO = "#d4d4d4"
APAGADO = "#858585"
AZUL = "#569cd6"
ROXO = "#c586c0"
VERDE = "#6a9955"
LARANJA = "#ce9178"
AMARELO = "#dcdcaa"
CIANO = "#4ec9b0"
VERMELHO = "#d16969"
CINZA_COMENTARIO = "#6a9955"
SELECAO = "#264f78"
BOTAO = "#3a3d41"
VERDE_BOTAO = "#2ea043"
VERDE_ESCURO = "#238636"

FONTE = ("DejaVu Sans Mono", 11)
FONTE_UI = ("DejaVu Sans", 10)
FONTE_TERMINAL = ("DejaVu Sans Mono", 10)

# Todos os comandos que o interpretador conhece. Serve só para colorir.
COMANDOS = {
    "var", "ler", "se", "senao", "rep", "fim", "func",
    "esc", "esc tel", "esc jan", "sty", "img", "bot",
    "serv", "rota", "rota_arq", "sys",
    "sal", "abr", "apa", "esp", "ale", "ocu", "lim",
    "som", "not", "web",
    "mov", "cli", "dig", "tec", "cap", "nav", "cada", "whk",
    "bot_tel", "resp",
    "site", "front", "back", "titulo", "texto", "campo", "botao",
    "responder", "html",
    "api", "red", "ses", "ip", "bloq",
    "banco", "gravar", "buscar",
    "crip", "juntar", "contem", "horas", "data",
    "maiusculo", "minusculo", "tamanho", "dividir", "substituir", "fatiar",
    "calc", "trocar", "cortar", "maiuscula", "minuscula", "limpar_texto",
    "lista", "add", "pegar", "para_cada", "tentar", "se_falhar", "json_ler",
    "exec", "criar_prog", "rodar", "macro",
    "se acertar", "se errar",
    "assinc", "sinc", "termine",
    "servidor", "param", "pagina", "importar", "parar_cada",
    "processos", "portas", "rede_scan", "buscar_arq", "filtrar", "coluna",
    "env", "permissoes", "sistema", "pipe",
    "varrer_portas", "info_host", "hash_arq", "cron", "servicos",
    "auditar_senha", "permissao_mundo",
    "posicao", "fonte", "formatar",
    "placa", "status_placa", "reiniciar_placa", "ip_placa", "desconectar_placa",
    "pino", "ler_pino", "analogico", "pwm", "pulso",
    "led", "rgb", "pixel", "matriz", "limpar_led", "brilho",
    "oled", "oled_pos", "oled_limpar", "oled_desenho",
    "temperatura", "umidade", "distancia", "servo", "buzzer", "rele",
    "luminosidade", "movimento", "iniciar_lote", "enviar_lote",
}

# Categorias usadas só pelo destaque de sintaxe.
SISTEMA = {
    "esc", "esc tel", "ler", "ocu", "lim", "esp", "ale", "sal", "abr", "apa",
    "not", "som", "sys", "banco", "gravar", "buscar", "crip", "juntar",
    "contem", "mov", "cli", "dig", "tec", "cap", "nav", "cada", "whk",
    "bot_tel", "resp", "horas", "data", "html",
    "maiusculo", "minusculo", "tamanho", "dividir", "substituir", "fatiar",
    "calc", "trocar", "cortar", "maiuscula", "minuscula", "limpar_texto",
    "lista", "add", "pegar", "json_ler",
    "param", "parar_cada",
    "processos", "portas", "rede_scan", "buscar_arq", "filtrar", "coluna",
    "env", "permissoes", "sistema", "pipe",
    "varrer_portas", "info_host", "hash_arq", "cron", "servicos",
    "auditar_senha", "permissao_mundo",
    "placa", "status_placa", "reiniciar_placa", "ip_placa", "desconectar_placa",
    "pino", "ler_pino", "analogico", "pwm", "pulso",
    "led", "rgb", "pixel", "matriz", "limpar_led", "brilho",
    "oled", "oled_pos", "oled_limpar", "oled_desenho",
    "temperatura", "umidade", "distancia", "servo", "buzzer", "rele",
    "luminosidade", "movimento", "iniciar_lote", "enviar_lote",
}
ESTRUTURA = {
    "site", "front", "back", "titulo", "texto", "campo", "botao",
    "responder", "html", "serv", "rota", "rota_arq", "api", "red", "ses", "ip",
    "bloq", "esc jan", "sty", "img", "bot", "se", "senao", "rep", "func",
    "exec", "criar_prog", "rodar", "macro", "se acertar", "se errar",
    "assinc", "sinc", "termine", "para_cada", "tentar", "se_falhar",
    "servidor", "pagina", "importar",
    "posicao", "fonte", "formatar",
}

# Argumento-modelo de cada comando, usado na previsão fantasma (ghost text):
# é o texto apagado que o editor sugere antes de você digitar.
ARG_MODELO = {
    "esc": '""', "esc tel": '""', "esc jan": '""',
    "var": 'nome = ""', "ler": '"" -> variavel', "ocu": '"" -> variavel',
    "se": "condicao", "rep": "3", "func": "nome_funcao",
    "se acertar": 'esc: ""', "se errar": 'esc: ""',
    "titulo": '""', "texto": '""', "campo": '"" -> variavel', "html": '""',
    "botao": '"" -> nome_funcao', "bot": '"" -> nome_funcao',
    "responder": '""', "sal": '"" <- texto', "abr": '"" -> variavel',
    "apa": '""', "esp": "1", "ale": "1..100 -> variavel",
    "lim": "", "not": '""', "som": '""', "sys": '""',
    "posicao": "centro", "fonte": '"Arial"',
    "formatar": 'posicao="centro", fonte="Arial"',
    "sty": 'cor="azul", fundo="preto", tamanho=20',
    "img": '""', "serv": "8080", "servidor": "8080",
    "param": '"nome" -> variavel', "pagina": '"index.html"',
    "rota": '"/" -> ""',
    "rota_arq": '"/foto" -> ""', "web": '"" -> variavel',
    "site": '"Nome do Site" porta=8080', "front": "", "back": "",
    "mov": "500, 300", "cli": "atual", "dig": '""', "tec": '""',
    "cap": '""', "nav": '""', "cada": "60 -> nome_funcao",
    "whk": '"" <- ""', "bot_tel": '""', "resp": '"" -> ""',
    "api": '"/caminho" -> nome_funcao', "red": '""',
    "ses": '"" <- ""', "ip": "-> variavel", "bloq": "",
    "banco": '""', "gravar": '"tabela", chave <- valor',
    "buscar": '"tabela", chave -> variavel',
    "crip": "texto -> variavel", "juntar": 'parte1, parte2 -> variavel',
    "contem": 'texto, ""', "horas": "-> variavel", "data": "-> variavel",
    "maiusculo": "texto -> variavel", "minusculo": "texto -> variavel",
    "tamanho": "texto -> variavel", "dividir": 'texto, "," -> variavel',
    "substituir": 'texto, "velho", "novo" -> variavel',
    "fatiar": "texto, 0, 5 -> variavel",
    "calc": "10 + 5 -> variavel", "trocar": 'texto, "a", "b" -> variavel',
    "cortar": 'texto, "," -> variavel_lista',
    "maiuscula": "texto -> variavel", "minuscula": "texto -> variavel",
    "limpar_texto": "texto -> variavel",
    "lista": 'nome = ["item"]', "add": "lista <- item",
    "pegar": "lista, 0 -> variavel", "para_cada": "item em lista",
    "tentar": "", "se_falhar": "", "json_ler": 'texto, "chave" -> variavel',
    "placa": '"simulador"', "status_placa": "-> estado",
    "reiniciar_placa": "", "ip_placa": "-> ip",
    "desconectar_placa": "",
    "pino": '"D13", 1', "ler_pino": '"D13" -> valor',
    "analogico": '"A0" -> valor', "pwm": '"D9", 128', "pulso": '"D13", 200',
    "led": '"D2", 1', "rgb": "255, 0, 0", "pixel": "1, 1, 255, 0, 0",
    "matriz": '"111/101/111", 255, 255, 255',
    "limpar_led": "", "brilho": "128",
    "oled": '"texto"', "oled_pos": "0, 0", "oled_limpar": "",
    "oled_desenho": '"111/101/111"',
    "temperatura": "-> t", "umidade": "-> u", "distancia": "-> d",
    "servo": '"D14", 90', "buzzer": '"D25", 880, 200', "rele": '"D15", 1',
    "luminosidade": '"A0" -> valor', "movimento": '"D14" -> valor',
    "iniciar_lote": "", "enviar_lote": "",
    "processos": '"filtro" -> lista', "portas": "-> lista",
    "rede_scan": '"192.168.0." -> ativos',
    "buscar_arq": '"pasta", "*.teo" -> encontrados',
    "filtrar": 'texto, "termo" -> resultado',
    "coluna": "texto, 1 -> resultado", "env": '"HOME" -> valor',
    "permissoes": '"arquivo" -> info', "sistema": "-> info",
    "pipe": '"ls | wc -l" -> saida',
    "varrer_portas": '"127.0.0.1", "22,80" -> abertas',
    "info_host": '"localhost" -> info', "hash_arq": '"arquivo" -> hash',
    "cron": "-> lista", "servicos": "-> lista",
    "auditar_senha": '"" -> resultado', "permissao_mundo": '"arquivo" -> resultado',
    "exec": "codigo", "criar_prog": '"" <- texto',
    "rodar": '""', "importar": '"arquivo.teo"', "parar_cada": "nome_funcao",
    "macro": '"novo:" -> "comando_base "',
    "assinc": "comando", "sinc": "comando", "termine": "",
}
# Ordem de preferência quando um prefixo casa com vários comandos.
ORDEM_COMANDO = [
    "esc", "esc tel", "esc jan", "var", "se", "rep", "func", "ler", "ocu",
] + sorted(COMANDOS)

# Contextos: o editor sugere só o que faz sentido onde você está digitando.
WEB_ONLY = {"site", "front", "back", "titulo", "texto", "campo", "botao",
            "responder"}
FRONT_CMDS = ["titulo", "texto", "campo", "botao", "img", "sty", "esc", "bot",
              "horas"]
ORDEM_NORMAL = [c for c in ORDEM_COMANDO if c not in WEB_ONLY]

# Suporte a Python no editor (destaque + ghost): palavras-chave e builtins.
PALAVRAS_PYTHON = [
    "def", "class", "import", "from", "return", "if", "elif", "else", "for",
    "while", "try", "except", "finally", "with", "as", "pass", "break",
    "continue", "lambda", "yield", "raise", "global", "nonlocal", "assert",
    "del", "True", "False", "None", "print", "len", "str", "int", "float",
    "list", "dict", "set", "tuple", "bool", "range", "type", "isinstance",
    "self", "super", "open", "input", "enumerate", "zip", "map", "filter",
    "sum", "min", "max", "abs",
]
PYTHON_ESTRUTURA = {"def", "class"}

# Painel lateral: todos os comandos por categoria (ordem alfabética dentro).
CATEGORIAS_COMANDOS = [
    ("Núcleo e Memória",
     ["var", "{variavel}", "->", "<-", "comentários naturais"]),
    ("Controle de Fluxo e Funções",
     ["se", "senao", "rep", "func", "fim", "se acertar", "se errar",
      "assinc", "sinc", "termine"]),
    ("Terminal, Entrada e Tempo",
     ["esc", "esc tel", "ler", "ocu", "lim", "esp", "ale", "horas", "data",
      "true", "false"]),
    ("Banco de Dados (SQLite)",
     ["banco", "gravar", "buscar"]),
    ("Criptografia e Texto",
     ["crip", "juntar", "contem", "maiusculo", "minusculo", "tamanho",
      "dividir", "substituir", "fatiar", "trocar", "cortar", "maiuscula",
      "minuscula", "limpar_texto", "calc"]),
    ("Arquivos e Sistema (Arch Linux)",
     ["sal", "abr", "apa", "not", "som", "sys"]),
    ("Servidor & Backend",
     ["servidor", "rota", "param", "responder", "pagina"]),
    ("Web Full-Stack e Servidores",
     ["site", "front", "back", "titulo", "texto", "campo", "botao",
      "html", "serv", "rota_arq", "api", "red", "ses",
      "ip", "bloq", "web"]),
    ("Interface Gráfica (GUI)",
     ["esc jan", "sty", "img", "bot", "posicao", "fonte", "formatar"]),
    ("Automação e Bots",
     ["mov", "cli", "dig", "tec", "cap", "nav", "cada", "parar_cada", "whk",
      "bot_tel", "resp"]),
    ("Admin & LotL (Bash)",
     ["processos", "portas", "rede_scan", "buscar_arq", "filtrar", "coluna",
      "env", "permissoes", "sistema", "pipe", "varrer_portas", "info_host",
      "hash_arq", "cron", "servicos", "auditar_senha", "permissao_mundo",
      ]),
    ("Metaprogramação e Histórico",
     ["inline aninhados", "remet", "macro", "exec", "criar_prog", "rodar",
      "importar"]),
    ("Mobile / Android (planejado)",
     ["app", "toque", "card", "vibrar", "apk", "arma"]),
    ("Listas, Erros e JSON",
     ["lista", "add", "pegar", "para_cada", "tentar", "se_falhar",
      "json_ler"]),
    ("IoT / ESP32",
     ["placa", "status_placa", "reiniciar_placa", "ip_placa",
      "desconectar_placa", "pino", "ler_pino", "analogico", "pwm", "pulso",
      "led", "rgb", "pixel", "matriz", "limpar_led", "brilho",
      "oled", "oled_pos", "oled_limpar", "oled_desenho",
      "temperatura", "umidade", "distancia", "servo", "buzzer", "rele",
      "luminosidade", "movimento", "iniciar_lote", "enviar_lote"]),
]
PLANEJADOS = {"app", "toque", "card", "vibrar", "apk", "arma"}

# Modelos de bloco inseridos pelo painel: (texto, onde fica o cursor).
BLOCOS_MODELO = {
    "se": ("se: condicao\n    \nfim", 4),
    "rep": ("rep: 3\n    \nfim", 5),
    "func": ("func: nome_funcao\n    \nfim", 6),
    "front": ("front:\n    \nfim", 7),
    "back": ("back:\n    \nfim", 6),
    "para_cada": ("para_cada: item em lista\n    \nfim", 11),
    "tentar": ("tentar:\n    \nse_falhar:\n    \nfim", 8),
}

# teo.py fica na mesma pasta deste editor.
TEO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "teo.py")


def comando_teo(*args, _u=False):
    """Monta o comando pra rodar o interpretador.

    No repositório: `python teo.py ...`. Dentro do executável único
    (TeoCode zipapp), o teo.py não é um arquivo de verdade — aí o próprio
    executável roda o interpretador via `--teo-run`.
    """
    base = [sys.executable] + (["-u"] if _u else [])
    if os.path.isfile(TEO):
        return base + [TEO, *args]
    return base + [os.path.abspath(sys.argv[0]), "--teo-run", *args]

# Nomes completos (desabreviados) vindos do interpretador: o painel mostra
# e insere a palavra completa; a abreviação antiga continua aceita no parser.
try:
    import teo as _teo_modulo
    NOMES_COMPLETOS = {}
    NOMES_COMPLETOS_INV = dict(_teo_modulo.ALIASES_COMANDOS)
    for _alias, _canon in _teo_modulo.ALIASES_COMANDOS.items():
        if _alias.isascii() and len(_alias) > len(_canon) \
                and _canon not in NOMES_COMPLETOS:
            NOMES_COMPLETOS[_canon] = _alias
except Exception:
    NOMES_COMPLETOS = {}
    NOMES_COMPLETOS_INV = {}


class EditorTeo(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Téo Code")
        self.geometry("1100x640")
        self.configure(bg=FUNDO)
        self.minsize(700, 480)

        self.caminho_atual: str | None = None
        self.pasta = os.path.dirname(TEO)
        self.processo: subprocess.Popen | None = None
        self.master_pty: int | None = None
        self.fila_saida: queue.Queue | None = None
        self.modo_hacker = False
        self.execucao = 0
        self._atraso_destaque = None
        # Previsão fantasma (ghost text): texto visível, mas ainda não vale.
        self._fantasma = ""
        self._fantasma_cursor = 0
        self._inserindo_fantasma = False

        self._montar_barra()
        self._montar_status()
        self._montar_terminal()
        self._montar_area_principal()
        self._atalhos()
        self._atualizar_explorador()
        self._atualizar_aba()
        self._cursor_mudou()

        self.protocol("WM_DELETE_WINDOW", self._fechar)

    # -----------------------------------------------------------------------
    # Construção da interface
    # -----------------------------------------------------------------------

    def _montar_barra(self):
        barra = tk.Frame(self, bg=BARRA, height=48)
        barra.pack(side="top", fill="x")
        barra.pack_propagate(False)

        def botao(texto, comando, cor=BOTAO, frente="white"):
            b = tk.Button(
                barra, text=texto, command=comando,
                bg=cor, fg=frente, activebackground=BORDA,
                activeforeground="white", relief="flat",
                bd=0, padx=14, pady=7, font=FONTE_UI, cursor="hand2",
                highlightthickness=1, highlightbackground=BORDA,
            )
            b.pack(side="left", padx=(8, 0), pady=7)
            return b

        botao("Novo", self.novo)
        botao("Abrir", self.abrir)
        botao("Salvar (Ctrl+S)", self.salvar)
        botao("▶ Rodar (F5)", self.rodar, cor=VERDE_BOTAO, frente="white")
        botao("Gerar Executável", self.gerar_executavel)
        self.botao_hacker = botao("Modo Hacker (F12)", self._alternar_hacker)
        self.rotulo_arquivo = tk.Label(
            barra, text="Sem título", bg=BARRA, fg=APAGADO, font=FONTE_UI
        )
        self.rotulo_arquivo.pack(side="right", padx=12)
        # Mostra o modo atual: site: no topo adapta tudo para web.
        self.rotulo_modo = tk.Label(
            barra, text="Modo terminal", bg=BARRA, fg=APAGADO,
            font=("DejaVu Sans", 9, "bold"),
        )
        self.rotulo_modo.pack(side="right", padx=4)

    def _montar_area_principal(self):
        # PanedWindow horizontal: explorador | editor.
        self.principal = tk.PanedWindow(
            self, orient="horizontal", bg=BORDA,
            sashwidth=4, bd=0, relief="flat",
        )
        self.principal.pack(side="top", fill="both", expand=True)

        # Activity bar: faixa de ícones igual à do VS Code.
        atividade = tk.Frame(self.principal, bg=ATIVIDADE, width=48)
        atividade.pack_propagate(False)
        for icone, acao in (
            ("▤", None), ("◎", None), ("⑂", None),
            ("▶", self.rodar), ("▦", None),
        ):
            rotulo_icone = tk.Label(
                atividade, text=icone, bg=ATIVIDADE,
                fg=AZUL if acao else APAGADO,
                font=("DejaVu Sans", 15), pady=10, cursor="hand2",
            )
            rotulo_icone.pack(fill="x")
            if acao:
                rotulo_icone.bind("<Button-1>", lambda e: acao())
        self.principal.add(atividade, minsize=48, width=48)

        lateral = tk.Frame(self.principal, bg=PAINEL, width=230)

        explorador = tk.Frame(lateral, bg=PAINEL)
        explorador.pack(side="top", fill="both", expand=True)
        tk.Label(
            explorador, text="EXPLORADOR", bg=PAINEL, fg=APAGADO,
            font=("DejaVu Sans", 9, "bold"), anchor="w", padx=10, pady=8,
        ).pack(fill="x")

        self.lista = tk.Listbox(
            explorador, bg=PAINEL, fg=TEXTO, selectbackground=SELECAO,
            selectforeground="white", bd=0, highlightthickness=0,
            font=FONTE_UI, activestyle="none",
        )
        self.lista.pack(side="left", fill="both", expand=True)
        self.lista.bind("<<ListboxSelect>>", self._abrir_da_lista)

        rolagem = tk.Scrollbar(
            explorador, command=self.lista.yview,
            bg=PAINEL, troughcolor=PAINEL, bd=0,
        )
        rolagem.pack(side="right", fill="y")
        self.lista.configure(yscrollcommand=rolagem.set)

        tk.Frame(lateral, bg=BORDA, height=2).pack(side="top", fill="x")

        # Lista de comandos por categoria (ordem alfabética dentro delas).
        tk.Label(
            lateral, text="COMANDOS (2 cliques insere)", bg=PAINEL,
            fg=APAGADO, font=("DejaVu Sans", 9, "bold"),
            anchor="w", padx=10, pady=6,
        ).pack(fill="x")
        self.busca_comandos = tk.Entry(
            lateral, bg=FUNDO, fg=TEXTO, insertbackground="white",
            relief="flat", font=FONTE_UI,
        )
        self.busca_comandos.pack(fill="x", padx=8, pady=(0, 4), ipady=3)
        self.busca_comandos.insert(0, "")
        self.busca_comandos.bind(
            "<KeyRelease>",
            lambda e: self._montar_lista_comandos(self.busca_comandos.get()),
        )

        quadro_comandos = tk.Frame(lateral, bg=PAINEL)
        quadro_comandos.pack(side="top", fill="both", expand=True)
        self.lista_comandos = tk.Listbox(
            quadro_comandos, bg=PAINEL, fg=TEXTO,
            selectbackground=SELECAO, selectforeground="white", bd=0,
            highlightthickness=0, font=FONTE_UI, activestyle="none",
            height=14,
        )
        self.lista_comandos.pack(side="left", fill="both", expand=True)
        rolagem_cmd = tk.Scrollbar(
            quadro_comandos, command=self.lista_comandos.yview,
            bg=PAINEL, troughcolor=PAINEL, bd=0,
        )
        rolagem_cmd.pack(side="right", fill="y")
        self.lista_comandos.configure(yscrollcommand=rolagem_cmd.set)
        self.lista_comandos.bind(
            "<Double-Button-1>", self._inserir_comando_selecionado
        )
        self._montar_lista_comandos()

        self.principal.add(lateral, minsize=180, width=230)

        # Editor + aba do arquivo + números de linha.
        area = tk.Frame(self.principal, bg=FUNDO)
        aba = tk.Frame(area, bg=PAINEL, height=34)
        aba.pack(side="top", fill="x")
        aba.pack_propagate(False)
        self.aba_rotulo = tk.Label(
            aba, text="Sem título", bg=FUNDO, fg="white",
            font=FONTE_UI, padx=14, pady=6,
        )
        self.aba_rotulo.pack(side="left", pady=(5, 0))
        self.aba_caminho = tk.Label(
            aba, text="", bg=PAINEL, fg=APAGADO, font=FONTE_UI, padx=8,
        )
        self.aba_caminho.pack(side="left")

        self.numeros = tk.Text(
            area, width=5, padx=6, pady=8, bg=PAINEL, fg=APAGADO,
            font=FONTE, bd=0, highlightthickness=0, takefocus=0,
            state="disabled", wrap="none", cursor="arrow",
        )
        self.numeros.pack(side="left", fill="y")

        self.texto = tk.Text(
            area, bg=FUNDO, fg=TEXTO, insertbackground=AZUL,
            selectbackground=SELECAO, selectforeground="white",
            font=FONTE, undo=True, bd=0, highlightthickness=0,
            padx=8, pady=8, wrap="none", tabs=("4c",),
        )
        self.texto.pack(side="left", fill="both", expand=True)

        # Minimapa: barrinhas coloridas por tipo de linha, como no VS Code.
        self.minimap = tk.Canvas(
            area, width=64, bg=FUNDO, bd=0, highlightthickness=0,
        )
        self.minimap.pack(side="right", fill="y")

        self.rolagem = tk.Scrollbar(area, command=self._rolar, bg=PAINEL, bd=0)
        self.rolagem.pack(side="right", fill="y")
        self.texto.configure(yscrollcommand=self._sincronizar)

        self.principal.add(area, minsize=300)
        self._configurar_tags()
        self.texto.bind("<<Modified>>", self._mudou)
        # Tab/→ aceita a previsão; qualquer outra tecla apaga e digita.
        self.texto.bind("<KeyPress>", self._tecla_fantasma, add="+")
        self.texto.bind("<Button-1>", lambda e: self._remover_fantasma(), add="+")
        self.texto.bind("<Button-1>", self._cursor_mudou, add="+")
        self.texto.bind("<KeyRelease>", self._cursor_mudou, add="+")

    def _montar_status(self):
        """Barra de status azul embaixo, igual à do VS Code."""
        barra = tk.Frame(self, bg=STATUS, height=24)
        barra.pack(side="bottom", fill="x")
        barra.pack_propagate(False)

        def rotulo(texto, bold=False):
            return tk.Label(
                barra, text=texto, bg=STATUS, fg="white",
                font=("DejaVu Sans", 9, "bold" if bold else "normal"),
                padx=8,
            )

        rotulo("⑂ teo", bold=True).pack(side="left")
        self.status_modo = rotulo("Modo terminal", bold=True)
        self.status_modo.pack(side="left")
        rotulo("Téo").pack(side="right")
        rotulo("UTF-8").pack(side="right")
        self.status_pos = rotulo("Ln 1, Col 1")
        self.status_pos.pack(side="right")

    def _montar_terminal(self):
        quadro = tk.Frame(self, bg=PAINEL, height=180)
        quadro.pack(side="bottom", fill="x")

        topo = tk.Frame(quadro, bg=PAINEL)
        topo.pack(fill="x")
        tk.Label(
            topo, text="TERMINAL", bg=PAINEL, fg=APAGADO,
            font=("DejaVu Sans", 9, "bold"), padx=10, pady=6,
        ).pack(side="left")
        self.botao_parar = tk.Button(
            topo, text="Parar", command=self._parar_processo,
            bg=BOTAO, fg="white", relief="flat", bd=0,
            padx=10, font=FONTE_UI, cursor="hand2",
        )
        self.botao_parar.pack(side="right", padx=8, pady=4)

        self.terminal = tk.Text(
            quadro, height=8, bg=FUNDO, fg="#cccccc",
            insertbackground="white", font=FONTE_TERMINAL, bd=0,
            highlightthickness=0, padx=8, pady=4, wrap="word",
            state="disabled",
        )
        self.terminal.pack(fill="both", expand=True)

        linha = tk.Frame(quadro, bg=PAINEL)
        linha.pack(fill="x", padx=8, pady=6)
        tk.Label(
            linha, text="›", bg=PAINEL, fg=VERDE_BOTAO,
            font=(FONTE_TERMINAL[0], 14, "bold"),
        ).pack(side="left")
        self.entrada = tk.Entry(
            linha, bg=FUNDO, fg="white", insertbackground="white",
            relief="flat", font=FONTE_TERMINAL,
        )
        self.entrada.pack(side="left", fill="x", expand=True, padx=6, ipady=4)
        self.entrada.bind("<Return>", self._enviar_entrada)

    def _atalhos(self):
        self.bind("<Control-s>", lambda evento: self.salvar())
        self.bind("<Control-S>", lambda evento: self.salvar())
        self.bind("<Control-o>", lambda evento: self.abrir())
        self.bind("<Control-n>", lambda evento: self.novo())
        self.bind("<F5>", lambda evento: self.rodar())
        self.bind("<F12>", lambda evento: self._alternar_hacker())

    # -----------------------------------------------------------------------
    # Destaque de sintaxe
    # -----------------------------------------------------------------------

    def _configurar_tags(self):
        negrito = (FONTE[0], FONTE[1], "bold")
        italico = (FONTE[0], FONTE[1], "italic")
        self.texto.tag_configure("comentario", foreground=CINZA_COMENTARIO, font=italico)
        self.texto.tag_configure("sistema", foreground=CIANO, font=negrito)
        self.texto.tag_configure("estrutura", foreground=ROXO, font=negrito)
        self.texto.tag_configure("variavel", foreground=AZUL, font=negrito)
        self.texto.tag_configure("nome_var", foreground=VERMELHO)
        self.texto.tag_configure("numero", foreground=AMARELO)
        self.texto.tag_configure("operador", foreground=AMARELO)
        self.texto.tag_configure("string", foreground=LARANJA)
        # Ghost text: cinza apagado e itálico, parece meio transparente.
        self.texto.tag_configure(
            "fantasma", foreground="#585b70", font=italico
        )
        # Strings e nomes de variáveis por cima dos operadores.
        # 'remet' em amarelo ouro/negrito, por cima até das strings.
        self.texto.tag_configure("remet", foreground=AMARELO, font=negrito)
        # Linha atual (fundo sutil, por baixo da sintaxe).
        self.texto.tag_configure("linha_atual", background="#2a2d2e")
        self.texto.tag_lower("linha_atual")
        self.texto.tag_raise("string")
        self.texto.tag_raise("nome_var")
        self.texto.tag_raise("remet")
        self.texto.tag_raise("fantasma")

    def _atualizar_modo(self):
        """'site:' no topo do arquivo liga o modo web do editor inteiro."""
        topo = self.texto.get("1.0", "10.end")
        eh_site = any(
            re.match(r"\s*site:", linha) for linha in topo.split("\n")
        )
        if eh_site:
            self.rotulo_modo.configure(
                text="Modo site", fg=VERDE_BOTAO
            )
            self.status_modo.configure(text="Modo site")
        else:
            self.rotulo_modo.configure(
                text="Modo terminal", fg=APAGADO
            )
            self.status_modo.configure(text="Modo terminal")

    def _mudou(self, _evento=None):
        """Agenda o destaque e atualiza números/contagem de linhas."""
        if self._inserindo_fantasma:
            # Foi só a previsão entrando: não redesenha nem sugere de novo.
            self._inserindo_fantasma = False
            self.texto.edit_modified(False)
            return
        self.texto.edit_modified(False)
        self._atualizar_modo()
        self._atualizar_numeros()
        if self._atraso_destaque is not None:
            self.after_cancel(self._atraso_destaque)
        self._atraso_destaque = self.after(80, self._destacar)

    def _destacar_python(self):
        """Destaque de sintaxe Python (palavras-chave, strings, comentários)."""
        for tag in ("comando", "estrutura", "variavel", "nome_var",
                    "numero", "operador", "string", "remet", "comentario"):
            self.texto.tag_remove(tag, "1.0", "end")
        linhas = self.texto.get("1.0", "end-1c").split("\n")
        re_str = re.compile(
            r'("""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"(?:\\.|[^"\\])*"'
            r"|'(?:\\.|[^'\\])*')")
        re_palavra = re.compile(r"\b[A-Za-z_][A-Za-z0-9_]*\b")
        re_numero = re.compile(r"\b\d+(?:\.\d+)?\b")
        for indice, linha in enumerate(linhas, start=1):
            ini = f"{indice}.0"
            fim = f"{indice}.end"
            spans_str = [(m.start(), m.end()) for m in re_str.finditer(linha)]

            def dentro_de_string(pos):
                return any(a <= pos < b for a, b in spans_str)

            # comentário: primeiro '#' fora de string
            pos_coment = None
            for i, ch in enumerate(linha):
                if ch == "#" and not dentro_de_string(i):
                    pos_coment = i
                    break
            limite = pos_coment if pos_coment is not None else len(linha)
            if pos_coment is not None:
                self.texto.tag_add(
                    "comentario", f"{indice}.{pos_coment}", fim)
            # decorator
            m_dec = re.match(r"\s*@[\w.]+", linha)
            if m_dec and m_dec.end() <= limite:
                self.texto.tag_add("estrutura", ini, f"{indice}.{m_dec.end()}")
            for m in re_palavra.finditer(linha[:limite]):
                if dentro_de_string(m.start()):
                    continue
                palavra = m.group(0)
                if palavra in PYTHON_ESTRUTURA:
                    self.texto.tag_add("estrutura",
                                       f"{indice}.{m.start()}", f"{indice}.{m.end()}")
                elif palavra in PALAVRAS_PYTHON:
                    self.texto.tag_add("comando",
                                       f"{indice}.{m.start()}", f"{indice}.{m.end()}")
            for m in re_numero.finditer(linha[:limite]):
                if not dentro_de_string(m.start()):
                    self.texto.tag_add("numero",
                                       f"{indice}.{m.start()}", f"{indice}.{m.end()}")
            for a, b in spans_str:
                if a < limite:
                    self.texto.tag_add("string", f"{indice}.{a}",
                                       f"{indice}.{min(b, limite)}")
        self.texto.tag_lower("comentario")
        self._desenhar_minimap()
        self._cursor_mudou()
        self._mostrar_fantasma()

    def _destacar(self):
        self._atraso_destaque = None
        if self.caminho_atual and self.caminho_atual.lower().endswith(".py"):
            self._destacar_python()
            return
        conteudo = self.texto.get("1.0", "end-1c")
        linhas = conteudo.split("\n")

        # Funções definidas no arquivo também são "comandos" válidos.
        funcoes = set()
        macros_custom = set()
        for linha in linhas:
            m = re.match(r"^\s*func:\s*([^\W\d]\w*)\s*$", linha, re.UNICODE)
            if m:
                funcoes.add(m.group(1))
            # Aliases criados com macro: "oi:" -> "..."
            m = re.match(r'^\s*macro:\s*"([^"]+):?\s*"', linha, re.IGNORECASE)
            if m:
                macros_custom.add(" ".join(m.group(1).strip().rstrip(":").lower().split()))

        for tag in (
            "comentario", "sistema", "estrutura", "variavel",
            "nome_var", "numero", "operador", "string", "remet",
        ):
            self.texto.tag_remove(tag, "1.0", "end")

        for indice, linha in enumerate(linhas, start=1):
            inicio = f"{indice}.0"
            fim = f"{indice}.end"
            texto = linha.strip()

            if not texto:
                continue

            if texto.lower() == "fim":
                self.texto.tag_add("estrutura", inicio, fim)
                continue

            prefixo, separador, _ = linha.partition(":")
            chave = " ".join(prefixo.strip().lower().split())
            chave = NOMES_COMPLETOS_INV.get(chave, chave)

            valido = bool(separador) and (
                chave in COMANDOS or chave in macros_custom
            )
            chamada = texto in funcoes

            if not valido and not chamada:
                self.texto.tag_add("comentario", inicio, fim)
                continue

            if not valido:
                continue

            if chave == "var":
                tag_comando = "variavel"
            elif chave in SISTEMA:
                tag_comando = "sistema"
            else:
                tag_comando = "estrutura"

            fim_comando = f"{indice}.{linha.index(':') + 1}"
            self.texto.tag_add(tag_comando, inicio, fim_comando)

            resto_inicio = f"{indice}.{linha.index(':') + 1}"
            coluna_base = int(resto_inicio.split(".")[1])
            resto = self.texto.get(resto_inicio, fim)

            def faixa(inicio_rel, fim_rel):
                return (
                    f"{indice}.{coluna_base + inicio_rel}",
                    f"{indice}.{coluna_base + fim_rel}",
                )

            # Nome declarado em "var: nome = ..." ou "var: nome <- ..."
            # (na forma invertida "var: valor -> nome", o nome vem depois
            # da seta e é marcado pelo laço das setas logo abaixo).
            if chave == "var":
                m = re.match(r"\s*([^\W\d]\w*)\s*(?:=|<-)", resto, re.UNICODE)
                if m:
                    self.texto.tag_add(
                        "nome_var", *faixa(m.start(1), m.end(1))
                    )

            # Setas e o nome da variável logo depois delas.
            for m in re.finditer(r"->|<-", resto):
                self.texto.tag_add(
                    "operador", *faixa(m.start(), m.end())
                )
                nome = re.match(
                    r"\s*([^\W\d]\w*)", resto[m.end():], re.UNICODE
                )
                # Em "var: nome <- valor" o nome está antes da seta, não depois.
                if nome and not (chave == "var" and m.group(0) == "<-"):
                    self.texto.tag_add(
                        "nome_var",
                        *faixa(
                            m.end() + nome.start(1),
                            m.end() + nome.end(1),
                        ),
                    )

            # Operadores de comparação e números.
            for m in re.finditer(r"==|!=|<=|>=|<|>", resto):
                self.texto.tag_add(
                    "operador", *faixa(m.start(), m.end())
                )
            for m in re.finditer(r"\b\d+(?:\.\d+)?\b", resto):
                self.texto.tag_add(
                    "numero", *faixa(m.start(), m.end())
                )
            # true/false (e verdadeiro/falso) em amarelo, como os números.
            for m in re.finditer(
                r"\b(true|false|verdadeiro|falso)\b", resto, re.IGNORECASE
            ):
                self.texto.tag_add(
                    "numero", *faixa(m.start(), m.end())
                )

            # Strings por último para cobrir qualquer tag anterior.
            for m in re.finditer(r'"[^"\n]*"', resto):
                self.texto.tag_add(
                    "string", *faixa(m.start(), m.end())
                )
                # {variavel} dentro da string ganha a cor de variável.
                for interp in re.finditer(r"\{[^{}]*\}", m.group(0)):
                    self.texto.tag_add(
                        "nome_var",
                        *faixa(m.start() + interp.start(),
                               m.start() + interp.end()),
                    )

            # Palavra 'remet' em destaque (amarelo), onde aparecer.
            for m in re.finditer(r"\bremet\b", resto):
                self.texto.tag_add("remet", *faixa(m.start(), m.end()))

        self._desenhar_minimap()
        self._mostrar_fantasma()

    # -----------------------------------------------------------------------
    # Previsão fantasma (ghost text, estilo VS Code)
    # -----------------------------------------------------------------------

    def _eh_site(self):
        topo = self.texto.get("1.0", "10.end")
        return any(
            re.match(r"\s*site:", linha) for linha in topo.split("\n")
        )

    def _contexto_cursor(self):
        """'front', 'back' ou 'topo', pelo bloco aberto acima do cursor."""
        linha_num = int(self.texto.index("insert").split(".")[0])
        pilha = []
        for numero in range(1, linha_num):
            texto = self.texto.get(f"{numero}.0", f"{numero}.end").strip().lower()
            if texto.startswith("front:"):
                pilha.append("front")
            elif texto.startswith("back:"):
                pilha.append("back")
            elif re.match(
                r"(se|rep|func|para_cada|tentar|assinc|sinc):", texto
            ) or texto in (
                "se acertar:", "se errar:"
            ):
                pilha.append("bloco")
            elif texto == "fim" and pilha:
                pilha.pop()
        if pilha and pilha[-1] == "front":
            return "front"
        if "back" in pilha:
            return "back"
        return "topo"

    def _comandos_contexto(self):
        """Lista de comandos que o cursor aceita aqui (adaptação por modo)."""
        contexto = self._contexto_cursor()
        if contexto == "front":
            return FRONT_CMDS
        if contexto == "back":
            return ORDEM_NORMAL[:9] + ["responder"] + ORDEM_NORMAL[9:]
        if self._eh_site():
            return ["site", "front", "back"] + ORDEM_NORMAL
        return ORDEM_NORMAL

    def _fantasma_python(self, texto, linha_num, montar):
        """Ghost text de Python: completa palavra-chave/builtin e prevê pass."""
        if not texto:
            if int(linha_num) > 1:
                anterior = self.texto.get(
                    f"{int(linha_num) - 1}.0", f"{int(linha_num) - 1}.end"
                ).strip()
                if anterior.endswith(":") and re.match(
                        r"(def |class |if |elif |else:|for |while |with |try:|except)", anterior):
                    return montar("pass")
            return None
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", texto):
            digitado = texto.lower()
            for palavra in PALAVRAS_PYTHON:
                if palavra.lower().startswith(digitado) \
                        and palavra.lower() != digitado:
                    resto = palavra[len(digitado):]
                    return montar(resto)
        return None

    def _calcular_fantasma(self):
        """Devolve (texto, onde_fica_o_cursor) ou None. Só no fim da linha."""
        if self.texto.tag_ranges("sel"):
            return None
        cursor = self.texto.index("insert")
        linha_num, _col = cursor.split(".")
        linha = self.texto.get(f"{linha_num}.0", "insert")
        if self.texto.get("insert", f"{linha_num}.end") != "":
            return None  # cursor no meio da linha: não chuta

        indent = linha[: len(linha) - len(linha.lstrip())]
        texto = linha.strip()

        def montar(sugestao):
            foto = sugestao.find('""')
            onde = foto + 1 if foto >= 0 else len(sugestao)
            return sugestao, onde

        if self.caminho_atual and self.caminho_atual.lower().endswith(".py"):
            return self._fantasma_python(texto, linha_num, montar)

        contexto = self._contexto_cursor()
        candidatos = self._comandos_contexto()

        # Linha vazia logo após um bloco: prevê o "fim" que fecha o bloco.
        if not texto:
            anterior = self.texto.get(
                f"{int(linha_num) - 1}.0", f"{int(linha_num) - 1}.end"
            ) if int(linha_num) > 1 else ""
            if re.match(
                r"\s*(se|rep|func|front|back|para_cada|tentar|assinc|sinc):",
                anterior,
            ):
                return montar("fim")
            # Dentro do front:: prevê o próximo elemento da página.
            if contexto == "front":
                conteudo = self.texto.get("1.0", "end-1c")
                usados = [
                    c for c in FRONT_CMDS
                    if re.search(rf"^\s*{re.escape(c)}:", conteudo, re.M)
                ]
                proximo = next(
                    (c for c in FRONT_CMDS if c not in usados),
                    "botao",
                )
                return montar(f"{proximo}: {ARG_MODELO[proximo]}")
            # Modo site no topo: prevê a próxima seção que falta.
            if contexto == "topo" and self._eh_site():
                conteudo = self.texto.get("1.0", "end-1c")
                if not re.search(r"^\s*front:", conteudo, re.M):
                    return montar("front:")
                if not re.search(r"^\s*back:", conteudo, re.M):
                    return montar("back:")
            return None

        # Começo de comando (sem ':'): completa o nome + argumento-modelo.
        if ":" not in texto:
            digitado = texto.lower()
            # Já digitou o comando inteiro ("esc"): prevê ": argumento".
            if digitado in ARG_MODELO and digitado in candidatos:
                return montar(": " + ARG_MODELO[digitado])
            for comando in candidatos:
                if comando.startswith(digitado) and comando != digitado \
                        and " " not in digitado[len(comando.split()[0]):]:
                    if " " in digitado and not comando.startswith(digitado):
                        continue
                    resto_nome = comando[len(digitado):]
                    return montar(resto_nome + ": " + ARG_MODELO.get(comando, '""'))
            if contexto == "front":
                return None
            # Completa nome de função definida no arquivo.
            conteudo = self.texto.get("1.0", "end-1c")
            for nome in re.findall(r"^\s*func:\s*([^\W\d]\w*)", conteudo, re.M):
                if nome.lower().startswith(digitado) and nome.lower() != digitado:
                    return montar(nome[len(digitado):])
            return None

        # Comando já digitado ("esc:" / "esc: "): prevê o argumento.
        prefixo, _sep, resto = texto.partition(":")
        chave = " ".join(prefixo.strip().lower().split())
        chave = NOMES_COMPLETOS_INV.get(chave, chave)
        if not resto.strip() and chave in ARG_MODELO \
                and chave in candidatos:
            modelo = ARG_MODELO[chave]
            if modelo:
                # Linha "esc:" pede um espaço; "esc: " já tem.
                return montar(("" if linha.endswith(" ") else " ") + modelo)
        return None

    def _mostrar_fantasma(self):
        self._remover_fantasma()
        sugestao = self._calcular_fantasma()
        if not sugestao:
            return
        texto, onde = sugestao
        if not texto:
            return
        self._fantasma = texto
        self._fantasma_cursor = onde
        inicio = self.texto.index("insert")
        self._inserindo_fantasma = True
        self.texto.insert(inicio, texto)
        fim = self.texto.index(f"{inicio}+{len(texto)}c")
        self.texto.tag_add("fantasma", inicio, fim)
        self.texto.mark_set("insert", inicio)

    def _remover_fantasma(self):
        if not self._fantasma:
            return
        for inicio, fim in zip(
            self.texto.tag_ranges("fantasma")[0::2],
            self.texto.tag_ranges("fantasma")[1::2],
        ):
            self.texto.delete(str(inicio), str(fim))
        self.texto.tag_remove("fantasma", "1.0", "end")
        self._fantasma = ""

    def _tecla_fantasma(self, evento):
        if not self._fantasma:
            return None
        if evento.keysym in ("Tab", "Right", "End"):
            # Aceita: a previsão vira texto de verdade.
            inicio = self.texto.index("insert")
            self.texto.tag_remove("fantasma", "1.0", "end")
            self._fantasma = ""
            destino = f"{inicio}+{self._fantasma_cursor}c"
            self.texto.mark_set("insert", destino)
            self._mudou()
            return "break"
        # Qualquer outra tecla: apaga a previsão e digita normalmente.
        self._remover_fantasma()
        return None

    # -----------------------------------------------------------------------
    # Números de linha e rolagem
    # -----------------------------------------------------------------------

    def _atualizar_aba(self):
        nome = (
            os.path.basename(self.caminho_atual)
            if self.caminho_atual else "Sem título"
        )
        self.aba_rotulo.configure(text=nome)
        self.aba_caminho.configure(text=self.caminho_atual or "")

    def _cursor_mudou(self, _evento=None):
        linha, coluna = self.texto.index("insert").split(".")
        self.texto.tag_remove("linha_atual", "1.0", "end")
        self.texto.tag_add(
            "linha_atual", f"{linha}.0", f"{linha}.end"
        )
        self.status_pos.configure(text=f"Ln {linha}, Col {int(coluna) + 1}")

    def _desenhar_minimap(self):
        mapa = self.minimap
        mapa.delete("all")
        altura = mapa.winfo_height()
        if altura <= 1:
            return
        linhas = self.texto.get("1.0", "end-1c").split("\n")
        passo = max(2, altura // max(1, len(linhas)))
        for i, linha in enumerate(linhas[:500]):
            texto = linha.strip()
            if not texto:
                continue
            prefixo = texto.split(":", 1)[0].strip().lower()
            if texto.lower() == "fim":
                cor = ROXO
            elif ":" in texto and prefixo in COMANDOS:
                cor = AZUL
            elif '"' in texto:
                cor = VERDE
            elif ":" in texto:
                cor = AZUL
            else:
                cor = "#6a6a6a"
            largura = min(58, 5 + len(linha) * 1.2)
            y = i * passo
            mapa.create_rectangle(
                3, y, 3 + largura, y + max(1, passo - 1),
                fill=cor, outline="", tags="barras",
            )
        topo, base = self.texto.yview()
        mapa.create_rectangle(
            1, topo * altura, 61, max(topo * altura + 8, base * altura),
            outline=AZUL, width=1, tags="visao",
        )

    def _atualizar_numeros(self):
        total = int(self.texto.index("end-1c").split(".")[0])
        numeros = "\n".join(str(n) for n in range(1, total + 1))
        self.numeros.configure(state="normal")
        self.numeros.delete("1.0", "end")
        self.numeros.insert("1.0", numeros)
        self.numeros.configure(state="disabled")
        self.numeros.yview_moveto(float(self.texto.yview()[0]))

    def _sincronizar(self, primeiro, ultimo):
        self.rolagem.set(primeiro, ultimo)
        self.numeros.yview_moveto(float(primeiro))

    def _rolar(self, *args):
        self.texto.yview(*args)
        self.numeros.yview(*args)

    # -----------------------------------------------------------------------
    # Arquivos
    # -----------------------------------------------------------------------

    def novo(self):
        self._remover_fantasma()
        self.texto.delete("1.0", "end")
        self.caminho_atual = None
        self.rotulo_arquivo.configure(text="Sem título")
        self._atualizar_aba()
        self.title("Téo Code")
        self._mudou()

    def abrir(self):
        caminho = filedialog.askopenfilename(
            title="Abrir arquivo Téo",
            initialdir=self.pasta,
            filetypes=[("Arquivos Téo", "*.teo"), ("Python", "*.py"),
                       ("Markdown", "*.md"), ("Todos", "*")],
        )
        if caminho:
            self._carregar(caminho)

    def _abrir_da_lista(self, _evento=None):
        selecao = self.lista.curselection()
        if not selecao:
            return
        nome = self.lista.get(selecao[0])
        self._carregar(os.path.join(self.pasta, nome))

    def _carregar(self, caminho):
        try:
            with open(caminho, "r", encoding="utf-8") as arquivo:
                conteudo = arquivo.read()
        except OSError as exc:
            messagebox.showerror("Téo Code", f"Não consegui abrir:\n{exc}")
            return

        self._remover_fantasma()
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", conteudo)
        self.caminho_atual = caminho
        self.pasta = os.path.dirname(caminho)
        self.rotulo_arquivo.configure(text=os.path.basename(caminho))
        self._atualizar_aba()
        self.title(f"Téo Code — {os.path.basename(caminho)}")
        self._atualizar_explorador()
        self._mudou()

    def salvar(self):
        caminho = self._salvar_interno()
        if caminho:
            self._atualizar_explorador()
        return caminho

    def _salvar_interno(self):
        # A previsão fantasma nunca vai para o arquivo.
        self._remover_fantasma()
        if self.caminho_atual is None:
            caminho = filedialog.asksaveasfilename(
                title="Salvar arquivo Téo",
                initialdir=self.pasta,
                defaultextension=".teo",
                filetypes=[("Arquivos Téo", "*.teo"), ("Python", "*.py"),
                       ("Markdown", "*.md"), ("Todos", "*")],
            )
            if not caminho:
                return None
            self.caminho_atual = caminho
            self.pasta = os.path.dirname(caminho)
            self.rotulo_arquivo.configure(text=os.path.basename(caminho))
            self._atualizar_aba()
            self.title(f"Téo Code — {os.path.basename(caminho)}")

        try:
            with open(self.caminho_atual, "w", encoding="utf-8") as arquivo:
                arquivo.write(self.texto.get("1.0", "end-1c"))
        except OSError as exc:
            messagebox.showerror("Téo Code", f"Não consegui salvar:\n{exc}")
            return None
        return self.caminho_atual

    def _montar_lista_comandos(self, filtro=""):
        """Monta o painel: categorias na ordem, comandos em ordem alfabética."""
        filtro = filtro.strip().lower()
        self.lista_comandos.delete(0, "end")
        self._itens_comandos = []
        for categoria, comandos in CATEGORIAS_COMANDOS:
            nomes = [
                nome for nome in sorted(
                    comandos,
                    key=lambda n: NOMES_COMPLETOS.get(n, n).lower())
                if not filtro or filtro in nome.lower()
                or filtro in NOMES_COMPLETOS.get(nome, "").lower()
            ]
            if filtro and not nomes:
                continue
            self.lista_comandos.insert("end", categoria)
            self.lista_comandos.itemconfig("end", fg=ROXO)
            self._itens_comandos.append(None)
            for nome in nomes:
                planejado = nome in PLANEJADOS
                exibido = NOMES_COMPLETOS.get(nome, nome)
                rotulo = f"  {exibido}:" if nome not in (
                    "{variavel}", "->", "<-", "comentários naturais",
                    "inline aninhados", "remet", "true", "false",
                ) else f"  {nome}"
                if planejado:
                    rotulo += " (planejado)"
                self.lista_comandos.insert("end", rotulo)
                self.lista_comandos.itemconfig(
                    "end", fg=APAGADO if planejado else TEXTO
                )
                self._itens_comandos.append(nome)

    def _inserir_comando_selecionado(self, _evento=None):
        selecao = self.lista_comandos.curselection()
        if not selecao:
            return
        nome = self._itens_comandos[selecao[0]]
        if nome:
            self._inserir_comando(nome)

    def _inserir_comando(self, nome):
        """Insere o modelo do comando na posição do cursor."""
        if nome == "{variavel}":
            texto, onde = "{variavel}", 1
        elif nome in ("->", "<-"):
            texto, onde = f" {nome} ", len(nome) + 2
        elif nome == "comentários naturais":
            texto, onde = "escreva um comentario aqui", 0
        elif nome == "inline aninhados":
            texto, onde = "esc: ale: 1..100", 16
        elif nome == "fim":
            exibido = NOMES_COMPLETOS.get(nome, nome)
            texto, onde = exibido, len(exibido)
        elif nome in ("true", "false", "remet"):
            texto, onde = nome, len(nome)
        elif nome in BLOCOS_MODELO:
            texto, onde = BLOCOS_MODELO[nome]
            exibido = NOMES_COMPLETOS.get(nome, nome)
            if exibido != nome:  # insere a palavra completa, nao a abreviacao
                texto = exibido + texto[len(nome):]
                onde += len(exibido) - len(nome)
                if "fim" in NOMES_COMPLETOS:
                    texto = texto.replace("\nfim", "\n" + NOMES_COMPLETOS["fim"])
                if "se_falhar" in NOMES_COMPLETOS:
                    texto = texto.replace(
                        "\nse_falhar:", "\n" + NOMES_COMPLETOS["se_falhar"] + ":")
        else:
            exibido = NOMES_COMPLETOS.get(nome, nome)
            modelo = ARG_MODELO.get(nome, '""')
            texto = f"{exibido}: {modelo}".rstrip()
            onde = len(exibido) + 2 if modelo else len(texto)

        self._remover_fantasma()
        inicio = self.texto.index("insert")
        self.texto.insert(inicio, texto)
        self.texto.mark_set("insert", f"{inicio}+{onde}c")
        self.texto.focus_set()
        self._cursor_mudou()
        self._mudou()

    def _atualizar_explorador(self):
        self.lista.delete(0, "end")
        try:
            # Código .teo e documentação .md lado a lado no explorador.
            arquivos = sorted(
                nome for nome in os.listdir(self.pasta)
                if nome.endswith((".teo", ".md", ".py"))
            )
        except OSError:
            arquivos = []
        for nome in arquivos:
            self.lista.insert("end", nome)

    # -----------------------------------------------------------------------
    # Terminal integrado
    # -----------------------------------------------------------------------

    def gerar_executavel(self):
        """Roda 'teo.py --build <arquivo>' e mostra a saída no terminal."""
        caminho = self._salvar_interno()
        if not caminho:
            return
        self._escrever_terminal(f"$ python {TEO} --build {caminho}\n")
        comando = comando_teo("--build", caminho)

        def trabalhar():
            resultado = subprocess.run(
                comando, capture_output=True, text=True,
                cwd=os.path.dirname(TEO))
            texto = (resultado.stdout or "") + (resultado.stderr or "")
            self.after(0, self._escrever_terminal, texto)

        threading.Thread(target=trabalhar, daemon=True).start()

    def rodar(self):
        caminho = self._salvar_interno()
        if not caminho:
            return

        self._parar_processo()
        self._limpar_terminal()

        comando = comando_teo(caminho, _u=True)
        if caminho.lower().endswith(".py"):
            # Arquivo Python: roda direto com o interpretador (da pra editar
            # e rodar o proprio TEO CODE/teo.py aqui dentro).
            comando = [sys.executable, "-u", caminho]
        self._iniciar_processo(comando, os.path.dirname(caminho))

    def _iniciar_processo(self, comando, pasta_cwd):
        """Sobe o processo no terminal integrado (pty no Linux, pipes no Windows)."""
        self._escrever_terminal("$ " + " ".join(comando) + "\n\n")

        self.execucao += 1
        self.fila_saida = queue.Queue()

        if pty is not None:
            # Linux/macOS: pseudo-terminal faz input() e getpass funcionarem.
            master, slave = pty.openpty()
            try:
                self.processo = subprocess.Popen(
                    comando,
                    stdin=slave, stdout=slave, stderr=slave,
                    cwd=pasta_cwd,
                    preexec_fn=os.setsid,
                    close_fds=True,
                )
            except OSError as exc:
                os.close(master)
                os.close(slave)
                messagebox.showerror("Téo Code", f"Não consegui rodar:\n{exc}")
                return
            finally:
                try:
                    os.close(slave)
                except OSError:
                    pass
            self.master_pty = master
            threading.Thread(
                target=self._ler_saida, args=(master, self.fila_saida),
                daemon=True,
            ).start()
        else:
            # Windows: sem pty, a entrada/saída vai por pipes do processo.
            try:
                self.processo = subprocess.Popen(
                    comando,
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, cwd=pasta_cwd,
                    text=True, encoding="utf-8", errors="replace",
                    bufsize=1,
                )
            except OSError as exc:
                messagebox.showerror("Téo Code", f"Não consegui rodar:\n{exc}")
                return
            threading.Thread(
                target=self._ler_pipes, args=(self.fila_saida,), daemon=True
            ).start()

        self.after(30, self._drenar_saida, self.execucao, self.fila_saida)
        self.entrada.focus_set()


    def _ler_saida(self, master, fila):
        """Lê o pseudo-terminal numa thread e entrega tudo por fila."""
        while True:
            try:
                dados = os.read(master, 4096)
            except OSError:
                break
            if not dados:
                break
            texto = dados.decode("utf-8", errors="replace")
            texto = texto.replace("\r\n", "\n").replace("\r", "\n")
            fila.put(texto)
        fila.put(None)

    def _ler_pipes(self, fila):
        """Windows: lê a saída do processo pelos pipes e entrega por fila."""
        while True:
            linha = self.processo.stdout.readline()
            if not linha:
                break
            fila.put(linha.replace("\r\n", "\n"))
        fila.put(None)

    def _drenar_saida(self, execucao, fila):
        """Roda na thread do Tk: imprime o que chegou sem travar a janela."""
        if execucao != self.execucao:
            return

        terminou = False
        while True:
            try:
                item = fila.get_nowait()
            except queue.Empty:
                break
            if item is None:
                terminou = True
                break
            self._escrever_terminal(item)

        if terminou:
            codigo = self.processo.poll() if self.processo else None
            self._escrever_terminal(f"\n[processo terminou com código {codigo}]\n")
            self._fechar_pty()
            return

        self.after(40, self._drenar_saida, execucao, fila)

    def _escrever_terminal(self, texto):
        self.terminal.configure(state="normal")
        self.terminal.insert("end", texto)
        self.terminal.see("end")
        self.terminal.configure(state="disabled")

    # -- Modo Hacker (botao/F12) -------------------------------------------------

    def _alternar_hacker(self, _evento=None, ligar=None):
        """Troca o tema para verde fosforescente de terminal (#00ff41)."""
        self.modo_hacker = (not self.modo_hacker) if ligar is None else ligar
        fundos = {
            FUNDO: "#050805", PAINEL: "#081208", BARRA: "#0a1a0a",
            ATIVIDADE: "#020802", BORDA: "#00ff41", BOTAO: "#0a2a0a",
            STATUS: "#003b00",
        }
        textos = {
            TEXTO: "#00ff41", "white": "#00ff41", APAGADO: "#00aa2b",
        }
        if self.modo_hacker:
            self._cores_salvas = {}
            self._guardar_cores(self)
            self._recolorir(self, fundos, textos)
        elif getattr(self, "_cores_salvas", None):
            self._restaurar_cores(self)
        else:
            fundos = {v: k for k, v in fundos.items()}
            textos = {v: k for k, v in textos.items()}
            self._recolorir(self, fundos, textos)
        verde = "#00ff41" if self.modo_hacker else None
        for tag in ("comando", "estrutura", "variavel", "nome_var",
                    "string", "numero", "operador", "remet"):
            self.texto.tag_configure(
                tag, foreground=verde or {
                    "comando": CIANO, "estrutura": ROXO,
                    "variavel": AZUL, "nome_var": VERMELHO,
                    "string": LARANJA, "numero": AMARELO,
                    "operador": AMARELO, "remet": AMARELO,
                }[tag])
        self.texto.tag_configure(
            "comentario",
            foreground="#00aa2b" if self.modo_hacker else CINZA_COMENTARIO)
        self.texto.tag_configure(
            "linha_atual",
            background="#062b0f" if self.modo_hacker else "#2a2d2e")
        mensagem = (
            "[MODO HACKER ATIVADO] console hibrido: comando Teo roda no Teo,\n"
            "o resto vai pro bash. F12 ou o botao desliga.\n"
            if self.modo_hacker else
            "[modo hacker desativado]\n"
        )
        self._escrever_terminal(mensagem)
        self.entrada.focus_set()

    def _guardar_cores(self, widget):
        registro = {}
        for opcao in ("bg", "fg"):
            try:
                registro[opcao] = str(widget.cget(opcao))
            except Exception:
                pass
        if registro:
            self._cores_salvas[id(widget)] = registro
        for filho in widget.winfo_children():
            self._guardar_cores(filho)

    def _restaurar_cores(self, widget):
        registro = self._cores_salvas.get(id(widget))
        if registro:
            for opcao, valor in registro.items():
                try:
                    widget.configure(**{opcao: valor})
                except Exception:
                    pass
        for filho in widget.winfo_children():
            self._restaurar_cores(filho)

    def _recolorir(self, widget, fundos, textos):
        try:
            fundo_atual = str(widget.cget("bg"))
        except Exception:
            fundo_atual = ""
        if fundo_atual in fundos:
            try:
                widget.configure(bg=fundos[fundo_atual])
            except Exception:
                pass
        try:
            texto_atual = str(widget.cget("fg"))
        except Exception:
            texto_atual = ""
        if texto_atual in textos:
            try:
                widget.configure(fg=textos[texto_atual])
            except Exception:
                pass
        for filho in widget.winfo_children():
            self._recolorir(filho, fundos, textos)

    def _capturar_linha_hacker(self, texto: str) -> str:
        """Executa UMA linha: Téo se for comando Téo, bash caso contrário."""
        chave = " ".join(texto.partition(":")[0].strip().lower().split())
        try:
            if chave in COMANDOS:
                fd, tmp = tempfile.mkstemp(
                    suffix=".teo", dir=self.pasta, text=True)
                try:
                    with os.fdopen(fd, "w", encoding="utf-8") as arq_tmp:
                        arq_tmp.write(texto + "\n")
                    resultado = subprocess.run(
                        comando_teo(tmp, _u=True), cwd=self.pasta,
                        capture_output=True, text=True, timeout=30,
                        encoding="utf-8", errors="replace")
                finally:
                    try:
                        os.unlink(tmp)
                    except OSError:
                        pass
            else:
                executavel = "/bin/bash" if os.name != "nt" \
                    and shutil.which("bash") else None
                resultado = subprocess.run(
                    texto, shell=True, executable=executavel, cwd=self.pasta,
                    capture_output=True, text=True, timeout=30,
                    encoding="utf-8", errors="replace")
            return (resultado.stdout or "") + (resultado.stderr or "")
        except subprocess.TimeoutExpired:
            return "[timeout]\n"
        except OSError as exc:
            return f"[erro] {exc}\n"

    def _rodar_hacker_async(self, texto: str):
        def trabalhar():
            saida = self._capturar_linha_hacker(texto)
            self.after(0, self._escrever_terminal, saida)

        threading.Thread(target=trabalhar, daemon=True).start()

    def _limpar_terminal(self):
        self.terminal.configure(state="normal")
        self.terminal.delete("1.0", "end")
        self.terminal.configure(state="disabled")

    def _enviar_entrada(self, _evento=None):
        texto = self.entrada.get()
        self.entrada.delete(0, "end")
        # Com o Modo Hacker ligado (e sem programa rodando), a entrada vira
        # console híbrido: comando Téo roda no Téo, resto vai pro bash.
        if self.modo_hacker and (
                self.processo is None or self.processo.poll() is not None):
            if texto.strip().lower() in ("sair", "exit"):
                self._alternar_hacker(ligar=False)
                return
            self._escrever_terminal(f"teo> {texto}\n")
            self._rodar_hacker_async(texto)
            return
        if self.processo is None or self.processo.poll() is not None:
            return
        try:
            if self.master_pty is not None:
                os.write(self.master_pty, (texto + "\n").encode("utf-8"))
            elif self.processo.stdin is not None:
                self.processo.stdin.write(texto + "\n")
                self.processo.stdin.flush()
        except (OSError, ValueError):
            pass

    def _parar_processo(self):
        if self.processo is not None and self.processo.poll() is None:
            try:
                if os.name == "nt":
                    self.processo.terminate()
                else:
                    os.killpg(os.getpgid(self.processo.pid), signal.SIGTERM)
            except OSError:
                pass
            self._escrever_terminal("\n[processo interrompido]\n")
        self.execucao += 1
        self._fechar_pty()

    def _fechar_pty(self):
        if self.master_pty is not None:
            try:
                os.close(self.master_pty)
            except OSError:
                pass
            self.master_pty = None

    # -----------------------------------------------------------------------
    # Fechamento
    # -----------------------------------------------------------------------

    def _fechar(self):
        self._parar_processo()
        self.destroy()


def main():
    if not os.path.isfile(TEO):
        print(f"Aviso: não encontrei {TEO}", file=sys.stderr)
    EditorTeo().mainloop()


if __name__ == "__main__":
    # Executável único (TeoCode.exe/.zipapp): o botão Rodar chama o próprio
    # executável com --teo-run; aqui viramos interpretador em vez de abrir a IDE.
    if len(sys.argv) > 1 and sys.argv[1] == "--teo-run":
        import teo
        raise SystemExit(teo.main([sys.argv[0]] + sys.argv[2:]))
    main()
