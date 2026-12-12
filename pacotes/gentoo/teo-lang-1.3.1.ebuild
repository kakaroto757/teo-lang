# Copyright 2026 kakaroto757
# Distributed under the terms of the MIT license

EAPI=8

PYTHON_COMPAT=( python3_{11..13} )
inherit python-single-r1

DESCRIPTION="Linguagem de programação direta + TEO CODE (IDE)"
HOMEPAGE="https://github.com/kakaroto757/teo-lang"
SRC_URI="https://github.com/kakaroto757/teo-lang/archive/refs/tags/v${PV}.tar.gz -> ${P}.tar.gz"

LICENSE="MIT"
SLOT="0"
KEYWORDS="~amd64 ~arm64"
IUSE=""

REQUIRED_USE="${PYTHON_REQUIRED_USE}"
# Tkinter: no Gentoo vem com dev-lang/python[tk]
RDEPEND="${PYTHON_DEPS}"

src_install() {
	insinto /usr/lib/teo-lang
	doins *.py

	# Wrapper fixando o caminho de instalação (o do repo é /usr/lib/teo-lang).
	cat > "${T}/teocode" <<EOF
#!/bin/sh
exec ${EPYTHON} /usr/lib/teo-lang/teo_code.py "\$@"
EOF
	exeinto /usr/bin
	doexe "${T}/teocode"

	insinto /usr/share/applications
	doins pacotes/compartilhado/teocode.desktop
	insinto /usr/share/pixmaps
	newins imagens/teo-logo.png teocode.png

	einstalldocs
}
