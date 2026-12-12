#!/usr/bin/env python3
"""
TeoESP32 virtual — um ESP32 simulado que roda Téo (v1.1.2).

Sobe um servidor HTTP que fala o mesmo protocolo do firmware-ponte
(`POST /cmd` com JSON), usando o simulador do `mod_iot.py` por trás:
pinos, PWM, OLED e matriz são desenhados em ASCII neste terminal.

    python3 esp32_virtual.py                  ' porta 8080
    python3 esp32_virtual.py --porta=9000      ' outra porta
    TEO_ESP32_TOKEN=segredo python3 esp32_virtual.py

No programa Téo, conecte com o endereço dele:

    placa: "127.0.0.1:8080" token="segredo"   ' token só se definiu um

Também é empacotado como executável próprio (`dist/TeoESP32`) pelo
`criar_executaveis.py`.
"""
from __future__ import annotations

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import mod_iot

PLACA: mod_iot.SimuladorPlaca | None = None
TOKEN = os.environ.get("TEO_ESP32_TOKEN", "")


class Manipulador(BaseHTTPRequestHandler):
    """Servidor HTTP do ESP32 virtual (mesmo protocolo do firmware-ponte)."""

    def _responder(self, payload: dict, codigo: int = 200):
        corpo = json.dumps(payload).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _token_ok(self, pedido: dict) -> bool:
        if not TOKEN:
            return True
        return (self.headers.get("X-Token") == TOKEN
                or pedido.get("token") == TOKEN)

    def do_POST(self):
        if self.path.split("?")[0] != "/cmd":
            self._responder({"ok": False, "erro": "use POST /cmd"}, 404)
            return
        tamanho = int(self.headers.get("Content-Length", 0))
        bruto = self.rfile.read(tamanho) if tamanho else b"{}"
        try:
            pedido = json.loads(bruto.decode("utf-8") or "{}")
        except ValueError:
            self._responder({"ok": False, "erro": "JSON invalido"}, 400)
            return
        if not self._token_ok(pedido):
            self._responder({"ok": False, "erro": "token invalido"}, 401)
            return
        try:
            if "lote" in pedido:
                itens = [dict(item) for item in pedido["lote"]]
                self._responder(PLACA._enviar_lote(itens))
            else:
                acao = str(pedido.get("acao", ""))
                self._responder(PLACA.executar(acao, pedido))
        except mod_iot.ErroIoT as exc:
            self._responder({"ok": False, "erro": str(exc)}, 400)

    def do_GET(self):
        if self.path.startswith("/status"):
            self._responder(PLACA.executar("status", {}))
        else:
            corpo = ("TeoESP32 virtual no ar. Fale comigo via POST /cmd "
                     "(JSON) — do programa Teo: placa: \"127.0.0.1:<porta>\"")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo.encode("utf-8"))))
            self.end_headers()
            self.wfile.write(corpo.encode("utf-8"))

    def log_message(self, *args):  # silencioso: quem imprime é a placa
        pass


def criar_servidor(host: str = "127.0.0.1", porta: int = 8080):
    """Cria o servidor com uma placa simulada nova (usado no main e nos testes)."""
    global PLACA
    PLACA = mod_iot.SimuladorPlaca()
    return ThreadingHTTPServer((host, porta), Manipulador)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    host, porta = "127.0.0.1", 8080
    for arg in argv:
        if arg.startswith("--porta="):
            porta = int(arg.split("=", 1)[1])
        elif arg.startswith("--host="):
            host = arg.split("=", 1)[1]
    servidor = criar_servidor(host, porta)
    endereco = f"{host}:{servidor.server_address[1]}"
    print("=" * 60, flush=True)
    print(" TeoESP32 virtual — um ESP32 simulado rodando Téo", flush=True)
    print(f" Escutando em http://{endereco}  (POST /cmd)", flush=True)
    print(f' No programa Téo, conecte com:  placa: "{endereco}"'
          + (f' token="{TOKEN}"' if TOKEN else ""), flush=True)
    print(" Ctrl+C para desligar a plaquinha.", flush=True)
    print("=" * 60, flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nTeoESP32 desligado. Até logo!", flush=True)
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
