{ lib, stdenvNoCC, python3 }:

stdenvNoCC.mkDerivation {
  pname = "teo-lang";
  version = "1.3.3";

  # Quando usado via flake deste repo, a fonte é a raiz do checkout.
  src = ../..;

  dontBuild = true;

  installPhase = ''
    runHook preInstall
    mkdir -p $out/lib/teo-lang $out/bin $out/share/applications $out/share/pixmaps
    cp $src/*.py $out/lib/teo-lang/
    cat > $out/bin/teocode <<EOF
    #!/bin/sh
    exec ${python3}/bin/python3 $out/lib/teo-lang/teo_code.py "$@"
    EOF
    chmod +x $out/bin/teocode
    cp $src/pacotes/compartilhado/teocode.desktop $out/share/applications/
    cp $src/imagens/teo-logo.png $out/share/pixmaps/teocode.png
    runHook postInstall
  '';

  meta = {
    description = "Linguagem de programação direta + TEO CODE (IDE)";
    homepage = "https://github.com/kakaroto757/teo-lang";
    license = lib.licenses.mit;
    mainProgram = "teocode";
    platforms = lib.platforms.unix;
  };
}
