#!/usr/bin/env python3
"""
Téo - interpretador da linguagem Téo.

Uso:
    python teo.py arquivo.teo

A ideia da linguagem é ser curta: cada comando é "nome: argumento".
Linhas que não são comandos válidos viram comentários automaticamente.
"""

from __future__ import annotations

import ast
import contextlib
import difflib
import getpass
import io
import hashlib
import html
import json
import math
import os
import random
import re
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser

import mod_auto
import mod_debug
import mod_iot
import mod_plataforma
import mod_serv
import mod_ui


# ---------------------------------------------------------------------------
# Erros
# ---------------------------------------------------------------------------

class ErroTeo(Exception):
    """Erro causado pelo programa .teo (sintaxe ou execução)."""


# Comandos reconhecidos. Se o texto antes dos dois-pontos não estiver aqui,
# a linha inteira é tratada como comentário natural.
COMANDOS = {
    "var", "ler", "se", "senao", "rep", "fim", "func",
    "se acertar", "se errar",
    "esc", "esc tel", "esc jan", "sty", "img", "bot",
    "serv", "rota", "rota_arq", "sys",
    # arquivos, tempo, aleatoriedade e terminal
    "sal", "abr", "apa", "esp", "ale", "ocu", "lim",
    # formatacao: posicao/fonte do proximo elemento (GUI e web)
    "posicao", "fonte", "formatar",
    # som, notificação e internet
    "som", "not", "web",
    # automação de desktop, navegador e bots
    "mov", "cli", "dig", "tec", "cap", "nav", "cada", "whk",
    "bot_tel", "resp",
    # modo web full-stack
    "site", "front", "back", "titulo", "texto", "campo", "botao",
    "responder", "html",
    # servidores avançados, banco e texto
    "api", "red", "ses", "ip", "bloq",
    "banco", "gravar", "buscar",
    "crip", "juntar", "contem", "horas", "data",
    "maiusculo", "minusculo", "tamanho", "dividir", "substituir", "fatiar",
    "calc", "trocar", "cortar", "maiuscula", "minuscula", "limpar_texto",
    "lista", "add", "pegar", "para_cada", "tentar", "se_falhar", "json_ler",
    
    
    # metaprogramação
    "exec", "criar_prog", "rodar", "macro",
    # bisíncrono: roda comando/bloco em segundo plano ou não
    "assinc", "sinc", "termine",
    # servidor & backend (o "PHP do Téo")
    "servidor", "param", "pagina", "importar", "parar_cada",
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    # Admin & Living off the Land (utilitários nativos do sistema)
    "processos", "portas", "rede_scan", "buscar_arq", "filtrar", "coluna",
    "env", "permissoes", "sistema", "pipe",
    "varrer_portas", "info_host", "hash_arq", "cron", "servicos",
    "auditar_senha", "permissao_mundo",
    # IoT / ESP32 (mod_iot.py + firmware-ponte em firmware_esp32/)
    "placa", "status_placa", "reiniciar_placa", "ip_placa", "desconectar_placa",
    "pino", "ler_pino", "analogico", "pwm", "pulso",
    "led", "rgb", "pixel", "matriz", "limpar_led", "brilho",
    "oled", "oled_pos", "oled_limpar", "oled_desenho",
    "temperatura", "umidade", "distancia", "servo", "buzzer", "rele",
    "luminosidade", "movimento",
    "iniciar_lote", "enviar_lote",
}


# Comandos IoT/ESP32 (executados por mod_iot.py via HTTP ou simulador local).
IOT_CMDS = {
    "placa", "status_placa", "reiniciar_placa", "ip_placa", "desconectar_placa",
    "pino", "ler_pino", "analogico", "pwm", "pulso",
    "led", "rgb", "pixel", "matriz", "limpar_led", "brilho",
    "oled", "oled_pos", "oled_limpar", "oled_desenho",
    "temperatura", "umidade", "distancia", "servo", "buzzer", "rele",
    "luminosidade", "movimento",
    "iniciar_lote", "enviar_lote",
}
# Comandos IoT que devolvem valor (com '-> var' guardam; sem destino, imprimem).
IOT_VALOR_CMDS = {
    "status_placa", "ip_placa", "ler_pino", "analogico", "temperatura",
    "umidade", "distancia", "luminosidade", "movimento",
}


# Nomes completos (desabreviados) -> comando. O parser aceita os dois jeitos:
# o programa antigo com abreviação continua rodando, e o novo pode escrever
# tudo por extenso (ex.: "escreva:", "variavel:", "leia:", "repita:").
ALIASES_COMANDOS = {
    "variavel": "var", "leia": "ler", "repita": "rep", "funcao": "func",
    "função": "func", "escreva": "esc", "escreva no terminal": "esc tel",
    "escreva na janela": "esc jan", "estilo": "sty", "imagem": "img",
    "salve": "sal", "abra": "abr", "apague": "apa", "espere": "esp",
    "aleatorio": "ale", "aleatório": "ale", "oculto": "ocu", "limpe": "lim",
    "notifique": "not", "executar": "sys", "mova": "mov", "clique": "cli",
    "digite": "dig", "pressione": "tec", "capture": "cap",
    "navegue": "nav", "responda": "resp", "webhook": "whk",
    "bot_telegram": "bot_tel", "criptografe": "crip", "junte": "juntar",
    "divida": "dividir", "substitua": "substituir", "fatie": "fatiar",
    "troque": "trocar", "corte": "cortar", "limpe_o_texto": "limpar_texto",
    "calcule": "calc", "grave": "gravar", "busque": "buscar",
    "redirecione": "red", "sessao": "ses", "sessão": "ses",
    "bloqueie": "bloq", "parametro": "param", "parâmetro": "param",
    "página": "pagina", "rota_arquivo": "rota_arq",
    "assincrono": "assinc", "assíncrono": "assinc",
    "sincrono": "sinc", "síncrono": "sinc",
    "execute": "exec", "criar_programa": "criar_prog", "rode": "rodar",
    "adicionar": "add", "pegue": "pegar",
    "varredura_rede": "rede_scan", "buscar_arquivo": "buscar_arq",
    "ambiente": "env", "permissões": "permissoes",
    "info do host": "info_host", "hash do arquivo": "hash_arq",
    "serviços": "servicos", "frente": "front", "fundo": "back",
    # --- completando: todo comando restante ganha tambem a forma completa ---
    "rota_api": "api", "auditar a senha": "auditar_senha",
    "banco_de_dados": "banco", "botao da janela": "bot", "botao_web": "botao",
    "sempre": "cada", "campo_de_texto": "campo",
    "extrair_coluna": "coluna", "contém": "contem", "agendamento": "cron",
    "pos": "posicao", "fnt": "fonte", "fmt": "formatar",
    "data_de_hoje": "data",
    "filtrar_linhas": "filtrar", "fechar": "fim",
    "que horas sao": "horas",
    "codigo_html": "html", "importe": "importar",
    "endereco_ip": "ip", "ler_json": "json_ler", "nova_lista": "lista",
    "comando_novo": "macro", "frase_maiuscula": "maiuscula",
    "em_maiusculo": "maiusculo", "frase_minuscula": "minuscula",
    "em_minusculo": "minusculo", "para_cada_item": "para_cada", "pare de repetir": "parar_cada",
    "permissao_publica": "permissao_mundo", "canalizar": "pipe",
    "portas_abertas": "portas", "processos_ativos": "processos",
    "enviar_resposta": "responder",
    "rota_do_site": "rota", "condicao": "se", "condição": "se",
    "se_deu_certo": "se acertar", "se_deu_errado": "se errar",
    "se der erro": "se_falhar", "caso_contrario": "senao", "senão": "senao",
    "servidor_web": "serv", "servidor_http": "servidor",
    "informacoes do sistema": "sistema", "pagina_web": "site",
    "tocar_som": "som", "quantidade_de_caracteres": "tamanho",
    "tente": "tentar",
    "esperar_tudo": "termine", "texto_da_pagina": "texto",
    "titulo_principal": "titulo",
    "varrer as portas": "varrer_portas",
    "requisicao_web": "web", # --- IoT/ESP32 (v1.1.0): formas completas dos comandos novos ---
    "conectar_placa": "placa", "estado_placa": "status_placa",
    "reset_placa": "reiniciar_placa", "endereco_placa": "ip_placa",
    "sair_da_placa": "desconectar_placa",
    "pino_digital": "pino", "leitura_digital": "ler_pino",
    "ler_analogico": "analogico", "saida_pwm": "pwm", "pulsar_pino": "pulso",
    "controlar_led": "led", "cor_rgb": "rgb", "desenhar_pixel": "pixel",
    "matriz_led": "matriz", "apagar_leds": "limpar_led", "brilho_led": "brilho",
    "escrever_oled": "oled", "posicao_oled": "oled_pos",
    "limpar_oled": "oled_limpar", "bitmap_oled": "oled_desenho",
    "ler_temperatura": "temperatura", "ler_umidade": "umidade",
    "ler_distancia": "distancia", "mover_servo": "servo",
    "tocar_buzzer": "buzzer", "controlar_rele": "rele",
    "leitura_luz": "luminosidade", "detectar_movimento": "movimento",
    "comecar_lote": "iniciar_lote", "fechar_lote": "enviar_lote",
    "mandar_lote": "enviar_lote",
}

# Nome válido para variável/função: começa com letra ou "_", aceita acentos.
RE_NOME = re.compile(r"^[^\W\d]\w*$", re.UNICODE)

# Usado para descobrir os nomes das funções antes de executar o programa.
# Assim uma função pode ser chamada antes da linha "func:" que a define.
RE_FUNC = re.compile(r"^\s*func:\s*([^\W\d]\w*)\s*$", re.UNICODE)


_PREPOSICOES_INICIAIS = {"no", "na", "em", "o", "a", "os", "as", "um", "uma", "do", "da"}


def _chave_sem_preposicao(palavra: str) -> str:
    """'no front' -> 'front': prosa de comentário que só menciona o comando."""
    partes = palavra.split()
    if len(partes) > 1 and partes[0] in _PREPOSICOES_INICIAIS:
        return " ".join(partes[1:])
    return palavra


def _sugerir_comando(palavra: str, corte: float = 0.6):
    """Comando válido mais parecido com `palavra` (curto ou por extenso)."""
    if not palavra:
        return None
    achados = difflib.get_close_matches(
        palavra, COMANDOS | set(ALIASES_COMANDOS), n=5, cutoff=corte)
    if not achados:
        return None
    # Desempate: mesma primeira letra, letras iguais (transposição), maior semelhança.
    achados.sort(
        key=lambda c: (c[:1] == palavra[:1],
                       sorted(c) == sorted(palavra),
                       difflib.SequenceMatcher(None, palavra, c).ratio()),
        reverse=True)
    return achados[0]

# CSS e JavaScript do modo site: (tema escuro limpo).
CSS_SITE = """
:root { color-scheme: dark; }
* { box-sizing: border-box; }
body {
  margin: 0; min-height: 100vh; display: grid; place-items: center;
  background: #0f1115; color: #e6edf3;
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}
main {
  width: min(560px, 92vw); background: #161b22; border: 1px solid #30363d;
  border-radius: 16px; padding: 32px; display: flex; flex-direction: column;
  gap: 14px; box-shadow: 0 20px 60px rgba(0,0,0,.45);
}
h1 { margin: 0 0 4px; font-size: 1.6rem; }
p { margin: 0; color: #9da7b3; line-height: 1.5; }
label { display: flex; flex-direction: column; gap: 6px; color: #9da7b3; font-size: .9rem; }
input {
  padding: 10px 12px; border-radius: 9px; border: 1px solid #30363d;
  background: #0d1117; color: #e6edf3; font-size: 1rem;
}
input:focus { outline: none; border-color: #2ea043; }
button {
  padding: 11px 16px; border: none; border-radius: 9px;
  background: #2ea043; color: white; font-weight: 600; cursor: pointer;
}
button:hover { background: #238636; }
img { max-width: 100%; border-radius: 10px; }
#resposta { min-height: 1.2em; color: #7ee787; white-space: pre-wrap; }
"""

JS_SITE = """
async function enviar(nome) {
  const dados = {};
  document.querySelectorAll('[data-campo]').forEach(function (campo) {
    dados[campo.dataset.campo] = campo.value;
  });
  const resposta = document.getElementById('resposta');
  resposta.textContent = 'Enviando...';
  try {
    const r = await fetch('/api/' + nome, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(dados)
    });
    const j = await r.json();
    resposta.textContent = j.resposta;
  } catch (erro) {
    resposta.textContent = 'Erro de conexão com o servidor Téo.';
  }
}
// Relógio do front: (comando horas:) — atualiza a cada segundo no navegador.
(function () {
  var el = document.getElementById('relogio-teo');
  if (!el) return;
  function tick() { el.textContent = new Date().toLocaleTimeString('pt-BR'); }
  tick();
  setInterval(tick, 1000);
})();
"""



# ---------------------------------------------------------------------------
# Parser: transforma o texto do arquivo em uma árvore de comandos
# ---------------------------------------------------------------------------

