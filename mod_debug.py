"""
Depurador de terminal do Téo.

O interpretador chama "antes()" antes de cada comando. O depurador decide
se deve parar naquela linha e, quando para, conversa com o usuário pelo
mesmo terminal onde o programa está rodando.

Comandos durante a pausa:
    Enter / c   continua até o próximo breakpoint
    s           entra no próximo comando
    f           sai da função atual (volta para quem chamou)
    v           mostra variáveis e pilha de chamadas
    p nome      mostra uma variável
    b [linha]   adiciona breakpoint (sem linha = linha atual)
    d [linha]   remove breakpoint
    h           ajuda
    q           encerra
"""

from __future__ import annotations

import json
import socket


def _ler_linhas(caminho: str) -> list[str]:
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            return arquivo.read().splitlines()
    except OSError:
        return []


class DepuradorTerminal:
    def __init__(self, interprete, quebras=None):
        self.interprete = interprete
        self.quebras = set(quebras or ())
        self.parar_no_inicio = True
        self.modo_passo = False
        self.sair_ate = None
        self.linhas = _ler_linhas(interprete.caminho)
        self.ativo = True

    # -- gancho chamado pelo interpretador ----------------------------------

    def antes(self, numero: int, comando):
        if not self.ativo:
            return

        if self.sair_ate is not None:
            if len(self.interprete.pilha) < self.sair_ate:
                self.sair_ate = None
                self.modo_passo = False
                self.parar(numero, comando)
            return

        if self.parar_no_inicio:
            self.parar_no_inicio = False
        elif not self.modo_passo and numero not in self.quebras:
            return

        self.modo_passo = False
        self.parar(numero, comando)

    # -- interface do terminal ----------------------------------------------

    def parar(self, numero: int, comando):
        print()
        print(f"=== Téo debug: linha {numero} ===")
        if 0 < numero <= len(self.linhas):
            print(f"{numero:>4} | {self.linhas[numero - 1].strip()}")

        while True:
            try:
                entrada = input("(teo) ").strip()
            except EOFError:
                raise SystemExit(0)

            if entrada == "" or entrada in ("c", "continuar"):
                return

            if entrada in ("s", "passo", "n", "next", "dentro"):
                self.modo_passo = True
                return

            if entrada in ("f", "fora", "stepout", "sairfuncao", "finalizar"):
                pilha = getattr(self.interprete, "pilha", [])
                if not pilha:
                    print("não está dentro de uma função")
                    continue
                self.sair_ate = len(pilha)
                self.modo_passo = False
                return

            if entrada in ("q", "sair"):
                raise SystemExit(0)

            if entrada in ("v", "vars", "variaveis", "variáveis"):
                self.mostrar_variaveis()
                continue

            if entrada in ("h", "ajuda", "?"):
                self.ajuda()
                continue

            if entrada.startswith("p "):
                self.mostrar_variavel(entrada[2:].strip())
                continue

            if entrada == "b" or entrada.startswith("b "):
                self.adicionar_quebra(entrada[1:].strip(), numero)
                continue

            if entrada == "d" or entrada.startswith("d "):
                self.remover_quebra(entrada[1:].strip(), numero)
                continue

            print("Comando desconhecido. Digite h para ajuda.")

    def mostrar_variaveis(self):
        variaveis = self.interprete.ambiente
        if not variaveis:
            print("(nenhuma variável)")
        else:
            for nome in sorted(variaveis):
                print(f"{nome} = {variaveis[nome]!r}")

        pilha = getattr(self.interprete, "pilha", [])
        if pilha:
            caminho = " -> ".join(f"{nome} (linha {linha})" for nome, linha in pilha)
            print(f"chamadas: {caminho}")

    def mostrar_variavel(self, nome: str):
        if nome in self.interprete.ambiente:
            print(f"{nome} = {self.interprete.ambiente[nome]!r}")
        else:
            print(f"variável '{nome}' não existe")

    def adicionar_quebra(self, texto: str, atual: int):
        numero = self._numero(texto, atual)
        if numero is None:
            return
        self.quebras.add(numero)
        print(f"breakpoint na linha {numero}")

    def remover_quebra(self, texto: str, atual: int):
        if not texto and atual in self.quebras:
            self.quebras.discard(atual)
            print(f"breakpoint da linha {atual} removido")
            return
        if not texto:
            print("nenhum breakpoint nesta linha")
            return

        numero = self._numero(texto, atual)
        if numero is None:
            return
        if numero in self.quebras:
            self.quebras.discard(numero)
            print(f"breakpoint da linha {numero} removido")
        else:
            print(f"não havia breakpoint na linha {numero}")

    @staticmethod
    def _numero(texto: str, atual: int):
        if not texto:
            return atual
        try:
            return int(texto)
        except ValueError:
            print("use um número de linha, por exemplo: b 12")
            return None

    @staticmethod
    def ajuda():
        print("c/Enter  continuar        s  entrar no próximo comando")
        print("f        sair da função    v  variáveis e chamadas")
        print("p nome   mostra variável   b [n]  cria breakpoint")
        print("d [n]    remove breakpoint h  ajuda          q  sair")


