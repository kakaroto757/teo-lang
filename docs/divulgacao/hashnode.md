# Hashnode — artigo

## Título
Criei uma linguagem de programação inteira aos 12 anos (e ela agora instala em qualquer distro)

## Subtítulo

## Tags
python, archlinux, opensource, programming, linux

---


Na **v1.3.3** fechei os pacotes por sistema — baixe o seu na release e instale:

| Sistema | Pacote |
|---|---|
| Windows | `TeoCode.exe` (dois cliques) |
| Arch Linux | `.pkg.tar.zst` (`pacman -U`) |
| Ubuntu/Mint/Debian | `.deb` (`dpkg -i`) |
| Fedora / openSUSE | `.rpm` (`dnf`/`zypper install`) |
| Slackware | `.tgz` (`installpkg`) |
| NixOS | flake no repo (`nix run github:kakaroto757/teo-lang#teo-code`) |
| Gentoo | ebuild no repo |
| macOS | `.app` em zip |

Tudo gerado por um comando só: `python3 criar_executaveis.py`.

### Destaques da linguagem (142 comandos)

- **--checar**: analisa a sintaxe sem executar e aponta a linha do erro (bloco sem `fim`, aspas abertas, comando desconhecido com sugestão!)
- **var: com 3 formas**: `var: nome = valor`, `var: nome <- valor` e `var: valor -> nome`
- **Web full-stack num arquivo só**: `site:`/`front:`/`back:` com rotas, sessões e JSON
- Formas curta e por extenso lado a lado: `esc:`/`escreva:`, `var:`/`variavel:` — a antiga continua valendo, compatibilidade total

### Teste em 2 minutos

```teo
site: "Meu Site"
front:
    escreva: "Olá, mundo!"
fim
```

`python teo.py meu_site.teo` → http://localhost:8080

- Repo: https://github.com/kakaroto757/teo-lang
- Release com os pacotes: https://github.com/kakaroto757/teo-lang/releases/latest
- Blog + tutoriais: https://kakaroto757.github.io/teo-lang/

Se testar, conta pra mim o que achou — e uma ⭐ no repo ajuda demais um projeto feito por um dev de 12 anos. Obrigado!
