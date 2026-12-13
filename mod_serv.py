"""
Módulo de servidor web do Téo.

Usa apenas http.server da biblioteca padrão. As rotas são guardadas em
dicionários e consultadas pelo handler de cada requisição.

O servidor só começa a aceitar conexões no fim do programa. Isso permite
escrever "serv:" primeiro e declarar as rotas depois.
"""

from __future__ import annotations

import json
import mimetypes
import os
import secrets
import threading
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse


class ServidorTeo:
    def __init__(self, porta: int):
        self.porta = int(porta)
        self.rotas: dict[str, str] = {}
        self.arquivos: dict[str, str] = {}
        self.api: dict[str, callable] = {}
        self.apis_rota: dict[str, callable] = {}
        self.dinamicas: dict[str, callable] = {}
        self.sessoes: dict[str, dict] = {}
        self.bloqueados: set[str] = set()
        self._local = threading.local()
        self._httpd: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    # -- configuração -------------------------------------------------------

    def adicionar_rota(self, caminho: str, conteudo: str):
        self.rotas[caminho] = conteudo

    def adicionar_arquivo(self, caminho: str, arquivo: str):
        self.arquivos[caminho] = arquivo

    def adicionar_api(self, nome: str, funcao):
        """funcao(dados) deve devolver o texto que vai para o navegador."""
        self.api[nome] = funcao

    def adicionar_api_rota(self, caminho: str, funcao):
        """Rota REST completa, como '/login', criada pelo comando api:."""
        self.apis_rota[caminho] = funcao

    def adicionar_rota_dinamica(self, caminho: str, funcao):
        """Rota ligada a uma func: do Téo (GET e POST). funcao(dados) -> (texto, tipo)."""
        self.dinamicas[caminho] = funcao

    def bloquear(self, ip: str):
        self.bloqueados.add(str(ip))

    def contexto(self) -> dict | None:
        """Dados da requisição atual (IP, sessão e redirecionamento)."""
        return getattr(self._local, "contexto", None)

    # -- sessão e IP --------------------------------------------------------

    def _preparar(self, handler: BaseHTTPRequestHandler):
        ip = handler.client_address[0]
        if ip in self.bloqueados:
            self._responder(
                handler, 403, "text/plain; charset=utf-8",
                b"Acesso Bloqueado",
            )
            return None

        cookies = SimpleCookie()
        cookies.load(handler.headers.get("Cookie", ""))
        biscoito = cookies.get("teo_sessao")
        token = biscoito.value if biscoito else secrets.token_hex(16)
        sessao = self.sessoes.setdefault(token, {})

        contexto = {
            "ip": ip,
            "sessao": sessao,
            "token": token,
            "redirecionar": None,
            "params": {},
        }
        self._local.contexto = contexto
        handler._teo_token = token
        return contexto

    # -- resposta HTTP ------------------------------------------------------

    def _chamar_dinamica(self, handler, funcao, dados, contexto):
        contexto["params"] = dados
        try:
            resultado = funcao(dados)
            if isinstance(resultado, tuple) and len(resultado) == 2:
                texto, tipo = str(resultado[0]), str(resultado[1])
            else:
                texto, tipo = str(resultado), "text/html; charset=utf-8"
        except Exception as exc:
            texto, tipo = f"Erro Téo: {exc}", "text/plain; charset=utf-8"
        if contexto.get("redirecionar"):
            self._responder(
                handler, 302, "text/html; charset=utf-8", b"",
                {"Location": str(contexto["redirecionar"])},
            )
            return
        self._responder(handler, 200, tipo, texto.encode("utf-8"))

    def _atender(self, handler: BaseHTTPRequestHandler):
        contexto = self._preparar(handler)
        if contexto is None:
            return
        analise = urlparse(handler.path)
        caminho = unquote(analise.path)

        if caminho in self.dinamicas:
            dados = {
                chave: valores[-1]
                for chave, valores in parse_qs(analise.query).items()
            }
            self._chamar_dinamica(
                handler, self.dinamicas[caminho], dados, contexto)
            return

        if caminho in self.rotas:
            corpo = str(self.rotas[caminho]).encode("utf-8")
            self._responder(handler, 200, "text/html; charset=utf-8", corpo)
            return

        if caminho in self.arquivos:
            arquivo = self.arquivos[caminho]
            if not os.path.isfile(arquivo):
                corpo = f"<h1>404 - Arquivo não encontrado</h1><p>{arquivo}</p>"
                self._responder(handler, 404, "text/html; charset=utf-8",
                                corpo.encode("utf-8"))
                return

            tipo = mimetypes.guess_type(arquivo)[0] or "application/octet-stream"
            with open(arquivo, "rb") as f:
                corpo = f.read()
            self._responder(handler, 200, tipo, corpo)
            return

        corpo = b"<h1>404 - Rota nao encontrada</h1>"
        self._responder(handler, 404, "text/html; charset=utf-8", corpo)

    @staticmethod
    def _responder(
        handler, status: int, tipo: str, corpo: bytes,
        cabecalhos: dict | None = None,
    ):
        handler.send_response(status)
        handler.send_header("Content-Type", tipo)
        handler.send_header("Content-Length", str(len(corpo)))
        token = getattr(handler, "_teo_token", None)
        if token:
            handler.send_header(
                "Set-Cookie",
                f"teo_sessao={token}; Path=/; HttpOnly; SameSite=Lax",
            )
        for nome, valor in (cabecalhos or {}).items():
            handler.send_header(nome, valor)
        handler.end_headers()
        if getattr(handler, "command", "") != "HEAD":
            handler.wfile.write(corpo)

    # -- API do modo site ---------------------------------------------------

    def _atender_post(self, handler: BaseHTTPRequestHandler):
        contexto = self._preparar(handler)
        if contexto is None:
            return

        caminho = unquote(urlparse(handler.path).path)

        try:
            tamanho = int(handler.headers.get("Content-Length") or 0)
            corpo = handler.rfile.read(tamanho) if tamanho else b""
            tipo = handler.headers.get("Content-Type", "")
            if "application/json" in tipo:
                dados = json.loads(corpo.decode("utf-8") or "{}")
                if not isinstance(dados, dict):
                    dados = {"valor": dados}
            else:
                dados = {
                    chave: valores[-1]
                    for chave, valores in parse_qs(
                        corpo.decode("utf-8")
                    ).items()
                }
        except Exception:
            dados = {}

        if caminho in self.dinamicas:
            self._chamar_dinamica(handler, self.dinamicas[caminho], dados, contexto)
            return

        funcao = self.apis_rota.get(caminho)
        if funcao is None and caminho.startswith("/api/"):
            funcao = self.api.get(caminho[len("/api/"):])
        if funcao is None:
            self._responder_json(handler, 404, {"resposta": "Rota não encontrada"})
            return

        try:
            resposta = str(funcao(dados))
        except Exception as exc:
            resposta = f"Erro Téo: {exc}"

        if contexto.get("redirecionar"):
            self._responder(
                handler, 302, "text/html; charset=utf-8", b"",
                {"Location": str(contexto["redirecionar"])},
            )
            return

        self._responder_json(handler, 200, {"resposta": resposta})

    @staticmethod
    def _responder_json(handler, status: int, dados: dict):
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        ServidorTeo._responder(
            handler, status, "application/json; charset=utf-8", corpo
        )

    def _criar_handler(self):
        servidor = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                servidor._atender(self)

            def do_HEAD(self):
                servidor._atender(self)

            def do_POST(self):
                servidor._atender_post(self)

            def log_message(self, formato, *argumentos):
                print("[serv] " + (formato % argumentos), flush=True)

        return Handler

    # -- início -------------------------------------------------------------

    def _abrir(self):
        if self._httpd is not None:
            return
        try:
            self._httpd = ThreadingHTTPServer(
                ("0.0.0.0", self.porta), self._criar_handler()
            )
        except OSError as exc:
            raise RuntimeError(
                f"não consegui abrir a porta {self.porta}: {exc}"
            ) from exc
        print(
            f"Servidor Téo em http://localhost:{self.porta}",
            flush=True,
        )

    def iniciar(self):
        """Bloqueia o programa servindo páginas (usado sem janela gráfica)."""
        self._abrir()
        self._httpd.serve_forever()

    def iniciar_em_thread(self):
        """Serve em segundo plano quando uma janela Tk também está aberta."""
        self._abrir()
        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            daemon=True,
        )
        self._thread.start()