class Parser:
    def __init__(self, codigo: str, macros=None, linha_ini: int = 1):
        self.linhas = list(enumerate(codigo.splitlines(), start=linha_ini))
        self.i = 0
        # Aliases de 'macro:' (nome sem ':' -> texto que o substitui).
        # Herdados do interpretador quando um exec:/rodar: é parseado.
        self.macros: dict[str, str] = dict(macros or {})

        # Nomes de funções conhecidos, usados para diferenciar uma chamada
        # de função de um comentário solto.
        self.funcoes: set[str] = set()
        for _, bruta in self.linhas:
            m = RE_FUNC.match(bruta)
            if m:
                self.funcoes.add(m.group(1))

    # -- utilidades ---------------------------------------------------------

    @staticmethod
    def _comando(texto: str):
        """Separa 'esc tel: algo' em ('esc tel', 'algo')."""
        prefixo, separador, resto = texto.partition(":")
        if not separador:
            return None, None
        chave = " ".join(prefixo.strip().lower().split())
        chave = ALIASES_COMANDOS.get(chave, chave)
        return chave, resto.strip()

    @staticmethod
    def _seta(texto: str, numero: int):
        """Separa 'esquerda -> direita'."""
        esquerda, seta, direita = texto.partition("->")
        if not seta:
            raise ErroTeo(f"linha {numero}: falta o '->' neste comando")
        return esquerda.strip(), direita.strip()

    @staticmethod
    def _literal(texto: str) -> str:
        """'\"oi:\"' -> oi: ; texto sem aspas volta como está."""
        texto = texto.strip()
        try:
            valor_literal = ast.literal_eval(texto)
        except (ValueError, SyntaxError):
            return texto.strip('"')
        return str(valor_literal)

    def _expandir_macro(self, texto: str) -> str:
        """Troca o alias inicial pelo comando base (até 10 vezes)."""
        for _ in range(10):
            minusculo = texto.lower()
            achou = False
            for nome, base in sorted(
                self.macros.items(), key=lambda item: -len(item[0])
            ):
                prefixo = nome + ":"
                if minusculo.startswith(prefixo):
                    resto = texto[len(prefixo):]
                    if ":" in base:
                        texto = base + resto
                    else:
                        # "esc tel " vira "esc tel:" antes do argumento.
                        texto = base.rstrip() + ":" + resto
                    achou = True
                    break
            if not achou:
                return texto
        return texto

    @staticmethod
    def _seta_volta(texto: str, numero: int):
        """Separa 'arquivo <- valor', usado por 'sal:'."""
        esquerda, seta, direita = texto.partition("<-")
        if not seta:
            raise ErroTeo(f"linha {numero}: falta o '<-' neste comando")
        return esquerda.strip(), direita.strip()

    def _bloco(self):
        """
        Lê comandos até encontrar 'fim' ou 'senao:'.
        Retorna (lista_de_comandos, terminador).
        """
        comandos = []
        while self.i < len(self.linhas):
            numero, bruta = self.linhas[self.i]
            texto = self._expandir_macro(bruta.strip())

            if not texto:
                self.i += 1
                continue

            minusculo = texto.lower()
            chave_linha = ALIASES_COMANDOS.get(
                minusculo.rstrip(":"), minusculo.rstrip(":"))
            if minusculo == "fim" or (
                    chave_linha == "fim" and not minusculo.endswith(":")):
                self.i += 1
                return comandos, "fim"
            if minusculo == "senao:" or chave_linha == "senao":
                self.i += 1
                return comandos, "senao"
            if minusculo == "se_falhar:" or chave_linha == "se_falhar":
                self.i += 1
                return comandos, "se_falhar"

            # Compatibilidade: bloco cyrber: antigo vira transparente
            # (as linhas de dentro executam normalmente, sem modo hacker).
            _chave_c, resto_c = self._comando(texto)
            if _chave_c == "cyrber":
                self.i += 1
                if resto_c:
                    sub_c = Parser(resto_c, macros=self.macros,
                                   linha_ini=numero)
                    comandos.extend(sub_c.parse())
                    self.macros.update(sub_c.macros)
                else:
                    _inner_c, _term_c = self._bloco()
                    comandos.extend(_inner_c)
                continue

            comando = self._declaracao(numero, texto)
            if comando is not None:
                comandos.append(comando)

        return comandos, None

    # -- comandos individuais ----------------------------------------------

    def _declaracao(self, numero: int, texto: str):
        chave, resto = self._comando(texto)

        # Sem ":" só existe uma possibilidade: chamada de função.
        if chave is None:
            if texto in self.funcoes:
                self.i += 1
                return ("call", numero, texto)
            self.i += 1
            return None  # comentário natural

        # Linha com ":" mas com prefixo desconhecido também é comentário.
        # Se parecer erro de digitação, avisa com sugestão (não quebra nada).
        if chave not in COMANDOS:
            sugestao = None if _chave_sem_preposicao(chave) in COMANDOS \
                else _sugerir_comando(chave)
            if sugestao:
                print(f"Aviso Téo (linha {numero}): comando desconhecido "
                      f"'{chave}:' — você quis dizer '{sugestao}:'? "
                      f"(linha tratada como comentário)", file=sys.stderr)
            self.i += 1
            return None

        if chave == "fim" or chave == "senao":
            raise ErroTeo(f"linha {numero}: '{chave}' fora de um bloco")
        if chave == "se_falhar":
            raise ErroTeo(f"linha {numero}: 'se_falhar:' fora de 'tentar:'")

        if chave == "se":
            self.i += 1
            entao, terminador = self._bloco()
            senao = []
            if terminador == "senao":
                senao, terminador = self._bloco()
            if terminador != "fim":
                raise ErroTeo(f"linha {numero}: 'se:' sem 'fim'")
            return ("se", numero, resto, entao, senao)

        if chave in ("se acertar", "se errar"):
            # Ramo do último 'se:': uma linha ou bloco até 'fim'.
            tipo = "se_acertar" if chave == "se acertar" else "se_errar"
            self.i += 1
            if resto:
                sub = Parser(resto, macros=self.macros, linha_ini=numero)
                corpo = sub.parse()
                self.macros.update(sub.macros)
                return (tipo, numero, corpo)
            corpo, terminador = self._bloco()
            if terminador != "fim":
                raise ErroTeo(f"linha {numero}: '{chave}:' sem 'fim'")
            return (tipo, numero, corpo)

        if chave == "tentar":
            self.i += 1
            if resto:
                sub = Parser(resto, macros=self.macros, linha_ini=numero)
                corpo = sub.parse()
                self.macros.update(sub.macros)
                return ("tentar", numero, corpo, [])
            corpo, terminador = self._bloco()
            recuperacao = []
            if terminador == "se_falhar":
                recuperacao, terminador = self._bloco()
            if terminador != "fim":
                raise ErroTeo(f"linha {numero}: 'tentar:' sem 'fim'")
            return ("tentar", numero, corpo, recuperacao)

        if chave == "para_cada":
            m = re.match(r"^(.+?)\s+em\s+(.+)$", resto, re.IGNORECASE)
            if not m or not RE_NOME.match(m.group(1).strip()):
                raise ErroTeo(
                    f"linha {numero}: use 'para_cada: item em lista'"
                )
            self.i += 1
            corpo, terminador = self._bloco()
            if terminador != "fim":
                raise ErroTeo(f"linha {numero}: 'para_cada:' sem 'fim'")
            return ("para_cada", numero, m.group(1).strip(),
                    m.group(2).strip(), corpo)

        if chave in ("assinc", "sinc"):
            # Uma linha ("assinc: esp: 5") ou bloco até 'fim'.
            self.i += 1
            if resto:
                sub = Parser(resto, macros=self.macros, linha_ini=numero)
                corpo = sub.parse()
                self.macros.update(sub.macros)
                return (chave, numero, corpo)
            corpo, terminador = self._bloco()
            if terminador != "fim":
                raise ErroTeo(f"linha {numero}: '{chave}:' sem 'fim'")
            return (chave, numero, corpo)

        if chave == "termine":
            self.i += 1
            return ("termine", numero)

        if chave == "rep":
            self.i += 1
            corpo, terminador = self._bloco()
            if terminador != "fim":
                raise ErroTeo(f"linha {numero}: 'rep:' sem 'fim'")
            if resto.lower().startswith("enquanto"):
                condicao = resto[len("enquanto"):].strip()
                return ("rep_enq", numero, condicao, corpo)
            return ("rep_cont", numero, resto, corpo)

        if chave == "func":
            nome = resto.strip()
            if not RE_NOME.match(nome):
                raise ErroTeo(f"linha {numero}: nome de função inválido: {nome!r}")
            self.i += 1
            corpo, terminador = self._bloco()
            if terminador != "fim":
                raise ErroTeo(f"linha {numero}: função '{nome}' sem 'fim'")
            return ("func", numero, nome, corpo)

        if chave == "site":
            self.i += 1
            nome, porta = self._site(resto, numero)
            return ("site", numero, nome, porta)

        if chave in ("front", "back"):
            self.i += 1
            corpo, terminador = self._bloco()
            if terminador != "fim":
                raise ErroTeo(f"linha {numero}: bloco '{chave}:' sem 'fim'")
            return (chave, numero, corpo)

        # Daqui para baixo são comandos simples, de uma linha só.
        self.i += 1

        if chave == "var":
            # Três formas, todas equivalentes:
            #   var: nome = valor    (clássica)
            #   var: nome <- valor   (<- como sinônimo de =)
            #   var: valor -> nome   (invertida, como 'ler: ... -> nome')
            m = re.match(r"^([^\W\d]\w*)\s*(?:=|<-)\s*(.+)$", resto, re.UNICODE)
            if m:
                return ("var", numero, m.group(1), m.group(2).strip())
            esquerda_v, seta_v, nome_v = resto.rpartition("->")
            nome_v = nome_v.strip()
            if seta_v and esquerda_v.strip() and RE_NOME.match(nome_v):
                return ("var", numero, nome_v, esquerda_v.strip())
            raise ErroTeo(
                f"linha {numero}: use 'var: nome = valor', "
                f"'var: nome <- valor' ou 'var: valor -> nome'"
            )

        if chave == "ler":
            prompt, destino = self._seta(resto, numero)
            if not RE_NOME.match(destino):
                raise ErroTeo(
                    f"linha {numero}: variável inválida em 'ler': {destino!r}"
                )
            return ("ler", numero, prompt, destino)

        if chave in ("esc tel", "esc"):
            # esc: sozinho é o print do Téo (escreve no terminal).
            return ("esc_tel", numero, resto)

        if chave == "esc jan":
            return ("esc_jan", numero, resto)

        if chave == "sty":
            return ("sty", numero, self._estilo(resto, numero))

        if chave in ("posicao", "fonte"):
            return (chave, numero, resto)

        if chave == "formatar":
            return ("formatar", numero, self._estilo(resto, numero))

        if chave == "img":
            return ("img", numero, resto)

        if chave == "bot":
            rotulo, funcao = self._seta(resto, numero)
            return ("bot", numero, rotulo, funcao)

        if chave in ("serv", "servidor"):
            return ("serv", numero, resto)

        if chave == "rota":
            caminho, conteudo = self._seta(resto, numero)
            # -> nome_funcao: rota dinâmica GET+POST (backend novo)
            if RE_NOME.match(conteudo.strip()) \
                    and conteudo.strip() in self.funcoes:
                return ("rota_func", numero, caminho, conteudo.strip())
            return ("rota", numero, caminho, conteudo)

        if chave == "param":
            nome_param, destino = self._seta(resto, numero)
            if not RE_NOME.match(destino):
                raise ErroTeo(
                    f"linha {numero}: variável inválida em 'param': {destino!r}"
                )
            return ("param", numero, nome_param, destino)

        if chave == "pagina":
            return ("pagina", numero, resto)

        if chave == "importar":
            return ("importar", numero, resto)

        if chave == "parar_cada":
            return ("parar_cada", numero, resto.strip())

        if chave == "rota_arq":
            caminho, arquivo = self._seta(resto, numero)
            return ("rota_arq", numero, caminho, arquivo)

        if chave == "sys":
            return ("sys", numero, resto)

        if chave == "sal":
            arquivo, conteudo = self._seta_volta(resto, numero)
            return ("salvar", numero, arquivo, conteudo)

        if chave == "abr":
            arquivo, destino = self._seta(resto, numero)
            if not RE_NOME.match(destino):
                raise ErroTeo(
                    f"linha {numero}: variável inválida em 'abr': {destino!r}"
                )
            return ("abrir", numero, arquivo, destino)

        if chave == "apa":
            return ("apagar", numero, resto)

        if chave == "esp":
            return ("esperar", numero, resto)

        if chave == "ale":
            intervalo, destino = self._seta(resto, numero)
            if not RE_NOME.match(destino):
                raise ErroTeo(
                    f"linha {numero}: variável inválida em 'ale': {destino!r}"
                )
            return ("aleatorio", numero, intervalo, destino)

        if chave == "ocu":
            prompt, destino = self._seta(resto, numero)
            if not RE_NOME.match(destino):
                raise ErroTeo(
                    f"linha {numero}: variável inválida em 'ocu': {destino!r}"
                )
            return ("oculto", numero, prompt, destino)

        if chave == "lim":
            return ("limpar", numero)

        if chave == "som":
            return ("som", numero, resto)

        if chave == "not":
            return ("notificar", numero, resto)

        if chave == "web":
            url, destino = self._seta(resto, numero)
            if not RE_NOME.match(destino):
                raise ErroTeo(
                    f"linha {numero}: variável inválida em 'web': {destino!r}"
                )
            return ("web", numero, url, destino)

        # -- automação de desktop, navegador e bots ------------------------
        if chave in ("mov", "cli", "dig", "tec", "cap", "nav", "bot_tel"):
            return (chave, numero, resto)

        if chave == "cada":
            segundos, funcao = self._seta(resto, numero)
            return ("cada", numero, segundos, funcao)

        if chave == "whk":
            url, conteudo = self._seta_volta(resto, numero)
            return ("whk", numero, url, conteudo)

        if chave == "resp":
            gatilho, resposta = self._seta(resto, numero)
            return ("resp", numero, gatilho, resposta)

        # -- modo web full-stack ------------------------------------------
        if chave in ("titulo", "texto", "responder", "html"):
            return (chave, numero, resto)

        if chave == "campo":
            rotulo, destino = self._seta(resto, numero)
            if not RE_NOME.match(destino):
                raise ErroTeo(
                    f"linha {numero}: variável inválida em 'campo': {destino!r}"
                )
            return ("campo", numero, rotulo, destino)

        if chave == "botao":
            rotulo, funcao = self._seta(resto, numero)
            if not RE_NOME.match(funcao):
                raise ErroTeo(
                    f"linha {numero}: função inválida em 'botao': {funcao!r}"
                )
            return ("botao", numero, rotulo, funcao)

        # -- servidores avançados, banco e texto ---------------------------
        if chave == "api":
            caminho, funcao = self._seta(resto, numero)
            if not RE_NOME.match(funcao):
                raise ErroTeo(
                    f"linha {numero}: função inválida em 'api': {funcao!r}"
                )
            return ("api", numero, caminho, funcao)

        if chave == "red":
            return ("red", numero, resto)

        if chave == "ses":
            if "<-" in resto:
                chave_sessao, valor_sessao = self._seta_volta(resto, numero)
                return ("ses_gravar", numero, chave_sessao, valor_sessao)
            chave_sessao, destino = self._seta(resto, numero)
            if not RE_NOME.match(destino):
                raise ErroTeo(
                    f"linha {numero}: variável inválida em 'ses': {destino!r}"
                )
            return ("ses_ler", numero, chave_sessao, destino)

        if chave == "ip":
            _vazio, destino = self._seta(resto, numero)
            if not RE_NOME.match(destino):
                raise ErroTeo(
                    f"linha {numero}: variável inválida em 'ip': {destino!r}"
                )
            return ("ip", numero, destino)

        if chave == "bloq":
            return ("bloq", numero, resto)

        if chave == "banco":
            return ("banco", numero, resto)

        if chave == "gravar":
            esquerda, seta, valor_gravado = resto.partition("<-")
            if not seta:
                raise ErroTeo(
                    f"linha {numero}: use "
                    f"'gravar: \"tabela\", chave <- valor'"
                )
            partes = esquerda.split(",", 1)
            if len(partes) != 2:
                raise ErroTeo(
                    f"linha {numero}: falta a tabela ou a chave em 'gravar:'"
                )
            return (
                "gravar", numero,
                partes[0].strip(), partes[1].strip(), valor_gravado.strip(),
            )

        if chave == "buscar":
            esquerda, destino = self._seta(resto, numero)
            if not RE_NOME.match(destino):
                raise ErroTeo(
                    f"linha {numero}: variável inválida em 'buscar': {destino!r}"
                )
            partes = esquerda.split(",", 1)
            if len(partes) != 2:
                raise ErroTeo(
                    f"linha {numero}: use "
                    f"'buscar: \"tabela\", chave -> variavel'"
                )
            return (
                "buscar", numero,
                partes[0].strip(), partes[1].strip(), destino,
            )

        if chave == "crip":
            texto, destino = self._seta(resto, numero)
            if not RE_NOME.match(destino):
                raise ErroTeo(
                    f"linha {numero}: variável inválida em 'crip': {destino!r}"
                )
            return ("crip", numero, texto, destino)

        if chave == "juntar":
            partes, destino = self._seta(resto, numero)
            if not RE_NOME.match(destino):
                raise ErroTeo(
                    f"linha {numero}: variável inválida em 'juntar': {destino!r}"
                )
            return ("juntar", numero, partes, destino)

        if chave == "contem":
            return ("contem", numero, resto)

        if chave == "horas":
            # horas: | horas: "%H:%M" | horas: -> variavel
            if "->" in resto:
                formato, destino = self._seta(resto, numero)
                if not RE_NOME.match(destino):
                    raise ErroTeo(
                        f"linha {numero}: variável inválida em 'horas': {destino!r}"
                    )
                return ("horas", numero, formato, destino)
            return ("horas", numero, resto.strip(), None)

        if chave == "data":
            # data: | data: "%d/%m/%Y" | data: -> variavel
            if "->" in resto:
                formato, destino = self._seta(resto, numero)
                if not RE_NOME.match(destino):
                    raise ErroTeo(
                        f"linha {numero}: variável inválida em 'data': {destino!r}"
                    )
                return ("data", numero, formato, destino)
            return ("data", numero, resto.strip(), None)

        if chave in ("maiusculo", "minusculo", "tamanho",
                     "dividir", "substituir", "fatiar",
                     "trocar", "cortar", "maiuscula", "minuscula",
                     "limpar_texto"):
            # Igual a horas:/data: — sem '->' imprime, com '->' guarda.
            if "->" in resto:
                esquerda, destino = self._seta(resto, numero)
                if not RE_NOME.match(destino):
                    raise ErroTeo(
                        f"linha {numero}: variável inválida em "
                        f"'{chave}': {destino!r}"
                    )
                return (chave, numero, esquerda, destino)
            return (chave, numero, resto.strip(), None)

        if chave == "calc":
            if "->" in resto:
                expressao, destino = self._seta(resto, numero)
                if not RE_NOME.match(destino):
                    raise ErroTeo(
                        f"linha {numero}: variável inválida em 'calc': {destino!r}"
                    )
                return ("calc", numero, expressao, destino)
            return ("calc", numero, resto.strip(), None)


        if chave in ("processos", "portas", "rede_scan", "buscar_arq",
                     "filtrar", "coluna", "env", "permissoes", "sistema",
                     "pipe", "varrer_portas", "info_host", "hash_arq",
                     "cron", "servicos", "auditar_senha",
                     "permissao_mundo"):
            if "->" in resto:
                esquerda, destino = self._seta(resto, numero)
                if not RE_NOME.match(destino):
                    raise ErroTeo(
                        f"linha {numero}: variável inválida em "
                        f"'{chave}': {destino!r}"
                    )
            else:
                esquerda, destino = resto.strip(), None
            partes_lotl = _dividir_top(esquerda) if esquerda else []
            return (chave, numero, partes_lotl, destino)

        if chave in IOT_CMDS:
            if "->" in resto:
                esquerda_i, destino_i = self._seta(resto, numero)
                if not RE_NOME.match(destino_i):
                    raise ErroTeo(
                        f"linha {numero}: variável inválida em '{chave}': {destino_i!r}")
            else:
                esquerda_i, destino_i = resto.strip(), None
            partes_i = _dividir_top(esquerda_i) if esquerda_i else []
            return (chave, numero, partes_i, destino_i)


        if chave == "lista":
            m = re.match(r"^([^\W\d]\w*)\s*=\s*(.+)$", resto, re.UNICODE)
            if not m:
                raise ErroTeo(
                    f"linha {numero}: use 'lista: nome = [\"a\", \"b\"]'"
                )
            return ("lista", numero, m.group(1), m.group(2).strip())

        if chave == "add":
            alvo, item = self._seta_volta(resto, numero)
            return ("add", numero, alvo, item)

        if chave == "pegar":
            if "->" in resto:
                esquerda, destino = self._seta(resto, numero)
                if not RE_NOME.match(destino):
                    raise ErroTeo(
                        f"linha {numero}: variável inválida em 'pegar': {destino!r}"
                    )
            else:
                esquerda, destino = resto.strip(), None
            partes = _dividir_top(esquerda)
            if len(partes) != 2:
                raise ErroTeo(
                    f"linha {numero}: use 'pegar: lista, indice -> variavel'"
                )
            return ("pegar", numero, partes[0], partes[1], destino)

        if chave == "json_ler":
            if "->" in resto:
                esquerda, destino = self._seta(resto, numero)
                if not RE_NOME.match(destino):
                    raise ErroTeo(
                        f"linha {numero}: variável inválida em 'json_ler': {destino!r}"
                    )
            else:
                esquerda, destino = resto.strip(), None
            partes = _dividir_top(esquerda)
            if len(partes) != 2:
                raise ErroTeo(
                    f"linha {numero}: use 'json_ler: texto, \"caminho\" -> variavel'"
                )
            return ("json_ler", numero, partes[0], partes[1], destino)

        # -- metaprogramação ----------------------------------------------
        if chave in ("exec", "rodar"):
            return (chave, numero, resto)

        if chave == "criar_prog":
            arquivo, conteudo = self._seta_volta(resto, numero)
            return ("criar_prog", numero, arquivo, conteudo)

        if chave == "macro":
            novo_bruto, base_bruta = self._seta(resto, numero)
            novo = self._literal(novo_bruto).strip().rstrip(":").strip().lower()
            base = self._literal(base_bruta)
            if not novo:
                raise ErroTeo(f"linha {numero}: macro sem nome")
            # Vale já para as próximas linhas deste mesmo arquivo.
            self.macros[novo] = base
            return ("macro", numero, novo, base)

        raise ErroTeo(f"linha {numero}: comando desconhecido: {chave}")

    @staticmethod
    def _site(texto: str, numero: int):
        """Lê 'site: "Nome" porta=8080' (porta é opcional)."""
        m = re.match(r'^\s*"([^"]*)"\s*(.*)$', texto)
        if m:
            nome, resto = m.group(1), m.group(2)
        else:
            partes = re.split(r"\bporta\s*=", texto, maxsplit=1)
            nome = partes[0].strip().strip('"')
            resto = ("porta=" + partes[1]) if len(partes) > 1 else ""

        encontrada = re.search(r"porta\s*=\s*(\d+)", resto)
        porta = int(encontrada.group(1)) if encontrada else 8080
        if not 0 < porta < 65536:
            raise ErroTeo(f"linha {numero}: porta inválida: {porta}")
        return (nome or "Téo", porta)

    @staticmethod
    def _estilo(texto: str, numero: int) -> dict:
        """
        Lê 'cor="azul", fundo="preto", tamanho=20'.

        Usamos o próprio parser do Python só para aproveitar a divisão correta
        de vírgulas e valores literais.
        """
        try:
            arvore = ast.parse(f"estilo({texto})", mode="eval")
        except SyntaxError as exc:
            raise ErroTeo(f"linha {numero}: estilo inválido: {exc.msg}") from exc

        estilo = {}
        if not isinstance(arvore.body, ast.Call):
            raise ErroTeo(f"linha {numero}: estilo inválido")
        for palavra in arvore.body.keywords:
            if palavra.arg is None:
                raise ErroTeo(f"linha {numero}: estilo inválido")
            try:
                valor = ast.literal_eval(palavra.value)
            except (ValueError, SyntaxError):
                # Permite escrever cor=azul, sem aspas.
                valor = ast.unparse(palavra.value)
            estilo[palavra.arg.lower()] = valor
        return estilo

    def parse(self):
        comandos, terminador = self._bloco()
        if terminador == "fim":
            raise ErroTeo("'fim' sem bloco para fechar")
        if terminador == "senao":
            raise ErroTeo("'senao:' sem 'se:' para pertencer")
        if terminador == "se_falhar":
            raise ErroTeo("'se_falhar:' sem 'tentar:' para pertencer")
        return comandos


