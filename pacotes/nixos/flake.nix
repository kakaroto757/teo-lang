{
  description = "Téo — linguagem de programação direta + TEO CODE";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in
    {
      packages = forAllSystems (system: {
        teo-lang = nixpkgs.legacyPackages.${system}.callPackage ./default.nix { };
        default = self.packages.${system}.teo-lang;
      });

      apps = forAllSystems (system: {
        teo-code = {
          type = "app";
          program = "${self.packages.${system}.teo-lang}/bin/teocode";
        };
        default = self.apps.${system}.teo-code;
      });
    };
}
