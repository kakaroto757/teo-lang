# Téo para VS Code

Extensão da linguagem **Téo** (`.teo`).

## Recursos

- Destaque de sintaxe para comandos, strings, números, operadores e
  comentários naturais.
- Snippets de todos os comandos (`var`, `se`, `rep`, `sal`, `web`, ...).
- Comando **Téo: Executar arquivo atual** na paleta (`Ctrl+Shift+P`) e
  no botão da barra do editor.
- Debug nativo no painel **Run and Debug** (`type: "teo"`).
- Breakpoints, continuar, próximo passo, pilha de chamadas e variáveis.
- Autoindentação para `se:`, `rep:`, `func:` e `senao:`.

## Rodar um arquivo

1. Abra a pasta do projeto Téo no VS Code.
2. Abra qualquer arquivo `.teo`.
3. Pressione `Ctrl+Shift+P` e escolha **Téo: Executar arquivo atual**.

O comando salva o arquivo, abre um terminal e executa:

```bash
python3 /caminho/do/teo.py /caminho/do/arquivo.teo
```

## Depurar um arquivo

1. Abra um `.teo` e marque breakpoints nas linhas desejadas.
2. Pressione `F5` ou use **Téo: Depurar arquivo atual**.

O programa roda no terminal integrado (então `ler:` e `ocu:` funcionam) e
o VS Code mostra pilha, variáveis e os controles de passo no painel de
debug. Não precisa da extensão Python.

## Configurações

- `teo.pythonPath`: executável Python (padrão `python3`).
- `teo.interpreterPath`: caminho do `teo.py`. Se ficar vazio, a extensão
  procura o arquivo na raiz do workspace e nas pastas acima do `.teo`.

## Instalar

### Modo desenvolvimento

Abra esta pasta (`vscode-teo`) no VS Code ou VSCodium e pressione `F5`.
Uma nova janela chamada **Extension Development Host** será aberta.

### Pacote `.vsix`

```bash
npm install -g @vscode/vsce
cd vscode-teo
vsce package
code --install-extension teo-language-0.1.0.vsix
```

No VSCodium, use `codium --install-extension teo-language-0.1.0.vsix`.