# ---------------------------------------------------------------------------
# Avaliação de valores
# ---------------------------------------------------------------------------

class Ambiente(dict):
    """Variáveis do programa + ponteiro para o interpretador (p/ remet/inline)."""


RE_INTERP = re.compile(r"\{([^{}]+)\}")
RE_INLINE = re.compile(
    r"^(ale|crip|abr|buscar|juntar|contem|ler|ocu|web|ip|horas|data|calc|"
    r"pegar|json_ler|trocar|cortar|maiuscula|minuscula|limpar_texto|"
    r"maiusculo|minusculo|tamanho|dividir|substituir|fatiar)\s*:\s*(.*)$",
    re.DOTALL,
)
_ARG_REMET = r'''"[^"]*"(?:\s*,\s*(?:"[^"]*"|[^\s,]+))*|[^\s]+(?:\s*,\s*(?:"[^"]*"|[^\s,]+))*'''
RE_REMET_COMPLETO = re.compile(
    r"\b(?P<cmd>[A-Za-z_][\w]*)\s*:\s*(?P<arg>" + _ARG_REMET + r")"
    r"\s*->\s*(?P<var>[^\W\d]\w*)\s+remet\b", re.UNICODE,
)
RE_REMET_ARG = re.compile(
    r"\b(?P<cmd>[A-Za-z_][\w]*)\s*:\s*(?P<arg>" + _ARG_REMET + r")\s+remet\b",
    re.UNICODE,
)
RE_REMET_VAR = re.compile(
    r"\b(?P<cmd>[A-Za-z_][\w]*)\s*:\s*->\s*(?P<var>[^\W\d]\w*)\s+remet\b",
    re.UNICODE,
)
RE_REMET_GERAL = re.compile(r"\b(?P<cmd>[A-Za-z_][\w]*)\s*:\s*remet\b")
RE_REMET_SOLTO = re.compile(r"\bremet\b")
RE_INLINE_EXPR = re.compile(
    r"\b(?P<cmd>ale|crip|abr|buscar|juntar|contem|web|ip|horas|data|"
    r"pegar|json_ler|trocar|cortar|maiuscula|minuscula|limpar_texto|"
    r"maiusculo|minusculo|tamanho|dividir|substituir|fatiar)\s*:\s*"
    r"(?P<arg>(?:\"[^\"]*\"|[^\s,]+)(?:\s*,\s*(?:\"[^\"]*\"|[^\s,]+))*)"
    r"(?=\s*(?:==|!=|<=|>=|<|>|\)|,|\band\b|\bor\b|$))",
    re.UNICODE,
)


def _chaves_arg(arg: str, ambiente: dict) -> list[str]:
    """Formas de indexar um argumento (cru, avaliado, última parte...)."""
    candidatos = [str(arg).strip()]
    avaliado = valor(str(arg), ambiente)
    if isinstance(avaliado, (str, int, float)):
        candidatos.append(str(avaliado))
    if "," in str(arg):
        ultima = str(arg).rsplit(",", 1)[1].strip()
        candidatos.append(ultima)
        aval_ultima = valor(ultima, ambiente)
        if isinstance(aval_ultima, (str, int, float)):
            candidatos.append(str(aval_ultima))
    candidatos.append(str(arg).strip().strip('"'))
    candidatos.append(str(arg).replace(" ", ""))
    vistos = []
    for candidato in candidatos:
        if candidato not in vistos:
            vistos.append(candidato)
    return vistos


def _resolver_remet(ambiente: dict, cmd: str, arg=None, var=None):
    cmd = str(cmd).lower()
    geral = getattr(ambiente, "historico_geral", {}) or {}
    por_arg = getattr(ambiente, "historico_por_arg", {}) or {}
    por_var = getattr(ambiente, "historico_por_var", {}) or {}
    if var and (cmd, var) in por_var:
        return por_var[(cmd, var)]
    if arg is not None:
        texto_arg = str(arg).strip()
        if re.fullmatch(r"[^\W\d]\w*", texto_arg, re.UNICODE) \
                and (cmd, texto_arg) in por_var:
            return por_var[(cmd, texto_arg)]
        for chave in _chaves_arg(texto_arg, ambiente):
            if (cmd, chave) in por_arg:
                return por_arg[(cmd, chave)]
    return geral.get(cmd, "")


def _substituir_remet(texto: str, ambiente: dict, modo: str,
                      solto: bool = False) -> str:
    """Troca referências 'remet' pelo valor guardado no histórico."""
    def fmt(valor_resolvido):
        return repr(valor_resolvido) if modo == "repr" else str(valor_resolvido)

    geral0 = getattr(ambiente, "historico_geral", {}) or {}
    if texto.strip() == "remet":
        return fmt(geral0.get("_ultimo", ""))

    texto = RE_REMET_VAR.sub(
        lambda m: fmt(_resolver_remet(
            ambiente, m.group("cmd"), var=m.group("var"))),
        texto,
    )
    texto = RE_REMET_COMPLETO.sub(
        lambda m: fmt(_resolver_remet(
            ambiente, m.group("cmd"), m.group("arg"), m.group("var"))),
        texto,
    )
    texto = RE_REMET_ARG.sub(
        lambda m: fmt(_resolver_remet(
            ambiente, m.group("cmd"), m.group("arg"))),
        texto,
    )
    texto = RE_REMET_GERAL.sub(
        lambda m: fmt(_resolver_remet(ambiente, m.group("cmd"))),
        texto,
    )
    if modo == "repr" and solto:
        # 'remet' solto só vale como expressão, não dentro de frases/texto.
        geral = getattr(ambiente, "historico_geral", {}) or {}
        texto = RE_REMET_SOLTO.sub(
            lambda m: fmt(geral.get("_ultimo", "")), texto
        )
    return texto


def _interpolar(texto: str, ambiente: dict) -> str:
    """Troca {nome} pelo valor da variável e {cmd: ... remet} pelo histórico."""
    def trocar(m):
        conteudo = m.group(1).strip()
        if "remet" in conteudo:
            return _substituir_remet(conteudo, ambiente, "str")
        if conteudo in ambiente:
            return str(ambiente[conteudo])
        return m.group(0)

    return RE_INTERP.sub(trocar, texto)


RE_CALC_EXPR = re.compile(
    r"\bcalc\s*:\s*(?P<expr>.+?)"
    r"(?=\s*(?:==|!=|<=|>=|<|>)|\s+and\b|\s+or\b|$)",
    re.DOTALL,
)


def _substituir_inline(texto: str, ambiente: dict) -> str:
    """Troca 'ale: 1..100' etc. dentro de expressões pelo valor calculado."""
    interprete = getattr(ambiente, "_interprete", None)
    if interprete is None:
        return texto

    def trocar_calc(m):
        try:
            expr = m.group("expr").strip()
            # Parênteses da expressão maior: "(calc: 1+2)" -> "(3)".
            fechamentos = 0
            while expr.endswith(")") and expr.count("(") < expr.count(")"):
                expr = expr[:-1].rstrip()
                fechamentos += 1
            return repr(_avaliar_calc(expr, ambiente)) + ")" * fechamentos
        except Exception:
            return m.group(0)

    texto = RE_CALC_EXPR.sub(trocar_calc, texto)

    def trocar(m):
        try:
            resultado = interprete._valor_inline(
                m.group("cmd").lower(), m.group("arg").strip()
            )
        except Exception:
            return m.group(0)
        return repr(resultado)

    return RE_INLINE_EXPR.sub(trocar, texto)


def _substituir_chaves(texto: str, ambiente: dict) -> str:
    """
    Resolve {variavel} e {cmd: ... remet} antes de olhar as aspas.

    Assim um remet com argumento entre aspas dentro de chaves, ex.:
    "valor: {ocu: \"Codigo: \" remet}", não confunde o fim da string.
    Dentro de aspas o valor entra como texto; fora, como literal Python.
    """
    saida = []
    i = 0
    dentro = False
    while i < len(texto):
        c = texto[i]
        if dentro and c == "\\" and i + 1 < len(texto):
            saida.append(texto[i:i + 2])
            i += 2
            continue
        if c == '"':
            dentro = not dentro
            saida.append(c)
            i += 1
            continue
        if c == "{":
            fim = texto.find("}", i)
            if fim == -1:
                break
            conteudo = texto[i + 1:fim].strip()
            if "remet" in conteudo:
                valor_chave = _substituir_remet(conteudo, ambiente, "str")
            elif conteudo in ambiente:
                valor_chave = ambiente[conteudo]
            else:
                saida.append(texto[i:fim + 1])
                i = fim + 1
                continue
            if dentro:
                saida.append(
                    str(valor_chave)
                    .replace("\\", "\\\\")
                    .replace('"', '\\"')
                    .replace("\n", "\\n")
                    .replace("\r", "\\r")
                    .replace("\t", "\\t")
                )
            else:
                saida.append(repr(valor_chave))
            i = fim + 1
            continue
        saida.append(c)
        i += 1
    if i < len(texto):
        saida.append(texto[i:])
    return "".join(saida)


def _preparar_expressao(texto: str, ambiente: dict) -> str:
    """Dentro de aspas: interpola texto. Fora: remet/inline viram literais."""
    texto = _substituir_chaves(texto, ambiente)
    # Padrões 'cmd: ... remet' e inline atravessam aspas (argumento citado):
    # resolvem no texto todo antes de separar aspas/fora-das-aspas.
    texto = _substituir_remet(texto, ambiente, "repr")
    texto = _substituir_inline(texto, ambiente)

    def fora(trecho):
        return _substituir_remet(trecho, ambiente, "repr", solto=True)

    saida = []
    pos = 0
    for m in re.finditer(r'"[^"\n]*"', texto):
        saida.append(fora(texto[pos:m.start()]))
        trecho = _interpolar(m.group(0), ambiente)
        saida.append(_substituir_remet(trecho, ambiente, "str"))
        pos = m.end()
    saida.append(fora(texto[pos:]))
    return "".join(saida)


def valor(expressao: str, ambiente: dict):
    """
    Converte um argumento Téo em valor Python.

    Ordem:
      1. literais: "texto", 10, [1, 2]
      2. variáveis e contas: nome, x + 1
      3. texto cru: foto.png, Olá mundo
    """
    texto = str(expressao).strip()
    if not texto:
        return ""

    # Inline: "ale: 1..100", "crip: \"1234\"", "buscar: ..." viram valor direto.
    # Com 'remet' na frente, quem resolve primeiro é o histórico (abaixo).
    interprete = getattr(ambiente, "_interprete", None)
    if interprete is not None and "remet" not in texto:
        casamento = RE_INLINE.match(texto)
        if casamento:
            return interprete._valor_inline(
                casamento.group(1).lower(), casamento.group(2).strip()
            )

    texto = _preparar_expressao(texto, ambiente)

    if interprete is not None and "remet" not in texto:
        casamento = RE_INLINE.match(texto)
        if casamento:
            return interprete._valor_inline(
                casamento.group(1).lower(), casamento.group(2).strip()
            )

    try:
        resultado = ast.literal_eval(texto)
    except (ValueError, SyntaxError):
        try:
            resultado = eval(
                texto,
                {"__builtins__": {}, "contem": _contem,
                 "true": True, "false": False,
                 "verdadeiro": True, "falso": False},
                ambiente,
            )
        except Exception:
            return _interpolar(texto, ambiente)

    if isinstance(resultado, str):
        return _interpolar(resultado, ambiente)
    return resultado


def _igual(a, b):
    """Comparação flexível: 1234 == "1234" também é verdadeiro."""
    if a == b:
        return True
    return str(a) == str(b)


def _contem(texto, palavra):
    """Usada dentro de condições: contem(mensagem, "palavra")."""
    return str(palavra) in str(texto)


def _avaliar_calc(expressao: str, ambiente: dict):
    """
    Avalia conta com segurança: só números, variáveis numéricas, + - * / // % **
    (ou ^), parênteses e raiz()/arredondar()/abs(). Nada de eval livre.
    """
    texto = str(expressao).strip().replace("^", "**")
    if not texto:
        raise ErroTeo("calc: expressão vazia")
    arvore = ast.parse(texto, mode="eval")

    def numero(valor_n):
        if isinstance(valor_n, bool) or not isinstance(valor_n, (int, float)):
            raise ErroTeo(f"calc: '{valor_n}' não é número")
        return valor_n

    def ev(no):
        if isinstance(no, ast.Expression):
            return ev(no.body)
        if isinstance(no, ast.Constant):
            return numero(no.value)
        if isinstance(no, ast.Name):
            if no.id in ambiente:
                return numero(ambiente[no.id])
            if no.id in ("true", "verdadeiro"):
                return 1
            if no.id in ("false", "falso"):
                return 0
            raise ErroTeo(f"calc: variável '{no.id}' não existe")
        if isinstance(no, ast.UnaryOp) and isinstance(
            no.op, (ast.USub, ast.UAdd)
        ):
            valor_no = ev(no.operand)
            return -valor_no if isinstance(no.op, ast.USub) else valor_no
        if isinstance(no, ast.BinOp):
            esquerda, direita = ev(no.left), ev(no.right)
            if isinstance(no.op, ast.Add):
                return esquerda + direita
            if isinstance(no.op, ast.Sub):
                return esquerda - direita
            if isinstance(no.op, ast.Mult):
                return esquerda * direita
            if isinstance(no.op, ast.Div):
                return esquerda / direita
            if isinstance(no.op, ast.FloorDiv):
                return esquerda // direita
            if isinstance(no.op, ast.Mod):
                return esquerda % direita
            if isinstance(no.op, ast.Pow):
                return esquerda ** direita
            raise ErroTeo("calc: operador não permitido")
        if isinstance(no, ast.Call) and isinstance(no.func, ast.Name):
            nome = no.func.id
            args = [ev(a) for a in no.args]
            if nome == "raiz" and len(args) == 1:
                return math.sqrt(args[0])
            if nome == "abs" and len(args) == 1:
                return abs(args[0])
            if nome == "arredondar" and len(args) in (1, 2):
                return round(*args)
            raise ErroTeo(f"calc: função '{nome}' não permitida")
        raise ErroTeo("calc: expressão não permitida")

    return ev(arvore)


def _dividir_top(texto: str) -> list[str]:
    """Divide por vírgulas que estão fora de aspas: '"a,b", c' -> 2 partes."""
    partes, atual, dentro, escape = [], [], False, False
    for c in str(texto):
        if escape:
            atual.append(c)
            escape = False
        elif c == "\\" and dentro:
            atual.append(c)
            escape = True
        elif c == '"':
            dentro = not dentro
            atual.append(c)
        elif c == "," and not dentro:
            partes.append("".join(atual).strip())
            atual = []
        else:
            atual.append(c)
    partes.append("".join(atual).strip())
    return [p for p in partes if p != ""]


