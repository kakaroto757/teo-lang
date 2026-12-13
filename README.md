<p align="center">
  <img src="imagens/teo-logo.png" alt="Logo oficial da Téo: um T grande com dois pontos ao lado e o letreiro teo" width="220">
</p>

# Téo — Linguagem de Programação

![Versão](https://img.shields.io/badge/versão-1.6.2-blue) [![Última release](https://img.shields.io/github/v/release/kakaroto757/teo-lang)](https://github.com/kakaroto757/teo-lang/releases/latest) ![Python](https://img.shields.io/badge/Python-3.10%2B-informational) ![Licença](https://img.shields.io/badge/Licença-MIT-green)

<p align="center">
  ⬇️ <strong><a href="https://github.com/kakaroto757/teo-lang/releases/latest">Baixar a última versão (Release)</a></strong>
  · <a href="https://github.com/kakaroto757/teo-lang/releases">Todas as releases</a>
</p>

<p align="center">
  Compartilhe: <a href="https://twitter.com/intent/tweet?text=T%C3%A9o%20%E2%80%94%20linguagem%20direta%20em%20Python%20puro%2C%20com%20IDE%20pr%C3%B3pria%20e%20pacote%20pra%20cada%20distro%3A%20https%3A%2F%2Fgithub.com%2Fkakaroto757%2Fteo-lang">𝕏</a>
  · <a href="https://wa.me/?text=https%3A%2F%2Fgithub.com%2Fkakaroto757%2Fteo-lang">WhatsApp</a>
  · <a href="https://t.me/share/url?url=https://github.com/kakaroto757/teo-lang&text=T%C3%A9o%20%E2%80%94%20linguagem%20direta%20em%20Python%20puro">Telegram</a>
</p>

<p align="center">
  <img src="imagens/teo-code.png" alt="TEO CODE aberto com código colorido em Téo e o terminal integrado executando o programa" width="900">
</p>

> 📝 **Blog oficial da Téo:** [kakaroto757.github.io/teo-lang](https://kakaroto757.github.io/teo-lang/)
> — é a página inicial do site, onde ficam os avisos de novidades/atualizações,
> o print do TEO CODE e a caixa de comentários (via Giscus, com login do GitHub)
> para sugestões de comandos e relatos de bugs.
>
> 📖 **Documentação da Téo:** [kakaroto757.github.io/teo-lang/DOCS_TEO.html](https://kakaroto757.github.io/teo-lang/DOCS_TEO.html)
> — a referência completa dos 123 comandos por categoria (com exemplos, busca e
> as novidades da v1.0.3); o mesmo conteúdo em Markdown está em
> [`docs/DOCS_TEO.md`](docs/DOCS_TEO.md).

## Novidades da v1.6.2 — Ollama com erro de verdade

- O cliente Ollama agora trata `HTTPError` separadamente: quando o servidor
  responde erro (ex.: modelo inexistente no `baixar_modelo:`), a mensagem
  mostra o motivo real vindo do servidor (`pull model manifest: file does
  not exist`) em vez do genérico "não respondeu".

## Novidades da v1.6.1 — caça aos bugs

- **Fuzz completo nos 123 comandos** (475 execuções de formas inesperadas —
  tipos errados, negativos, índices fora da lista, arquivos inexistentes):
  **nenhum traceback vazou**; todo erro vira `Erro Téo: linha N: ...` limpo.
- **TEO CODE verificado por dentro:** painel/ghost/destaque consistentes com
  o interpretador, Rodar e Modo Hacker exercitados de verdade.
- Novo `tests/test_fuzz.py` na suíte (47 testes) pra travar regressão.
- Nenhum comando ou sintaxe mudou — só testes.

## Novidades da v1.6.0 — projeto enxuto

- Limpeza geral: **123 comandos** no núcleo direto ao ponto (terminal, web
  full-stack, GUI, automação, banco de dados, gráficos e Ollama local).
  A suíte de testes continua cobrindo tudo o que ficou.

## Novidades da v1.5.0 — Ollama: IA local com qualquer modelo

- **7 comandos novos de Ollama** (`mod_ollama.py`, só stdlib): `ollama:` /
  `configurar_ollama:` define servidor e modelo padrão; `modelos:` /
  `listar_modelos:` lista **todos os modelos instalados**; `perguntar:` /
  `perguntar_ollama:` faz pergunta direta com `-> resposta`;
  `chat:` / `conversar:` mantém a conversa com memória; `baixar_modelo:` /
  `instalar_modelo:` baixa modelo por dentro do programa;
  `info_modelo:` / `detalhes_modelo:` mostra a ficha; `limpar_chat:` /
  `resetar_chat:` zera o histórico. Servidor padrão
  `http://localhost:11434` (ou `OLLAMA_HOST`/`OLLAMA_MODEL`).
- Exemplo pronto: `exemplos/ollama_exemplo.teo` (testado de verdade contra
  um servidor Ollama local).
- Total: **153 comandos**. Compatível com a v1.4.0 — nada antigo mudou.

## Novidades da v1.4.0 — gráficos interativos!

- **Comandos de gráfico** (`mod_graficos.py`, só stdlib): `grafico:` /
  `grafico_linha:`, `barras:` / `grafico_barras:`, `pizza:` /
  `grafico_pizza:` desenham em **ASCII no terminal**; `grafico_janela:` /
  `grafico_interativo:` abre **janela interativa** (mouse sobre
  barra/ponto/fatia mostra o valor). Total: **146 comandos**.
- Bônus da comunidade: o divisor de argumentos agora respeita `[...]` —
  lista inline como argumento (`pizza: [50, 25, 25]`) funciona.

## Novidades da v1.3.3 — docs dos pacotes novos

- Blog e documentação ganharam a seção **"Baixar por sistema"** com todos os
  pacotes novos (Fedora, openSUSE, Slackware, NixOS e Gentoo, além de Arch,
  Ubuntu/Mint, Windows e macOS) e o comando de instalação de cada distro.

## Novidades da v1.3.2 — docs atualizados

- Documentação e blog revisados e sincronizados com o estado atual do projeto:
  exemplos de matemática com variáveis no `calc:` (docs + lista do blog),
  versão correta no topo da documentação gerada e pacotes das distros
  (Arch, Debian/Ubuntu/Mint, Fedora, openSUSE, Slackware, macOS e Windows)
  regenerados na v1.3.2. Nenhum comando mudou.

## Novidades da v1.3.1 — pacotes para as distros de programador

- **Fedora e openSUSE:** `.rpm` prontos na release (spec em `pacotes/fedora/`);
- **Slackware:** `TeoCode-Slackware.tgz` (`installpkg`);
- **NixOS:** flake + derivação em `pacotes/nixos/`;
- **Gentoo:** ebuild em `pacotes/gentoo/` (copie para seu overlay e `emerge teo-lang`);
- Arch, Ubuntu/Mint (Debian) e demais pacotes da v1.3.0 continuam.

## Novidades da v1.3.0 — TEO CODE em todo sistema

Pacotes prontos do TEO CODE para cada sistema (anexos da release):

- **Windows:** `TeoCode.exe` de dois cliques + `Teo-Windows.zip` (`.bat` + `.pyz`);
- **Arch Linux:** `TeoCode-Arch.pkg.tar.zst` (instalável com `pacman -U`; fonte em `pacotes/arch/`);
- **Ubuntu/Mint:** `TeoCode-Ubuntu-Mint.deb` (`sudo dpkg -i ...`);
- **macOS:** `TeoCode-macOS.zip` com o `TeoCode.app` (descompacte e dê dois cliques);
- **Linux genérico:** o executável único `TeoCode` (zipapp).

Tudo é gerado por `python3 criar_executaveis.py`. Nenhum comando ou sintaxe mudou (142 no núcleo).

## Novidades da v1.2.2 — executáveis Windows de verdade

- **`TeoCode.exe` anexado à release** — executável Windows
  x86-64 de arquivo único (PyInstaller): dois cliques e o TEO CODE abre,
  sem precisar instalar nada. Corrigido o empacotamento do tkinter/Tcl no exe
  e o modo `--teo-run` do executável.

## Novidades da v1.2.1 — Téo em todo lugar

- **Windows:** pacote `Teo-Windows.zip` na release — `TeoCode.bat` de dois
  cliques + o `.pyz` (requer só o Python instalado).
- `criar_executaveis.py` agora gera também o pacote Windows de uma vez.

## Novidades da v1.2.0

- **Reorganização e foco no núcleo:** repositório mais enxuto e direto —
  documentação só em `docs/`, exemplos só em `exemplos/`, e o conjunto de
  comandos enxutado para **142** (só o núcleo direto ao ponto: terminal, web
  full-stack, GUI, automação e banco de dados).
- A suíte de testes (`tests/`, 43 testes) continua cobrindo cada categoria
  que resta — o que ficou, está testado.

## Novidades da v1.1.2 — executáveis únicos

- **`dist/TeoCode`** — o TEO CODE completo (editor + interpretador Téo
  embutido) num **único executável**: rode `./dist/TeoCode` e ele abre a IDE;
  o botão Rodar executa os programas pelo próprio executável.
- Ele é gerado por `python3 criar_executaveis.py` (zipapp de arquivo
  único, só stdlib) e está **anexado a esta release** para baixar e rodar.

## Novidades da v1.1.1 — estabilização

- **Suíte de testes automatizados** (`tests/`, `unittest` da stdlib):
  `python3 -m unittest discover -s tests` roda 41 testes por categoria
  (núcleo, fluxo, texto/listas, arquivos/banco, web/`--checar`, CLI e IoT)
  para pegar regressão antes de release.
- **Repo limpo:** documentação só em `docs/`, exemplos só em `exemplos/`.
- **3 Tutoriais de 2 Minutos** no blog, antes da lista de comandos.

## Novidades da v1.0.3

- **`var:` com três formas de atribuir** (sugestão da comunidade no Diolinux
  Plus — consistência semântica dos operadores): além de
  `var: nome = valor`, agora também valem `var: nome <- valor`
  (`<-` como sinônimo de `=`) e **`var: valor -> nome`** — a forma invertida,
  consistente com `ler: ... -> nome`. As três funcionam com `variavel:`,
  no `--checar` e no TEO CODE. Programas da v1.0.2 continuam rodando igual.

## Novidades da v1.0.2

- **`python teo.py --checar arquivo.teo`** — analisa a sintaxe sem executar e
  aponta cada problema com a linha: bloco aberto (`se:`, `rep:`, `func:`,
  `front:`, `back:`, `assinc:`, `tentar:`...) sem o `fim`, aspas não fechadas
  e comandos desconhecidos.
- **"Você quis dizer...?"** — erro de digitação num comando (ex.: `ecs:`)
  agora vem com sugestão do comando certo, tanto no `--checar` quanto ao rodar.
- **Busca no blog** — a lista de comandos do site filtra em tempo real
  enquanto você digita (agora ignorando acentos e escondendo categorias vazias).
- Compatível com a v1.0.1: programas antigos continuam rodando igual.

Uma linguagem de programação **direta, sem excesso de parênteses ou burocracia**:

```teo
esc: "Olá, mundo!"
```

Cada comando é `comando: argumento`, e uma única linguagem cobre **automação,
bots, web full-stack, GUI e administração Linux (LotL)** num arquivo
`.teo` legível — de um script de terminal a um site com backend, um banco de
dados e um Battle Royale.

## Filosofia

- **Zero burocracia:** sem imports manuais, sem dezenas de linhas de configuração
- **Comentários naturais:** linha que não é comando válido é simplesmente ignorada (sem `#`, sem `//`)
- **Uma linguagem para tudo:** terminal, arquivos, SQLite, HTTP, GUI Tkinter,
  automação de desktop, Telegram/Discord e auditoria de sistema
- **Bilíngue por natureza:** os comandos são palavras curtas em português —
  porque programar deve ser tão natural quanto falar

## Créditos e transparência

A Téo foi **idealizada e projetada por um desenvolvedor brasileiro de 12 anos
rodando Arch Linux**, e desenvolvida com o auxílio de inteligência artificial
(**OpenCode**), usando **Python como motor de interpretação** (o interpretador
é escrito em Python puro, só com a biblioteca padrão, e roda sobre ele).

## Instalação e uso

### Linux (Arch e derivados)

> 📦 Sem clonar nada? Baixe o `.zip`/`.tar.gz` da [última release](https://github.com/kakaroto757/teo-lang/releases/latest) e descompacte.

```bash
git clone https://github.com/kakaroto757/teo-lang.git
cd teo-lang
./instalar_linux.sh            # instala Python + opcionais na sua distro
python3 teo.py exemplos/debug.teo
```

Opcionais (só para os comandos que pedirem), no Arch:

```bash
sudo pacman -S tk python-pillow mpv libnotify xdotool scrot   # GUI, som, notificações, automação
```

### Windows

1. Instale o Python do [python.org](https://www.python.org/downloads/)
   marcando **"Add python.exe to PATH"** e **"tcl/tk and Tk"**.
2. Dê dois cliques em **`instalar_windows.bat`**.
3. Rode: `python teo.py exemplos\debug.teo`

> O núcleo da Téo **não tem nenhuma dependência obrigatória** (só biblioteca
> padrão do Python, 3.10+). `requirements.txt` lista apenas os opcionais
> (Pillow para imagens na GUI).

### Pacotes prontos por sistema

Sem clonar nem instalar nada manualmente — baixe o pacote do seu sistema na
[última release](https://github.com/kakaroto757/teo-lang/releases/latest):

| Sistema | Arquivo | Instalar |
|---|---|---|
| Windows | `TeoCode.exe` / `Teo-Windows.zip` | dois cliques |
| Arch Linux | `TeoCode-Arch.pkg.tar.zst` | `sudo pacman -U TeoCode-Arch.pkg.tar.zst` |
| Ubuntu / Mint / Debian | `TeoCode-Ubuntu-Mint.deb` | `sudo dpkg -i TeoCode-Ubuntu-Mint.deb` |
| Fedora | `TeoCode-Fedora.rpm` | `sudo dnf install ./TeoCode-Fedora.rpm` |
| openSUSE | `TeoCode-openSUSE.rpm` | `sudo zypper install ./TeoCode-openSUSE.rpm` |
| Slackware | `TeoCode-Slackware.tgz` | `sudo installpkg TeoCode-Slackware.tgz` |
| NixOS | flake em `pacotes/nixos/` | `nix run github:kakaroto757/teo-lang#teo-code` |
| Gentoo | ebuild em `pacotes/gentoo/` | copiar p/ overlay + `emerge teo-lang` |
| macOS | `TeoCode-macOS.zip` | descompactar e abrir o `TeoCode.app` |
| Linux genérico | `TeoCode` | `./TeoCode` (só requer Python 3.10+) |

Todos gerados por `python3 criar_executaveis.py` a partir deste repo.

### Rodar scripts

```bash
python teo.py meu_programa.teo                 # executa
python teo.py --checar meu_programa.teo        # só analisa a sintaxe (sem executar): blocos sem 'fim', aspas e comandos desconhecidos, com sugestão
python teo.py --depurar meu_programa.teo       # depurador no terminal (breakpoints, variáveis)
python teo.py --build meu_programa.teo         # gera executável único em dist/
```

### TEO CODE (editor)

```bash
python teo_code.py
```

Editor dedicado em Tkinter (tema VS Code escuro) com: barra de ferramentas
(Novo/Abrir/Salvar/**Rodar F5**), explorador de `.teo`/`.md`, destaque de
sintaxe por categoria, **painel de comandos** com busca (clique duplo insere
o snippet), previsão fantasma (ghost text) estilo VS Code, suporte a
arquivos **Python** (destaque de sintaxe, ghost text de palavras-chave e
F5 roda o `.py` direto — dá para mexer no próprio TEO CODE/`teo.py` por
dentro dele), terminal
integrado para `ler:`/`ocu:` e o **Modo Hacker** (`F12` ou botão na barra) com console híbrido Téo+bash.

## Exemplos rápidos

### Um site em 3 linhas

```teo
site: "Meu Site"
front:
    esc: "mi bombo"
fim
```

```bash
python teo.py meu_site.teo   # sobe o servidor e abre http://localhost:8080
```

### Automação/auditoria

```teo
sistema: -> info
portas: -> abertas
esc: info
para_cada: linha em abertas
    esc: linha
fim
```

### Console hacker interativo (terminal)

```bash
python teo.py --repl   # Téo + bash na mesma sessão; 'ajuda' lista os comandos
```

## Referência de comandos (123)

Documentação completa em [`docs/DOCS_TEO.md`](docs/DOCS_TEO.md) (e a versão
web em `docs/DOCS_TEO.html`, gerada por `gerar_doc_web.py`):

| Categoria | Qtde | Destaques |
|---|---|---|
| Núcleo e Memória | 1 | `var:` + `{variavel}`, `->`, `<-` |
| Controle de Fluxo e Funções | 13 | `se:`, `rep:`, `func:`, `para_cada:`, `tentar:`, `assinc:` |
| Terminal, Entrada e Tempo | 9 | `esc:`, `ler:`, `ocu:`, `esp:`, `ale:`, `horas:`, `data:` |
| Matemática | 1 | `calc:` seguro |
| Banco de Dados SQLite | 3 | `banco:`, `gravar:`, `buscar:` |
| Criptografia e Texto | 14 | `crip:`, `juntar:`, `filtrar`, maiúsculas, `fatiar:`... |
| Arquivos e Sistema | 6 | `sal:`, `abr:`, `apa:`, `not:`, `som:`, `sys:` |
| Servidor & Backend ("PHP do Téo") | 6 | `servidor:`, `rota:`, `param:`, `responder:`, `pagina:` |
| Web Full-Stack | 15 | `site:`, `front:`, `back:`, `campo:`, `botao:`... |
| GUI Desktop | 4 | `esc jan:`, `sty:`, `img:`, `bot:` |
| Automação e Bots | 11 | `mov:`, `dig:`, `cap:`, `cada:`, `whk:`, `bot_tel:` |
| Metaprogramação | 6 | `macro:`, `exec:`, `importar:`, `rodar:`, `criar_prog:` |
| Admin & LotL (Bash) | 17 | `processos:`, `portas:`, `rede_scan:`, `pipe:` |

## Estrutura do repositório

```
teo.py / mod_ui.py / mod_serv.py / mod_auto.py / mod_debug.py  # interpretador
teo_code.py                 # TEO CODE (editor)
docs/PORTABILIDADE.md       # guia Linux/Windows + instaladores
exemplos/                   # scripts .teo prontos para testar
docs/                       # documentação completa (123 comandos)
vscode-teo/                 # extensão de VS Code (syntax, snippets, run/debug)
imagens/                    # capturas de tela (print do TEO CODE)
```

## Segurança e ética (LotL)

Os comandos de administração e varredura (`processos:`, `rede_scan:`,
`varrer_portas:`...) são ferramentas de **administração de
sistemas próprios, auditoria autorizada e estudo**. Use-as apenas em
máquinas e redes suas ou com permissão explícita do responsável — nunca
contra sistemas de terceiros sem autorização.

## Licença

MIT — veja [`LICENSE`](LICENSE).
