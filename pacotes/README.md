# Pacotes por distribuição Linux

O mesmo TEO CODE, empacotado para as distros focadas em programação.
Gere tudo de uma vez com `python3 criar_executaveis.py` (saída em `dist/`):

| Distro | Pacote | Como instalar |
|---|---|---|
| Arch Linux | `TeoCode-Arch.pkg.tar.zst` | `sudo pacman -U TeoCode-Arch.pkg.tar.zst` (ou `makepkg -si` em `pacotes/arch/`) |
| Ubuntu / Mint / Debian | `TeoCode-Ubuntu-Mint.deb` | `sudo dpkg -i TeoCode-Ubuntu-Mint.deb` |
| Fedora | `TeoCode-Fedora.rpm` | `sudo dnf install ./TeoCode-Fedora.rpm` (spec em `pacotes/fedora/`) |
| openSUSE | `TeoCode-openSUSE.rpm` | `sudo zypper install ./TeoCode-openSUSE.rpm` (mesma spec, dep `python3-tk`) |
| Slackware | `TeoCode-Slackware.tgz` | `sudo installpkg TeoCode-Slackware.tgz` |
| NixOS | flake em `pacotes/nixos/` | `nix run github:kakaroto757/teo-lang#teo-code` (após o push) ou `nix-build pacotes/nixos` |
| Gentoo | ebuild em `pacotes/gentoo/` | copie para um overlay e `emerge teo-lang` |

Todos instalam os mesmos arquivos: módulos em `/usr/lib/teo-lang/`,
o comando `teocode` em `/usr/bin` e a entrada no menu de aplicativos.
Dependência comum: Python 3.10+ com Tk (o pacote cuida disso via
`depends`/`Requires`/`RDEPEND` de cada distro).