class _IgualFlexivel(ast.NodeTransformer):
    """Troca 'a == b' por '_igual(a, b)' antes de avaliar a condição."""

    def visit_Compare(self, node):
        self.generic_visit(node)
        if len(node.ops) == 1 and isinstance(node.ops[0], ast.Eq):
            chamada = ast.Call(
                func=ast.Name(id="_igual", ctx=ast.Load()),
                args=[node.left, node.comparators[0]],
                keywords=[],
            )
            return ast.copy_location(chamada, node)
        return node


def condicao(expressao: str, ambiente: dict, numero: int):
    """Avalia uma condição de 'se:' ou 'rep: enquanto'. Aqui erro é erro."""
    if not expressao.strip():
        raise ErroTeo(f"linha {numero}: condição vazia")
    try:
        expressao = _preparar_expressao(expressao, ambiente)
        arvore = ast.parse(expressao, mode="eval")
        arvore = _IgualFlexivel().visit(arvore)
        arvore = ast.fix_missing_locations(arvore)
        codigo = compile(arvore, "<condicao-teo>", "eval")
        return eval(
            codigo,
            {"__builtins__": {}, "_igual": _igual, "contem": _contem,
             "true": True, "false": False,
             "verdadeiro": True, "falso": False},
            ambiente,
        )
    except Exception as exc:
        raise ErroTeo(
            f"linha {numero}: não consegui avaliar a condição "
            f"{expressao!r} ({exc})"
        ) from exc


# ---------------------------------------------------------------------------
# Apoio aos comandos de sistema (som, notificação e internet)
# ---------------------------------------------------------------------------

