const fs = require("fs");
const net = require("net");
const os = require("os");
const path = require("path");
const vscode = require("vscode");

/**
 * Expande "~" e transforma caminhos relativos em absolutos.
 */
function expandir(caminhoTexto, base) {
  if (!caminhoTexto) {
    return caminhoTexto;
  }
  if (caminhoTexto === "~" || caminhoTexto.startsWith("~/")) {
    caminhoTexto = path.join(os.homedir(), caminhoTexto.slice(1));
  }
  return path.isAbsolute(caminhoTexto)
    ? caminhoTexto
    : path.resolve(base, caminhoTexto);
}

/**
 * "python3" continua sendo um comando; "/usr/bin/python3" ou "./python"
 * são expandidos como caminho.
 */
function expandirExecutavel(valor, base) {
  if (!valor) {
    return valor;
  }
  if (valor === "~" || valor.startsWith("~/") || path.isAbsolute(valor)) {
    return expandir(valor, base);
  }
  if (valor.includes("/") || valor.includes("\\")) {
    return path.resolve(base, valor);
  }
  return valor;
}

/**
 * Cita um argumento para o shell do terminal integrado.
 */
function citar(argumento) {
  if (process.platform === "win32") {
    return '"' + argumento.replace(/"/g, '\\"') + '"';
  }
  return "'" + argumento.replace(/'/g, "'\\''") + "'";
}

/**
 * Procura o teo.py: caminho configurado, raiz do workspace e pastas acima
 * do arquivo .teo.
 */
function acharTeo(arquivo, configurado) {
  const base = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath
    || path.dirname(arquivo);

  if (configurado) {
    const caminho = expandir(configurado, base);
    if (fs.existsSync(caminho)) {
      return caminho;
    }
  }

  const candidatos = [];
  for (const pasta of vscode.workspace.workspaceFolders || []) {
    candidatos.push(path.join(pasta.uri.fsPath, "teo.py"));
  }

  let atual = path.dirname(arquivo);
  for (let i = 0; i < 6; i += 1) {
    candidatos.push(path.join(atual, "teo.py"));
    const pai = path.dirname(atual);
    if (pai === atual) {
      break;
    }
    atual = pai;
  }

  return candidatos.find((candidato) => fs.existsSync(candidato)) || null;
}

function acharInterpretador(documento, configuracao) {
  return acharTeo(
    documento.uri.fsPath,
    configuracao.get("interpreterPath")
  );
}

async function prepararArquivo(acao) {
  const editor = vscode.window.activeTextEditor;
  if (!editor || editor.document.languageId !== "teo") {
    vscode.window.showWarningMessage(`Abra um arquivo .teo para ${acao}.`);
    return null;
  }

  const documento = editor.document;
  const arquivo = documento.uri.fsPath;

  if (documento.isUntitled) {
    vscode.window.showWarningMessage(
      `Salve o arquivo .teo antes de ${acao}.`
    );
    return null;
  }

  if (documento.isDirty) {
    await documento.save();
  }

  const configuracao = vscode.workspace.getConfiguration("teo", documento.uri);
  const base = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath
    || path.dirname(arquivo);
  const python = expandirExecutavel(
    configuracao.get("pythonPath") || "python3",
    base
  );
  const interpretador = acharInterpretador(documento, configuracao);

  if (!interpretador) {
    vscode.window.showErrorMessage(
      'Não encontrei teo.py. Coloque-o na raiz do workspace ou configure "teo.interpreterPath".'
    );
    return null;
  }

  return { arquivo, python, interpretador };
}

async function executarArquivo() {
  const dados = await prepararArquivo("executar");
  if (!dados) {
    return;
  }

  const terminal = vscode.window.createTerminal({
    name: "Téo",
    cwd: path.dirname(dados.arquivo),
  });
  terminal.show(true);
  terminal.sendText(
    [citar(dados.python), citar(dados.interpretador), citar(dados.arquivo)].join(" "),
    true
  );
}

async function depurarArquivo() {
  const dados = await prepararArquivo("depurar");
  if (!dados) {
    return;
  }

  const pasta = vscode.workspace.getWorkspaceFolder(
    vscode.Uri.file(dados.arquivo)
  );
  const iniciou = await vscode.debug.startDebugging(pasta, {
    type: "teo",
    request: "launch",
    name: "Téo: Depurar arquivo atual",
    program: dados.arquivo,
    teoPath: dados.interpretador,
    pythonPath: dados.python,
  });

  if (!iniciou) {
    vscode.window.showErrorMessage("Não consegui iniciar o depurador Téo.");
  }
}

/**
 * Sessão de debug nativa do VS Code.
 *
 * A extensão abre o programa no terminal integrado (para ler/ocu funcionarem)
 * e conversa com o depurador Python por um socket local.
 */
class TeoDebugSession {
  constructor() {
    this._emissor = new vscode.EventEmitter();
    this.onDidSendMessage = this._emissor.event;

    this._servidor = null;
    this._socket = null;
    this._terminal = null;
    this._buffer = "";
    this._breakpoints = new Set();
    this._programa = "";
    this._configDone = false;
    this._connected = false;
    this._started = false;
    this._state = null;
    this._timer = null;
    this._terminou = false;
    this._encerrado = false;
    this._descartado = false;
  }

  _enviar(mensagem) {
    if (!this._descartado) {
      this._emissor.fire(mensagem);
    }
  }

  _responder(pedido, body, sucesso = true, mensagem = undefined) {
    const resposta = {
      type: "response",
      request_seq: pedido.seq,
      success: sucesso,
      command: pedido.command,
    };
    if (body !== undefined) {
      resposta.body = body;
    }
    if (mensagem) {
      resposta.message = mensagem;
    }
    this._enviar(resposta);
  }

  _evento(evento, body) {
    this._enviar({ type: "event", event: evento, body });
  }

  _enviarRunner(mensagem) {
    if (!this._socket || this._socket.destroyed) {
      return;
    }
    this._socket.write(JSON.stringify(mensagem) + "\n");
  }

  handleMessage(mensagem) {
    if (mensagem.type !== "request") {
      return;
    }

    switch (mensagem.command) {
      case "initialize":
        this._responder(mensagem, {
          supportsConfigurationDoneRequest: true,
          supportsTerminateRequest: true,
          supportsStepIn: true,
          supportsStepOut: true,
        });
        break;

      case "launch":
        this._iniciar(mensagem);
        break;

      case "setBreakpoints":
        this._definirBreakpoints(mensagem);
        break;

      case "configurationDone":
        this._configDone = true;
        this._responder(mensagem);
        this._iniciarRunner();
        break;

      case "threads":
        this._responder(mensagem, {
          threads: [{ id: 1, name: "Téo" }],
        });
        break;

      case "stackTrace":
        this._stackTrace(mensagem);
        break;

      case "scopes":
        this._responder(mensagem, {
          scopes: [
            { name: "Variáveis", variablesReference: 1, expensive: false },
          ],
        });
        break;

      case "variables":
        this._variaveis(mensagem);
        break;

      case "continue":
        this._enviarRunner({ cmd: "continue" });
        this._responder(mensagem, { allThreadsContinued: true });
        break;

      case "next":
      case "stepIn":
        this._enviarRunner({ cmd: "next" });
        this._responder(mensagem);
        break;

      case "stepOut":
        this._enviarRunner({ cmd: "stepOut" });
        this._responder(mensagem);
        break;

      case "pause":
        this._enviarRunner({ cmd: "pause" });
        this._responder(mensagem);
        break;

      case "evaluate":
        this._avaliar(mensagem);
        break;

      case "setExceptionBreakpoints":
        this._responder(mensagem, { breakpoints: [] });
        break;

      case "disconnect":
      case "terminate":
        this._responder(mensagem);
        this._encerrar();
        break;

      default:
        this._responder(mensagem);
        break;
    }
  }

  _iniciar(pedido) {
    const argumentos = pedido.arguments || {};
    const programa = argumentos.program
      ? path.resolve(argumentos.program)
      : "";

    if (!programa || !fs.existsSync(programa)) {
      this._responder(
        pedido,
        undefined,
        false,
        "Arquivo .teo não encontrado. Abra um arquivo e tente de novo."
      );
      return;
    }

    const teoPath = acharTeo(programa, argumentos.teoPath);
    if (!teoPath) {
      this._responder(
        pedido,
        undefined,
        false,
        'Não encontrei teo.py. Configure "teo.interpreterPath".'
      );
      return;
    }

    const configuracao = vscode.workspace.getConfiguration(
      "teo",
      vscode.Uri.file(programa)
    );
    const python = expandirExecutavel(
      argumentos.pythonPath
        || configuracao.get("pythonPath")
        || "python3",
      path.dirname(programa)
    );

    this._programa = programa;
    this._responder(pedido, {});

    this._servidor = net.createServer((socket) => this._conectar(socket));
    this._servidor.on("error", (erro) => {
      this._evento("output", {
        category: "stderr",
        output: `Erro no depurador Téo: ${erro.message}\n`,
      });
      this._terminar();
    });

    this._servidor.listen(0, "127.0.0.1", () => {
      if (this._encerrado) {
        return;
      }
      const porta = this._servidor.address().port;
      try {
        this._terminal = vscode.window.createTerminal({
          name: "Téo debug",
          cwd: path.dirname(programa),
        });
        this._terminal.show(true);
        this._terminal.sendText(
          [
            citar(python),
            citar(teoPath),
            `--debug-port=${porta}`,
            citar(programa),
          ].join(" "),
          true
        );
      } catch (erro) {
        this._evento("output", {
          category: "stderr",
          output: `Erro ao abrir terminal: ${erro.message}\n`,
        });
        this._terminar();
      }
    });

    this._timer = setTimeout(() => {
      if (!this._connected && !this._terminou) {
        this._evento("output", {
          category: "stderr",
          output: "Não consegui conectar ao processo Téo.\n",
        });
        this._terminar();
      }
    }, 10000);
  }

  _definirBreakpoints(pedido) {
    const argumentos = pedido.arguments || {};
    const linhas = (argumentos.breakpoints || []).map((quebra) => quebra.line);
    const origem = argumentos.source?.path;
    const mesmoArquivo = !origem
      || path.resolve(origem) === path.resolve(this._programa || origem);

    if (mesmoArquivo) {
      this._breakpoints = new Set(linhas);
      this._enviarRunner({
        cmd: "setBreakpoints",
        lines: [...this._breakpoints],
      });
    }

    this._responder(pedido, {
      breakpoints: linhas.map((linha) => ({
        verified: mesmoArquivo,
        line: linha,
      })),
    });
  }

  _conectar(socket) {
    if (this._encerrado) {
      socket.destroy();
      return;
    }

    this._connected = true;
    if (this._timer) {
      clearTimeout(this._timer);
      this._timer = null;
    }

    this._socket = socket;
    socket.setEncoding("utf8");
    socket.on("data", (dados) => this._receberDados(dados));
    socket.on("error", () => {});
    socket.on("close", () => {
      if (!this._terminou && !this._encerrado) {
        this._terminar();
      }
    });

    this._enviarRunner({
      cmd: "setBreakpoints",
      lines: [...this._breakpoints],
    });
    this._iniciarRunner();
  }

  _iniciarRunner() {
    if (!this._configDone || !this._socket || this._started) {
      return;
    }
    this._started = true;
    this._enviarRunner({
      cmd: "start",
      lines: [...this._breakpoints],
    });
  }

  _receberDados(dados) {
    this._buffer += dados;
    let fim = this._buffer.indexOf("\n");
    while (fim >= 0) {
      const linha = this._buffer.slice(0, fim).trim();
      this._buffer = this._buffer.slice(fim + 1);
      if (linha) {
        try {
          this._mensagemRunner(JSON.parse(linha));
        } catch (erro) {
          // Mensagem inválida é ignorada.
        }
      }
      fim = this._buffer.indexOf("\n");
    }
  }

  _mensagemRunner(mensagem) {
    if (mensagem.event === "stopped") {
      this._state = {
        variables: mensagem.variables || {},
        stack: mensagem.stack || [],
      };
      this._evento("stopped", {
        reason: mensagem.reason || "breakpoint",
        description: mensagem.source || "",
        threadId: 1,
        allThreadsStopped: true,
      });
      return;
    }

    if (mensagem.event === "output") {
      this._evento("output", {
        category: mensagem.category || "console",
        output: mensagem.text || "",
      });
      return;
    }

    if (mensagem.event === "terminated") {
      this._terminar();
    }
  }

  _stackTrace(pedido) {
    const frames = this._state?.stack || [{ name: "programa", line: 1 }];
    this._responder(pedido, {
      stackFrames: frames.map((frame, indice) => ({
        id: indice + 1,
        name: frame.name,
        line: frame.line,
        column: 1,
        source: {
          name: path.basename(this._programa),
          path: this._programa,
        },
      })),
      totalFrames: frames.length,
    });
  }

  _variaveis(pedido) {
    const valores = this._state?.variables || {};
    this._responder(pedido, {
      variables: Object.entries(valores).map(([nome, valor]) => ({
        name: nome,
        value: String(valor),
        variablesReference: 0,
      })),
    });
  }

  _avaliar(pedido) {
    const expressao = (pedido.arguments?.expression || "").trim();
    const valores = this._state?.variables || {};
    if (Object.prototype.hasOwnProperty.call(valores, expressao)) {
      this._responder(pedido, {
        result: String(valores[expressao]),
        variablesReference: 0,
      });
      return;
    }
    this._responder(
      pedido,
      undefined,
      false,
      "No modo Téo, o console aceita apenas nomes de variáveis."
    );
  }

  _fecharRecursos() {
    if (this._timer) {
      clearTimeout(this._timer);
      this._timer = null;
    }
    if (this._socket) {
      try {
        this._socket.destroy();
      } catch (erro) {
        // ignora
      }
      this._socket = null;
    }
    if (this._servidor) {
      try {
        this._servidor.close();
      } catch (erro) {
        // ignora
      }
      this._servidor = null;
    }
  }

  _terminar() {
    if (this._terminou || this._encerrado) {
      return;
    }
    this._terminou = true;
    this._fecharRecursos();
    this._evento("terminated");
    this._evento("exited", { exitCode: 0 });
  }

  _encerrar() {
    if (this._encerrado) {
      return;
    }
    this._encerrado = true;
    this._enviarRunner({ cmd: "quit" });
    this._fecharRecursos();
  }

  dispose() {
    this._encerrar();
    this._descartado = true;
    this._emissor.dispose();
  }
}

const provedorConfiguracao = {
  provideDebugConfigurations() {
    return [
      {
        type: "teo",
        request: "launch",
        name: "Téo: Depurar arquivo atual",
        program: "${file}",
        teoPath: "${workspaceFolder}/teo.py",
      },
    ];
  },

  resolveDebugConfiguration(pasta, configuracao) {
    if (!configuracao.type && !configuracao.request) {
      const editor = vscode.window.activeTextEditor;
      if (!editor || editor.document.languageId !== "teo") {
        vscode.window.showWarningMessage("Abra um arquivo .teo para depurar.");
        return undefined;
      }
      configuracao.type = "teo";
      configuracao.request = "launch";
      configuracao.name = "Téo: Depurar arquivo atual";
      configuracao.program = editor.document.uri.fsPath;
    }

    if (!configuracao.program) {
      vscode.window.showWarningMessage("O debug precisa de um arquivo .teo.");
      return undefined;
    }

    if (!configuracao.teoPath) {
      const documento = { uri: { fsPath: configuracao.program } };
      const configuracaoTeo = vscode.workspace.getConfiguration(
        "teo",
        vscode.Uri.file(configuracao.program)
      );
      configuracao.teoPath = acharInterpretador(documento, configuracaoTeo)
        || "";
    }

    return configuracao;
  },
};

// ---------------------------------------------------------------------------
// Previsão fantasma (ghost text): o VS Code mostra o palpite meio apagado
// antes de você digitar; Tab/Enter aceita. É a InlineCompletionItemProvider.
// ---------------------------------------------------------------------------

const MODELOS = [
  ["esc", 'esc: "${1:Olá, mundo!}"$0'],
  ["esc tel", 'esc tel: "${1:Olá, mundo!}"$0'],
  ["esc jan", 'esc jan: "${1:Olá, mundo!}"$0'],
  ["var", 'var: ${1:nome} = ${2:"valor"}$0'],
  ["ler", 'ler: "${1:Digite: }" -> ${2:resposta}$0'],
  ["ocu", 'ocu: "${1:Senha: }" -> ${2:senha}$0'],
  ["se", "se: ${1:condicao}\n\t$0\nsenao:\n\t\nfim"],
  ["rep", "rep: ${1:5}\n\t$0\nfim"],
  ["func", "func: ${1:minha_funcao}\n\t$0\nfim"],
  ["sal", 'sal: "${1:arquivo.txt}" <- ${2:texto}$0'],
  ["abr", 'abr: "${1:arquivo.txt}" -> ${2:conteudo}$0'],
  ["apa", 'apa: "${1:arquivo.txt}"$0'],
  ["lim", "lim:$0"],
  ["esp", "esp: ${1:3}$0"],
  ["ale", "ale: ${1:1000..9999} -> ${2:codigo}$0"],
  ["not", 'not: "${1:Mensagem}"$0'],
  ["som", 'som: "${1:audio.mp3}"$0'],
  ["sys", 'sys: "${1:ls -la}"$0'],
  ["web", 'web: "${1:https://}" -> ${2:texto}$0'],
  ["sty", 'sty: cor="${1:azul}", fundo="${2:preto}", tamanho=${3:20}$0'],
  ["img", 'img: "${1:foto.png}"$0'],
  ["bot", 'bot: "${1:Clique}" -> ${2:minha_funcao}$0'],
  ["serv", "serv: ${1:8080}$0"],
  ["rota", 'rota: "${1:/}" -> "${2:<h1>Olá</h1>}"$0'],
  ["site", 'site: "${1:Meu Site}" porta=${2:8080}\n\nfront:\n\t$0\nfim\n\nback:\n\t\nfim'],
  ["titulo", 'titulo: "${1:Título}"$0'],
  ["texto", 'texto: "${1:Texto}"$0'],
  ["campo", 'campo: "${1:Senha}" -> ${2:senha}$0'],
  ["botao", 'botao: "${1:Enviar}" -> ${2:enviar}$0'],
  ["responder", 'responder: "${1:Feito!}"$0'],
  ["banco", 'banco: "${1:dados.db}"$0'],
  ["gravar", 'gravar: "${1:tabela}", ${2:chave} <- ${3:valor}$0'],
  ["buscar", 'buscar: "${1:tabela}", ${2:chave} -> ${3:variavel}$0'],
  ["crip", "crip: ${1:senha} -> ${2:hash}$0"],
  ["juntar", 'juntar: ${1:parte1}, ${2:parte2} -> ${3:texto}$0'],
  ["contem", 'contem: ${1:texto}, "${2:palavra}"$0'],
  ["api", 'api: "${1:/caminho}" -> ${2:minha_funcao}$0'],
  ["red", 'red: "${1:/nova_rota}"$0'],
  ["ses", 'ses: "${1:chave}" <- ${2:valor}$0'],
  ["ip", "ip: -> ${1:visitante}$0"],
  ["bloq", "bloq: ${1:ip}$0"],
  ["exec", "exec: ${1:codigo}$0"],
  ["rodar", 'rodar: "${1:arquivo.teo}"$0'],
  ["criar_prog", 'criar_prog: "${1:novo.teo}" <- ${2:texto}$0'],
  ["macro", 'macro: "${1:novo:}" -> "${2:esc tel: }"$0'],
  ["mov", "mov: ${1:500}, ${2:300}$0"],
  ["cli", "cli: ${1:500}, ${2:300}$0"],
  ["dig", 'dig: "${1:Texto}"$0'],
  ["tec", 'tec: "${1:enter}"$0'],
  ["cap", 'cap: "${1:print.png}"$0'],
  ["nav", 'nav: "${1:https://}"$0'],
  ["cada", "cada: ${1:60} -> ${2:minha_funcao}$0"],
  ["whk", 'whk: "${1:https://discord.com/api/webhooks/...}" <- "${2:Olá}"$0'],
  ["bot_tel", 'bot_tel: "${1:TOKEN}"$0'],
  ["resp", 'resp: "${1:/oi}" -> "${2:Olá}"$0'],
];

// Palpite do argumento logo depois de "comando:".
const ARGUMENTOS = {
  "esc": ' "${1:Olá, mundo!}"$0',
  "esc tel": ' "${1:Olá, mundo!}"$0',
  "esc jan": ' "${1:Olá, mundo!}"$0',
  "var": " ${1:nome} = $0",
  "ler": ' "${1:Digite: }" -> ${2:resposta}$0',
  "ocu": ' "${1:Senha: }" -> ${2:senha}$0',
  "se": " ${1:condicao}$0",
  "rep": " ${1:5}$0",
  "func": " ${1:minha_funcao}$0",
  "titulo": ' "${1:Título}"$0',
  "texto": ' "${1:Texto}"$0',
  "responder": ' "${1:Feito!}"$0',
};

function funcoesDoDocumento(documento) {
  const nomes = new Set();
  const texto = documento.getText();
  for (const m of texto.matchAll(/^\s*func:\s*([^\W\d]\w*)/gm)) {
    nomes.add(m[1]);
  }
  return [...nomes];
}

function provedorFantasma(documento, posicao) {
  const linha = documento.lineAt(posicao.line).text;
  const ate = linha.slice(0, posicao.character);
  const digitado = ate.trim();
  const itens = [];

  const fantasma = (texto, inicioColuna) => {
    const faixa = inicioColuna === undefined
      ? undefined
      : new vscode.Range(posicao.line, inicioColuna, posicao.line, posicao.character);
    return new vscode.InlineCompletionItem(new vscode.SnippetString(texto), faixa);
  };

  // 1) Linha vazia: sugere os comandos mais usados.
  if (digitado === "") {
    for (const nome of ["esc", "var", "ler", "se", "func"]) {
      const modelo = MODELOS.find(([comando]) => comando === nome);
      if (modelo) itens.push(fantasma(modelo[1]));
    }
    return itens;
  }

  // 2) Logo depois de "comando:" -> palpite do argumento.
  const chave = digitado.replace(/:\s*$/, "").trim().toLowerCase();
  if (digitado.endsWith(":") && ARGUMENTOS[chave]) {
    itens.push(fantasma(ARGUMENTOS[chave]));
    return itens;
  }

  // 3) Começo de palavra -> completa o comando (ou função) que está vindo.
  if (/^[a-zà-öø-ÿ_ ]+$/i.test(digitado)) {
    const inicio = posicao.character - digitado.length;
    for (const [comando, modelo] of MODELOS) {
      if (comando.startsWith(digitado.toLowerCase()) && comando !== digitado.toLowerCase()) {
        itens.push(fantasma(modelo, inicio));
      }
    }
    for (const nome of funcoesDoDocumento(documento)) {
      if (nome.toLowerCase().startsWith(digitado.toLowerCase()) && nome !== digitado) {
        itens.push(fantasma(nome, inicio));
      }
    }
  }
  return itens;
}

const provedorInline = {
  provideInlineCompletions(documento, posicao) {
    return new vscode.InlineCompletions(provedorFantasma(documento, posicao));
  },
};

// Dropdown clássico do IntelliSense (funciona mesmo sem ghost text).
const provedorComandos = {
  provideCompletionItems(documento, posicao) {
    const itens = MODELOS.map(([comando, modelo]) => {
      const item = new vscode.CompletionItem(comando, vscode.CompletionItemKind.Snippet);
      item.insertText = new vscode.SnippetString(modelo);
      item.detail = `Téo: ${comando}`;
      return item;
    });
    for (const nome of funcoesDoDocumento(documento)) {
      const item = new vscode.CompletionItem(nome, vscode.CompletionItemKind.Function);
      item.insertText = nome;
      item.detail = "função Téo";
      itens.push(item);
    }
    return itens;
  },
};

function activate(contexto) {
  contexto.subscriptions.push(
    vscode.commands.registerCommand("teo.run", executarArquivo),
    vscode.commands.registerCommand("teo.debug", depurarArquivo),
    vscode.debug.registerDebugAdapterDescriptorFactory("teo", {
      createDebugAdapterDescriptor() {
        return new vscode.DebugAdapterInlineImplementation(
          new TeoDebugSession()
        );
      },
    }),
    vscode.debug.registerDebugConfigurationProvider(
      "teo",
      provedorConfiguracao
    ),
    vscode.languages.registerCompletionItemProvider(
      { language: "teo" },
      provedorComandos,
      " ", ":"
    )
  );

  // Ghost text (texto fantasma meio transparente). Se o VS Code for
  // antigo e não tiver essa API, o dropdown acima continua funcionando.
  if (
    typeof vscode.languages.registerInlineCompletionItemProvider === "function" &&
    typeof vscode.InlineCompletionItem === "function"
  ) {
    contexto.subscriptions.push(
      vscode.languages.registerInlineCompletionItemProvider(
        { language: "teo" },
        provedorInline
      )
    );
  }
}

function deactivate() {}

module.exports = { activate, deactivate };
