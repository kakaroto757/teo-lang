"""
Ollama para a linguagem Téo (v1.5.0) — só biblioteca padrão (urllib + json).

Fala com o servidor local do Ollama (padrão http://localhost:11434, ou a
variável OLLAMA_HOST) e funciona com **qualquer modelo instalado** —
o nome do modelo é só uma string repassada para a API do Ollama:

    ollama: "llama3.1:8b"                    ' modelo padrão
    modelos: -> lista                        ' todos os modelos instalados
    perguntar: "Escreva um haicai" -> resp   ' resposta direta
    chat: "Meu nome é Davi" -> r1            ' conversa com histórico
    chat: "Qual é meu nome?" -> r2           ' (ele lembra!)
    baixar_modelo: "phi3:mini"               ' ollama pull por dentro
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

__all__ = [
    "ErroOllama", "configurar", "info", "listar_modelos", "detalhes_modelo",
    "baixar_modelo", "perguntar", "conversar", "limpar_historico",
    "modelo_padrao",
]


class ErroOllama(Exception):
    """Servidor fora do ar, modelo inexistente ou resposta inválida."""


def _normalizar_host(host: str | None) -> str:
    texto = (host or "").strip() or os.environ.get("OLLAMA_HOST", "")
    texto = texto.strip() or "http://localhost:11434"
    if "://" not in texto:
        texto = "http://" + texto
    return texto.rstrip("/")


_host = _normalizar_host(None)
_modelo_padrao: str | None = os.environ.get("OLLAMA_MODEL") or None
_historico: list[dict] = []


def configurar(host: str | None = None, modelo: str | None = None) -> dict:
    """Define host e/ou modelo padrão da sessão. Devolve as infos atuais."""
    global _host, _modelo_padrao
    if host:
        _host = _normalizar_host(str(host))
    if modelo:
        _modelo_padrao = str(modelo)
    return info()


def info() -> dict:
    return {"host": _host, "modelo": _modelo_padrao}


def modelo_padrao() -> str | None:
    return _modelo_padrao


def _pedido(caminho: str, corpo: dict | None = None, timeout: float = 120) -> dict:
    url = _host + caminho
    dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
    pedido = urllib.request.Request(
        url, data=dados,
        headers={"Content-Type": "application/json"},
        method="GET" if corpo is None else "POST")
    try:
        with urllib.request.urlopen(pedido, timeout=timeout) as resp:
            bruto = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        # Servidor respondeu (404 modelo inexistente, 400 pedido ruim...):
        # mostra a mensagem dele em vez de dizer que não respondeu.
        detalhe = ""
        try:
            detalhe = str(json.loads(
                exc.read().decode("utf-8") or "{}").get("error", ""))
        except (ValueError, AttributeError):
            pass
        raise ErroOllama(
            f"o Ollama respondeu erro ({exc.code} em {_host}): "
            f"{detalhe or exc.reason}") from exc
    except urllib.error.URLError as exc:
        raise ErroOllama(
            f"o Ollama não respondeu em {_host} — ele está rodando? "
            f"(inicie com `ollama serve`): {exc.reason}") from exc
    except TimeoutError as exc:
        raise ErroOllama(
            f"o Ollama demorou demais para responder em {_host} "
            f"(timeout de {timeout:.0f}s)") from exc
    try:
        return json.loads(bruto or "{}")
    except ValueError as exc:
        raise ErroOllama(f"resposta inválida do Ollama: {exc}") from exc


def listar_modelos() -> list[str]:
    """Todos os modelos instalados no servidor (GET /api/tags)."""
    dados = _pedido("/api/tags")
    nomes = []
    for item in dados.get("models", []):
        nome = item.get("name") or item.get("model")
        if nome:
            nomes.append(nome)
    return nomes


def detalhes_modelo(modelo: str) -> dict:
    """Ficha completa do modelo (POST /api/show)."""
    return _pedido("/api/show", {"model": modelo})


def baixar_modelo(modelo: str) -> dict:
    """Baixa o modelo se faltar (POST /api/pull, espera terminar)."""
    return _pedido("/api/pull", {"model": modelo, "stream": False}, timeout=3600)


def _resolver_modelo(explicito: str | None) -> str:
    if explicito:
        return str(explicito)
    if _modelo_padrao:
        return _modelo_padrao
    instalados = listar_modelos()
    if instalados:
        return instalados[0]
    raise ErroOllama(
        "nenhum modelo instalado no Ollama — baixe um com "
        "baixar_modelo: \"<nome>\" ou `ollama pull <nome>`")


def gerar(prompt: str, modelo: str | None = None, sistema: str | None = None) -> str:
    """Geração única (POST /api/generate): devolve o texto de resposta."""
    corpo = {"model": _resolver_modelo(modelo), "prompt": prompt, "stream": False}
    if sistema:
        corpo["system"] = sistema
    resp = _pedido("/api/generate", corpo, timeout=300)
    return str(resp.get("response", "")).strip()


def perguntar(texto: str, modelo: str | None = None) -> str:
    """Pergunta direta ao modelo padrão (ou ao informado)."""
    return gerar(texto, modelo)


def conversar(texto: str, modelo: str | None = None,
              sistema: str | None = None) -> str:
    """Conversa com histórico da sessão (POST /api/chat)."""
    global _historico
    _historico.append({"role": "user", "content": texto})
    mensagens = ([{"role": "system", "content": sistema}] if sistema else []) \
        + list(_historico)
    resp = _pedido("/api/chat",
                   {"model": _resolver_modelo(modelo), "messages": mensagens,
                    "stream": False}, timeout=300)
    conteudo = str(resp.get("message", {}).get("content", "")).strip()
    _historico.append({"role": "assistant", "content": conteudo})
    return conteudo


def limpar_historico() -> None:
    _historico.clear()
