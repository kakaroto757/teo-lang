"""Ajudante dos testes: roda um programa Téo em processo e captura a saída."""
import contextlib
import io
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import teo


def rodar(codigo: str, pasta: str | None = None) -> str:
    """Executa `codigo` (.teo) e devolve tudo que foi impresso no stdout."""
    if pasta is None:
        pasta = tempfile.mkdtemp(prefix="teo_test_")
    caminho = os.path.join(pasta, "prog.teo")
    with open(caminho, "w", encoding="utf-8") as arq:
        arq.write(codigo)
    comandos = teo.Parser(codigo).parse()
    interp = teo.Interprete(caminho)
    interp.registrar_funcoes(comandos)
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        interp.executar(comandos)
        interp.finalizar()
    return saida.getvalue()
