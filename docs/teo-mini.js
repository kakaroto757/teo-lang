"use strict";
/*
 * Mini-interpretador Téo para web/Android (TEO CODE Mobile).
 * Subconjunto amigável da linguagem, para rodar programinhas no navegador:
 *   var:/variavel: nas 3 formas (=, <-, valor -> nome), esc:/escreva:,
 *   ler: (via prompt), se:/senao:/fim, rep: (N vezes ou enquanto),
 *   calc:/calcule:, func: + chamada, interpolação {var} em textos
 *   e comentários naturais (linhas sem comando são ignoradas).
 * O subconjunto completo (web, arquivos, banco, IoT...) roda no teo.py.
 */
if (typeof module !== "undefined") { /* Node: só para testes */ }

function interpretar(codigo, lerFn) {
  const linhas = codigo.split("\n");
  const amb = {};
  const funcoes = {};
  let saida = "";
  let pos = 0;
  let passos = 0;

  function erro(msg) { throw new Error(msg); }

  function limparCmd(texto) {
    const i = texto.indexOf(":");
    if (i < 0) return null;
    const bruto = texto.slice(0, i).trim().toLowerCase().replace(/\s+/g, " ");
    const alias = {
      variavel: "var", escreva: "esc", "escreva no terminal": "esc tel",
      leia: "ler", repita: "rep", calcule: "calc", condicao: "se",
      caso_contrario: "senao", funcao: "func",
    };
    return { cmd: alias[bruto] || bruto, resto: texto.slice(i + 1).trim() };
  }

  function interpolar(texto) {
    return texto.replace(/\{([A-Za-z_][\w]*)\}/g, (m, n) =>
      n in amb ? String(amb[n]) : m);
  }

  function valorDe(expr) {
    expr = String(expr).trim();
    if (expr.length >= 2 && expr[0] === '"' && expr[expr.length - 1] === '"') {
      return interpolar(expr.slice(1, -1));
    }
    if (expr === "true" || expr === "verdadeiro") return true;
    if (expr === "false" || expr === "falso") return false;
    let e = expr.replace(/==|!=|<=|>=|&&|\|\||[A-Za-z_][\w$]*/g, (tok) => {
      if (["==", "!=", "<=", ">=", "&&", "||"].includes(tok)) return tok;
      if (tok === "true" || tok === "verdadeiro") return "true";
      if (tok === "false" || tok === "falso") return "false";
      if (!(tok in amb)) erro("variável indefinida: " + tok);
      const v = amb[tok];
      return typeof v === "string" ? JSON.stringify(v) : String(v);
    });
    e = e.replace(/([^=!<>])=([^=])/g, "$1===$2"); // '=' solto em condição -> ===
    try {
      return Function('"use strict"; return (' + e + ")")();
    } catch (err) {
      erro("expressão inválida: " + expr);
    }
  }

  function valorEsc(expr) {
    // esc: aceita texto puro ("oi") além de expressão/variável.
    const t = String(expr).trim();
    if (t[0] === '"') return valorDe(t);
    try { return valorDe(t); } catch (e) { return interpolar(t); }
  }

  // Pré-varredura: nomes de funções (chamada antes da definição vale).
  for (const bruta of linhas) {
    const m = bruta.match(/^\s*func\s*:\s*([^\W\d]\w*)\s*$/i);
    if (m) funcoes[m[1]] = null;
  }

  function parseAte(pararEm) {
    const corpo = [];
    while (pos < linhas.length) {
      const numero = pos + 1;
      const texto = linhas[pos++].trim();
      if (!texto) continue;
      const minusculo = texto.toLowerCase();
      if (minusculo === "fim" || minusculo === "fechar") {
        if (pararEm.includes("fim")) return { corpo, terminador: "fim" };
        erro("linha " + numero + ": 'fim' fora de bloco");
      }
      const c = limparCmd(texto);
      if (!c) {
        if (texto in funcoes) corpo.push({ cmd: "call", nome: texto });
        continue; // comentário natural
      }
      if (pararEm.includes(c.cmd)) return { corpo, terminador: c.cmd };
      if (c.cmd === "fim" || c.cmd === "senao") {
        erro("linha " + numero + ": '" + c.cmd + "' fora de bloco");
      }
      if (c.cmd === "se") {
        const entao = parseAte(["senao", "fim"]);
        let senao = [];
        if (entao.terminador === "senao") senao = parseAte(["fim"]).corpo;
        corpo.push({ cmd: "se", cond: c.resto, corpo: entao.corpo, senao });
      } else if (c.cmd === "rep") {
        corpo.push({ cmd: "rep", resto: c.resto, corpo: parseAte(["fim"]).corpo });
      } else if (c.cmd === "func") {
        const nomeF = c.resto.trim();
        funcoes[nomeF] = parseAte(["fim"]).corpo;
        if (!/^[^\W\d]\w*$/.test(nomeF)) erro("linha " + numero + ": nome de função inválido");
      } else {
        corpo.push({ cmd: c.cmd, resto: c.resto });
      }
    }
    if (pararEm.length) erro("bloco sem 'fim'");
    return { corpo, terminador: null };
  }

  function atribuirVar(resto) {
    let m = resto.match(/^([A-Za-z_][\w]*)\s*(?:=|<-)\s*(.+)$/);
    if (m) { amb[m[1]] = valorDe(m[2]); return; }
    const seta = resto.lastIndexOf("->");
    if (seta > 0) {
      const nome = resto.slice(seta + 2).trim();
      if (/^[A-Za-z_][\w]*$/.test(nome)) {
        amb[nome] = valorDe(resto.slice(0, seta));
        return;
      }
    }
    erro("use 'var: nome = valor', 'var: nome <- valor' ou 'var: valor -> nome'");
  }

  function executar(corpo) {
    for (const st of corpo) {
      if (++passos > 1000000) erro("limite de passos excedido (loop infinito?)");
      if (st.cmd === "var") {
        atribuirVar(st.resto);
      } else if (st.cmd === "esc" || st.cmd === "esc tel") {
        saida += String(valorEsc(st.resto)) + "\n";
      } else if (st.cmd === "se") {
        executar(valorDe(st.cond) ? st.corpo : st.senao);
      } else if (st.cmd === "rep") {
        if (/^enquanto\s+/i.test(st.resto)) {
          const cond = st.resto.replace(/^enquanto\s+/i, "");
          while (valorDe(cond)) executar(st.corpo);
        } else {
          const n = Math.max(0, Math.floor(Number(valorDe(st.resto)) || 0));
          for (let i = 0; i < n; i++) executar(st.corpo);
        }
      } else if (st.cmd === "ler") {
        if (typeof lerFn !== "function") erro("ler: não disponível aqui");
        const seta = st.resto.lastIndexOf("->");
        if (seta < 0) erro("use 'ler: \"pergunta\" -> nome'");
        const nome = st.resto.slice(seta + 2).trim();
        amb[nome] = String(lerFn(String(valorDe(st.resto.slice(0, seta)))));
      } else if (st.cmd === "calc") {
        const seta = st.resto.lastIndexOf("->");
        if (seta > 0 && /^[A-Za-z_][\w]*$/.test(st.resto.slice(seta + 2).trim())) {
          amb[st.resto.slice(seta + 2).trim()] = valorDe(st.resto.slice(0, seta));
        } else {
          saida += String(valorDe(st.resto)) + "\n";
        }
      } else if (st.cmd === "call") {
        executar(funcoes[st.nome] || []);
      } else {
        erro("comando '" + st.cmd + ":' não roda no mini do celular (use o teo.py completo)");
      }
    }
  }

  executar(parseAte([]).corpo);
  return saida;
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { interpretar };
}
