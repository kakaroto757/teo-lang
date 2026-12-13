Name:           teo-lang
Version:        1.6.2
Release:        1%{?dist}
Summary:        Linguagem de programação direta + TEO CODE (IDE)
License:        MIT
URL:            https://github.com/kakaroto757/teo-lang
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
Requires:       python3 >= 3.10
Requires:       python3-tkinter

%description
Téo é uma linguagem de programação direta (comando: argumento) com
editor próprio (TEO CODE), web full-stack, automação, banco de dados
— tudo com Python puro, só stdlib.

%prep
%setup -q

%build
# Nada a compilar (Python puro).

%install
install -d %{buildroot}/usr/lib/teo-lang
install -m 644 *.py %{buildroot}/usr/lib/teo-lang/
install -Dm755 pacotes/compartilhado/teocode %{buildroot}/usr/bin/teocode
install -Dm644 pacotes/compartilhado/teocode.desktop \
    %{buildroot}/usr/share/applications/teocode.desktop
install -Dm644 imagens/teo-logo.png %{buildroot}/usr/share/pixmaps/teocode.png

%files
/usr/lib/teo-lang/
/usr/bin/teocode
/usr/share/applications/teocode.desktop
/usr/share/pixmaps/teocode.png
%license LICENSE
%doc README.md

%changelog
* Sun Dec 13 2026 kakaroto757 - 1.6.2-1
- Ollama: erro HTTP do servidor vira mensagem clara (modelo inexistente etc.)

* Sun Dec 13 2026 kakaroto757 - 1.6.1-1
- Suite de testes ampliada (fuzz de formas inesperadas)

* Sun Dec 13 2026 kakaroto757 - 1.6.0-1
- Projeto enxuto: foco no núcleo (123 comandos)

* Sat Dec 12 2026 kakaroto757 - 1.5.0-1
- Integração com Ollama (mod_ollama.py)

* Sat Dec 12 2026 kakaroto757 - 1.4.0-1
- Comandos de graficos (mod_graficos.py)

* Sat Dec 12 2026 kakaroto757 - 1.3.3-1
- Docs dos pacotes por sistema

* Sat Dec 12 2026 kakaroto757 - 1.3.2-1
- Docs atualizados; pacotes regenerados

* Sat Dec 12 2026 kakaroto757 - 1.3.1-1
- Pacote inicial (Fedora; openSUSE usa a variante em pacotes/opensuse/)
