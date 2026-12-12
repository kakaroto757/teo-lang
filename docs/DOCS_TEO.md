# Téo v1.0.1 — Documentação Técnica Oficial

> Linguagem de programação modular interpretada em Python, feita para ser curta: `comando: argumento`.
> Arquivo oficial: `~/teo/docs/DOCS_TEO.md` · Motor: `~/teo/teo.py` · IDE: `~/teo/teo_code.py`

## Sumário

- [Parte 1: Sobre a Téo](#parte-1-sobre-a-téo-visão-geral-e-arquitetura)
  - [Arquitetura e Execução](#1-arquitetura-e-execução)
  - [Escalabilidade e Desempenho](#2-escalabilidade-e-desempenho)
  - [Vantagens e Ecossistema](#3-vantagens-e-ecossistema)
  - [Recursos Oficiais](#4-recursos-oficiais)
- [Parte 2: Biblioteca Padrão](#parte-2-biblioteca-padrão-catálogo-completo-por-tipo-de-comando)
  - [1. Núcleo e Memória](#1-núcleo-e-memória)
  - [2. Controle de Fluxo e Funções](#2-controle-de-fluxo-e-funções)
  - [3. Terminal, Entrada e Tempo](#3-terminal-entrada-e-tempo)
  - [4. Banco de Dados Nativo (SQLite)](#4-banco-de-dados-nativo-sqlite)
  - [5. Criptografia e Texto](#5-criptografia-e-texto)
  - [6. Arquivos e Sistema Operacional (Arch Linux)](#6-arquivos-e-sistema-operacional-arch-linux)
  - [7. Web Full-Stack e Servidores HTTP](#7-web-full-stack-e-servidores-http)
  - [8. Interface Gráfica Desktop (GUI)](#8-interface-gráfica-desktop-gui)
  - [9. Automação de Desktop e Bots](#9-automação-de-desktop-e-bots)
  - [10. Metaprogramação e Histórico](#10-metaprogramação-e-histórico)

---

# PARTE 1: SOBRE A TÉO (VISÃO GERAL E ARQUITETURA)

A Téo é uma linguagem de programação de **tipagem dinâmica e flexível**, **multiparadigma**
(imperativa, orientada a fluxo direto, orientada a eventos web/UI e com suporte a
metaprogramação), projetada para eliminar a burocracia sintática e permitir criar aplicações
completas — de scripts de terminal e automações a servidores web full-stack, bancos de dados
e integrações 3D — em um único arquivo `.teo`.

Regra de ouro da linguagem: **zero burocracia**. Toda tarefa é expressa como
`comando: argumento`, sem imports manuais e sem dezenas de linhas de configuração.

```teo
var: criador = "Davi"
esc: "Linguagem criada por {criador}!"
```

## 1. Arquitetura e Execução

- **Como o código roda:** a Téo é interpretada linha a linha por um motor modular escrito em
  Python (`teo.py` + `mod_ui.py`, `mod_serv.py`, `mod_auto.py`, `mod_debug.py`), garantindo
  inicialização instantânea, sem etapa de compilação, portabilidade total em ambientes
  Linux/Arch e execução imediata via IDE dedicada (**Téo Code**, `teo_code.py`).
- **Modelo de concorrência e I/O:** **síncrona por padrão** nas operações de linha de comando
  e banco de dados (um comando termina antes do próximo começar), mas **bisíncrona**:
  os comandos `assinc:`/`sinc:` permitem rodar qualquer comando ou bloco em segundo plano
  (`threading`), e `termine:` espera todas as tarefas pendentes. Servidores HTTP são
  não-bloqueantes por requisição (`ThreadingHTTPServer`), tarefas agendadas (`cada:`) e
  reprodução de mídia (`som:`) rodam em threads/processos separados, e bots fazem polling
  (`bot_tel:`).
- **Gerenciamento de memória:** automático, via tabela de símbolos em memória (dicionário de
  escopo global compartilhado por todas as funções) e histórico de execução (`remet`),
  apoiado pelo coletor de lixo (garbage collector) nativo do runtime Python.

## 2. Escalabilidade e Desempenho

- **Uso de recursos:** baixíssimo consumo de memória em repouso, delegando operações pesadas
  para bibliotecas nativas em C do sistema — `SQLite` para banco de dados, `hashlib` para
  SHA-256, `Tkinter/Pillow` para renderização gráfica e `xdotool`/`scrot` para automação
  do sistema operacional.
- **Segurança e previsibilidade:** igualdade flexível inteligente (`1234 == "1234"` vale
  como verdadeiro), comentários naturais seguros (qualquer linha não reconhecida como
  comando válido é ignorada sem quebrar o fluxo), criptografia nativa (`crip:`) e defesa
  ativa de rede com bloqueio de IP (`bloq:`).

## 3. Vantagens e Ecossistema

- **Sintaxe e produtividade:** sintaxe ultra-compacta baseada em `comando: argumento`,
  operadores visuais de fluxo (`->` e `<-`), interpolação de variáveis em strings
  (`{variavel}`), encadeamento de comandos na mesma linha (*inline*) e memória automática
  de comandos anteriores (`remet`).
- **Sistema de módulos:** modularização nativa baseada em arquivos `.teo` através do comando
  `rodar: "arquivo.teo"`, além de expansão léxica em tempo de execução com `macro:` e `exec:`.
- **Biblioteca padrão (Standard Library):** já vem equipada nativamente com módulos
  integrados para terminal, SQLite, criptografia SHA-256, manipulação de arquivos, servidor
  HTTP full-stack (`front:`/`back:`), GUI desktop, bots (Discord/Telegram) e automação de
  desktop.

## 4. Recursos Oficiais

- **Site e documentação:** `~/teo/docs/DOCS_TEO.md` (Documentação Local Oficial)
- **Repositório oficial:** estrutura pronta para publicação no GitHub (`github.com/<seu-usuario>/teo-lang`)
- **IDE e executor:** Téo Code (`teo_code.py`) e motor `teo` (`~/teo/teo.py`)
- **Suporte a Python no TEO CODE:** o explorador lista `.py`, com destaque de sintaxe Python (palavras-chave, strings, comentários), ghost text de palavras-chave/builtins e F5 executando o `.py` direto no terminal integrado — dá para editar e testar o próprio `teo.py`/`teo_code.py` por dentro do editor.
- **Portabilidade Linux/Windows:** instaladores `instalar_linux.sh` (detecta pacman/apt/dnf/zypper/xbps/apk e usa os nomes de pacote de cada distro) e `instalar_windows.bat` (aceita o lançador `py` ou `python`), terminal do Téo Code por pipes no Windows, áudio/notificação nativos por sistema e `--build` multiplataforma (zipapp no Linux; `.exe` via PyInstaller ou `.pyz`+`.bat` no Windows). Detalhes em `docs/PORTABILIDADE.md`.

```bash
python ~/teo/teo.py arquivo.teo          # roda direto
python ~/teo/teo.py --depurar arquivo.teo # depurador de terminal
python ~/teo/teo_code.py                  # abre a IDE
```

### Pacotes prontos por sistema (v1.3.x)

Baixe o arquivo da sua distro na [página de releases](https://github.com/kakaroto757/teo-lang/releases)
(todos gerados por `python3 criar_executaveis.py`; fontes em `pacotes/`):

| Sistema | Arquivo | Como instalar |
|---|---|---|
| Windows | `TeoCode.exe` (ou `Teo-Windows.zip`) | dois cliques no `.exe` |
| Arch Linux | `TeoCode-Arch.pkg.tar.zst` | `sudo pacman -U TeoCode-Arch.pkg.tar.zst` |
| Ubuntu / Mint / Debian | `TeoCode-Ubuntu-Mint.deb` | `sudo dpkg -i TeoCode-Ubuntu-Mint.deb` |
| Fedora | `TeoCode-Fedora.rpm` | `sudo dnf install ./TeoCode-Fedora.rpm` |
| openSUSE | `TeoCode-openSUSE.rpm` | `sudo zypper install ./TeoCode-openSUSE.rpm` |
| Slackware | `TeoCode-Slackware.tgz` | `sudo installpkg TeoCode-Slackware.tgz` |
| NixOS | flake em `pacotes/nixos/` | `nix run github:kakaroto757/teo-lang#teo-code` |
| Gentoo | ebuild em `pacotes/gentoo/` | copiar para um overlay e `emerge teo-lang` |
| macOS | `TeoCode-macOS.zip` | descompactar e abrir o `TeoCode.app` (1ª vez: botão direito → Abrir) |
| Linux genérico | `TeoCode` | `./TeoCode` (requer só Python 3.10+) |

Todos instalam o mesmo conteúdo: comando `teocode` + módulos em
`/usr/lib/teo-lang/` + atalho no menu de aplicativos.

---

# PARTE 2: BIBLIOTECA PADRÃO (CATÁLOGO COMPLETO POR TIPO DE COMANDO)

Cada comando tem uma ficha com três campos: **O que faz**, **Como usar**, **Onde usar**.

## 1. Núcleo e Memória

### `var:`
- **O que faz:** cria ou atualiza uma variável (texto, número, lista ou resultado de expressão/inline).
- **Como usar:** três formas equivalentes (desde a v1.0.3): `var: nome = valor` — ex.: `var: idade = 19`; `var: nome <- valor` (`<-` como sinônimo de `=`); e `var: valor -> nome` (invertida, consistente com `ler: ... -> nome` — ex.: `var: 19 -> idade`)
- **Onde usar:** qualquer lugar; variáveis são globais e compartilhadas por funções, `exec:` e `rodar:`.

### `{variavel}` (interpolação)
- **O que faz:** dentro de uma string `"..."`, troca `{nome}` pelo valor atual da variável.
- **Como usar:** `esc: "Olá, {nome}!"` — aceita também remet: `"{ocu: s1 remet}"`.
- **Onde usar:** qualquer comando que receba texto (`esc:`, `not:`, `sal:`, `responder:`, `titulo:`...).

### `->` (operador de fluxo de saída)
- **O que faz:** envia um valor para uma variável de destino ou marca a função chamada por um botão/botão web.
- **Como usar:** `ler: "Nome: " -> nome` · `ale: 1..100 -> codigo`
- **Onde usar:** terminal, banco de dados, web (`campo:`/`botao:`), bots (`resp:`).

### `<-` (operador de fluxo de entrada)
- **O que faz:** grava um valor em um destino (arquivo, banco de dados ou sessão).
- **Como usar:** `sal: "log.txt" <- texto` · `gravar: "usuarios", user <- hash`
- **Onde usar:** arquivos, SQLite, sessões web (`ses:`), webhooks (`whk:`).

### Comentários naturais
- **O que faz:** qualquer linha sem comando válido, sem `fim` e sem nome de função já definida é ignorada como comentário (não usa `#` nem `//`).
- **Como usar:** escreva texto livre em qualquer linha.
- **Onde usar:** documentação inline em qualquer arquivo `.teo`.

## 2. Controle de Fluxo e Funções

### `se:`
- **O que faz:** inicia bloco condicional; a condição aceita comparações flexíveis (`1234 == "1234"`), `contem(...)` e referências `remet`.
- **Como usar:**
  ```teo
  se: senha == "1234"
      esc: "liberado"
  fim
  ```
- **Onde usar:** terminal, `back:` de sites, automações e bots.

### `senao:`
- **O que faz:** bloco alternativo executado quando o `se:` anterior é falso.
- **Como usar:**
  ```teo
  se: x > 10
      esc: "maior"
  senao:
      esc: "menor ou igual"
  fim
  ```
- **Onde usar:** junto com `se:` em qualquer contexto.

### `rep:` (contagem e enquanto)
- **O que faz:** repete o bloco N vezes ou enquanto uma condição for verdadeira.
- **Como usar:** `rep: 3 ... fim` ou `rep: enquanto tentativas < 3 ... fim`
- **Onde usar:** loops de terminal, automação e servidores.

### `func:`
- **O que faz:** define uma função reutilizável, sem parâmetros formais; usa as variáveis globais.
- **Como usar:**
  ```teo
  func: saudar
      esc: "olá"
  fim
  saudar
  ```
- **Onde usar:** base de botões (`bot:`/`botao:`), rotas `api:`, bots Telegram (`resp:`) e `cada:`.

### `fim`
- **O que faz:** fecha qualquer bloco aberto (`se:`, `senao:`, `rep:`, `func:`, `front:`, `back:`, `assinc:`...).
- **Como usar:** palavra sozinha na linha.
- **Onde usar:** fim de todos os blocos.

### `se acertar:` / `se errar:`
- **O que faz:** executa uma linha ou bloco conforme o resultado do **último** `se:` avaliado.
- **Como usar:** `se acertar: esc: "ok"` ou em bloco até `fim`.
- **Onde usar:** fluxos de login/validação logo após um `se:` (ex.: `exemplos/login.teo`).

### `assinc:` / `sinc:` / `termine:` (bisíncrono)
- **O que faz:** `assinc:` roda o comando ou bloco em segundo plano (thread) sem travar o programa; `sinc:` força o modo síncrono explícito; `termine:` espera todas as tarefas `assinc:` pendentes.
- **Como usar:** `assinc: esp: 2` ou bloco `assinc: ... fim`; ao final, `termine:`
- **Onde usar:** esperas, downloads e tarefas demoradas sem bloquear o fluxo principal.

## 3. Terminal, Entrada e Tempo

### `esc:`
- **O que faz:** versão curta do print — escreve o valor no terminal.
- **Como usar:** `esc: "texto"` ou `esc: variavel`
- **Onde usar:** terminal; no `front:` de um site vira parágrafo `<p>`.

### `esc tel:`
- **O que faz:** escreve no terminal (mesmo efeito do `esc:`).
- **Como usar:** `esc tel: "bem vindo {user}!"`
- **Onde usar:** terminal e logs do servidor no `back:`.

### `ler:`
- **O que faz:** lê uma linha digitada do teclado e guarda na variável.
- **Como usar:** `ler: "Nome: " -> nome`
- **Onde usar:** programas interativos de terminal.

### `ocu:`
- **O que faz:** lê uma senha oculta (nada é exibido ao digitar) via `getpass`.
- **Como usar:** `ocu: "Senha: " -> senha`
- **Onde usar:** logins e cadastros no terminal.

### `lim:`
- **O que faz:** limpa a tela do terminal.
- **Como usar:** `lim:`
- **Onde usar:** abertura de programas interativos de terminal.

### `esp:`
- **O que faz:** pausa o programa por X segundos.
- **Como usar:** `esp: 2`
- **Onde usar:** qualquer contexto síncrono (`assinc: esp: ...` pausa só a thread).

### `ale:`
- **O que faz:** sorteia um número inteiro aleatório no intervalo informado.
- **Como usar:** `ale: 1000..9999 -> codigo` ou inline `esc: ale: 1..100`
- **Onde usar:** códigos de verificação e sorteios.

### `horas:`
- **O que faz:** mostra a hora atual; com formato customizado (`%H:%M:%S` etc.) ou guardando em variável. No `front:` vira relógio ao vivo no navegador.
- **Como usar:** `horas:` · `horas: "%H:%M"` · `horas: -> agora`
- **Onde usar:** terminal, `back:` (hora do servidor via `responder:`) e `front:` (relógio JS).

### `data:`
- **O que faz:** mostra/guarda a data atual (padrão `dd/mm/aaaa`, formato `%d/%m/%Y`).
- **Como usar:** `data:` · `data: -> hoje` · `data: "%Y-%m-%d" -> iso`
- **Onde usar:** logs, registros com carimbo de data, telas web.

### `true` / `false` (literais)
- **O que faz:** valores booleanos; os apelidos `verdadeiro`/`falso` também valem.
- **Como usar:** `var: ligado = true` · `se: ligado == true`
- **Onde usar:** variáveis, condições e retorno de comandos em qualquer contexto.

## 4. Banco de Dados Nativo (SQLite)

### `banco:`
- **O que faz:** abre (ou cria) um banco SQLite no arquivo indicado.
- **Como usar:** `banco: "davi.db"`
- **Onde usar:** antes de `gravar:`/`buscar:`, em terminal e no `back:` de sites.

### `gravar:`
- **O que faz:** cria a tabela (`chave TEXT PRIMARY KEY, valor TEXT`) se não existir e salva/atualiza o registro. Aceita inline: `gravar: "usuarios", user <- crip: s_cad`
- **Como usar:** `gravar: "tabela", chave <- valor`
- **Onde usar:** cadastros e configurações persistentes.

### `buscar:`
- **O que faz:** busca o valor da chave na tabela e guarda na variável (`""` se não existir). Aceita inline: `buscar: "usuarios", "davi"`
- **Como usar:** `buscar: "usuarios", user -> hash_salvo`
- **Onde usar:** login, recuperação de configurações, memória entre sessões.

## 5. Criptografia e Texto

### `crip:`
- **O que faz:** gera o hash SHA-256 irreversível do texto/senha.
- **Como usar:** `crip: senha -> hash` ou inline `esc: crip: "1234"`
- **Onde usar:** senhas em banco de dados (nunca grave senha pura), tokens e checksums.

### `juntar:`
- **O que faz:** concatena duas ou mais partes separadas por vírgula.
- **Como usar:** `juntar: "a", nome, "!" -> frase`
- **Onde usar:** montar textos, URLs, mensagens e caminhos de arquivo.

### `contem:`
- **O que faz:** verifica se um texto contém uma substring; imprime `verdadeiro`/`falso`, e dentro de `se:` funciona como função booleana.
- **Como usar:** `contem: mensagem, "erro"` ou `se: contem(mensagem, "erro")`
- **Onde usar:** filtros de texto, checagem de respostas e logs.

### `maiusculo:` / `minusculo:`
- **O que faz:** converte o texto para maiúsculas/minúsculas; sem `->` imprime, com `->` guarda na variável. Também funciona inline.
- **Como usar:** `maiusculo: nome -> gritando` · `esc: minusculo: "ABC"`
- **Onde usar:** padronizar entradas do usuário, títulos e comparações sem diferenciar caixa.

### `tamanho:`
- **O que faz:** conta quantos caracteres (ou itens de uma lista) tem o valor; sem `->` imprime o número.
- **Como usar:** `tamanho: senha -> quantas` · `esc: tamanho: "abc"` → `3`
- **Onde usar:** validar tamanho de senhas/textos e limitar entradas.

### `dividir:`
- **O que faz:** quebra um texto num separador e guarda uma **lista** na variável; sem separador, quebra por espaços. Vírgulas dentro de aspas não separam os argumentos.
- **Como usar:** `dividir: "a,b,c", "," -> partes` · `dividir: frase -> palavras`
- **Onde usar:** processar listas CSV, comandos digitados e respostas longas.

### `substituir:`
- **O que faz:** troca todas as ocorrências de um trecho por outro no texto.
- **Como usar:** `substituir: texto, "erro", "ok" -> corrigido`
- **Onde usar:** limpar textos, trocar nomes/placeholders e gerar saídas formatadas.

### `fatiar:`
- **O que faz:** corta um trecho do texto (`inicio` até `fim`, igual ao Python; índices negativos contam do fim).
- **Como usar:** `fatiar: "abcdef", 1, 4 -> trecho` → `"bcd"`
- **Onde usar:** prefixos, códigos de verificação, máscaras e resumos.

### `trocar:` (apelido de `substituir:`)
- **O que faz:** substitui todas as ocorrências de um trecho por outro.
- **Como usar:** `trocar: texto, "erro", "ok" -> corrigido`
- **Onde usar:** limpar textos e trocar placeholders; mesmo comportamento de `substituir:`.

### `cortar:` (apelido de `dividir:`)
- **O que faz:** divide o texto pelo separador e guarda uma lista na variável.
- **Como usar:** `cortar: texto, "," -> partes`
- **Onde usar:** CSV, comandos digitados e respostas separadas; mesmo comportamento de `dividir:`.

### `maiuscula:` / `minuscula:` (apelidos de `maiusculo:`/`minusculo:`)
- **O que faz:** converte o texto inteiro para maiúsculas/minúsculas.
- **Como usar:** `maiuscula: nome -> gritando`
- **Onde usar:** padronizar entradas; mesmo comportamento de `maiusculo:`/`minusculo:`.

### `limpar_texto:`
- **O que faz:** remove espaços em branco extras das pontas do texto (`.strip()` do Python).
- **Como usar:** `limpar_texto: entrada -> entrada_limpa`
- **Onde usar:** entradas de `ler:`/`web:` antes de comparar ou salvar.

### `calc:`
- **O que faz:** avalia expressão matemática com soma, subtração, multiplicação, divisão, divisão inteira (`//`), resto (`%`), potência (`**` ou `^`), parênteses e funções `raiz(x)`, `arredondar(x)`, `abs(x)` — de forma segura (whitelist via AST, sem execução arbitrária), trocando nomes de variáveis pelos valores numéricos.
- **Como usar:** `calc: (preco - desconto) / 2 -> metade` · com variáveis: `calc: 2 + yu -> r` e `calc: yu + ziu -> r` (espaços opcionais: `2+yu` também vale) · inline: `esc: calc: 10 + 5 * 2` · em condição: `se: calc: preco - desconto > 0`. Dentro de um texto entre aspas só `{variavel}` interpola — comando inline vai fora das aspas (`esc: calc: ...`)
- **Onde usar:** contas em var/esc/se, preços e médias em qualquer contexto.

## 6. Arquivos e Sistema Operacional (Arch Linux)

### `sal:`
- **O que faz:** acrescenta uma linha ao arquivo (cria se não existir).
- **Como usar:** `sal: "log.txt" <- texto_ou_var`
- **Onde usar:** logs, registros de eventos e listas simples.

### `abr:`
- **O que faz:** lê o conteúdo inteiro do arquivo para a variável. Inline: `esc: abr: "dados.txt"`
- **Como usar:** `abr: "arquivo.txt" -> conteudo`
- **Onde usar:** carregar textos/configurações; caminhos relativos ficam ao lado do `.teo`.

### `apa:`
- **O que faz:** apaga o arquivo do disco (não reclama se ele não existir).
- **Como usar:** `apa: "velho.txt"`
- **Onde usar:** limpeza temporária e reinício de logs.

### `not:`
- **O que faz:** envia notificação pop-up nativa do Linux (`notify-send`).
- **Como usar:** `not: "Alerta: servidor caiu"`
- **Onde usar:** alertas de automações e programas em segundo plano.

### `som:`
- **O que faz:** toca áudio em segundo plano sem travar o programa, via player do sistema (`mpv`, `ffplay`, `paplay`, `aplay` no Linux; `winsound`/MCI no Windows).
- **Como usar:** `som: "alarme.mp3"`
- **Onde usar:** alarmes, sons de UI e efeitos sonoros.

### `sys:`
- **O que faz:** executa qualquer comando direto no shell do Linux.
- **Como usar:** `sys: "ls -la"`
- **Onde usar:** automação de sistema, pacotes do Arch, scripts externos.

## 7. Web Full-Stack e Servidores HTTP

### `site:`
- **O que faz:** diretiva de topo que ativa o **modo Web Full-Stack**: compila o `front:` para HTML/CSS, sobe o servidor e abre o navegador. Porta padrão `8080`.
- **Como usar:** `site: "Nome do Site" porta=8080`
- **Onde usar:** primeira linha de um arquivo de site (`.teo` completo).

### `front:`
- **O que faz:** bloco da interface visual da página; vira HTML com tema escuro limpo.
- **Como usar:**
  ```teo
  front:
      titulo: "Olá"
  fim
  ```
- **Onde usar:** telas de site (comandos: `titulo:`, `texto:`, `campo:`, `botao:`, `img:`, `sty:`, `esc:`, `bot:`, `horas:`).

### `back:`
- **O que faz:** bloco da lógica do servidor; as `func:` dentro dele respondem aos botões do `front:` e às rotas `api:`.
- **Como usar:** comandos normais do Téo + `responder:`.
- **Onde usar:** login, banco de dados, regras de negócio do servidor.

### `titulo:`
- **O que faz:** gera um `<h1>` na página.
- **Como usar:** `titulo: "Bem-vindo"`
- **Onde usar:** dentro do `front:`.

### `texto:`
- **O que faz:** gera um parágrafo `<p>` na página.
- **Como usar:** `texto: "Descrição do site"`
- **Onde usar:** dentro do `front:`.

### `campo:`
- **O que faz:** cria um `<input>`; se o texto tiver "senha", vira `type="password"` automaticamente.
- **Como usar:** `campo: "Senha" -> senha`
- **Onde usar:** formulários do `front:` (os valores são enviados por `fetch()` POST).

### `botao:`
- **O que faz:** cria um `<button>` que envia os valores de todos os `campo:` (fetch POST) para `/api/<funcao>` e mostra a resposta na tela sem recarregar.
- **Como usar:** `botao: "Entrar" -> entrar`
- **Onde usar:** dentro do `front:`, chamando uma função do `back:`.

### `responder:`
- **O que faz:** devolve a resposta ao navegador — no modo `site:` como JSON `{"resposta": ...}`; em rota de backend, detectando automaticamente HTML ou JSON e configurando o `Content-Type` certo.
- **Como usar:** `responder: "Acesso liberado!"` ou `responder: variavel`
- **Onde usar:** dentro de funções do `back:` chamadas por `botao:`/`api:`.

### `html:`
- **O que faz:** insere HTML puro (sem escapar e sem interpolar) na página gerada — usado para navegação, âncoras, `<pre>` de código e estilos extras.
- **Como usar:** `html: <nav><a href="#secao">Seção</a></nav>`
- **Onde usar:** somente dentro do `front:`; fora dele gera erro avisando o contexto certo.

### `servidor:`
- **O que faz:** inicia o servidor web na porta escolhida e mantém escutando requisições (o "PHP do Téo"); é o alias completo do `serv:`.
- **Como usar:** `servidor: 8080`
- **Onde usar:** sites dinâmicos e APIs REST em `.teo`, junto com `rota:`/`param:`/`pagina:`.

### `param:`
- **O que faz:** captura um parâmetro da requisição atual (query string `?nome=Teo`, formulário ou JSON POST) e guarda na variável.
- **Como usar:** `param: "nome" -> nome`
- **Onde usar:** dentro das funções ligadas por `rota:` em servidor web.

### `pagina:`
- **O que faz:** carrega um arquivo HTML externo e devolve o conteúdo com todas as variáveis `{variavel}` substituídas (mecanismo de templates nativo).
- **Como usar:** `pagina: "index.html"`
- **Onde usar:** dentro de funções de rota do servidor web (o caminho é relativo ao `.teo`).

### `serv:`
- **O que faz:** inicia um servidor web simples na porta escolhida (modo clássico, sem telas automáticas).
- **Como usar:** `serv: 8080`
- **Onde usar:** servidores manuais com `rota:`/`rota_arq:`/`api:`.

### `rota:`
- **O que faz:** com texto, define a resposta HTML fixa do caminho; com o nome de uma `func:`, liga a URL (GET e POST) à função do backend, que responde com `responder:`/`pagina:`.
- **Como usar:** `rota: "/" -> "<h1>Online!</h1>"` ou `rota: "/perfil" -> func_perfil`
- **Onde usar:** junto com `serv:`/`servidor:` (antes ou depois da declaração).

### `rota_arq:`
- **O que faz:** serve um arquivo/imagem do disco num caminho do navegador.
- **Como usar:** `rota_arq: "/foto" -> foto.png`
- **Onde usar:** imagens e arquivos estáticos de sites clássicos.

### `api:`
- **O que faz:** cria uma rota REST: recebe JSON via POST, executa a função Téo e devolve `{"resposta": ...}`.
- **Como usar:** `api: "/login" -> entrar`
- **Onde usar:** integrações externas, apps e o botão do `front:` sob caminho próprio.

### `red:`
- **O que faz:** redireciona o visitante (HTTP 302) para outro caminho/URL.
- **Como usar:** `red: "/nova_rota"`
- **Onde usar:** dentro de funções de API/`back:` após um login, por exemplo.

### `ses:`
- **O que faz:** salva/lê dados da sessão do visitante (cookie `teo_sessao`, só no servidor).
- **Como usar:** `ses: "usuario" <- user` grava · `ses: "usuario" -> quem` lê
- **Onde usar:** login persistente entre requisições no `back:`.

### `ip:`
- **O que faz:** captura o endereço IP do visitante atual.
- **Como usar:** `ip: -> visitante` ou inline `ip:`
- **Onde usar:** logs de acesso, auditoria e bloqueio no `back:`.

### `bloq:`
- **O que faz:** bloqueia um IP no servidor; requisições dele recebem HTTP 403 "Acesso Bloqueado".
- **Como usar:** `bloq: "203.0.113.10"` ou `bloq: visitante`
- **Onde usar:** defesa contra abuso em sites e APIs.

### `web:`
- **O que faz:** faz uma requisição HTTP GET e guarda a resposta (texto/JSON) na variável.
- **Como usar:** `web: "https://api.exemplo.com/dados" -> resposta`
- **Onde usar:** consumir APIs externas em terminal e no `back:`.

## 8. Interface Gráfica Desktop (GUI)

### `esc jan:`
- **O que faz:** escreve texto na janela gráfica (abre a janela automaticamente no primeiro comando visual).
- **Como usar:** `esc jan: "Bem-vindo"`
- **Onde usar:** programas de janela Tkinter.

### `sty:`
- **O que faz:** aplica estilo (cor, fundo, tamanho) ao próximo elemento visual ou ao fundo da janela; no `front:` vira CSS inline.
- **Como usar:** `sty: cor="branco", fundo="azul", tamanho=20`
- **Onde usar:** GUI desktop e páginas do `front:`.

### `posicao:` (abreviado `pos:`)
- **O que faz:** muda a posição/alinhamento do próximo elemento: `esquerda`, `centro`, `direita` (e, na GUI, `topo`, `base`, `meio`); no `front:` vira `text-align`.
- **Como usar:** `posicao: centro` ou `pos: direita`
- **Onde usar:** antes de `esc jan:`/`bot:`/`img:` na GUI e de `titulo:`/`texto:`/`botao:` no `front:`.

### `fonte:` (abreviado `fnt:`)
- **O que faz:** muda a fonte do próximo elemento (nome da família tipográfica); vale na GUI e no `front:` (`font-family`).
- **Como usar:** `fonte: "DejaVu Serif"` ou `fnt: "Arial"`
- **Onde usar:** antes do elemento que você quer estilizar, junto do `posicao:`/`formatar:`.

### `formatar:` (abreviado `fmt:`)
- **O que faz:** formatação completa do próximo elemento num comando só, com as mesmas chaves do `sty:` mais `posicao`, `fonte` e `estilo` (`negrito`/`italico`); no `front:` tudo vira CSS inline.
- **Como usar:** `formatar: posicao="centro", fonte="Arial", tamanho=18, estilo="negrito"` ou `fmt: posicao="direita"`
- **Onde usar:** GUI desktop e páginas do `front:`, no lugar de vários `posicao:`/`fonte:` separados.

### `img:`
- **O que faz:** exibe uma imagem na janela (PNG, JPG etc., via Pillow quando disponível); no `front:` serve o arquivo estático automaticamente.
- **Como usar:** `img: foto.png`
- **Onde usar:** janela desktop e páginas web.

### `bot:`
- **O que faz:** cria botão clicável que executa uma função Téo; no `front:` equivale ao `botao:` web.
- **Como usar:** `bot: "Dizer olá" -> saudar`
- **Onde usar:** janelas Tkinter e páginas do `front:`.

## 9. Automação de Desktop e Bots

### `mov:`
- **O que faz:** move o mouse para as coordenadas X, Y (via `pyautogui` ou `xdotool`).
- **Como usar:** `mov: 500, 300`
- **Onde usar:** automação de desktop no Arch Linux.

### `cli:`
- **O que faz:** clica com o botão esquerdo na posição indicada ou onde o mouse já está.
- **Como usar:** `cli: 500, 300` ou `cli: atual`
- **Onde usar:** automação de cliques (mouse/teclado).

### `dig:`
- **O que faz:** digita um texto automaticamente no teclado.
- **Como usar:** `dig: "Texto automático"`
- **Onde usar:** preencher formulários e automatizar digitação.

### `tec:`
- **O que faz:** pressiona uma tecla especial ou um atalho.
- **Como usar:** `tec: "enter"` · `tec: "ctrl+s"`
- **Onde usar:** atalhos de apps e confirmações automáticas.

### `cap:`
- **O que faz:** tira uma captura de tela e salva em PNG (`scrot`, `gnome-screenshot`, Pillow ou ImageMagick).
- **Como usar:** `cap: "print.png"`
- **Onde usar:** registros visuais de automações e testes.

### `nav:`
- **O que faz:** abre uma URL no navegador padrão do sistema.
- **Como usar:** `nav: "https://exemplo.com"`
- **Onde usar:** abrir páginas a partir de scripts e bots.

### `cada:`
- **O que faz:** executa a função Téo repetidamente a cada X segundos, em segundo plano, sem travar a execução principal ou o servidor.
- **Como usar:** `cada: 60 -> tarefa`
- **Onde usar:** monitoramento, lembretes, geração periódica de inimigos/itens e tarefas periódicas.

### `parar_cada:`
- **O que faz:** cancela o agendamento `cada:` de uma função (chamar `cada:` de novo para a mesma função também substitui o agendamento anterior).
- **Como usar:** `parar_cada: tarefa`
- **Onde usar:** ligar/desligar tarefas periódicas em tempo de execução (terminal e servidor).

### `whk:`
- **O que faz:** envia uma mensagem JSON via POST para um webhook (Discord, etc.).
- **Como usar:** `whk: "https://discord.com/api/webhooks/..." <- "Olá!"`
- **Onde usar:** alertas externos, logs de invasão e notificações remotas.

### `bot_tel:`
- **O que faz:** inicia o loop de escuta de mensagens do bot do Telegram (`getUpdates`, polling longo).
- **Como usar:** `bot_tel: "TOKEN_DO_BOT"`
- **Onde usar:** bots de Telegram escritos 100% em Téo.

### `resp:`
- **O que faz:** define a resposta do bot para um comando recebido: texto fixo ou nome de uma função.
- **Como usar:** `resp: "/oi" -> "Olá!"`
- **Onde usar:** junto com `bot_tel:`; respostas por função usam a variável `resposta`.

## 10. Metaprogramação e Histórico

### Comandos Inline Aninhados
- **O que faz:** um comando que gera valor pode ser usado direto como argumento de outro, na mesma linha, sem variável intermediária.
- **Como usar:** `esc: ale: 1..100` · `esc: crip: "1234"` · `esc: abr: "dados.txt"` · `esc: buscar: "usuarios", "davi"` · `var: x = ale: 1..10`
- **Onde usar:** qualquer argumento (inclusive dentro de condições, ex.: `se: ale: 5..5 == 5`).

### `remet`
- **O que faz:** busca o resultado de um comando anterior no histórico de execução — geral (último uso), por argumento/texto usado, ou por variável de destino.
- **Como usar:** `ocu: remet` · `ocu: "Senha: " remet` · `ocu: s1 remet` · `ocu: "Senha: " -> s1 remet` · dentro de interpolação: `"{ocu: s1 remet}"`
- **Onde usar:** condições (`se: ocu: "Senha: " remet == "1234"`), argumentos e strings, com os comandos `ocu:`, `ler:`, `ale:`, `buscar:`, `crip:`, `abr:`, `web:`, `ip:`, `horas:`, `data:` etc.

### `macro:`
- **O que faz:** cria um alias/comando novo em tempo de execução; toda linha que começa com o alias é substituída pelo comando base antes de executar.
- **Como usar:** `macro: "oi:" -> "esc tel "` e depois `oi: "Olá"`
- **Onde usar:** atalhos pessoais e expandir a sintaxe em tempo de execução (vale dali em diante no mesmo arquivo/bloco).

### `exec:`
- **O que faz:** interpreta e executa imediatamente um texto com código Téo no contexto atual, compartilhando variáveis e funções.
- **Como usar:** `exec: codigo` (variável com o código) ou `exec: "esc: \"oi\""`
- **Onde usar:** código gerado em tempo de execução, plugins e testes dinâmicos.

### `criar_prog:`
- **O que faz:** cria ou sobrescreve um arquivo `.teo` no disco com o conteúdo da string/variável.
- **Como usar:** `criar_prog: "gerado.teo" <- "esc: \"olá\""`
- **Onde usar:** geradores de código e scripts que produzem outros scripts.

### `rodar:`
- **O que faz:** lê e executa outro arquivo `.teo` dentro do interpretador atual (módulos), compartilhando variáveis e funções; caminhos relativos passam a valer a partir da pasta do arquivo rodado.
- **Como usar:** `rodar: "modulos/login.teo"`
- **Onde usar:** dividir projetos grandes em vários arquivos `.teo`.

### `importar:`
- **O que faz:** como o `rodar:`, mas cada arquivo é importado **uma única vez** por execução (proteção contra loops de importação); vale no `teo.py`.
- **Como usar:** `importar: "biblioteca.teo"`
- **Onde usar:** bibliotecas compartilhadas de `func:`/`var:` entre vários programas e módulos que se importam entre si.

### Compilador standalone (`--build`)
- **O que faz:** `python teo.py --build meu_app.teo [--saida=nome]` empacota o interpretador Téo + o script (e arquivos irmãos `.teo`/`.html`/`.png`/`.txt`/`.json`/`.wav`/`.mp3`/`.csv`) num **executável único** em `~/teo/dist/<nome>`, pronto para rodar como `./dist/<nome>` em qualquer máquina com Python 3.
- **Como usar:** botão **Gerar Executável** no Téo Code, ou a flag `--build` no terminal.
- **Executáveis dos apps (v1.2.2):** `python3 criar_executaveis.py` gera `dist/TeoCode` (TEO CODE + interpretador embutidos; o botão Rodar usa o modo interno `--teo-run`), `dist/TeoESP32` (ESP32 virtual) e o pacote Windows `dist/Teo-Windows.zip` (`.bat` de dois cliques + `.pyz`). Na release do GitHub também vão os `.exe` Windows x86-64 (`TeoCode.exe` janela GUI e `TeoESP32.exe` console, via PyInstaller — o tkinter/Tcl precisa ser coletado com `--collect-all tkinter` e `--add-data` das pastas `tcl8.6`/`tk8.6`, senão a GUI morre com "Can't find a usable init.tcl").
- **Onde usar:** distribuir um app Téo sem precisar instalar a linguagem.


### Nomes completos dos comandos (desabreviados)
Todo comando aceita também o **nome completo por extenso** — os dois jeitos rodam igual, inclusive no inline e no `remet` (programa antigo não quebra). No Téo Code o painel já mostra e insere a forma completa. São 135 nomes completos (todos os 127 comandos têm versão completa):

| Nome completo | Comando |
|---|---|
| `abra` | `abr:` |
| `adicionar` | `add:` |
| `agendamento` | `cron:` |
| `aleatorio` | `ale:` |
| `aleatório` | `ale:` |
| `altura do pulo` | `pulo:` |
| `ambiente` | `env:` |
| `apague` | `apa:` |
| `assincrono` | `assinc:` |
| `assíncrono` | `assinc:` |
| `atirar` | `tiro:` |
| `auditar a senha` | `auditar_senha:` |
| `banco_de_dados` | `banco:` |
| `bloqueie` | `bloq:` |
| `bot_telegram` | `bot_tel:` |
| `botao da janela` | `bot:` |
| `botao_web` | `botao:` |
| `buscar_arquivo` | `buscar_arq:` |
| `busque` | `buscar:` |
| `calcule` | `calc:` |
| `campo_de_texto` | `campo:` |
| `canalizar` | `pipe:` |
| `capture` | `cap:` |
| `caso_contrario` | `senao:` |
| `clique` | `cli:` |
| `codigo_html` | `html:` |
| `comando_novo` | `macro:` |
| `condicao` | `se:` |
| `condição` | `se:` |
| `contém` | `contem:` |
| `corte` | `cortar:` |
| `criar_programa` | `criar_prog:` |
| `criptografe` | `crip:` |
| `data_de_hoje` | `data:` |
| `digite` | `dig:` |
| `divida` | `dividir:` |
| `em_maiusculo` | `maiusculo:` |
| `em_minusculo` | `minusculo:` |
| `endereco_ip` | `ip:` |
| `enviar_resposta` | `responder:` |
| `escreva` | `esc:` |
| `escreva na janela` | `esc jan:` |
| `escreva no terminal` | `esc tel:` |
| `esperar_tudo` | `termine:` |
| `espere` | `esp:` |
| `estilo` | `sty:` |
| `executar` | `sys:` |
| `execute` | `exec:` |
| `extrair_coluna` | `coluna:` |
| `fatie` | `fatiar:` |
| `fechar` | `fim:` |
| `filtrar_linhas` | `filtrar:` |
| `forca da gravidade` | `gravidade:` |
| `frase_maiuscula` | `maiuscula:` |
| `frase_minuscula` | `minuscula:` |
| `frente` | `front:` |
| `funcao` | `func:` |
| `fundo` | `back:` |
| `função` | `func:` |
| `grave` | `gravar:` |
| `hash do arquivo` | `hash_arq:` |
| `imagem` | `img:` |
| `importe` | `importar:` |
| `info do host` | `info_host:` |
| `informacoes do sistema` | `sistema:` |
| `junte` | `juntar:` |
| `leia` | `ler:` |
| `ler_json` | `json_ler:` |
| `limpe` | `lim:` |
| `limpe_o_texto` | `limpar_texto:` |
| `mova` | `mov:` |
| `navegue` | `nav:` |
| `notifique` | `not:` |
| `nova_lista` | `lista:` |
| `oculto` | `ocu:` |
| `pagina_web` | `site:` |
| `para_cada_item` | `para_cada:` |
| `parametro` | `param:` |
| `pare de repetir` | `parar_cada:` |
| `parâmetro` | `param:` |
| `pegue` | `pegar:` |
| `permissao_publica` | `permissao_mundo:` |
| `permissões` | `permissoes:` |
| `personagem principal` | `jogador:` |
| `placar` | `hud:` |
| `pontos de vida` | `vida:` |
| `portas_abertas` | `portas:` |
| `pressione` | `tec:` |
| `processos_ativos` | `processos:` |
| `página` | `pagina:` |
| `quando_apertar` | `ao_apertar:` |
| `quando_colidir` | `ao_colidir:` |
| `quantidade_de_caracteres` | `tamanho:` |
| `que horas sao` | `horas:` |
| `redirecione` | `red:` |
| `repita` | `rep:` |
| `requisicao_web` | `web:` |
| `responda` | `resp:` |
| `rode` | `rodar:` |
| `rota_api` | `api:` |
| `rota_arquivo` | `rota_arq:` |
| `rota_do_site` | `rota:` |
| `salve` | `sal:` |
| `se der erro` | `se_falhar:` |
| `se_deu_certo` | `se acertar:` |
| `se_deu_errado` | `se errar:` |
| `sempre` | `cada:` |
| `senão` | `senao:` |
| `servidor_http` | `servidor:` |
| `servidor_web` | `serv:` |
| `serviços` | `servicos:` |
| `sessao` | `ses:` |
| `sessão` | `ses:` |
| `sincrono` | `sinc:` |
| `substitua` | `substituir:` |
| `surgir` | `spawn:` |
| `síncrono` | `sinc:` |
| `tente` | `tentar:` |
| `texto_da_pagina` | `texto:` |
| `tirar vida` | `dano:` |
| `titulo_principal` | `titulo:` |
| `tocar_som` | `som:` |
| `transportar` | `teleporte:` |
| `troque` | `trocar:` |
| `variavel` | `var:` |
| `varredura_rede` | `rede_scan:` |
| `varrer as portas` | `varrer_portas:` |
| `velocidade de movimento` | `velocidade:` |
| `vitoria` | `booyah:` |
| `webhook` | `whk:` |
| `zona_segura` | `zona:` |

### Arquivos complementares na mesma pasta (front/back separados)
Num site, você pode separar o `front:` num arquivo e o `back:` (funções que respondem) em **outro `.teo` na mesma pasta**: ao rodar o arquivo principal (com `site:`/`front:`/`back:`), o Téo carrega automaticamente os `.teo` irmãos da mesma pasta — as `func:` deles ficam disponíveis, o `front:` de um irmão é anexado ao da página e os `var:`/`back:` de topo rodam na subida. Arquivo em **outra pasta não** entra sozinho (para esses casos, `importar:`/`rodar:` explícitos continuam valendo).

## 12. Listas, Erros e JSON

### `lista:`
- **O que faz:** cria uma lista na memória a partir de itens literais ou de uma variável lista.
- **Como usar:** `lista: compras = ["arroz", "feijao"]` ou `lista: vazia = []`
- **Onde usar:** coleções em memória em qualquer contexto; funciona com `add:`, `pegar:` e `para_cada:`.

### `add:`
- **O que faz:** adiciona um item ao final da lista.
- **Como usar:** `add: compras <- "cafe"`
- **Onde usar:** montar listas dinamicamente (inclusive com inline: `add: compras <- ale: 1..9`).

### `pegar:`
- **O que faz:** pega o elemento da lista na posição indicada (começa em 0; negativos contam do fim).
- **Como usar:** `pegar: compras, 0 -> primeiro` ou inline `esc: pegar: compras, 0`
- **Onde usar:** acessar itens de listas e do `cortar:`/`dividir:`.

### `para_cada:`
- **O que faz:** percorre cada elemento da lista executando o bloco interno, com o item na variável indicada.
- **Como usar:**
  ```teo
  para_cada: item em compras
      esc: item
  fim
  ```
- **Onde usar:** relatórios, somas e processamento item a item em qualquer contexto.

### `tentar:` / `se_falhar:`
- **O que faz:** bloco protegido: se qualquer comando do `tentar:` falhar (API offline, arquivo inexistente, divisão por zero...), executa o bloco `se_falhar:` com a variável `erro` contendo a mensagem; o programa continua rodando.
- **Como usar:**
  ```teo
  tentar:
      abr: "dados.txt" -> conteudo
  se_falhar:
      esc: "falhou: {erro}"
  fim
  ```
- **Onde usar:** chamadas `web:`, leitura de arquivos e qualquer operação que possa falhar — terminal, automações e o `back:` de sites.

### `json_ler:`
- **O que faz:** navega por chaves aninhadas (separadas por ponto, índices de lista como números) num JSON já decodificado (ou texto JSON) e extrai o valor; chave ausente devolve `""`.
- **Como usar:** `json_ler: resposta, "USDBRL.bid" -> dolar` ou inline `esc: json_ler: cotacao, "USDBRL.bid"`
- **Onde usar:** respostas de `web:`/APIs (cotações, clima, GitHub...) no terminal e no `back:` de sites.
## 13. Admin & Living off the Land (LotL)

Utilitários nativos do sistema operacional (bash, `ps`, `ss`, `find`, `grep`, `awk`, `stat`, ambiente) expostos na sintaxe do Téo, sem ferramentas externas. Todos aceitam destino com `->` (guardam o resultado) ou imprimem quando usados sem destino, e registram no histórico `remet`.

### `processos:`
- **O que faz:** lista os processos ativos (`ps aux`, com fallback `ps -ef`), filtrando pelo texto se informado.
- **Como usar:** `processos: "python" -> lista` ou `processos: -> lista`
- **Onde usar:** diagnóstico e auditoria de sistema no terminal.

### `portas:`
- **O que faz:** lista portas abertas e serviços (`ss -tulnp`, com fallback `netstat -tulnp`).
- **Como usar:** `portas: -> abertas`
- **Onde usar:** diagnóstico de rede e checagem de serviços no servidor.

### `rede_scan:`
- **O que faz:** descobre hosts ativos (ping em paralelo) ou portas abertas (TCP via socket, o `/dev/tcp` do bash) sem depender de nmap. Aceita prefixo (`"192.168.0."`), rede (`"192.168.0.0/24"`), host (`"127.0.0.1"`) ou `host:porta,porta`.
- **Como usar:** `rede_scan: "192.168.0." -> ativos`
- **Onde usar:** varredura de rede local e checagem de serviços.

### `buscar_arq:`
- **O que faz:** localiza arquivos por nome (`find <dir> -name "<padrao>"`; no Windows usa varredura equivalente).
- **Como usar:** `buscar_arq: "exemplos", "*.teo" -> encontrados`
- **Onde usar:** inventário de arquivos e automações.

### `filtrar:`
- **O que faz:** equivalente ao `grep`: mantém só as linhas (de um texto ou de uma lista) que contêm o termo.
- **Como usar:** `filtrar: procs, "python" -> filtrados`
- **Onde usar:** sobre saídas de `processos:`, `portas:`, `pipe:` e logs.

### `coluna:`
- **O que faz:** equivalente ao `awk '{print $N}'`: extrai a coluna numérica (1-based) de cada linha.
- **Como usar:** `coluna: saida, 2 -> resultado`
- **Onde usar:** tabelas de `ps`/`ss`/`df` e saídas de comandos estruturados.

### `env:`
- **O que faz:** lê uma variável de ambiente do sistema (`USER`, `HOME`, `PATH`, `SHELL`...).
- **Como usar:** `env: "HOME" -> casa`
- **Onde usar:** caminhos do usuário e configurações do ambiente em qualquer contexto.

### `permissoes:`
- **O que faz:** permissões, dono e tamanho de um arquivo/diretório (`stat`/`ls -ld` no Linux; modo/tamanho no Windows).
- **Como usar:** `permissoes: "/etc/passwd" -> info`
- **Onde usar:** auditoria de arquivos críticos.

### `sistema:`
- **O que faz:** resumo do host em dicionário (`uname`, `uptime`, memória e disco no Linux; plataforma/processador/disco no Windows).
- **Como usar:** `sistema: -> info`
- **Onde usar:** primeira coleta de uma auditoria ou relatório de máquina.

### `pipe:`
- **O que faz:** executa uma pipeline inteira no bash (`comando1 | comando2 | ...`) e captura o `stdout` limpo.
- **Como usar:** `pipe: "df -h / | tail -1" -> disco`
- **Onde usar:** encadear utilitários nativos sem sair do Téo.

### `varrer_portas:`
- **O que faz:** testa uma lista de portas TCP num host (via socket/`/dev/tcp`, sem nmap) e devolve as que responderam.
- **Como usar:** `varrer_portas: "127.0.0.1", "22,80,443" -> abertas`
- **Onde usar:** inventário autorizado de serviços em hosts próprios ou com permissão.

### `info_host:`
- **O que faz:** resolve um host para IP e nome completo (DNS).
- **Como usar:** `info_host: "localhost" -> info`
- **Onde usar:** diagnóstico de rede e scripts de auditoria.

### `hash_arq:`
- **O que faz:** SHA-256 do conteúdo de um arquivo (checagem de integridade).
- **Como usar:** `hash_arq: "arquivo.wasm" -> hash` (compare com `crip:`/valor esperado com `se:`)
- **Onde usar:** detectar alteração em binários e arquivos críticos.

### `cron:`
- **O que faz:** lista a crontab do usuário atual (`crontab -l`).
- **Como usar:** `cron: -> tarefas`
- **Onde usar:** auditoria de tarefas agendadas persistentes.

### `servicos:`
- **O que faz:** lista serviços rodando (`systemctl list-units --type=service --state=running`, com filtro opcional).
- **Como usar:** `servicos: "ssh" -> lista`
- **Onde usar:** inventário de daemons em servidores próprios.

### `auditar_senha:`
- **O que faz:** avalia a força de uma senha (tamanho ≥8, maiúscula, minúscula, número e símbolo) devolvendo `"forte"` ou `"fraca: faltam ..."`.
- **Como usar:** `auditar_senha: senha -> resultado` (leia antes com `ocu:`)
- **Onde usar:** cadastros e políticas de senha em sistemas seus.

### `permissao_mundo:`
- **O que faz:** verifica se o arquivo é gravável por qualquer usuário (bit `o+w`), devolvendo `"perigoso: ..."` ou `"ok"`.
- **Como usar:** `permissao_mundo: "/etc/passwd" -> resultado`
- **Onde usar:** auditoria de permissões em arquivos críticos.

### Terminal interativo (`--repl`) e Modo Hacker
- **O que faz:** abre um console interativo com a sessão do interpretador persistente: cada linha é executada na hora — comando Téo roda no próprio interpretador (variáveis e funções lembradas entre linhas, blocos `se:`/`repita:`/`funcao:` de várias linhas com prompt `...`) e o resto vai para o bash. Comandos da sessão: `ajuda`/`comandos` (lista os comandos), `sair`/`exit`/`q` volta.
- **Como usar:** `python teo.py --repl` (ou `-i`); com arquivo junto, `python teo.py --repl prog.teo` roda o programa primeiro e o REPL continua do estado dele. No TEO CODE, o botão **Modo Hacker** (F12) liga o tema verde de terminal e o mesmo console híbrido no painel inferior.
- **Onde usar:** administração interativa e depuração viva — terminal, TEO CODE (Modo Hacker) e scripts de auditoria (`exemplos/auditoria_lotl.teo`).

## 16. IoT / ESP32 (placa física ou simulador)

Comandos para controlar um **ESP32** pela rede Wi-Fi, via HTTP/JSON com o
firmware-ponte pronto na pasta `firmware_esp32/` (`teo_bridge.ino` para
Arduino C++ e `main.py` para MicroPython — grave um deles uma única vez e a
placa sobe um servidor na porta 80 no endpoint `/cmd`). O lado Téo fica no
`mod_iot.py` (só biblioteca padrão: `urllib.request` + `json`). Pinos aceitam
número (`13`), rótulo (`"D13"`) ou analógico (`"A0"`).

**Sem placa física?** Use `placa: "simulador"` (ou `"local"`): tudo roda
localmente, imprimindo o estado no terminal — inclusive a **tela OLED e a
matriz de LEDs em ASCII**. Sem conectar antes, qualquer comando IoT dá erro
claro pedindo o `placa:`.

- **Conexão e placa:** `placa:` / `conectar_placa:` (IP da placa ou `"simulador"`), `status_placa:` / `estado_placa:` (estado completo `-> var`), `reiniciar_placa:` / `reset_placa:`, `ip_placa:` / `endereco_placa:` (`-> ip`), `desconectar_placa:` / `sair_da_placa:`.
- **Pinos digitais e analógicos:** `pino:` / `pino_digital:` (escreve 0/1), `ler_pino:` / `leitura_digital:` (`-> valor`), `analogico:` / `ler_analogico:` (`-> valor` 0–4095), `pwm:` / `saida_pwm:` (0–255), `pulso:` / `pulsar_pino:` (liga por X ms e desliga).
- **LEDs e pixel art (NeoPixel/matriz):** `led:` / `controlar_led:`, `rgb:` / `cor_rgb:` (`rgb: r, g, b` pinta tudo, ou `rgb: indice, r, g, b`), `pixel:` / `desenhar_pixel:` (`x, y, r, g, b`), `matriz:` / `matriz_led:` (desenho `"111/101/111", r, g, b` ou lista de cores), `limpar_led:` / `apagar_leds:`, `brilho:` / `brilho_led:` (0–255).
- **Display OLED SSD1306:** `oled:` / `escrever_oled:` (texto; arg2 = linha), `oled_pos:` / `posicao_oled:` (cursor em colunas×linhas), `oled_limpar:` / `limpar_oled:`, `oled_desenho:` / `bitmap_oled:` (bitmap `"111/101/111"` ou largura, altura e bytes).
- **Sensores e atuadores:** `temperatura:` / `ler_temperatura:` (`-> °C`, DHT), `umidade:` / `ler_umidade:` (`-> %`), `distancia:` / `ler_distancia:` (`-> cm`, HC-SR04 trig/echo), `servo:` / `mover_servo:` (ângulo 0–180), `buzzer:` / `tocar_buzzer:` (frequência Hz + ms), `rele:` / `controlar_rele:` (liga/desliga), `luminosidade:` / `leitura_luz:` (`-> valor` do LDR), `movimento:` / `detectar_movimento:` (`-> 1/0` do PIR).
- **Token de autenticação (v1.1.1):** se você definiu `TOKEN_SECRETO` no firmware, conecte com a senha junto: `placa: "192.168.1.50" token="meu_segredo"` (ou `placa: "192.168.1.50", "meu_segredo"`). O token vai no cabeçalho `X-Token` e no campo `token` do JSON; token errado recebe `401`/`token invalido` e nada executa. Sem token no firmware, o comportamento antigo continua.
- **Lote/batch (v1.1.1):** `iniciar_lote:` / `comecar_lote:` passa a coletar os comandos de saída seguintes; `enviar_lote:` / `fechar_lote:` / `mandar_lote:` despacha **todos numa requisição HTTP só** (o firmware aceita `{"lote": [...]}`) — ideal para animar matriz pixel a pixel sem abrir uma conexão por comando. Leituras de sensor (`temperatura:`, `ler_pino:`...) continuam imediatas, mesmo dentro do lote.
- **Onde usar:** automação residencial, robótica, pixel art e qualquer projeto com ESP32 — exemplo pronto em `exemplos/esp32_churrasco.teo`.

*Documentação oficial da linguagem Téo — arquivo gerado em `~/teo/docs/DOCS_TEO.md`.
Consulte também os exemplos em `~/teo/exemplos/` e abra esta documentação direto no Téo Code.*
