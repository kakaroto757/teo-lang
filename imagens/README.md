# Imagens do repositório

Toda imagem feita/usada no projeto mora **nesta pasta** (`imagens/`).
Se ela precisar aparecer no site, uma cópia igual fica em `docs/`
(o GitHub Pages serve a partir de `docs/`).

| Arquivo | O que é |
|---|---|
| `teo-logo.png` | Logo oficial: **T** grande + dois pontos (o `T:`) + letreiro **teo**. Primeira imagem do README, cabeçalho e favicon do blog |
| `teo-social-preview.png` | Foto/social preview do repositório (1280×640) — a imagem ao compartilhar o link |
| `teo-code.png` | Print do editor TEO CODE funcionando (README e blog) |
| `meu-teocode.png` | Print do TEO CODE |
| `foto-exemplo.png` | Cópia da foto dos exemplos (`exemplos/foto.png` continua lá, os programas carregam ela de lá) |
| `gerar_logo.py` | Gera `teo-logo.png` e `teo-social-preview.png` (requer Pillow) |

## Regra

Imagem nova do projeto → nasce/salva aqui em `imagens/` primeiro.
Precisou no site (`docs/index.html`, README via caminho relativo etc.),
referencia esta pasta — e copia pra `docs/` só quando for arquivo
servido pelo GitHub Pages.