def tocar_som(caminho: str):
    """Toca o áudio em segundo plano (Linux: player externo; Windows: winsound)."""
    if not os.path.isfile(caminho):
        raise RuntimeError(f"áudio não encontrado: {caminho}")

    if os.name == "nt":
        if caminho.lower().endswith(".wav"):
            import winsound
            winsound.PlaySound(
                caminho, winsound.SND_FILENAME | winsound.SND_ASYNC)
            return
        # MP3 (e outros formatos do MCI) pelo winmm, sem player externo.
        import ctypes
        winmm = ctypes.windll.winmm
        alias = "teo_som"
        comando_abrir = f'open "{caminho}" type mpegvideo alias {alias}'
        if winmm.mciSendStringW(comando_abrir, None, 0, None) == 0:
            winmm.mciSendStringW(f"play {alias} notify", None, 0, None)
            return

    extensao = os.path.splitext(caminho)[1].lower()
    comando = None

    if shutil.which("mpv"):
        comando = ["mpv", "--no-video", "--really-quiet", caminho]
    elif shutil.which("ffplay"):
        comando = ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", caminho]
    elif extensao == ".wav" and shutil.which("paplay"):
        comando = ["paplay", caminho]
    elif extensao == ".wav" and shutil.which("aplay"):
        comando = ["aplay", "-q", caminho]
    elif extensao == ".wav" and shutil.which("pw-play"):
        comando = ["pw-play", caminho]
    elif extensao == ".mp3" and shutil.which("mpg123"):
        comando = ["mpg123", "-q", caminho]
    elif extensao == ".mp3" and shutil.which("cvlc"):
        comando = ["cvlc", "--play-and-exit", "-q", caminho]

    if comando is None:
        raise RuntimeError(
            "nenhum tocador de áudio encontrado. Instale um player, ex.:\n"
            f"  {mod_plataforma.comando_instalar('mpv')}"
            if os.name != "nt" else
            "nenhum tocador de áudio encontrado para este formato no Windows."
        )

    # Popen não espera terminar: o som fica em segundo plano.
    subprocess.Popen(
        comando,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


def notificar(mensagem: str):
    """Envia um pop-up nativo: notify-send no Linux, MessageBox no Windows."""
    if os.name == "nt":
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, str(mensagem), "Téo", 0)
        return
    if shutil.which("notify-send") is None:
        raise RuntimeError(
            "notify-send não encontrado. Instale com:\n"
            f"  {mod_plataforma.comando_instalar('libnotify')}"
        )
    subprocess.Popen(
        ["notify-send", "Téo", str(mensagem)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


def baixar(url: str) -> str:
    """Baixa uma página/API e devolve o texto."""
    pedido = urllib.request.Request(
        url,
        headers={"User-Agent": "Teo/1.0 (+https://local.teo)"},
    )
    try:
        with urllib.request.urlopen(pedido, timeout=20) as resposta:
            dados = resposta.read()
            codificacao = resposta.headers.get_content_charset() or "utf-8"
            return dados.decode(codificacao, errors="replace")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"o site respondeu HTTP {exc.code}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"não consegui acessar {url}: {exc.reason}") from exc


# ---------------------------------------------------------------------------
# Execução
# ---------------------------------------------------------------------------

class Interprete:
    def __init__(self, caminho: str):
        self.caminho = os.path.abspath(caminho)
        self.pasta = os.path.dirname(self.caminho)
        self.ambiente = Ambiente()
        self.ambiente._interprete = self
        # Histórico usado pelo 'remet' (geral, por argumento e por variável).
        self.historico_geral: dict = {}
        self.historico_por_arg: dict = {}
        self.historico_por_var: dict = {}
        self.ambiente.historico_geral = self.historico_geral
        self.ambiente.historico_por_arg = self.historico_por_arg
        self.ambiente.historico_por_var = self.historico_por_var
        self.ultimo_se: bool | None = None
        self._trava_web = threading.RLock()  # serializa funcs web (ambiente compartilhado)
        self.tarefas_assinc: list[threading.Thread] = []
        self.funcoes: dict[str, list] = {}
        self.macros: dict[str, str] = {}
        self.ui: mod_ui.Interface | None = None
        self.servidor: mod_serv.ServidorTeo | None = None
        self.depurador: mod_debug.DepuradorTerminal | None = None
        self.pilha: list[tuple[str, int]] = []

        # Rotas podem ser declaradas antes de 'serv:'.
        self.rotas: list[tuple[str, str]] = []
        self.arquivos: list[tuple[str, str]] = []

        # Bots e agendamentos.
        self.respostas_bot: dict[str, str] = {}
        self.agendamentos: dict[str, tuple] = {}
        self.rotas_func: list[tuple[str, str]] = []
        self._fronts_irmaos: list = []
        self._importados: set[str] = {os.path.realpath(caminho)}

        # Modo web full-stack (site:/front:/back:).
        self.site_ativo = False
        self.nome_site = "Téo"
        self.porta_site = 8080
        self.front_comandos: list = []
        self.pagina_web = ""
        self.arquivos_web: dict[str, str] = {}
        self.botoes_web: set[str] = set()
        self.resposta_web = ""

        # Servidores avançados, banco de dados e criptografia.
        self.apis_def: list[tuple[str, str]] = []
        self.bloqueados_def: set[str] = set()
        self.banco: sqlite3.Connection | None = None
        self.trava_banco = threading.Lock()

    # -- preparação ---------------------------------------------------------

    def registrar_funcoes(self, comandos):
        """Guarda todos os corpos de função antes de começar a executar."""
        for comando in comandos:
            tipo = comando[0]
            if tipo == "func":
                self.funcoes[comando[2]] = comando[3]
                self.registrar_funcoes(comando[3])
            elif tipo == "se":
                self.registrar_funcoes(comando[3])
                self.registrar_funcoes(comando[4])
            elif tipo in ("se_acertar", "se_errar", "assinc", "sinc"):
                self.registrar_funcoes(comando[2])
            elif tipo == "tentar":
                self.registrar_funcoes(comando[2])
                self.registrar_funcoes(comando[3])
            elif tipo == "para_cada":
                self.registrar_funcoes(comando[4])
            elif tipo in ("rep_cont", "rep_enq"):
                self.registrar_funcoes(comando[3])
            elif tipo in ("front", "back"):
                self.registrar_funcoes(comando[2])

    def resolver(self, caminho: str) -> str:
        """Caminhos relativos são procurados ao lado do arquivo .teo."""
        caminho = str(caminho)
        if os.path.isabs(caminho):
            return caminho
        return os.path.join(self.pasta, caminho)

    def _registrar(self, comando: str, resultado, arg=None, var=None):
        """Guarda o resultado para usos futuros de 'remet'."""
        self.historico_geral[comando] = resultado
        self.historico_geral["_ultimo"] = resultado
        argumentos = arg if isinstance(arg, (list, tuple)) else (
            [arg] if arg is not None else []
        )
        for argumento in argumentos:
            self.historico_por_arg[(comando, str(argumento))] = resultado
        if var:
            self.historico_por_var[(comando, var)] = resultado

    def _lotl_texto(self, comando_lista, timeout=30):
        """Roda binário nativo e devolve stdout limpo ('' se não existir)."""
        if shutil.which(comando_lista[0]) is None:
            return ""
        try:
            resultado = subprocess.run(
                comando_lista, capture_output=True, text=True,
                timeout=timeout, errors="replace")
            return resultado.stdout
        except (OSError, subprocess.TimeoutExpired):
            return ""

    def _linhas_de(self, expressao: str):
        """Converte texto ou lista numa lista de linhas de texto."""
        alvo = valor(expressao, self.ambiente)
        if isinstance(alvo, (list, tuple)):
            return [str(item) for item in alvo]
        return str(alvo).splitlines()

    def _repl_terminal(self):
        """
        Console hacker interativo (terminal): Téo quando é comando Téo
        (com variáveis/funções persistentes e blocos de várias linhas),
        bash caso contrário. Usado pela flag --repl da linha de comando
        e pelo Modo Hacker do TEO CODE.
        """
        verde = "\033[92m"
        reset = "\033[0m"
        print(f"{verde}╔══════════════════════════════════════════╗{reset}")
        print(f"{verde}║  TEO TERMINAL — Téo + bash (LotL)     ║{reset}")
        print(f"{verde}║  comando Téo roda no Téo; resto vai pro  ║{reset}")
        print(f"{verde}║  bash. 'ajuda' lista os comandos.        ║{reset}")
        print(f"{verde}║  Digite sair para voltar.                ║{reset}")
        print(f"{verde}╚══════════════════════════════════════════╝{reset}")

        def abre_bloco(texto_linha):
            chave_l, resto_l = Parser._comando(texto_linha)
            if chave_l in ("se", "rep", "func", "tentar", "para_cada",
                           "front", "back"):
                return True
            if chave_l in ("se acertar", "se errar", "assinc", "sinc") \
                    and not resto_l:
                return True
            return False

        def executar_linha(codigo_linha):
            primeira = codigo_linha.splitlines()[0] if codigo_linha else ""
            chave, _resto = Parser._comando(primeira)
            if chave in COMANDOS or primeira.strip() in self.funcoes:
                try:
                    self.executar_codigo(codigo_linha)
                except ErroTeo as exc:
                    print(f"Erro Téo: {exc}", file=sys.stderr)
                except Exception as exc:
                    print(f"Erro Téo: {exc}", file=sys.stderr)
            else:
                executavel = "/bin/bash" if os.name != "nt" \
                    and shutil.which("bash") else None
                subprocess.run(codigo_linha, shell=True,
                               executable=executavel)

        bloco: list[str] = []
        profundidade = 0
        while True:
            prompt = f"{verde}...{reset} " if bloco \
                else f"{verde}teo>{reset} "
            try:
                linha = input(prompt)
            except (EOFError, KeyboardInterrupt):
                print()
                return
            if not bloco:
                meta = linha.strip().lower()
                if meta in ("sair", "exit", "q", "voltar"):
                    return
                if meta in ("ajuda", "help", "comandos"):
                    print(f"{len(COMANDOS)} comandos registrados "
                          f"(+ {len(ALIASES_COMANDOS)} nomes completos):")
                    nomes = sorted(COMANDOS)
                    for i in range(0, len(nomes), 4):
                        print("  ".join(f"{n + ':':<18}" for n in nomes[i:i + 4]))
                    continue
                if not linha.strip():
                    continue
            bloco.append(linha)
            limpa = linha.strip().lower()
            if limpa == "fim":
                profundidade -= 1
            elif abre_bloco(linha):
                profundidade += 1
            if profundidade <= 0:
                codigo_bloco = "\n".join(bloco)
                bloco = []
                profundidade = 0
                executar_linha(codigo_bloco)

    def _executar_iot(self, tipo: str, comando):
        """Traduz um comando IoT/ESP32 para a ação HTTP (ou simulador)."""
        partes = comando[2]
        amb = self.ambiente

        def v(i, padrao=0):
            return valor(partes[i], amb) if i < len(partes) else padrao

        def num(i, padrao=0.0):
            try:
                return float(v(i, padrao))
            except (TypeError, ValueError):
                return float(padrao)

        def pino(i, padrao=0):
            return mod_iot.normalizar_pino(v(i, padrao))

        def digital(bruto):
            if isinstance(bruto, str) and bruto.strip().lower() in (
                    "desligado", "desligar", "off", "false", "falso", "nao", "não"):
                return 0
            try:
                return 1 if float(bruto) != 0 else 0
            except (TypeError, ValueError):
                return 1

        if tipo == "placa":
            endereco_pl, token_pl = str(v(0, "simulador")), None
            posicoes_pl = []
            for idx_p in range(len(partes)):
                m_tok = re.match(r'\s*token\s*=\s*(.+)$', str(partes[idx_p]), re.I)
                if m_tok:
                    bruto_tok = valor(m_tok.group(1).strip(), amb)
                    token_pl = str(bruto_tok) if bruto_tok is not None \
                        else m_tok.group(1).strip().strip('"')
                else:
                    posicoes_pl.append(idx_p)
            if posicoes_pl:
                endereco_pl = str(v(posicoes_pl[0], "simulador"))
            if token_pl is None and len(posicoes_pl) > 1:
                token_pl = str(v(posicoes_pl[1]))
            return mod_iot.conectar(endereco_pl, token_pl).info()
        if tipo == "desconectar_placa":
            mod_iot.desconectar()
            print("[placa] desconectada.", flush=True)
            return None

        cliente = mod_iot.placa_atual()

        if tipo == "iniciar_lote":
            cliente.iniciar_lote()
            print("[placa] lote iniciado: comandos de saida seguintes serao "
                  "coletados e despachados juntos em enviar_lote:", flush=True)
            return None
        if tipo == "enviar_lote":
            res_lote = cliente.enviar_lote()
            print(f"[placa] lote enviado: "
                  f"{len(res_lote.get('resultados', []))} comando(s) numa "
                  f"requisição só.", flush=True)
            return res_lote.get("resultados")

        _ACOES_LEITURA = {"leitura_digital", "ler_analogico", "ler_temperatura",
                          "ler_umidade", "ler_distancia"}

        def executa(acao, params):
            """Em lote, só coleta os comandos de saída; leituras são imediatas."""
            if cliente.esta_em_lote() and acao not in _ACOES_LEITURA:
                return cliente.coletar(acao, params)
            return cliente.executar(acao, params)

        if tipo == "status_placa":
            return executa("status", {})
        if tipo == "ip_placa":
            return executa("ip", {}).get("ip", "")
        if tipo == "reiniciar_placa":
            return executa("reiniciar", {})
        if tipo == "pino":
            executa("pino_digital", {"pino": pino(0), "valor": digital(v(1, 1))})
            return None
        if tipo == "led":
            executa("controlar_led", {"pino": pino(0, 2), "valor": digital(v(1, 1))})
            return None
        if tipo == "rele":
            executa("controlar_rele", {"pino": pino(0), "valor": digital(v(1, 1))})
            return None
        if tipo == "ler_pino":
            return float(executa("leitura_digital", {"pino": pino(0)})["valor"])
        if tipo in ("analogico", "luminosidade"):
            return float(executa("ler_analogico", {"pino": pino(0)})["valor"])
        if tipo == "movimento":
            return float(executa("leitura_digital", {"pino": pino(0, 14)})["valor"])
        if tipo == "pwm":
            executa("saida_pwm", {"pino": pino(0), "valor": num(1)})
            return None
        if tipo == "pulso":
            executa("pulsar_pino", {"pino": pino(0), "ms": num(1, 200)})
            return None
        if tipo == "rgb":
            if len(partes) >= 4:
                params_rgb = {"pixel": int(num(0)), "r": num(1), "g": num(2), "b": num(3)}
            else:
                params_rgb = {"pixel": -1, "r": num(0), "g": num(1), "b": num(2)}
            executa("cor_rgb", params_rgb)
            return None
        if tipo == "pixel":
            executa("desenhar_pixel", {
                "x": num(0), "y": num(1), "r": num(2), "g": num(3), "b": num(4, 255)})
            return None
        if tipo == "matriz":
            return self._iot_matriz(executa, partes, v, num)
        if tipo == "limpar_led":
            executa("apagar_leds", {})
            return None
        if tipo == "brilho":
            executa("brilho_led", {"valor": num(0, 255)})
            return None
        if tipo == "oled":
            params_oled = {"texto": str(v(0, ""))}
            if len(partes) > 1:
                params_oled["linha"] = num(1)
            executa("escrever_oled", params_oled)
            return None
        if tipo == "oled_pos":
            executa("posicao_oled", {"x": num(0), "y": num(1)})
            return None
        if tipo == "oled_limpar":
            executa("limpar_oled", {})
            return None
        if tipo == "oled_desenho":
            return self._iot_bitmap(executa, partes, v, num)
        if tipo == "temperatura":
            return float(executa(
                "ler_temperatura", {"pino": pino(0, 15)})["temperatura"])
        if tipo == "umidade":
            return float(executa(
                "ler_umidade", {"pino": pino(0, 15)})["umidade"])
        if tipo == "distancia":
            return float(executa("ler_distancia", {
                "trig": pino(0, 5), "echo": pino(1, 18)})["distancia_cm"])
        if tipo == "servo":
            executa("mover_servo", {"pino": pino(0), "angulo": num(1, 90)})
            return None
        if tipo == "buzzer":
            executa("tocar_buzzer", {
                "pino": pino(0, 25), "frequencia": num(1, 880), "ms": num(2, 200)})
            return None
        return None

    def _iot_matriz(self, executa, partes, v, num):
        """matriz: "111/101/111", r, g, b  OU  matriz: larg, alt, r,g,b, r,g,b..."""
        primeiro = v(0, "")
        if isinstance(primeiro, str) and "/" in primeiro:
            linhas = primeiro.split("/")
            larg = max((len(l) for l in linhas), default=0)
            cor = {"r": num(1, 255), "g": num(2, 255), "b": num(3, 255)}
            pixels = [{"x": x, "y": y, **cor}
                      for y, linha in enumerate(linhas)
                      for x, ch in enumerate(linha) if ch in "1#"]
            executa("matriz_led", {
                "largura": larg, "altura": len(linhas), "pixels": pixels})
            return None
        larg, alt = int(num(0, 8)), int(num(1, 8))
        pixels = []
        for k in range((len(partes) - 2) // 3):
            i = 2 + 3 * k
            pixels.append({"x": k % max(1, larg), "y": k // max(1, larg),
                           "r": num(i), "g": num(i + 1), "b": num(i + 2)})
        executa("matriz_led", {"largura": larg, "altura": alt, "pixels": pixels})
        return None

    def _iot_bitmap(self, executa, partes, v, num):
        """oled_desenho: "111/101/111"  OU  oled_desenho: larg, alt, bytes..."""
        primeiro = v(0, "")
        if isinstance(primeiro, str) and "/" in primeiro:
            linhas = primeiro.split("/")
            executa("bitmap_oled", {
                "bitmap": primeiro,
                "largura": max((len(l) for l in linhas), default=0),
                "altura": len(linhas)})
        else:
            executa("bitmap_oled", {
                "largura": int(num(0, 8)), "altura": int(num(1, 8)),
                "dados": [int(num(i)) for i in range(2, len(partes))]})
        return None

    def _executar_lotl(self, tipo: str, comando):
        """Admin & LotL: utilitários nativos (ps/ss/find/stat/...) via subprocess."""
        partes = comando[2]
        amb = self.ambiente

        def val(indice, padrao=""):
            if indice >= len(partes):
                return padrao
            return valor(partes[indice], amb)

        if tipo == "processos":
            saida = self._lotl_texto(["ps", "aux"]) \
                or self._lotl_texto(["ps", "-ef"])
            linhas = saida.splitlines()
            filtro = str(val(0, "")).strip() if partes else ""
            if filtro:
                linhas = [l for l in linhas if filtro in l]
            return linhas

        if tipo == "portas":
            saida = self._lotl_texto(["ss", "-tulnp"]) \
                or self._lotl_texto(["netstat", "-tulnp"]) \
                or self._lotl_texto(["lsof", "-i", "-P", "-n"])
            return saida.splitlines()

        if tipo == "rede_scan":
            return self._rede_scan(str(val(0, "")))

        if tipo == "buscar_arq":
            if len(partes) < 2:
                raise ErroTeo("use 'buscar_arq: \"pasta\", \"padrao\" -> lista'")
            pasta = self.resolver(val(0))
            padrao = str(val(1, "*"))
            if shutil.which("find"):
                saida = self._lotl_texto(["find", pasta, "-name", padrao],
                                         timeout=60)
                return [l for l in saida.splitlines() if l]
            encontrados = []
            for raiz, _dirs, arquivos in os.walk(pasta):
                for nome_arq in arquivos:
                    import fnmatch
                    if fnmatch.fnmatch(nome_arq, padrao):
                        encontrados.append(os.path.join(raiz, nome_arq))
            return encontrados

        if tipo == "filtrar":
            if len(partes) < 2:
                raise ErroTeo("use 'filtrar: texto, \"termo\" -> resultado'")
            termo = str(val(1, ""))
            return [l for l in self._linhas_de(partes[0]) if termo in l]

        if tipo == "coluna":
            if len(partes) < 2:
                raise ErroTeo("use 'coluna: texto, 1 -> resultado'")
            coluna_n = int(val(1, 1))
            resultado_col = []
            for linha in self._linhas_de(partes[0]):
                pedacos = linha.split()
                if 1 <= coluna_n <= len(pedacos):
                    resultado_col.append(pedacos[coluna_n - 1])
            return resultado_col

        if tipo == "env":
            return str(os.environ.get(str(val(0, "")), ""))

        if tipo == "permissoes":
            caminho_p = self.resolver(val(0, ""))
            if os.name == "nt":
                try:
                    st = os.stat(caminho_p)
                    return (f"{oct(st.st_mode)} {st.st_size} bytes {caminho_p}")
                except OSError:
                    return ""
            saida = self._lotl_texto(
                ["stat", "-c", "%A %U %G %s %n", caminho_p])
            if not saida:
                saida = self._lotl_texto(["ls", "-ld", caminho_p])
            return saida.strip()

        if tipo == "sistema":
            if os.name == "nt":
                import platform
                dados_sis = {
                    "sistema": platform.platform(),
                    "processador": platform.processor() or platform.machine(),
                    "disco": str(shutil.disk_usage(
                        os.path.abspath(os.sep)).total // (1024 ** 3)) + " GB",
                }
                return dados_sis
            return {
                "uname": self._lotl_texto(["uname", "-a"]).strip(),
                "uptime": self._lotl_texto(["uptime"]).strip(),
                "memoria": self._lotl_texto(["free", "-h"]).strip(),
                "disco": self._lotl_texto(["df", "-h", "/"]).strip(),
            }

        if tipo == "varrer_portas":
            if len(partes) < 1:
                raise ErroTeo("use 'varrer_portas: \"host\", \"22,80\" -> abertas'")
            host_v = str(val(0, ""))
            portas_txt = str(val(1, "22,80,443")) if len(partes) > 1 else "22,80,443"
            return self._rede_scan(f"{host_v}:{portas_txt}")

        if tipo == "info_host":
            import socket as _socket
            host_i = str(val(0, ""))
            try:
                ip_desc = _socket.gethostbyname(host_i)
                nome_desc = _socket.getfqdn(host_i)
            except (OSError, UnicodeError):
                ip_desc, nome_desc = "", ""
            return {"host": host_i, "ip": ip_desc, "nome": nome_desc}

        if tipo == "hash_arq":
            caminho_h = self.resolver(val(0, ""))
            try:
                resumo = hashlib.sha256()
                with open(caminho_h, "rb") as arq_hash:
                    for pedaco in iter(lambda: arq_hash.read(65536), b""):
                        resumo.update(pedaco)
                return resumo.hexdigest()
            except OSError:
                return ""

        if tipo == "cron":
            return self._lotl_texto(["crontab", "-l"]).splitlines()

        if tipo == "servicos":
            saida_svc = self._lotl_texto(
                ["systemctl", "--no-pager", "--plain", "list-units",
                 "--type=service", "--state=running"])
            if not saida_svc:
                saida_svc = self._lotl_texto(["service", "--status-all"])
            linhas_svc = saida_svc.splitlines()
            filtro_svc = str(val(0, "")).strip() if partes else ""
            if filtro_svc:
                linhas_svc = [l for l in linhas_svc if filtro_svc in l]
            return linhas_svc

        if tipo == "auditar_senha":
            senha_a = str(val(0, ""))
            faltam = []
            if len(senha_a) < 8:
                faltam.append("8+ caracteres")
            if not any(c.isupper() for c in senha_a):
                faltam.append("maiuscula")
            if not any(c.islower() for c in senha_a):
                faltam.append("minuscula")
            if not any(c.isdigit() for c in senha_a):
                faltam.append("numero")
            if not any(not c.isalnum() for c in senha_a):
                faltam.append("simbolo")
            return "forte" if not faltam else "fraca: faltam " + ", ".join(faltam)

        if tipo == "permissao_mundo":
            caminho_pm = self.resolver(val(0, ""))
            try:
                modo_pm = os.stat(caminho_pm).st_mode
            except OSError:
                return ""
            if modo_pm & 0o002:
                return "perigoso: gravavel por qualquer usuario"
            return "ok"

        if tipo == "pipe":
            pipeline = str(val(0, ""))
            executavel = "/bin/bash" if os.name != "nt" \
                and shutil.which("bash") else None
            try:
                resultado_pipe = subprocess.run(
                    pipeline, shell=True, executable=executavel,
                    capture_output=True, text=True, timeout=60,
                    errors="replace")
                return resultado_pipe.stdout.rstrip("\n")
            except (OSError, subprocess.TimeoutExpired):
                return ""

        return ""

    def _rede_scan(self, alvo: str):
        """Descobre hosts/portas só com ping e /dev/tcp (socket), sem nmap."""
        import socket
        from concurrent.futures import ThreadPoolExecutor

        def ping_ok(host):
            comando_ping = (["ping", "-n", "1", "-w", "1000", host]
                            if os.name == "nt"
                            else ["ping", "-c", "1", "-W", "1", host])
            try:
                r = subprocess.run(comando_ping, capture_output=True,
                                   timeout=3)
                return r.returncode == 0
            except (OSError, subprocess.TimeoutExpired):
                return False

        def porta_aberta(host, porta):
            try:
                with socket.create_connection((host, porta), timeout=1):
                    return True
            except OSError:
                return False

        alvo = alvo.strip()
        # host:porta,porta... -> testa as portas daquele host
        if ":" in alvo and not alvo.startswith("["):
            host, _sep, resto_portas = alvo.rpartition(":")
            portas_teste = []
            for trecho in resto_portas.split(","):
                trecho = trecho.strip()
                if trecho.isdigit():
                    portas_teste.append(int(trecho))
            if portas_teste and host:
                return [f"{host}:{p}" for p in portas_teste
                        if porta_aberta(host, p)]
            return []

        # CIDR ou prefixo "192.168.0." -> varre hosts com ping em paralelo
        hosts = []
        if "/" in alvo:
            import ipaddress
            try:
                rede = ipaddress.ip_network(alvo, strict=False)
                hosts = [str(ip) for ip in rede.hosts()][:1024]
            except ValueError:
                hosts = []
        elif alvo.endswith("."):
            hosts = [f"{alvo}{i}" for i in range(1, 255)]
        elif alvo:
            hosts = [alvo]
        if not hosts:
            return []
        with ThreadPoolExecutor(max_workers=16) as pool:
            ativos = [h for h, ok in zip(hosts, pool.map(ping_ok, hosts)) if ok]
        return ativos


    def _op_texto(self, comando: str, argumento: str):
        """Manipulação de texto: maiusculo/minusculo/tamanho/dividir/etc."""
        partes = _dividir_top(argumento)
        if not partes:
            raise ErroTeo(f"'{comando}:' quer um texto (ex.: {comando}: \"oi\")")
        if comando in ("maiusculo", "maiuscula"):
            return str(valor(partes[0], self.ambiente)).upper()
        if comando in ("minusculo", "minuscula"):
            return str(valor(partes[0], self.ambiente)).lower()
        if comando == "limpar_texto":
            return str(valor(partes[0], self.ambiente)).strip()
        if comando == "tamanho":
            alvo = valor(partes[0], self.ambiente)
            try:
                return len(alvo)
            except TypeError:
                return len(str(alvo))
        if comando in ("dividir", "cortar"):
            texto = str(valor(partes[0], self.ambiente))
            if len(partes) > 1:
                return texto.split(str(valor(partes[1], self.ambiente)))
            return texto.split()
        if comando in ("substituir", "trocar"):
            texto = str(valor(partes[0], self.ambiente))
            velho = str(valor(partes[1], self.ambiente)) if len(partes) > 1 else ""
            novo = str(valor(partes[2], self.ambiente)) if len(partes) > 2 else ""
            return texto.replace(velho, novo)
        if comando == "fatiar":
            texto = str(valor(partes[0], self.ambiente))
            inicio = int(valor(partes[1], self.ambiente)) if len(partes) > 1 else 0
            fim = int(valor(partes[2], self.ambiente)) if len(partes) > 2 else None
            return texto[inicio:fim]
        return valor(argumento, self.ambiente)

    def _ler_json(self, fonte_expr: str, caminho_expr: str):
        """Navega 'a.b.0.c' num JSON (texto ou já decodificado); falta = ''."""
        dados = valor(fonte_expr, self.ambiente)
        if isinstance(dados, str):
            try:
                dados = json.loads(dados)
            except json.JSONDecodeError:
                return ""
        caminho = str(valor(caminho_expr, self.ambiente))
        for parte in caminho.split("."):
            if isinstance(dados, dict) and parte in dados:
                dados = dados[parte]
            elif isinstance(dados, list) and parte.isdigit() \
                    and int(parte) < len(dados):
                dados = dados[int(parte)]
            else:
                return ""
        return dados

    def _valor_inline(self, comando: str, argumento: str):
        """Executa um comando que gera valor na mesma linha (esc: ale: ...)."""
        argumento = str(argumento).strip()
        # Sem destino neste uso: descarta um "-> variavel" final.
        if comando in ("ale", "crip", "abr", "web", "buscar", "juntar",
                       "ler", "ocu", "horas", "data", "calc",
                       "pegar", "json_ler",
                       "maiusculo", "minusculo", "tamanho",
                       "dividir", "substituir", "fatiar",
                       "trocar", "cortar", "maiuscula", "minuscula",
                       "limpar_texto"):
            esquerda, seta, _direita = argumento.partition("->")
            if seta and comando not in ("buscar",):
                argumento = esquerda.strip()
            elif seta and comando == "buscar":
                argumento = esquerda.strip()

        if comando == "ale":
            inicio, fim = self.intervalo(argumento, 0)
            resultado = random.randint(inicio, fim)
            self._registrar("ale", resultado, arg=argumento)
            return resultado

        if comando == "crip":
            texto = str(valor(argumento, self.ambiente))
            resultado = hashlib.sha256(texto.encode("utf-8")).hexdigest()
            self._registrar("crip", resultado, arg=[texto, argumento])
            return resultado

        if comando == "abr":
            caminho = self.resolver(valor(argumento, self.ambiente))
            with open(caminho, "r", encoding="utf-8") as entrada:
                resultado = entrada.read()
            self._registrar("abr", resultado,
                            arg=[str(valor(argumento, self.ambiente)),
                                 argumento])
            return resultado

        if comando == "buscar":
            if self.banco is None:
                return ""
            partes = argumento.split(",", 1)
            if len(partes) != 2:
                raise ErroTeo("inline 'buscar:' espera tabela e chave")
            tabela = str(valor(partes[0], self.ambiente))
            chave = str(valor(partes[1], self.ambiente))
            if not re.fullmatch(r"[A-Za-z_]\w*", tabela):
                return ""
            with self.trava_banco:
                self.banco.execute(
                    f'CREATE TABLE IF NOT EXISTS "{tabela}" '
                    "(chave TEXT PRIMARY KEY, valor TEXT)"
                )
                linha = self.banco.execute(
                    f'SELECT valor FROM "{tabela}" WHERE chave = ?',
                    (chave,),
                ).fetchone()
            resultado = linha[0] if linha else ""
            self._registrar("buscar", resultado,
                            arg=[chave, argumento, partes[1].strip()])
            return resultado

        if comando == "juntar":
            partes = argumento.split(",")
            resultado = "".join(
                str(valor(parte, self.ambiente)) for parte in partes
            )
            self._registrar("juntar", resultado, arg=argumento)
            return resultado

        if comando == "contem":
            partes = argumento.split(",", 1)
            if len(partes) != 2:
                return False
            resultado = _contem(
                valor(partes[0], self.ambiente),
                valor(partes[1], self.ambiente),
            )
            self._registrar("contem", resultado, arg=argumento)
            return resultado

        if comando == "ler":
            prompt = str(valor(argumento, self.ambiente))
            resultado = input(prompt)
            self._registrar("ler", resultado, arg=[prompt, argumento])
            return resultado

        if comando == "ocu":
            prompt = str(valor(argumento, self.ambiente))
            resultado = getpass.getpass(prompt)
            self._registrar("ocu", resultado, arg=[prompt, argumento])
            return resultado

        if comando == "web":
            url = str(valor(argumento, self.ambiente))
            resultado = baixar(url)
            self._registrar("web", resultado, arg=[url, argumento])
            return resultado

        if comando == "ip":
            resultado = str(self._contexto().get("ip", ""))
            self._registrar("ip", resultado)
            return resultado

        if comando == "horas":
            formato = (
                str(valor(argumento, self.ambiente)) if argumento
                else "%H:%M:%S"
            )
            resultado = time.strftime(formato)
            self._registrar("horas", resultado, arg=[formato, argumento])
            return resultado

        if comando == "data":
            formato = (
                str(valor(argumento, self.ambiente)) if argumento
                else "%d/%m/%Y"
            )
            resultado = time.strftime(formato)
            self._registrar("data", resultado, arg=[formato, argumento])
            return resultado

        if comando in ("maiusculo", "minusculo", "tamanho",
                       "dividir", "substituir", "fatiar",
                       "trocar", "cortar", "maiuscula", "minuscula",
                       "limpar_texto"):
            resultado = self._op_texto(comando, argumento)
            self._registrar(comando, resultado, arg=argumento)
            return resultado

        if comando == "calc":
            expr = _preparar_expressao(argumento, self.ambiente)
            resultado = _avaliar_calc(expr, self.ambiente)
            self._registrar("calc", resultado,
                            arg=[argumento, argumento.replace(" ", "")])
            return resultado

        if comando == "pegar":
            partes = _dividir_top(argumento)
            if len(partes) != 2:
                raise ErroTeo("inline 'pegar:' espera lista e indice")
            alvo = valor(partes[0], self.ambiente)
            indice = int(valor(partes[1], self.ambiente))
            resultado = alvo[indice]
            self._registrar("pegar", resultado, arg=argumento)
            return resultado

        if comando == "json_ler":
            partes = _dividir_top(argumento)
            if len(partes) != 2:
                raise ErroTeo("inline 'json_ler:' espera texto e caminho")
            resultado = self._ler_json(partes[0], partes[1])
            self._registrar("json_ler", resultado, arg=argumento)
            return resultado

        return valor(argumento, self.ambiente)

    def intervalo(self, expressao: str, numero: int):
        """Lê '1000..9999' e devolve (1000, 9999)."""
        texto = str(valor(expressao, self.ambiente))
        if ".." not in texto:
            texto = expressao

        if ".." not in texto:
            raise ErroTeo(
                f"linha {numero}: use 'ale: minimo..maximo -> variavel'"
            )

        inicio_texto, fim_texto = texto.split("..", 1)
        try:
            inicio = int(valor(inicio_texto, self.ambiente))
            fim = int(valor(fim_texto, self.ambiente))
        except (TypeError, ValueError) as exc:
            raise ErroTeo(
                f"linha {numero}: intervalo inválido: {texto!r}"
            ) from exc

        if inicio > fim:
            raise ErroTeo(
                f"linha {numero}: o início do intervalo é maior que o fim"
            )
        return inicio, fim

    def coordenadas(self, expressao: str, numero: int):
        """Lê '500, 300' e usa variáveis se aparecerem."""
        partes = str(expressao).split(",")
        if len(partes) != 2:
            raise ErroTeo(
                f"linha {numero}: use 'x, y', por exemplo: mov: 500, 300"
            )
        try:
            x = int(valor(partes[0].strip(), self.ambiente))
            y = int(valor(partes[1].strip(), self.ambiente))
        except (TypeError, ValueError) as exc:
            raise ErroTeo(f"linha {numero}: coordenadas inválidas") from exc
        return x, y

    def agendar(self, segundos: float, nome_funcao: str, numero: int):
        """Roda uma função Téo em segundo plano a cada X segundos."""
        nome_funcao = nome_funcao.strip()
        if nome_funcao not in self.funcoes:
            raise ErroTeo(
                f"linha {numero}: função '{nome_funcao}' não existe em 'cada:'"
            )

        self.parar_agendamento(nome_funcao)
        evento = threading.Event()

        def laco():
            while not evento.wait(segundos):
                try:
                    self.chamar(nome_funcao, numero)
                except Exception as exc:
                    print(f"Erro Téo em '{nome_funcao}': {exc}", file=sys.stderr)

        thread = threading.Thread(target=laco, daemon=True)
        thread.start()
        self.agendamentos[nome_funcao] = (thread, evento)

    def parar_agendamento(self, nome_funcao: str):
        """Cancela o cada: de uma função (usado por parar_cada:)."""
        registro = self.agendamentos.pop(nome_funcao.strip(), None)
        if registro is not None:
            registro[1].set()
            return True
        return False

    def laco_telegram(self, token: str, numero: int):
        """Escuta o bot do Telegram e responde conforme os 'resp:'."""
        if not token or token == "TOKEN_TELEGRAM":
            raise ErroTeo(
                f"linha {numero}: coloque o token real em 'bot_tel:'"
            )
        deslocamento = None
        while True:
            atualizacoes = mod_auto.telegram_atualizacoes(token, deslocamento)
            for atualizacao in atualizacoes:
                deslocamento = atualizacao.get("update_id", 0) + 1
                mensagem = atualizacao.get("message", {})
                texto = str(mensagem.get("text", ""))
                conversa = mensagem.get("chat", {}).get("id")
                if conversa is None:
                    continue
                for gatilho, destino in self.respostas_bot.items():
                    if texto != gatilho and not texto.startswith(gatilho + " "):
                        continue
                    if destino in self.funcoes:
                        self.chamar(destino, numero)
                        resposta = self.ambiente.get("resposta", "Feito.")
                    else:
                        resposta = valor(destino, self.ambiente)
                    mod_auto.telegram_enviar(token, conversa, str(resposta))
                    break
            time.sleep(2)

    def executar_codigo(self, codigo: str):
        """Parseia+e executa código Téo novo no contexto atual (exec:/rodar:)."""
        parser = Parser(str(codigo), macros=self.macros)
        comandos = parser.parse()
        self.macros.update(parser.macros)
        self.registrar_funcoes(comandos)
        self.executar(comandos)

    # -- execução -----------------------------------------------------------

    def executar(self, comandos):
        for comando in comandos:
            self.executar_um(comando)

    def executar_um(self, comando):
        tipo, numero = comando[0], comando[1]

        if tipo == "func":
            # Já registrada em registrar_funcoes().
            return

        # Declarações do modo web full-stack também não geram pausa.
        if tipo == "site":
            self.site_ativo = True
            self.nome_site = comando[2]
            self.porta_site = comando[3]
            return

        if tipo == "front":
            # var: dentro do front: vale já na hora de montar a página.
            for sub in comando[2]:
                if sub[0] == "var":
                    self.executar_um(sub)
            # front: de arquivos irmãos (mesma pasta) entra junto no fim.
            self.front_comandos = list(comando[2]) + list(self._fronts_irmaos)
            self.pagina_web = self.compilar_front()
            return

        if tipo == "back":
            # Funções já foram registradas; o resto roda uma vez na subida
            # do site (var:, banco:, bloq: de topo do back: inicializam aqui).
            for sub in comando[2]:
                if sub[0] != "func":
                    self.executar_um(sub)
            return

        # O depurador pode pausar antes de qualquer comando executável.
        if self.depurador is not None:
            self.depurador.antes(numero, comando)

        try:
            if tipo == "var":
                self.ambiente[comando[2]] = valor(comando[3], self.ambiente)
                return

            if tipo == "ler":
                prompt = str(valor(comando[2], self.ambiente))
                resposta = input(prompt)
                self.ambiente[comando[3]] = resposta
                self._registrar("ler", resposta,
                                arg=[prompt, comando[2]], var=comando[3])
                return

            if tipo == "se":
                self.ultimo_se = bool(
                    condicao(comando[2], self.ambiente, numero)
                )
                if self.ultimo_se:
                    self.executar(comando[3])
                else:
                    self.executar(comando[4])
                return

            if tipo == "se_acertar":
                if self.ultimo_se is True:
                    self.executar(comando[2])
                return

            if tipo == "se_errar":
                if self.ultimo_se is False:
                    self.executar(comando[2])
                return

            if tipo == "tentar":
                try:
                    self.executar(comando[2])
                except Exception as exc:
                    self.ambiente["erro"] = str(exc)
                    if comando[3]:
                        self.executar(comando[3])
                return

            if tipo == "para_cada":
                itens = valor(comando[3], self.ambiente)
                if not isinstance(itens, (list, tuple)):
                    raise ErroTeo(
                        f"linha {numero}: 'para_cada:' espera uma lista"
                    )
                for item in list(itens):
                    self.ambiente[comando[2]] = item
                    self.executar(comando[4])
                return

            # -- bisíncrono: sinc = na hora, assinc = em segundo plano -----
            if tipo == "sinc":
                self.executar(comando[2])
                return

            if tipo == "assinc":
                corpo = comando[2]
                if self.depurador is not None:
                    # Depurando não dá para duas threads dividirem o terminal.
                    self.executar(corpo)
                    return

                def rodar_assinc(corpo=corpo, numero=numero):
                    try:
                        self.executar(corpo)
                    except Exception as exc:
                        print(f"Erro Téo (assinc linha {numero}): {exc}",
                              file=sys.stderr, flush=True)

                tarefa = threading.Thread(target=rodar_assinc, daemon=True)
                tarefa.start()
                self.tarefas_assinc.append(tarefa)
                return

            if tipo == "termine":
                for tarefa in list(self.tarefas_assinc):
                    tarefa.join()
                self.tarefas_assinc.clear()
                return

            if tipo == "rep_cont":
                quantidade = valor(comando[2], self.ambiente)
                try:
                    quantidade = int(quantidade)
                except (TypeError, ValueError) as exc:
                    raise ErroTeo(
                        f"linha {numero}: 'rep:' espera um número, "
                        f"recebeu {quantidade!r}"
                    ) from exc
                for _ in range(max(0, quantidade)):
                    self.executar(comando[3])
                return

            if tipo == "rep_enq":
                while condicao(comando[2], self.ambiente, numero):
                    self.executar(comando[3])
                return

            if tipo == "call":
                self.chamar(comando[2], numero)
                return

            if tipo == "esc_tel":
                print(str(valor(comando[2], self.ambiente)), flush=True)
                return

            if tipo == "esc_jan":
                self.interface().escrever(valor(comando[2], self.ambiente))
                return

            if tipo == "sty":
                self.interface().aplicar_estilo(comando[2])
                return

            if tipo == "posicao":
                posicao_val = str(valor(comando[2], self.ambiente)).strip().lower()
                self.interface().aplicar_formato({"posicao": posicao_val})
                return

            if tipo == "fonte":
                fonte_val = str(valor(comando[2], self.ambiente)).strip()
                self.interface().aplicar_formato({"fonte": fonte_val})
                return

            if tipo == "formatar":
                self.interface().aplicar_formato(dict(comando[2]))
                return

            if tipo == "img":
                caminho = self.resolver(valor(comando[2], self.ambiente))
                self.interface().imagem(caminho)
                return

            if tipo == "bot":
                rotulo = valor(comando[2], self.ambiente)
                nome_funcao = comando[3]
                self.interface().botao(
                    rotulo,
                    lambda: self.chamar_seguro(nome_funcao, numero),
                )
                return

            if tipo == "serv":
                porta = valor(comando[2], self.ambiente)
                try:
                    porta = int(porta)
                except (TypeError, ValueError) as exc:
                    raise ErroTeo(
                        f"linha {numero}: porta inválida: {porta!r}"
                    ) from exc
                self.servidor = mod_serv.ServidorTeo(porta)
                self._configurar_servidor()
                return

            if tipo == "rota":
                caminho = str(valor(comando[2], self.ambiente))
                conteudo = str(valor(comando[3], self.ambiente))
                self.rotas.append((caminho, conteudo))
                if self.servidor:
                    self.servidor.adicionar_rota(caminho, conteudo)
                return

            if tipo == "rota_func":
                caminho = str(valor(comando[2], self.ambiente))
                if not caminho.startswith("/"):
                    caminho = "/" + caminho
                self.rotas_func.append((caminho, comando[3]))
                if self.servidor:
                    self._registrar_rota_dinamica(caminho, comando[3])
                return

            if tipo == "param":
                chave = str(valor(comando[2], self.ambiente))
                contexto = self._contexto()
                parametros = contexto.get("params", {}) if contexto else {}
                resultado = str(parametros.get(chave, ""))
                self.ambiente[comando[3]] = resultado
                self._registrar("param", resultado, arg=chave,
                                var=comando[3])
                return

            if tipo == "pagina":
                arquivo = self.resolver(valor(comando[2], self.ambiente))
                with open(arquivo, "r", encoding="utf-8") as entrada:
                    conteudo = entrada.read()
                resultado = _interpolar(conteudo, self.ambiente)
                self.resposta_web = resultado
                self._registrar("pagina", resultado, arg=arquivo)
                contexto = self._contexto()
                if "params" not in contexto and not self.site_ativo:
                    print(resultado, flush=True)
                return

            if tipo == "importar":
                arquivo = self.resolver(valor(comando[2], self.ambiente))
                chave_import = os.path.realpath(arquivo)
                if chave_import not in self._importados:
                    self._importados.add(chave_import)
                    with open(arquivo, "r", encoding="utf-8") as entrada:
                        codigo_importado = entrada.read()
                    pasta_antiga = self.pasta
                    self.pasta = os.path.dirname(chave_import)
                    try:
                        self.executar_codigo(codigo_importado)
                    finally:
                        self.pasta = pasta_antiga
                return

            if tipo == "parar_cada":
                nome = str(valor(comando[2], self.ambiente)).strip()
                if self.parar_agendamento(nome):
                    self._registrar("parar_cada", nome, arg=comando[2])
                return

            if tipo == "rota_arq":
                caminho = str(valor(comando[2], self.ambiente))
                arquivo = self.resolver(valor(comando[3], self.ambiente))
                self.arquivos.append((caminho, arquivo))
                if self.servidor:
                    self.servidor.adicionar_arquivo(caminho, arquivo)
                return

            if tipo == "sys":
                comando_linux = str(valor(comando[2], self.ambiente))
                subprocess.run(comando_linux, shell=True, check=False)
                return

            if tipo == "salvar":
                arquivo = self.resolver(valor(comando[2], self.ambiente))
                conteudo = valor(comando[3], self.ambiente)
                # Acrescenta uma linha, criando o arquivo se necessário.
                with open(arquivo, "a", encoding="utf-8") as saida:
                    saida.write(str(conteudo) + "\n")
                return

            if tipo == "abrir":
                arquivo = self.resolver(valor(comando[2], self.ambiente))
                with open(arquivo, "r", encoding="utf-8") as entrada:
                    resultado = entrada.read()
                self.ambiente[comando[3]] = resultado
                self._registrar(
                    "abr", resultado,
                    arg=[str(valor(comando[2], self.ambiente)), comando[2],
                         arquivo],
                    var=comando[3],
                )
                return

            if tipo == "apagar":
                arquivo = self.resolver(valor(comando[2], self.ambiente))
                try:
                    os.remove(arquivo)
                except FileNotFoundError:
                    pass  # apagar o que não existe não é erro
                return

            if tipo == "esperar":
                segundos = float(valor(comando[2], self.ambiente))
                if segundos < 0:
                    raise ErroTeo(f"linha {numero}: tempo negativo")
                time.sleep(segundos)
                return

            if tipo == "aleatorio":
                inicio, fim = self.intervalo(comando[2], numero)
                resultado = random.randint(inicio, fim)
                self.ambiente[comando[3]] = resultado
                self._registrar("ale", resultado, arg=comando[2],
                                var=comando[3])
                return

            if tipo == "oculto":
                prompt = str(valor(comando[2], self.ambiente))
                resultado = getpass.getpass(prompt)
                self.ambiente[comando[3]] = resultado
                self._registrar("ocu", resultado,
                                arg=[prompt, comando[2]], var=comando[3])
                return

            if tipo == "limpar":
                sys.stdout.write("\033[2J\033[H")
                sys.stdout.flush()
                return

            if tipo == "som":
                arquivo = self.resolver(valor(comando[2], self.ambiente))
                tocar_som(arquivo)
                return

            if tipo == "notificar":
                notificar(valor(comando[2], self.ambiente))
                return

            if tipo == "web":
                url = str(valor(comando[2], self.ambiente))
                resultado = baixar(url)
                self.ambiente[comando[3]] = resultado
                self._registrar("web", resultado,
                                arg=[url, comando[2]], var=comando[3])
                return

            # -- automação de desktop --------------------------------------
            if tipo == "mov":
                x, y = self.coordenadas(comando[2], numero)
                mod_auto.mover(x, y)
                return

            if tipo == "cli":
                argumento = str(valor(comando[2], self.ambiente)).strip()
                if argumento.lower() == "atual":
                    mod_auto.clicar()
                else:
                    x, y = self.coordenadas(comando[2], numero)
                    mod_auto.clicar(x, y)
                return

            if tipo == "dig":
                mod_auto.digitar(str(valor(comando[2], self.ambiente)))
                return

            if tipo == "tec":
                mod_auto.tecla(str(valor(comando[2], self.ambiente)))
                return

            if tipo == "cap":
                caminho = self.resolver(valor(comando[2], self.ambiente))
                mod_auto.capturar(caminho)
                return

            if tipo == "nav":
                mod_auto.abrir_navegador(
                    str(valor(comando[2], self.ambiente))
                )
                return

            if tipo == "cada":
                segundos = float(valor(comando[2], self.ambiente))
                if segundos <= 0:
                    raise ErroTeo(f"linha {numero}: intervalo inválido em 'cada:'")
                self.agendar(segundos, comando[3], numero)
                return

            if tipo == "whk":
                url = str(valor(comando[2], self.ambiente))
                mod_auto.webhook(url, valor(comando[3], self.ambiente))
                return

            if tipo == "resp":
                self.respostas_bot[str(valor(comando[2], self.ambiente))] = \
                    comando[3]
                return

            if tipo == "bot_tel":
                token = str(valor(comando[2], self.ambiente))
                self.laco_telegram(token, numero)
                return

            if tipo == "responder":
                self.resposta_web = str(
                    valor(comando[2], self.ambiente)
                )
                return

            # -- servidores avançados --------------------------------------
            if tipo == "api":
                caminho = str(valor(comando[2], self.ambiente))
                if not caminho.startswith("/"):
                    caminho = "/" + caminho
                self.apis_def.append((caminho, comando[3]))
                if self.servidor is not None:
                    self._registrar_api(caminho, comando[3])
                return

            if tipo == "red":
                destino = str(valor(comando[2], self.ambiente))
                contexto = self._contexto()
                contexto["redirecionar"] = destino
                return

            if tipo == "ses_gravar":
                chave = str(valor(comando[2], self.ambiente))
                contexto = self._contexto()
                if "sessao" not in contexto:
                    raise ErroTeo(
                        f"linha {numero}: 'ses:' só funciona num servidor web"
                    )
                contexto["sessao"][chave] = str(
                    valor(comando[3], self.ambiente)
                )
                return

            if tipo == "ses_ler":
                chave = str(valor(comando[2], self.ambiente))
                contexto = self._contexto()
                sessao = contexto.get("sessao", {})
                self.ambiente[comando[3]] = str(sessao.get(chave, ""))
                return

            if tipo == "ip":
                contexto = self._contexto()
                resultado = str(contexto.get("ip", ""))
                self.ambiente[comando[2]] = resultado
                self._registrar("ip", resultado, var=comando[2])
                return

            if tipo == "bloq":
                ip = str(valor(comando[2], self.ambiente))
                self.bloqueados_def.add(ip)
                if self.servidor is not None:
                    self.servidor.bloquear(ip)
                return

            # -- banco de dados SQLite -------------------------------------
            if tipo == "banco":
                caminho = self.resolver(valor(comando[2], self.ambiente))
                if self.banco is not None:
                    self.banco.close()
                self.banco = sqlite3.connect(caminho, check_same_thread=False)
                return

            if tipo in ("gravar", "buscar"):
                if self.banco is None:
                    raise ErroTeo(
                        f"linha {numero}: use 'banco: \"arquivo.db\"' antes"
                    )
                tabela = str(valor(comando[2], self.ambiente))
                if not re.fullmatch(r"[A-Za-z_]\w*", tabela):
                    raise ErroTeo(
                        f"linha {numero}: nome de tabela inválido: {tabela!r}"
                    )
                chave = str(valor(comando[3], self.ambiente))

                if tipo == "gravar":
                    valor_gravado = str(valor(comando[4], self.ambiente))
                    with self.trava_banco, self.banco:
                        self.banco.execute(
                            f'CREATE TABLE IF NOT EXISTS "{tabela}" '
                            "(chave TEXT PRIMARY KEY, valor TEXT)"
                        )
                        self.banco.execute(
                            f'INSERT INTO "{tabela}" (chave, valor) '
                            "VALUES (?, ?) "
                            "ON CONFLICT(chave) DO UPDATE SET valor=excluded.valor",
                            (chave, valor_gravado),
                        )
                    return

                with self.trava_banco:
                    # Tabela ainda não existe = chave não encontrada.
                    self.banco.execute(
                        f'CREATE TABLE IF NOT EXISTS "{tabela}" '
                        "(chave TEXT PRIMARY KEY, valor TEXT)"
                    )
                    linha = self.banco.execute(
                        f'SELECT valor FROM "{tabela}" WHERE chave = ?',
                        (chave,),
                    ).fetchone()
                resultado = linha[0] if linha else ""
                self.ambiente[comando[4]] = resultado
                self._registrar(
                    "buscar", resultado,
                    arg=[chave, comando[3],
                         f'"{tabela}", "{chave}"'],
                    var=comando[4],
                )
                return

            # -- criptografia e texto --------------------------------------
            if tipo == "crip":
                texto = str(valor(comando[2], self.ambiente))
                resultado = hashlib.sha256(
                    texto.encode("utf-8")
                ).hexdigest()
                self.ambiente[comando[3]] = resultado
                self._registrar("crip", resultado,
                                arg=[texto, comando[2]], var=comando[3])
                return

            if tipo == "juntar":
                partes = comando[2].split(",")
                resultado = "".join(
                    str(valor(parte, self.ambiente)) for parte in partes
                )
                self.ambiente[comando[3]] = resultado
                self._registrar("juntar", resultado, arg=comando[2],
                                var=comando[3])
                return

            if tipo == "contem":
                partes = comando[2].split(",", 1)
                if len(partes) != 2:
                    raise ErroTeo(
                        f"linha {numero}: use "
                        f"'contem: texto, \"palavra\"'"
                    )
                resultado = _contem(
                    valor(partes[0], self.ambiente),
                    valor(partes[1], self.ambiente),
                )
                print("verdadeiro" if resultado else "falso")
                return

            if tipo == "horas":
                formato = (
                    str(valor(comando[2], self.ambiente)) if comando[2]
                    else "%H:%M:%S"
                )
                resultado = time.strftime(formato)
                self._registrar(
                    "horas", resultado,
                    arg=[formato, comando[2]], var=comando[3],
                )
                if comando[3]:
                    self.ambiente[comando[3]] = resultado
                else:
                    print(resultado, flush=True)
                return

            if tipo == "data":
                formato = (
                    str(valor(comando[2], self.ambiente)) if comando[2]
                    else "%d/%m/%Y"
                )
                resultado = time.strftime(formato)
                self._registrar(
                    "data", resultado,
                    arg=[formato, comando[2]], var=comando[3],
                )
                if comando[3]:
                    self.ambiente[comando[3]] = resultado
                else:
                    print(resultado, flush=True)
                return

            if tipo in ("maiusculo", "minusculo", "tamanho",
                        "dividir", "substituir", "fatiar",
                        "trocar", "cortar", "maiuscula", "minuscula",
                        "limpar_texto"):
                resultado = self._op_texto(tipo, comando[2])
                self._registrar(tipo, resultado, arg=comando[2],
                                var=comando[3])
                if comando[3]:
                    self.ambiente[comando[3]] = resultado
                else:
                    print(resultado, flush=True)
                return


            if tipo in ("processos", "portas", "rede_scan", "buscar_arq",
                        "filtrar", "coluna", "env", "permissoes", "sistema",
                        "pipe", "varrer_portas", "info_host", "hash_arq",
                        "cron", "servicos", "auditar_senha",
                        "permissao_mundo"):
                resultado = self._executar_lotl(tipo, comando)
                self._registrar(
                    tipo, resultado,
                    arg=comando[2][0] if comando[2] else "",
                    var=comando[3],
                )
                if comando[3]:
                    self.ambiente[comando[3]] = resultado
                elif isinstance(resultado, list):
                    print("\n".join(str(item) for item in resultado), flush=True)
                else:
                    print(resultado, flush=True)
                return

            if tipo == "calc":
                expr = _preparar_expressao(comando[2], self.ambiente)
                resultado = _avaliar_calc(expr, self.ambiente)
                self._registrar(
                    "calc", resultado,
                    arg=[comando[2], comando[2].replace(" ", "")],
                    var=comando[3],
                )
                if comando[3]:
                    self.ambiente[comando[3]] = resultado
                else:
                    print(resultado, flush=True)
                return

            if tipo == "lista":
                valor_lista = valor(comando[3], self.ambiente)
                if not isinstance(valor_lista, list):
                    raise ErroTeo(
                        f"linha {numero}: 'lista:' espera algo como [\"a\", \"b\"]"
                    )
                self.ambiente[comando[2]] = list(valor_lista)
                self._registrar("lista", self.ambiente[comando[2]],
                                arg=comando[3], var=comando[2])
                return

            if tipo == "add":
                alvo_nome = comando[2].strip()
                alvo = self.ambiente.get(alvo_nome) \
                    if RE_NOME.match(alvo_nome) else None
                if not isinstance(alvo, list):
                    alvo = valor(comando[2], self.ambiente)
                if not isinstance(alvo, list):
                    raise ErroTeo(
                        f"linha {numero}: 'add:' alvo não é lista: {alvo_nome!r}"
                    )
                item = valor(comando[3], self.ambiente)
                alvo.append(item)
                self._registrar("add", item,
                                arg=[alvo_nome, comando[3]],
                                var=alvo_nome if RE_NOME.match(alvo_nome) else None)
                return

            if tipo == "pegar":
                alvo = valor(comando[2], self.ambiente)
                indice = int(valor(comando[3], self.ambiente))
                resultado = alvo[indice]
                self._registrar("pegar", resultado,
                                arg=[comando[2], comando[3]], var=comando[4])
                if comando[4]:
                    self.ambiente[comando[4]] = resultado
                else:
                    print(resultado, flush=True)
                return

            if tipo == "json_ler":
                resultado = self._ler_json(comando[2], comando[3])
                self._registrar("json_ler", resultado,
                                arg=[comando[2], comando[3]], var=comando[4])
                if comando[4]:
                    self.ambiente[comando[4]] = resultado
                else:
                    print(resultado, flush=True)
                return

            if tipo in IOT_CMDS:
                try:
                    resultado_iot = self._executar_iot(tipo, comando)
                except mod_iot.ErroIoT as exc:
                    raise ErroTeo(f"linha {numero}: {exc}") from exc
                destino_iot = comando[3] if len(comando) > 3 else None
                self._registrar(tipo, resultado_iot,
                                arg=comando[2][0] if comando[2] else "",
                                var=destino_iot)
                if destino_iot:
                    self.ambiente[destino_iot] = resultado_iot
                elif tipo in IOT_VALOR_CMDS and resultado_iot is not None:
                    print(resultado_iot, flush=True)
                return

            # -- metaprogramação -------------------------------------------
            if tipo == "exec":
                self.executar_codigo(str(valor(comando[2], self.ambiente)))
                return

            if tipo == "criar_prog":
                arquivo = self.resolver(valor(comando[2], self.ambiente))
                conteudo = str(valor(comando[3], self.ambiente))
                pasta = os.path.dirname(arquivo)
                if pasta:
                    os.makedirs(pasta, exist_ok=True)
                with open(arquivo, "w", encoding="utf-8") as saida:
                    saida.write(conteudo)
                return

            if tipo == "rodar":
                arquivo = self.resolver(valor(comando[2], self.ambiente))
                with open(arquivo, "r", encoding="utf-8") as entrada:
                    codigo = entrada.read()
                pasta_antiga = self.pasta
                self.pasta = os.path.dirname(arquivo)
                try:
                    self.executar_codigo(codigo)
                finally:
                    self.pasta = pasta_antiga
                return

            if tipo == "macro":
                self.macros[comando[2]] = comando[3]
                return

            if tipo in ("titulo", "texto", "campo", "botao", "html"):
                raise ErroTeo(
                    f"linha {numero}: '{tipo}:' só funciona dentro de 'front:'"
                )

            raise ErroTeo(f"linha {numero}: comando interno desconhecido: {tipo}")

        except ErroTeo:
            raise
        except mod_auto.Falta as exc:
            # Biblioteca opcional ausente: avisa e segue o programa.
            print(f"Aviso Téo: {exc}", file=sys.stderr)
            return
        except Exception as exc:
            raise ErroTeo(f"linha {numero}: {exc}") from exc

    def _configurar_servidor(self):
        """Aplica rotas, APIs e bloqueios acumulados ao servidor atual."""
        if self.servidor is None:
            return
        for caminho, conteudo in self.rotas:
            self.servidor.adicionar_rota(caminho, conteudo)
        for caminho, arquivo in self.arquivos:
            self.servidor.adicionar_arquivo(caminho, arquivo)
        for caminho, funcao in self.apis_def:
            self._registrar_api(caminho, funcao)
        for caminho, funcao in self.rotas_func:
            self._registrar_rota_dinamica(caminho, funcao)
        for ip in self.bloqueados_def:
            self.servidor.bloquear(ip)

    def _registrar_api(self, caminho: str, funcao: str):
        if self.servidor is None:
            return
        self.servidor.adicionar_api_rota(
            caminho,
            lambda dados, nome=funcao: self._api_web(nome, dados),
        )

    def carregar_complementos(self, caminho_principal: str,
                              principal_tem_front: bool):
        """
        Arquivos .teo da MESMA pasta complementam o principal (modo site):
        funções e var: dos irmãos valem direto, front: de irmão é anexado
        ao da página e back: de irmão roda na subida. Arquivo em outra
        pasta não entra (continua precisando de importar:/rodar: explícito).
        """
        pasta = os.path.dirname(os.path.realpath(caminho_principal))
        principal = os.path.realpath(caminho_principal)
        achou_front_irmao = False
        for nome in sorted(os.listdir(pasta)):
            if not nome.endswith(".teo"):
                continue
            caminho_irmao = os.path.join(pasta, nome)
            if os.path.realpath(caminho_irmao) == principal:
                continue
            try:
                with open(caminho_irmao, encoding="utf-8") as arq_irmao:
                    comandos_irmao = Parser(arq_irmao.read()).parse()
            except (OSError, ErroTeo) as exc:
                print(f"Aviso Téo: irmao {nome} ignorado ({exc})",
                      file=sys.stderr)
                continue
            self.registrar_funcoes(comandos_irmao)
            for comando in comandos_irmao:
                if comando[0] == "front":
                    self._fronts_irmaos.extend(comando[2])
                    achou_front_irmao = True
                elif comando[0] in ("var", "back"):
                    self.executar_um(comando)
        if achou_front_irmao and not principal_tem_front:
            self.front_comandos = list(self._fronts_irmaos)
            self.pagina_web = self.compilar_front()

    def _registrar_rota_dinamica(self, caminho: str, funcao: str):
        if self.servidor is None:
            return
        self.servidor.adicionar_rota_dinamica(
            caminho,
            lambda dados, nome=funcao: self._rota_dinamica(nome, dados),
        )

    def _rota_dinamica(self, nome_funcao: str, dados: dict):
        """Executa a func da rota e devolve (texto, content-type)."""
        with self._trava_web:
            return self._rota_dinamica_interna(nome_funcao, dados)

    def _rota_dinamica_interna(self, nome_funcao: str, dados: dict):
        for chave, valor_recebido in (dados or {}).items():
            if RE_NOME.match(str(chave)):
                self.ambiente[str(chave)] = valor_recebido
        self.resposta_web = ""
        try:
            self.chamar(nome_funcao, 0)
        except Exception as exc:
            return (f"Erro Téo: {exc}", "text/plain; charset=utf-8")
        texto = str(self.resposta_web)
        limpo = texto.strip()
        if limpo.startswith("{") or limpo.startswith("["):
            try:
                json.loads(limpo)
                return (texto, "application/json; charset=utf-8")
            except ValueError:
                pass
        return (texto, "text/html; charset=utf-8")

    def _contexto(self) -> dict:
        if self.servidor is not None:
            return self.servidor.contexto() or {}
        return {}

    # -- modo web full-stack ------------------------------------------------

    def _css_elemento(self, estilo: dict) -> str:
        """Transforma sty:/formatar: em um atributo style."""
        mapa = {"cor": "color", "fundo": "background", "tamanho": "font-size"}
        alinhamentos = {"esquerda": "left", "centro": "center",
                        "direita": "right"}
        itens = []
        for chave, valor in (estilo or {}).items():
            chave = str(chave).lower()
            if chave == "posicao":
                alinhamento = alinhamentos.get(str(valor).strip().lower())
                if alinhamento:
                    itens.append(f"text-align:{alinhamento}")
                continue
            if chave == "fonte":
                itens.append(f"font-family:'{str(valor)}'")
                continue
            if chave == "estilo":
                estilo_txt = str(valor).strip().lower()
                if estilo_txt in ("negrito", "bold"):
                    itens.append("font-weight:bold")
                elif estilo_txt in ("italico", "itálico", "italic"):
                    itens.append("font-style:italic")
                continue
            propriedade = mapa.get(chave)
            if not propriedade:
                continue
            texto = str(valor)
            if propriedade == "font-size":
                texto = f"{texto}px"
            itens.append(f"{propriedade}:{texto}")
        if not itens:
            return ""
        return ' style="' + html.escape(";".join(itens), quote=True) + '"'

    def compilar_front(self) -> str:
        """Converte o bloco front: em uma página HTML com tema escuro."""
        partes = []
        pendente = {}

        for comando in self.front_comandos:
            tipo = comando[0]

            if tipo == "sty":
                pendente = comando[2]
                continue

            if tipo == "posicao":
                pendente = dict(pendente)
                pendente["posicao"] = str(
                    valor(comando[2], self.ambiente)).strip().lower()
                continue

            if tipo == "fonte":
                pendente = dict(pendente)
                pendente["fonte"] = str(valor(comando[2], self.ambiente)).strip()
                continue

            if tipo == "formatar":
                pendente = {**pendente, **dict(comando[2])}
                continue

            estilo = self._css_elemento(pendente)
            pendente = {}

            if tipo == "titulo":
                texto = html.escape(str(valor(comando[2], self.ambiente)))
                partes.append(f"<h1{estilo}>{texto}</h1>")
            elif tipo in ("texto", "esc_tel", "esc_jan"):
                # No site, esc:/esc jan:/texto: viram parágrafo.
                texto = html.escape(str(valor(comando[2], self.ambiente)))
                partes.append(f"<p{estilo}>{texto}</p>")
            elif tipo == "campo":
                rotulo = str(valor(comando[2], self.ambiente))
                nome = comando[3]
                tipo_input = "password" if "senha" in rotulo.lower() else "text"
                rotulo_seguro = html.escape(rotulo)
                partes.append(
                    f'<label>{rotulo_seguro}'
                    f'<input type="{tipo_input}" data-campo="{nome}" '
                    f'placeholder="{rotulo_seguro}"{estilo}></label>'
                )
            elif tipo == "img":
                caminho = self.resolver(valor(comando[2], self.ambiente))
                nome = os.path.basename(caminho)
                rota = f"/static/{nome}"
                self.arquivos_web[rota] = caminho
                partes.append(
                    f'<img src="{html.escape(rota)}" '
                    f'alt="{html.escape(nome)}"{estilo}>'
                )
            elif tipo == "html":
                # HTML puro no front: (sem escapar, sem interpolar).
                bruto = comando[2].strip()
                try:
                    bruto = str(ast.literal_eval(bruto))
                except Exception:
                    pass
                partes.append(bruto)
            elif tipo == "horas":
                # No front:, vira relógio ao vivo (JS atualiza a cada segundo).
                formato = (
                    str(valor(comando[2], self.ambiente)) if comando[2]
                    else "%H:%M:%S"
                )
                agora = html.escape(time.strftime(formato))
                partes.append(f'<p id="relogio-teo"{estilo}>{agora}</p>')
            elif tipo in ("botao", "bot"):
                rotulo = html.escape(str(valor(comando[2], self.ambiente)))
                funcao = comando[3]
                self.botoes_web.add(funcao)
                partes.append(
                    f'<button type="button" onclick="enviar(\'{funcao}\')"'
                    f"{estilo}>{rotulo}</button>"
                )

        partes.append('<div id="resposta"></div>')

        return (
            "<!doctype html><html lang=\"pt-BR\"><head>"
            "<meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{html.escape(self.nome_site)}</title>"
            f"<style>{CSS_SITE}</style></head>"
            "<body><main>"
            + "\n".join(partes)
            + f"</main><script>{JS_SITE}</script></body></html>"
        )

    def _api_web(self, nome_funcao: str, dados: dict) -> str:
        """Chamado pelo servidor quando o navegador clica em um botão."""
        with self._trava_web:
            for chave, valor_recebido in (dados or {}).items():
                self.ambiente[chave] = valor_recebido
            self.resposta_web = ""
            try:
                self.chamar(nome_funcao, 0)
            except Exception as exc:
                return f"Erro Téo: {exc}"
            return self.resposta_web

    def iniciar_site(self):
        if not self.pagina_web:
            raise ErroTeo("site: sem bloco 'front:' para montar a página")

        servidor = mod_serv.ServidorTeo(self.porta_site)
        self.servidor = servidor
        servidor.adicionar_rota("/", self.pagina_web)
        for caminho, arquivo in self.arquivos_web.items():
            servidor.adicionar_arquivo(caminho, arquivo)
        for nome_funcao in sorted(self.botoes_web):
            servidor.adicionar_api(
                nome_funcao,
                lambda dados, nome=nome_funcao: self._api_web(nome, dados),
            )
        self._configurar_servidor()

        url = f"http://localhost:{self.porta_site}"
        print(f"Site Téo: {url}", flush=True)
        threading.Timer(0.8, webbrowser.open, args=(url,)).start()
        servidor.iniciar()

    # -- funções Téo --------------------------------------------------------

    def chamar(self, nome: str, numero: int):
        if nome not in self.funcoes:
            raise ErroTeo(f"linha {numero}: função '{nome}' não existe")
        self.pilha.append((nome, numero))
        try:
            self.executar(self.funcoes[nome])
        finally:
            self.pilha.pop()

    def chamar_seguro(self, nome: str, numero: int):
        """Usado por botões: um erro no clique não derruba a janela."""
        try:
            self.chamar(nome, numero)
        except Exception as exc:
            print(f"Erro Téo no botão '{nome}': {exc}", file=sys.stderr, flush=True)

    # -- módulos opcionais --------------------------------------------------

    def interface(self) -> mod_ui.Interface:
        if self.ui is None:
            self.ui = mod_ui.Interface()
        return self.ui

    def finalizar(self):
        """
        Depois do programa:
          - no modo site, sobe o servidor web e abre o navegador;
          - sobe o servidor (em thread se a janela também estiver aberta);
          - abre a janela gráfica, se algum comando visual foi usado.
        """
        if self.site_ativo:
            self.iniciar_site()
            return

        if self.servidor:
            if self.ui and self.ui.ativa:
                self.servidor.iniciar_em_thread()
            else:
                self.servidor.iniciar()

        if self.ui and self.ui.ativa:
            self.ui.rodar()

        # Sem janela nem servidor, 'cada:' mantém o programa vivo.
        if self.agendamentos:
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                pass


# ---------------------------------------------------------------------------
# Entrada do programa
# ---------------------------------------------------------------------------

USO = (
    "Uso: python teo.py [--depurar] [--quebra=12,20] arquivo.teo\n"
    "     python teo.py --debug-port=PORTA arquivo.teo  (usado pela extensão)\n"
    "     python teo.py --build [--saida=nome] arquivo.teo  (gera executável em dist/)\n"
    "     python teo.py --repl [arquivo.teo]  (terminal interativo Téo+bash)\n"
    "     python teo.py --checar arquivo.teo  (só analisa a sintaxe, sem executar)"
)


def _build_windows(caminho_app: str, destino: str) -> int:
    """
    Build no Windows: usa PyInstaller se estiver instalado (gera .exe único);
    senão gera .pyz + .bat (roda com o Python já instalado).
    """
    import shutil
    import subprocess
    import tempfile

    pasta_teo = os.path.dirname(os.path.abspath(__file__))
    nome = os.path.splitext(os.path.basename(destino))[0]
    codigo_entrada = '''import os
import sys

import teo


def main():
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    app = os.path.join(base, "app.teo")
    return teo.main([sys.argv[0]] + sys.argv[1:] + [app])


if __name__ == "__main__":
    raise SystemExit(main())
'''
    tem_pyinstaller = subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--version"],
        capture_output=True).returncode == 0
    if not tem_pyinstaller:
        destino_pyz = destino + ".pyz"
        _build_zipapp(caminho_app, destino_pyz)
        with open(destino + ".bat", "w", encoding="utf-8") as bat:
            bat.write('@echo off\r\npython "%~dp0'
                      + os.path.basename(destino_pyz) + '" %*\r\n')
        print(f"PyInstaller não encontrado; gerado {destino_pyz} + {destino}.bat")
        print("Para virar .exe único: pip install pyinstaller (e rode --build de novo)")
        return 0

    with tempfile.TemporaryDirectory() as palco:
        for modulo in ("mod_debug.py", "mod_ui.py", "mod_serv.py",
                       "mod_auto.py", "mod_plataforma.py"):
            origem = os.path.join(pasta_teo, modulo)
            if os.path.isfile(origem):
                shutil.copy2(origem, os.path.join(palco, modulo))
        shutil.copy2(os.path.abspath(__file__), os.path.join(palco, "teo.py"))
        shutil.copy2(caminho_app, os.path.join(palco, "app.teo"))
        pasta_app = os.path.dirname(os.path.abspath(caminho_app))
        extras = []
        for nome_arq in os.listdir(pasta_app):
            origem = os.path.join(pasta_app, nome_arq)
            if os.path.isfile(origem) and nome_arq != os.path.basename(caminho_app) \
                    and os.path.splitext(nome_arq)[1].lower() in (
                        ".teo", ".txt", ".html", ".json", ".png", ".jpg",
                        ".wav", ".mp3", ".csv"):
                shutil.copy2(origem, os.path.join(palco, nome_arq))
                extras += ["--add-data", f"{nome_arq};."]
        with open(os.path.join(palco, "teo_entry.py"), "w",
                  encoding="utf-8") as entrada:
            entrada.write(codigo_entrada)
        dist = os.path.dirname(destino)
        comando = [sys.executable, "-m", "PyInstaller", "--onefile",
                   "--noconfirm", "--hidden-import", "tkinter",
                   "--name", nome, "--distpath", dist,
                   "--workpath", os.path.join(palco, "build"),
                   "--specpath", palco,
                   "--add-data", "app.teo;.", *extras,
                   os.path.join(palco, "teo_entry.py")]
        resultado = subprocess.run(comando, cwd=palco)
        if resultado.returncode != 0:
            print("Erro Téo: o PyInstaller falhou (código "
                  f"{resultado.returncode})", file=sys.stderr)
            return 1
    print(f"Executável gerado: {destino}.exe")
    return 0


def _build_zipapp(caminho_app: str, destino: str):
    import shutil
    import tempfile
    import zipapp

    pasta_teo = os.path.dirname(os.path.abspath(__file__))
    caminho_app = os.path.abspath(caminho_app)
    if not os.path.isfile(caminho_app):
        print(f"Erro Téo: não consegui abrir {caminho_app}", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)

    codigo_main = '''import os
import shutil
import sys
import tempfile
import zipfile

import teo


def main():
    pasta_temp = tempfile.mkdtemp(prefix="teo_app_")
    try:
        with zipfile.ZipFile(sys.argv[0]) as arquivo_zip:
            for nome in arquivo_zip.namelist():
                if "/" in nome or nome == "__main__.py":
                    continue
                destino = os.path.join(pasta_temp, os.path.basename(nome))
                with open(destino, "wb") as saida:
                    saida.write(arquivo_zip.read(nome))
        app = os.path.join(pasta_temp, "app.teo")
        return teo.main([sys.argv[0]] + sys.argv[1:] + [app])
    finally:
        shutil.rmtree(pasta_temp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
'''
    with tempfile.TemporaryDirectory() as palco:
        for modulo in ("teo.py", "mod_debug.py", "mod_ui.py",
                       "mod_serv.py", "mod_auto.py", "mod_plataforma.py"):
            origem = os.path.join(pasta_teo, modulo)
            if os.path.isfile(origem):
                shutil.copy2(origem, os.path.join(palco, modulo))
        shutil.copy2(caminho_app, os.path.join(palco, "app.teo"))
        # Arquivos irmãos do .teo (imagens, textos...) vão junto.
        pasta_app = os.path.dirname(caminho_app)
        for nome in os.listdir(pasta_app):
            origem = os.path.join(pasta_app, nome)
            if os.path.isfile(origem) and nome != os.path.basename(caminho_app) \
                    and os.path.splitext(nome)[1].lower() in (
                        ".teo", ".txt", ".html", ".json", ".png", ".jpg",
                        ".wav", ".mp3", ".csv"):
                shutil.copy2(origem, os.path.join(palco, nome))
        with open(os.path.join(palco, "__main__.py"), "w",
                  encoding="utf-8") as saida_main:
            saida_main.write(codigo_main)
        zipapp.create_archive(palco, destino, interpreter="/usr/bin/env python3")
    os.chmod(destino, 0o755)
    print(f"Executável gerado: {destino}")
    return 0


def _build(caminho_app: str, saida: str | None) -> int:
    """--build multiplataforma: zipapp executável no Linux/macOS; .exe (ou
    .pyz+.bat) no Windows."""
    pasta_teo = os.path.dirname(os.path.abspath(__file__))
    caminho_app = os.path.abspath(caminho_app)
    if not os.path.isfile(caminho_app):
        print(f"Erro Téo: não consegui abrir {caminho_app}", file=sys.stderr)
        return 1
    nome_base = saida or os.path.splitext(os.path.basename(caminho_app))[0]
    destino = nome_base
    if not os.path.isabs(destino):
        destino = os.path.join(pasta_teo, "dist", os.path.basename(destino))
    if os.name == "nt":
        return _build_windows(caminho_app, destino)
    return _build_zipapp(caminho_app, destino)


def _aspas_fechadas(texto: str) -> bool:
    """True se todas as aspas duplas da linha fecharem na própria linha."""
    i, dentro = 0, False
    while i < len(texto):
        if texto.startswith('"""', i):
            i += 3
            continue
        if texto[i] == "\\":
            i += 2
            continue
        if texto[i] == '"':
            dentro = not dentro
        i += 1
    return not dentro


# Blocos que precisam de 'fim' (analisados pelo --checar).
_BLOCOS_CHECAR = {
    "se", "rep", "func", "front", "back", "assinc", "sinc", "tentar",
    "para_cada", "se acertar", "se errar",
}
_BLOCO_INLINE = {"assinc", "sinc", "tentar", "se acertar", "se errar"}  # com resto, não abrem bloco


def checar_codigo(codigo: str) -> list[tuple[int, str]]:
    """Analisa a sintaxe sem executar: retorno [(linha, mensagem), ...]."""
    erros: list[tuple[int, str]] = []
    macros: set[str] = set()
    pilha: list[tuple[str, int]] = []          # (bloco, linha de abertura)

    for numero, bruta in enumerate(codigo.splitlines(), start=1):
        texto = bruta.strip()
        if not texto:
            continue

        if pilha and pilha[-1][0] == "front":
            # Dentro de front: o resto é HTML cru; só o 'fim' fecha o bloco.
            cabeca = " ".join(texto.partition(":")[0].strip().lower().split())
            if cabeca in ("fim", "fechar"):
                pilha.pop()
            continue

        if texto.lower() in ("fim", "fechar"):
            if pilha:
                pilha.pop()
            else:
                erros.append((numero, "'fim' sem bloco aberto"))
            continue

        if not _aspas_fechadas(texto):
            erros.append((numero, "aspas não fechadas"))

        prefixo, sep, resto = texto.partition(":")
        if not sep:
            continue
        chave_bruta = " ".join(prefixo.strip().lower().split())
        if not re.match(r"^[^\W\d][\w ]*$", chave_bruta, re.UNICODE):
            continue                           # não parece comando (texto/dado)
        chave = ALIASES_COMANDOS.get(chave_bruta, chave_bruta)

        if chave_bruta == "macro":
            m = re.match(r'\s*"?([^"->]+?)"?\s*->', resto)
            if m:
                macros.add(m.group(1).strip().lower())
            continue

        if chave == "fim":
            if pilha:
                pilha.pop()
            else:
                erros.append((numero, "'fim' sem bloco aberto"))
            continue

        if chave in _BLOCOS_CHECAR:
            if not (chave in _BLOCO_INLINE and resto.strip()):
                pilha.append((chave, numero))
            continue

        if chave in COMANDOS or chave_bruta in macros:
            continue
        if ALIASES_COMANDOS.get(_chave_sem_preposicao(chave_bruta),
                                 _chave_sem_preposicao(chave_bruta)) in COMANDOS:
            continue  # comentário em prosa mencionando o comando ("No front: ...")

        sugestao = _sugerir_comando(chave_bruta, corte=0.6)
        if sugestao:
            erros.append((numero,
                          f"comando desconhecido '{chave_bruta}:' "
                          f"(você quis dizer '{sugestao}'?)"))

    for chave, numero in pilha:
        erros.append((numero,
                      f"bloco '{chave}:' aberto aqui sem o respectivo 'fim'"))

    # Segunda passada: o parser pega o resto dos erros de sintaxe.
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            Parser(codigo).parse()
    except ErroTeo as exc:
        msg = str(exc)
        m = re.match(r"linha (\d+):\s*(.*)$", msg)
        linha_e = int(m.group(1)) if m else 1
        texto_e = m.group(2) if m else msg
        if all(linha_e != ln for ln, _ in erros):
            erros.append((linha_e, texto_e))

    return sorted(set(erros))


def main(argv: list[str]) -> int:
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    depurar = False
    construir = False
    repl = False
    checar = False
    saida_build = None
    debug_port = None
    quebras: set[int] = set()
    arquivos = []

    for argumento in argv[1:]:
        if argumento in ("-d", "--depurar"):
            depurar = True
        elif argumento in ("--repl", "-i"):
            repl = True
        elif argumento in ("-h", "--help"):
            print(USO)
            return 0
        elif argumento == "--build":
            construir = True
        elif argumento == "--checar":
            checar = True
        elif argumento.startswith("--saida="):
            saida_build = argumento.split("=", 1)[1]
        elif argumento.startswith("--debug-port="):
            try:
                debug_port = int(argumento.split("=", 1)[1])
            except ValueError:
                print("Erro Téo: porta de debug inválida", file=sys.stderr)
                return 2
        elif argumento.startswith("--quebra="):
            depurar = True
            for parte in argumento.split("=", 1)[1].split(","):
                if not parte.strip():
                    continue
                try:
                    numero = int(parte)
                except ValueError:
                    print(f"Erro Téo: linha inválida em --quebra: {parte!r}",
                          file=sys.stderr)
                    return 2
                if numero < 1:
                    print("Erro Téo: as linhas começam em 1", file=sys.stderr)
                    return 2
                quebras.add(numero)
        elif argumento.startswith("-"):
            print(USO, file=sys.stderr)
            return 2
        else:
            arquivos.append(argumento)

    if repl and not arquivos:
        # Sem arquivo: sessão interativa do zero, direto no terminal.
        interprete_repl = Interprete(os.path.join(os.getcwd(), "repl.teo"))
        interprete_repl._repl_terminal()
        return 0

    if len(arquivos) != 1:
        print(USO, file=sys.stderr)
        return 2

    if construir:
        return _build(arquivos[0], saida_build)

    caminho = arquivos[0]
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            codigo = arquivo.read()
    except OSError as exc:
        print(f"Erro Téo: não consegui abrir {caminho}: {exc}", file=sys.stderr)
        return 1

    if checar:
        erros = checar_codigo(codigo)
        if erros:
            print(f"--checar: {len(erros)} problema(s) em {caminho}:")
            for linha_e, msg_e in erros:
                print(f"  linha {linha_e}: {msg_e}")
            return 1
        print(f"--checar: nenhum erro em {caminho} "
              f"({len(codigo.splitlines())} linhas, nada foi executado).")
        return 0

    depurador_socket = None
    try:
        comandos = Parser(codigo).parse()
        interprete = Interprete(caminho)
        interprete.registrar_funcoes(comandos)

        # Modo site: arquivos .teo da mesma pasta complementam este
        # (front: num arquivo, back: noutro) sem precisar de importar:.
        if any(c[0] in ("site", "front", "back") for c in comandos):
            interprete.carregar_complementos(
                caminho, any(c[0] == "front" for c in comandos))

        if debug_port is not None:
            depurador_socket = mod_debug.DepuradorSocket(interprete, debug_port)
            try:
                depurador_socket.conectar()
            except OSError as exc:
                print(
                    f"Erro Téo: não consegui conectar ao VS Code: {exc}",
                    file=sys.stderr,
                )
                return 1
            interprete.depurador = depurador_socket
        elif depurar:
            interprete.depurador = mod_debug.DepuradorTerminal(interprete, quebras)
            print(f"Téo debug: {caminho}")
            print("Digite h durante a pausa para ver os comandos.")

        interprete.executar(comandos)
        if repl:
            # Com arquivo junto: o REPL continua de onde o programa parou.
            interprete._repl_terminal()
        interprete.finalizar()
    except ErroTeo as exc:
        print(f"Erro Téo: {exc}", file=sys.stderr)
        return 1
    except RuntimeError as exc:
        # Erros ao abrir a janela ou a porta do servidor.
        print(f"Erro Téo: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nTéo encerrado.", file=sys.stderr)
        return 130
    finally:
        if depurador_socket is not None:
            depurador_socket.finalizar()

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
