# Téo v1.3.3 chegou — TEO CODE empacotado pra todo sistema 🚀

## Título sugerido
Téo v1.3.3: criei uma linguagem direta em Python e agora ela instala em qualquer distro (Windows, Arch, Ubuntu, Fedora, macOS...)

## Tags
python, archlinux, opensource, braziliandevs, programming

---

Fala, galera! Tudo certo?


Na **v1.3.3**, fechei o ciclo: agora dá pra baixar e instalar em qualquer sistema, direto da release:

- **Windows:** `TeoCode.exe` — dois cliques, sem instalar nada
- **Arch Linux:** pacote `.pkg.tar.zst` (`pacman -U`)
- **Ubuntu/Mint/Debian:** `.deb`
- **Fedora/openSUSE:** `.rpm` · **Slackware:** `.tgz`
- **NixOS:** flake pronto (`nix run github:kakaroto757/teo-lang#teo-code`)
- **Gentoo:** ebuild no repo
- **macOS:** app `.app` num zip
- **Linux genérico:** executável único `TeoCode`

Um comando só gera tudo: `python3 criar_executaveis.py`.

### O que a Téo faz em 142 comandos

- Terminal, arquivos, SQLite sem SQL manual, criptografia SHA-256
- Web full-stack num arquivo só (`site:`/`front:`/`back:`), servidor HTTP com rotas, sessões e JSON
- GUI desktop, automação de mouse/teclado, bots (Telegram/Discord/webhooks)
- Verificador de sintaxe sem executar (`--checar`) com sugestão "você quis dizer...?" quando você erra um comando
- E o `var:` aceita 3 formas equivalentes: `var: nome = valor`, `var: nome <- valor` e `var: valor -> nome`

Tudo em português, com formas curta e por extenso (`esc:`/`escreva:`, `var:`/`variavel:`...).

### Teste aí (2 minutos)

```teo
site: "Meu Site"
front:
    escreva: "Olá, mundo!"
fim
```

`python teo.py meu_site.teo` → http://localhost:8080

- Repo: https://github.com/kakaroto757/teo-lang
- Última release (pacotes por sistema): https://github.com/kakaroto757/teo-lang/releases/latest
- Blog + tutoriais: https://kakaroto757.github.io/teo-lang/

Se testar, me conta o que achou — e uma ⭐ no repo ajuda demais um projeto open-source feito por um dev de 12 anos. Sugestões de comandos novos são muito bem-vindas!
