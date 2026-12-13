"""
Módulo visual do Téo.

Responsabilidades:
  - abrir a janela automaticamente no primeiro comando visual;
  - escrever textos, imagens e botões;
  - guardar o estilo pedido por "sty:" e aplicar no próximo elemento.

Tkinter só é importado quando a janela é realmente usada. Assim os exemplos
de terminal e de servidor funcionam mesmo sem o pacote gráfico instalado.
"""

from __future__ import annotations

import os

import mod_plataforma


# Nomes de cores em português viram cores aceitas pelo Tk.
# Se a cor não estiver aqui, passamos o valor direto (ex.: "#ff8800").
CORES = {
    "azul": "blue",
    "preto": "black",
    "branco": "white",
    "vermelho": "red",
    "verde": "green",
    "amarelo": "yellow",
    "cinza": "gray",
    "roxo": "purple",
    "rosa": "pink",
    "laranja": "orange",
    "marrom": "brown",
    "ciano": "cyan",
    "magenta": "magenta",
}


class Interface:
    def __init__(self):
        self.ativa = False
        self._root = None
        self._frame = None
        self.tk = None

        # Estilo que será usado pelo próximo elemento.
        self._pendente: dict = {}
        # posicao:/fonte:/formatar: pendentes (sem abrir a janela por isso).
        self._formato_pendente: dict = {}

        # Fundo atual da janela. Permanece entre os elementos para a janela
        # não "piscar" de volta para branco.
        self._fundo_janela = "white"

        # Referências às imagens: o Tk não as mantém sozinho na memória.
        self._imagens = []

    # -- criação da janela --------------------------------------------------

    def _garantir(self):
        if self._root is not None:
            return

        try:
            import tkinter as tk
        except ImportError as exc:
            raise RuntimeError(
                "Tkinter não está instalado. Instale com:\n"
                f"  {mod_plataforma.comando_instalar('tk')}"
                if os.name != "nt" else
                "Tkinter não está instalado. Reinstale o Python do python.org "
                "marcando 'tcl/tk and Tk'."
            ) from exc

        self.tk = tk
        self._root = tk.Tk()
        self._root.title("Téo")
        self._root.geometry("700x560")
        self._root.configure(bg=self._fundo_janela)
        self._root.protocol("WM_DELETE_WINDOW", self.fechar)

        self._frame = tk.Frame(self._root, bg=self._fundo_janela)
        self._frame.pack(fill="both", expand=True, padx=18, pady=18)

        self.ativa = True

    def _cor(self, nome, padrao="black"):
        if nome is None or nome == "":
            return padrao
        return CORES.get(str(nome).lower(), str(nome))

    def _estilo(self) -> dict:
        """Entrega estilo+formatação pendentes e limpa para o próximo elemento."""
        estilo = {**self._formato_pendente, **self._pendente}
        self._pendente = {}
        self._formato_pendente = {}
        return estilo

    def aplicar_formato(self, formato: dict):
        """posicao:/fonte:/formatar: — vale para o próximo elemento, sem
        abrir a janela só por causa da formatação."""
        self._formato_pendente.update(formato)

    def _ancora(self, estilo: dict):
        """posicao -> (anchor, justify) do Tk para o próximo elemento."""
        mapa = {
            "esquerda": ("w", "left"), "centro": ("center", "center"),
            "direita": ("e", "right"), "topo": ("n", "center"),
            "base": ("s", "center"), "meio": ("center", "center"),
        }
        return mapa.get(str(estilo.get("posicao", "")).strip().lower(),
                        ("w", "left"))

    def _fundo(self, estilo: dict) -> str:
        return self._cor(estilo.get("fundo"), self._fundo_janela)

    def _fonte(self, estilo: dict, padrao=16):
        try:
            tamanho = int(estilo.get("tamanho", padrao))
        except (TypeError, ValueError):
            tamanho = padrao
        familia = str(estilo.get("fonte") or "DejaVu Sans")
        estilo_txt = str(estilo.get("estilo", "")).strip().lower()
        peso = ""
        if estilo_txt in ("negrito", "bold"):
            peso = "bold"
        elif estilo_txt in ("italico", "itálico", "italic"):
            peso = "italic"
        elif estilo_txt in ("negrito italico", "bold italic"):
            peso = "bold italic"
        if peso:
            return (familia, tamanho, peso)
        return (familia, tamanho)

    # -- comandos da linguagem ---------------------------------------------

    def aplicar_estilo(self, estilo: dict):
        """
        'sty:' vale para o próximo elemento e também para o fundo da janela.
        O fundo da janela é permanente; cor e tamanho são consumidos pelo
        próximo texto, imagem ou botão.
        """
        self._garantir()
        self._pendente = dict(estilo)

        if "fundo" in estilo:
            self._fundo_janela = self._cor(estilo["fundo"], "white")
            self._root.configure(bg=self._fundo_janela)
            self._frame.configure(bg=self._fundo_janela)

    def escrever(self, texto):
        self._garantir()
        estilo = self._estilo()
        fundo = self._fundo(estilo)

        ancora, justificar = self._ancora(estilo)
        rotulo = self.tk.Label(
            self._frame,
            text=str(texto),
            fg=self._cor(estilo.get("cor"), "black"),
            bg=fundo,
            font=self._fonte(estilo),
            wraplength=580,
            justify=justificar,
        )
        rotulo.pack(anchor=ancora, pady=6)

    def imagem(self, caminho: str):
        self._garantir()
        estilo = self._estilo()
        fundo = self._fundo(estilo)

        if not os.path.isfile(caminho):
            raise RuntimeError(f"imagem não encontrada: {caminho}")

        foto = self._abrir_imagem(caminho)
        rotulo = self.tk.Label(self._frame, image=foto, bg=fundo)
        rotulo.pack(anchor=self._ancora(estilo)[0], pady=6)
        self._imagens.append(foto)  # evita que o Python apague a imagem

    def _abrir_imagem(self, caminho: str):
        """
        Tenta usar Pillow, que entende PNG, JPG, WEBP etc.
        Sem Pillow, usa o Tk nativo (PNG/GIF funcionam; JPG não).
        """
        try:
            from PIL import Image, ImageTk
        except ImportError:
            try:
                return self.tk.PhotoImage(file=caminho)
            except Exception as exc:
                extensao = os.path.splitext(caminho)[1].lower()
                dica = ""
                if extensao in (".jpg", ".jpeg", ".webp"):
                    dica = (
                        f"\nPara abrir {extensao} instale o Pillow:\n"
                        + ("  pip install pillow" if os.name == "nt"
                           else f"  {mod_plataforma.comando_instalar('pillow')}")
                    )
                raise RuntimeError(f"não consegui abrir a imagem: {exc}{dica}") from exc

        imagem = Image.open(caminho)
        # Redimensiona só se for maior que a área da janela.
        filtro = getattr(getattr(Image, "Resampling", Image), "LANCZOS")
        imagem.thumbnail((600, 340), filtro)
        return ImageTk.PhotoImage(imagem)

    def botao(self, texto, acao):
        self._garantir()
        estilo = self._estilo()
        fundo = self._fundo(estilo)
        frente = self._cor(estilo.get("cor"), "black")

        botao = self.tk.Button(
            self._frame,
            text=str(texto),
            command=acao,
            fg=frente,
            bg=fundo,
            activebackground=fundo,
            activeforeground=frente,
            font=self._fonte(estilo, 14),
            padx=14,
            pady=6,
        )
        botao.pack(anchor=self._ancora(estilo)[0], pady=8)

    # -- ciclo de vida ------------------------------------------------------

    def rodar(self):
        if self._root is not None:
            self._root.mainloop()

    def fechar(self):
        if self._root is not None:
            self._root.destroy()
            self._root = None
            self._frame = None
            self.ativa = False