class DepuradorSocket:
    """
    Depurador usado pela extensão do VS Code.

    O programa roda no terminal integrado (então ler/ocu funcionam) e troca
    mensagens JSON com a extensão por um socket local.
    """

    def __init__(self, interprete, porta: int):
        self.interprete = interprete
        self.porta = int(porta)
        self.quebras: set[int] = set()
        self.modo_passo = False
        self.sair_ate = None
        self.linhas = _ler_linhas(interprete.caminho)
        self.socket = None
        self.leitor = None
        self.escritor = None
        self.finalizado = False

    # -- conexão ------------------------------------------------------------

    def conectar(self):
        self.socket = socket.create_connection(
            ("127.0.0.1", self.porta), timeout=10
        )
        self.socket.settimeout(None)
        self.leitor = self.socket.makefile("r", encoding="utf-8")
        self.escritor = self.socket.makefile("w", encoding="utf-8")
        self.enviar({"event": "ready"})

        # Espera a extensão mandar os breakpoints e o comando de início.
        while True:
            mensagem = self.receber()
            if mensagem is None:
                raise SystemExit(1)
            comando = mensagem.get("cmd")
            if comando == "setBreakpoints":
                self.definir_quebras(mensagem.get("lines", []))
            elif comando == "start":
                self.definir_quebras(mensagem.get("lines", []))
                return
            elif comando in ("quit", "disconnect"):
                self.fechar()
                raise SystemExit(0)

    def fechar(self):
        for recurso in (self.leitor, self.escritor, self.socket):
            try:
                if recurso is not None:
                    recurso.close()
            except OSError:
                pass
        self.leitor = None
        self.escritor = None
        self.socket = None

    def enviar(self, mensagem: dict):
        if self.escritor is None:
            return
        try:
            self.escritor.write(json.dumps(mensagem, ensure_ascii=False) + "\n")
            self.escritor.flush()
        except OSError:
            self.escritor = None

    def receber(self):
        if self.leitor is None:
            return None
        try:
            linha = self.leitor.readline()
        except OSError:
            return None
        if not linha:
            return None
        try:
            return json.loads(linha)
        except json.JSONDecodeError:
            return {}

    # -- execução -----------------------------------------------------------

    def definir_quebras(self, linhas):
        self.quebras = set()
        for valor in linhas:
            try:
                numero = int(valor)
            except (TypeError, ValueError):
                continue
            if numero > 0:
                self.quebras.add(numero)

    def antes(self, numero: int, comando):
        if self.sair_ate is not None:
            if len(self.interprete.pilha) < self.sair_ate:
                self.sair_ate = None
                self.parar(numero, "step")
            return

        if self.modo_passo:
            self.modo_passo = False
            self.parar(numero, "step")
        elif numero in self.quebras:
            self.parar(numero, "breakpoint")

    def parar(self, numero: int, motivo: str):
        variaveis = {
            nome: repr(valor)
            for nome, valor in self.interprete.ambiente.items()
        }
        origem = ""
        if 0 < numero <= len(self.linhas):
            origem = self.linhas[numero - 1].strip()

        self.enviar({
            "event": "stopped",
            "line": numero,
            "reason": motivo,
            "variables": variaveis,
            "stack": self._frames(numero),
            "source": origem,
        })

        while True:
            mensagem = self.receber()
            if mensagem is None:
                raise SystemExit(1)
            comando = mensagem.get("cmd")
            if comando == "setBreakpoints":
                self.definir_quebras(mensagem.get("lines", []))
            elif comando in ("continue", "continueAll"):
                self.modo_passo = False
                return
            elif comando in ("next", "stepIn"):
                self.modo_passo = True
                return
            elif comando == "stepOut":
                if self.interprete.pilha:
                    self.sair_ate = len(self.interprete.pilha)
                self.modo_passo = False
                return
            elif comando in ("quit", "disconnect"):
                self.fechar()
                raise SystemExit(0)

    def _frames(self, numero: int):
        pilha = self.interprete.pilha
        if not pilha:
            return [{"name": "programa", "line": numero}]

        frames = [{"name": pilha[-1][0], "line": numero}]
        for i in range(len(pilha) - 1, 0, -1):
            frames.append({
                "name": pilha[i - 1][0],
                "line": pilha[i][1],
            })
        frames.append({"name": "programa", "line": pilha[0][1]})
        return frames

    def finalizar(self):
        if not self.finalizado:
            self.finalizado = True
            self.enviar({"event": "terminated"})
        self.fechar()
