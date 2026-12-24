'use strict';
/* Tela de briefing do Vapt, so de leitura (M7a0, redesenho de 05/11).
   Regras: todo texto do job entra por textContent; posicao e tamanho pelo CSSOM; nada de pedido fora de 'self'.
   O palco usa coordenadas em pixel real da composicao; a escala muda so a exibicao. Cada palco abre em Ajustar (a
   composicao inteira na area, maior ou menor que 1:1); 1:1, Afastar e Aproximar valem ate trocar de formato.
   As abas de composicao sao miniaturas do mesmo modelo do palco, uma por grupo de proporcao parecida (revisao da
   decisao 163). O formato que a derivacao devolve mostra as versoes da galeria do motor ao lado do palco (decisao 164
   e notas de 05/11), a primeira ja escolhida. O texto da moldura nunca leva identificador do motor: tudo passa pelos
   mapas abaixo.
   M7a, fatia 1: quando a pagina chega com o token da meta dsd-csrf, a escolha de versao que o DA clica vai ao rascunho
   do job (decisao 167), gravado depois de o DA parar de clicar pela espera que o servidor manda; sem o token a tela
   continua so para ver. Todo botao com data-ato pede ao servidor um pedido de uso unico e abre a confirmacao na
   propria janela, com as duas respostas sem nada marcado e o foco no titulo (Enter nao confirma; Esc cancela);
   so o Confirmar manda o ato. Toda escrita leva o cabecalho X-Vapt-CSRF.
   M7a, fatia 2: o passo 1 tem as decisoes do DA em botoes (decisao 159): o arquivo de cada linkado, entre os
   candidatos do motor, e cada valor de spec que espera confirmacao. Cada botao leva o ato e os dados dele; depois do Confirmar a tela pede o estado de novo
   e redesenha o passo 1 e a lista do que falta. O que ainda nao tem botao aparece como bloqueio em texto simples.
   M7a, fatia 3: o passo 2 (Funcoes) e o Design system guardam as escolhas do DA no rascunho (vapt/tela/funcoes.py):
   a funcao por pasta ou por camada (a da pasta passa para dentro; a da camada vale sobre ela), a decisao das camadas
   cobertas no KV e a regra de escala e a ancora de cada funcao. Nada vem marcado: as opcoes sao as do esquema do
   briefing, mandadas pelo motor, e a funcao do briefing de teste nunca aparece como escolha. A heranca e a lista do que
   falta seguem a do motor (resolver e pendencias). Indeterminado vai ao rascunho mesmo sem a observacao, e a falta
   dela entra na lista do passo 2. Com a pagina parada, essa lista vem do servidor (estado.passo_2).
   M7a, fatia 4: a composicao e editada por familia, nunca peca a peca (decisoes 167 a 171). No palco, cada elemento
   e um botao: arrastar move, os cantos escalam por igual, a barrinha do meio de cada borda achata ou estica um lado
   so (0.20.0, decisao 222: so imagem, grafismo, fundo e foto, um elemento por vez), as setas movem 1 px (Shift,
   10 px), mais e menos escalam, Delete apaga; a barra embaixo do palco tem Diminuir, Aumentar, o campo Tamanho (M7b,
   D3: a porcentagem sobre o tamanho antes das edicoes; com o elemento esticado, a linha do escolhido diz a largura e a
   altura e tem "Voltar a proporcao"), Editar texto, Apagar e Desfazer. Durante o arraste so o no
   arrastado muda (transform), com uma linha discreta quando uma borda ou um centro encosta no de outro elemento; ao
   soltar, a edicao vai ao motor (/api/familia/previa), que a leva a cada arquivo da familia e alinha o mexido; o que o
   DA nao mexeu fica parado (0.9.5). O palco e as miniaturas de cada arquivo voltam desenhados. As edicoes e a versao ficam no
   rascunho; "Confirmar familia" e um ato da janela, com a confirmacao nela, e mexer depois volta a pedir a
   confirmacao. O texto editado vale so na familia (decisao 171), menos quando o DA copia o layout de outra familia
   (decisao 215: o texto copiado vira edicao desta), e a recusa do motor aparece no proprio editor.
   M7b, D5: o piso de escala ou de distancia que o elemento mexido pelo DA fura vem da previa em decisoes_do_da e sai
   com a marca discreta "Decisão do DA", com o valor no texto; "Pede ajuste" fica para o que o DA nao decidiu.
   Revisao do M7a: o passo 1 tem duas escolhas do DA que vao ao rascunho, sem nada marcado: a prancheta de onde a peca
   sai (so no PSD com pranchetas, com a previa de cada uma) e o giro de cada formato (o quarto de volta pede o
   sentido; o que a folha diz do giro aparece so como referencia). As duas mudam o layout: as familias voltam a pedir
   confirmacao e o passo 3 e montado de novo. Os avisos do servidor (o briefing salvo de outra versao do PSD ou das
   specs, e a tela que nao conseguiu se atualizar) ficam numa faixa logo abaixo do topo. */
(function () {
  const raiz = document.documentElement;
  /* 0.25.0 (decisao 232): os rotulos, os codigos e os textos que a tela divide com o Vapt chegam na meta
     vapt-vocabulario, que o servidor preenche uma vez ao abrir (vapt/tela/vocabulario_da_pagina.py). Sem ela a tela
     para antes de montar qualquer coisa */
  const metaVoc = document.querySelector('meta[name="vapt-vocabulario"]');
  let V = null;
  try { V = JSON.parse(metaVoc ? metaVoc.content : ''); } catch (e) { V = null; }
  if (!V || typeof V !== 'object') {
    document.getElementById('selo').textContent = 'A tela não conseguiu ler o estado do job.';
    raiz.dataset.pronto = 'erro';
    return;
  }
  // ESPELHO, comeco
  /* as contas que a pagina faz sem esperar o Vapt. Cada uma espelha uma conta do motor, citada ao lado. O bloco nao
     le a pagina, o estado nem a meta: tudo chega por parametro. Assim um teste recorta o texto entre as duas marcas e
     o roda num Chromium sem servidor, contra o Python (test_tela_espelho.py). As funcoes da pagina com o mesmo nome so
     chamam o bloco */
  const ESPELHO = (function () {
    /* a heranca do motor (briefing/modelo.py resolver): a camada coberta no KV nao herda da pasta; as outras pegam a
       escolha mais proxima, da propria camada para cima. p2: as escolhas do passo 2. arvore: os nos, o mapa por camada
       e as opcoes do passo 2. inversa: a troca da sugestao da decisao 10 */
    function resolver(n, p2, arvore, inversa) {
      if (!n) return null;
      const lid = String(n.camada);
      if (n.folha && n.coberta && !p2.funcoes[lid]) {
        const d = p2.cobertas[lid], sug = n.coberta.sugestao;
        if (d && inversa[sug]) return { funcao: d === 'aceita' ? sug : inversa[sug], por: 'decisao_10', raiz: n.camada };
        return null;
      }
      let x = n;
      while (x) {
        const e = p2.funcoes[String(x.camada)];
        if (e) return { funcao: e.funcao, por: x === n ? 'camada' : 'grupo', raiz: x.camada };
        x = x.pai === null ? null : arvore.por.get(x.pai);
      }
      return null;
    }
    // a funcao pede regra de escala e ancora (vapt/tela/funcoes.py opcoes)
    function geometria(f, opcoes) {
      const o = (opcoes.funcoes || []).find(function (x) { return x.id === f; });
      return o ? o.geometria : true;
    }
    function chaveDesign(r) { return r.funcao === 'indeterminado' ? 'c' + r.raiz : 'f' + r.funcao; }
    function designDe(chave, p2) {
      return (chave.charAt(0) === 'c' ? p2.design_camadas[chave.slice(1)] : p2.design[chave.slice(1)]) || null;
    }
    /* o que o Design system pede: uma entrada por funcao com geometria e uma por elemento indeterminado, na ordem do
       painel (vapt/tela/funcoes.py pendencias) */
    function vistasDoDesign(p2, arvore, inversa) {
      const vistas = [], por = new Map();
      arvore.nos.forEach(function (n) {
        if (!n.folha) return;
        const r = resolver(n, p2, arvore, inversa);
        if (!r || !geometria(r.funcao, arvore.opcoes)) return;
        const k = chaveDesign(r);
        if (!por.has(k)) { por.set(k, { chave: k, funcao: r.funcao, raiz: r.raiz, camadas: [] }); vistas.push(por.get(k)); }
        por.get(k).camadas.push(n.camada);
      });
      return vistas;
    }
    /* a observacao como o motor a le (o strip do Python): sem os brancos que o Python tira das pontas. O trim do JS
       e outro (ele tira o U+FEFF e deixa o U+0085 e o U+001C). O campo da observacao grava e avisa por esta regra */
    const BRANCO_DO_PYTHON = '[\\t\\n\\v\\f\\r\\x1c-\\x1f \\x85\\xa0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000]';
    const PONTAS_DO_PYTHON = new RegExp('^' + BRANCO_DO_PYTHON + '+|' + BRANCO_DO_PYTHON + '+$', 'g');
    function observacaoLimpa(t) { return String(t || '').replace(PONTAS_DO_PYTHON, ''); }
    function semObservacao(e) {
      return !!e && e.funcao === 'indeterminado' && !observacaoLimpa(e.observacao);
    }
    /* o que falta no passo 2 e no Design system, na ordem do painel (vapt/tela/funcoes.py pendencias e
       pendencias_na_tela). A camada ou a pasta com indeterminado sem observacao fica com ele (nao herda da pasta) e
       pede a observacao. nomeDaVista: o nome da funcao ou do elemento no detalhe do item. textos: o texto de cada
       tipo de item (funcoes.TEXTOS_DAS_PENDENCIAS) */
    function pendenciasP2(p2, arvore, inversa, nomeDaVista, textos) {
      const out = [];
      const item = function (tipo, detalhe, ir) { out.push({ texto: textos[tipo], detalhe: detalhe, ir: ir, tipo: tipo }); };
      arvore.nos.forEach(function (n) {
        const ir = { passo: 'funcoes', camada: n.camada };
        if (semObservacao(p2.funcoes[String(n.camada)])) { item('observacao', n.nome, ir); return; }
        if (!n.folha || resolver(n, p2, arvore, inversa)) return;
        item(n.coberta && !p2.funcoes[String(n.camada)] ? 'coberta' : 'funcao', n.nome, ir);
      });
      vistasDoDesign(p2, arvore, inversa).forEach(function (v) {
        const d = designDe(v.chave, p2) || {};
        const nome = nomeDaVista(v);
        if (!d.regra) item('regra', nome, { passo: 'design', chave: v.chave });
        if (!d.x || !d.y) item('ancora', nome, { passo: 'design', chave: v.chave });
      });
      return out;
    }
    // os elementos que a edicao mexe: o grupo (M7b, D1) ou o elemento so
    function membros(e) { return e.elementos || [e.elemento]; }
    /* o tamanho por igual de cada elemento (vapt.tela.edicao.escalas): o produto dos fatores das edicoes de escalar
       que o levam, sozinho ou no grupo. Apagar e a caixa copiada (decisao 215) voltam a 1 */
    function tamanhoDe(id, edicoes) {
      let s = 1;
      edicoes.forEach(function (e) {
        if ((e.acao === 'apagar' || e.acao === 'caixa') && e.elemento === id) s = 1;
        else if (e.acao === 'escalar' && membros(e).indexOf(id) >= 0) s *= e.fator;
      });
      return s;
    }
    /* decisao 222: [largura, altura] do elemento sobre o tamanho antes das edicoes do DA (vapt.tela.edicao.escalas_xy):
       apagar e caixa voltam a [1, 1], o escalar multiplica os dois eixos e o esticar cada um pelo seu. Sem esticar, os
       dois sao o mesmo produto de tamanhoDe, na mesma ordem */
    function tamanhoXY(id, edicoes) {
      let sx = 1;
      let sy = 1;
      edicoes.forEach(function (e) {
        if ((e.acao === 'apagar' || e.acao === 'caixa') && e.elemento === id) { sx = 1; sy = 1; }
        else if (e.acao === 'escalar' && membros(e).indexOf(id) >= 0) { sx *= e.fator; sy *= e.fator; }
        else if (e.acao === 'esticar' && e.elemento === id) { sx *= e.fator_x; sy *= e.fator_y; }
      });
      return [sx, sy];
    }
    /* [menor, maior] fator do eixo (0 largura, 1 altura) que deixa ele dentro dos limites do tamanho. lim: [menor,
       maior] tamanho (vapt.tela.edicao.limites_da_escala) */
    function faixaDoEixo(id, eixo, edicoes, lim) {
      const t = tamanhoXY(id, edicoes)[eixo];
      return [lim[0] / t, lim[1] / t];
    }
    /* [menor, maior] fator que deixa cada escolhido dentro dos limites do tamanho, em cada eixo (decisao 222; sem
       esticar, os dois eixos sao o tamanho de antes e a faixa e a mesma). O motor confere em escala_fora */
    function faixaDoFator(ids, edicoes, lim) {
      let fmin = 0;
      let fmax = Infinity;
      ids.forEach(function (i) {
        const xy = tamanhoXY(i, edicoes);
        fmin = Math.max(fmin, lim[0] / xy[0], lim[0] / xy[1]);
        fmax = Math.min(fmax, lim[1] / xy[0], lim[1] / xy[1]);
      });
      return [fmin, fmax];
    }
    /* o fator dentro da faixa, nas setas, nos botoes e no arraste. piso: o menor fator do arraste, que so a pagina
       tem */
    function naFaixa(faixa, f, piso) {
      return Math.min(faixa[1], Math.max(piso === undefined ? faixa[0] : Math.max(piso, faixa[0]), f));
    }
    // o fator gravado, com as casas da fracao
    function fracao(v, casas) { return Math.round(v * casas) / casas; }
    /* o leitor dos formatos digitados (0.9.2), espelho de vapt.specs.digitados.interpretar. So os brancos comuns
       (espaco, tab, espaco duro) e so os digitos 0 a 9: o \s e o \d do Python e do JS sao outros */
    const DIGITADOS_BRANCO = '[ \\t\\u00a0]';
    const DIGITADOS_SEPARADOR = /[,;\r\n]+/;
    const DIGITADOS_APARAR = new RegExp('^' + DIGITADOS_BRANCO + '+|' + DIGITADOS_BRANCO + '+$', 'g');
    // o numero aceita o milhar com ponto, como o DA escreve no Brasil ("1.080 x 1.920"; revisao do 0.9.2)
    const DIGITADOS_NUMERO = '([0-9]{1,3}(?:[.][0-9]{3})+|[0-9]+)';
    const DIGITADOS_MEDIDA = new RegExp('^' + DIGITADOS_BRANCO + '*' + DIGITADOS_NUMERO + DIGITADOS_BRANCO + '*(?:px)?' +
      DIGITADOS_BRANCO + '*[xX×*]' + DIGITADOS_BRANCO + '*' + DIGITADOS_NUMERO + DIGITADOS_BRANCO + '*(?:px)?' +
      DIGITADOS_BRANCO + '*$', 'i');
    const DIGITADOS_DECIMAL = /[0-9][.][0-9]/;
    /* {medidas: [[l, a]], erros: [{codigo, trecho, largura, altura}]}. r: os limites do motor (lido.specs.digitados) */
    function interpretarFormatos(texto, r) {
      const erro = function (codigo, trecho, l, a) {
        return { codigo: codigo, trecho: trecho === undefined ? null : trecho, largura: l === undefined ? null : l, altura: a === undefined ? null : a };
      };
      if (typeof texto !== 'string') return { medidas: [], erros: [erro('vazio')] };
      // o limite conta caracteres, como o len do motor. O length do JS conta o emoji duas vezes
      if (texto.length > r.texto_max && Array.from(texto).length > r.texto_max) {
        return { medidas: [], erros: [erro('texto_longo')] };
      }
      const pedacos = texto.split(DIGITADOS_SEPARADOR).map(function (p) { return p.replace(DIGITADOS_APARAR, ''); })
        .filter(function (p) { return p !== ''; });
      if (!pedacos.length) return { medidas: [], erros: [erro('vazio')] };
      const medidas = [];
      const erros = [];
      const repetidas = new Set();
      pedacos.forEach(function (p) {
        const m = DIGITADOS_MEDIDA.exec(p);
        if (!m) { erros.push(erro(DIGITADOS_DECIMAL.test(p) ? 'nao_inteiro' : 'nao_entendido', p)); return; }
        const l = Number(m[1].split('.').join(''));
        const a = Number(m[2].split('.').join(''));
        const chave = l + 'x' + a;
        if (Math.min(l, a) < r.lado_min) erros.push(erro('pequeno', null, l, a));
        else if (Math.max(l, a) > r.lado_max) erros.push(erro('grande', null, l, a));
        else if (medidas.some(function (x) { return x[0] === l && x[1] === a; })) {
          if (!repetidas.has(chave)) { repetidas.add(chave); erros.push(erro('repetido_no_texto', null, l, a)); }
        } else medidas.push([l, a]);
      });
      return { medidas: medidas, erros: erros };
    }
    /* o encaixe do motor depois de uma edicao (vapt/layout/edicao.py normalizar), para a linha guia do arraste mostrar
       a linha em que o Vapt vai encaixar o elemento quando o DA soltar. A conta e a do Python, passo a passo e
       na mesma ordem das operacoes, para dar os mesmos floats: as duas passadas (o alinhamento do KV primeiro), a
       linha mais perto primeiro com o empate pelos ids, o par que ja divide uma linha fica, a linha deixada para tras
       nao puxa (antes), o grupo anda inteiro e o preso no quadro nao anda. p: os argumentos pelo nome, os mesmos de
       normalizar (argumentosDoEncaixe), mais tolerancia, a fracao do lado maior que o motor le de limites. As caixas
       sao objetos {id: [x0, y0, x1, y1]}; presos, pares [id, eixo]. O valor de cada alinhado sai sem as 4 casas do
       motor: a linha so desenha, e o round do Python (o decimal exato, empate para o par) nao tem igual direto no JS */
    const LINHAS_DO_EIXO = { x: [['esquerda', 0, null], ['centro', 0, 2], ['direita', 2, null]],
      y: [['topo', 1, null], ['meio', 1, 3], ['base', 3, null]] };
    const EIXOS_DO_ENCAIXE = ['x', 'y'];
    // a folga numerica do motor para duas linhas no mesmo valor (vapt/layout/edicao.py IGUAL)
    const LINHA_IGUAL = 1e-6;
    function tem(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
    function linhaDe(c, eixo, nome) {
      const l = LINHAS_DO_EIXO[eixo];
      for (let i = 0; i < l.length; i++) {
        // a soma e depois a metade, como o motor: a outra ordem muda o ultimo bit e vira o teste de "<= tol"
        if (l[i][0] === nome) return l[i][2] === null ? c[l[i][1]] : (c[l[i][1]] + c[l[i][2]]) * 0.5;
      }
      throw new Error(nome);
    }
    function deslocarNoEixo(c, eixo, d) {
      return eixo === 'x' ? [c[0] + d, c[1], c[2] + d, c[3]] : [c[0], c[1] + d, c[2], c[3] + d];
    }
    /* a ordem das tuplas do Python: numero com numero, texto com texto pelo codigo de cada caractere (o sort e o <
       do JS, nunca localeCompare), lista com lista item a item */
    function compararTuplas(a, b) {
      for (let i = 0; i < Math.min(a.length, b.length); i++) {
        const x = a[i];
        const y = b[i];
        if (Array.isArray(x)) {
          const c = compararTuplas(x, y);
          if (c) return c;
        } else if (x < y) return -1;
        else if (x > y) return 1;
      }
      return a.length - b.length;
    }
    function menorTupla(lista) { return lista.slice().sort(compararTuplas)[0]; }
    // a chave do par (id, eixo) num Set: o id do elemento nunca tem o caractere zero
    function parDoEixo(k, eixo) { return k + '\u0000' + eixo; }
    function normalizar(p) {
      const tol = p.tolerancia * Math.max(p.W, p.H);
      const tolKv = p.kv_tamanho ? p.tolerancia * Math.max(p.kv_tamanho[0], p.kv_tamanho[1]) : null;
      const kv = p.kv_caixas || null;
      const presos = new Set((p.presos || []).map(function (x) { return parDoEixo(x[0], x[1]); }));
      const antes = p.antes || null;
      const caixas = new Map();
      Object.keys(p.caixas).sort().forEach(function (k) { caixas.set(k, p.caixas[k].slice()); });
      const junto = new Map();
      Object.keys(p.acompanham || {}).sort().forEach(function (k) {
        if (!caixas.has(k)) junto.set(k, p.acompanham[k].slice());
      });
      const grupoDe = new Map();
      (p.grupos || []).forEach(function (g) { g.forEach(function (k) { grupoDe.set(k, g.slice()); }); });
      const meus = function (k) { return grupoDe.get(k) || [k]; };
      // o que anda nesta edicao: o mexido e o grupo dele; o resto fica (decisao 185)
      const andam = new Set(p.mexidos);
      p.mexidos.forEach(function (m) { meus(m).forEach(function (x) { andam.add(x); }); });
      const feitos = new Set();
      const alinhados = [];
      function aFrente(m, o, eixo, n) {
        if (!antes || !tem(antes, m)) return true;
        const v0 = linhaDe(antes[m], eixo, n);
        const andou = linhaDe(caixas.get(m), eixo, n) - v0;
        const falta = linhaDe(caixas.get(o), eixo, n) - v0;
        return Math.abs(andou) > LINHA_IGUAL && Math.abs(falta) > LINHA_IGUAL && (andou > 0) === (falta > 0);
      }
      function pertoDe(m, o, eixo) {
        const difs = LINHAS_DO_EIXO[eixo].map(function (l) {
          return [Math.abs(linhaDe(caixas.get(m), eixo, l[0]) - linhaDe(caixas.get(o), eixo, l[0])), l[0]];
        });
        if (difs.some(function (x) { return x[0] <= LINHA_IGUAL; })) return [];
        return difs.filter(function (x) { return x[0] <= tol && aFrente(m, o, eixo, x[1]); });
      }
      function preso(k, eixo) { return meus(k).some(function (x) { return presos.has(parDoEixo(x, eixo)); }); }
      function encaixarNoMotor(anda, fica, eixo, nome) {
        if (preso(anda, eixo) || feitos.has(parDoEixo(anda, eixo))) return;
        const valor = linhaDe(caixas.get(fica), eixo, nome);
        const d = valor - linhaDe(caixas.get(anda), eixo, nome);
        meus(anda).forEach(function (k) {
          [caixas, junto].forEach(function (onde) {
            if (onde.has(k)) onde.set(k, deslocarNoEixo(onde.get(k), eixo, d));
          });
          feitos.add(parDoEixo(k, eixo));
        });
        alinhados.push({ elementos: [anda, fica], eixo: eixo, linha: nome, valor: valor });
      }
      function doKv(m, o, eixo, perto) {
        if (!(kv && tolKv !== null && tem(kv, m) && tem(kv, o))) return [];
        return perto.filter(function (x) {
          return Math.abs(linhaDe(kv[m], eixo, x[1]) - linhaDe(kv[o], eixo, x[1])) <= tolKv;
        });
      }
      function linhaDoKv(k, eixo, fica) {
        if (!(kv && tolKv !== null)) return false;
        const grupo = meus(k);
        return grupo.some(function (g) {
          if (!caixas.has(g) || !tem(kv, g)) return false;
          return Array.from(caixas.keys()).some(function (x) {
            if (x === fica || grupo.indexOf(x) >= 0 || !tem(kv, x)) return false;
            return LINHAS_DO_EIXO[eixo].some(function (l) {
              return Math.abs(linhaDe(caixas.get(g), eixo, l[0]) - linhaDe(caixas.get(x), eixo, l[0])) <= LINHA_IGUAL &&
                Math.abs(linhaDe(kv[g], eixo, l[0]) - linhaDe(kv[x], eixo, l[0])) <= tolKv;
            });
          });
        });
      }
      // o mexido com cada vizinho que nao anda com ele, na ordem do sorted do Python
      const pares = [];
      const vizinhos = Array.from(caixas.keys()).sort().filter(function (o) { return !andam.has(o); });
      Array.from(new Set(p.mexidos)).sort().forEach(function (m) {
        if (!caixas.has(m)) return;
        vizinhos.forEach(function (o) { EIXOS_DO_ENCAIXE.forEach(function (eixo) { pares.push([m, o, eixo]); }); });
      });
      // a linha mais perto primeiro, e o empate pelos ids: a ordem sai das posicoes atuais, uma vez por passada
      function maisPertoPrimeiro(lista) {
        const cands = [];
        pares.forEach(function (x) {
          const perto = lista(x[0], x[1], x[2]);
          if (!perto.length) return;
          const mn = menorTupla(perto);
          cands.push([mn[0], x[2], mn[1], [x[0], x[1]].sort(), x[0], x[1]]);
        });
        return cands.sort(compararTuplas).map(function (c) { return [c[4], c[5], c[1]]; });
      }
      // 1a passada: o alinhamento do KV vence, o mexido volta para a linha do outro
      maisPertoPrimeiro(function (m, o, eixo) { return doKv(m, o, eixo, pertoDe(m, o, eixo)); }).forEach(function (x) {
        const noKv = doKv(x[0], x[1], x[2], pertoDe(x[0], x[1], x[2]));
        if (noKv.length) encaixarNoMotor(x[0], x[1], x[2], menorTupla(noKv)[1]);
      });
      // 2a passada: o resto, com as posicoes da primeira
      maisPertoPrimeiro(function (m, o, eixo) {
        return doKv(m, o, eixo, pertoDe(m, o, eixo)).length ? [] : pertoDe(m, o, eixo);
      }).forEach(function (x) {
        const perto = pertoDe(x[0], x[1], x[2]);
        if (!perto.length || doKv(x[0], x[1], x[2], perto).length || linhaDoKv(x[0], x[2], x[1])) return;
        encaixarNoMotor(x[0], x[1], x[2], menorTupla(perto)[1]);
      });
      const saida = {};
      caixas.forEach(function (c, k) { saida[k] = c; });
      junto.forEach(function (c, k) { saida[k] = c; });
      return { caixas: saida, alinhados: alinhados };
    }
    /* os argumentos de normalizar a partir das entradas do encaixe que a previa manda (vapt/layout/edicao.py
       entradas_do_encaixe e argumentos_do_encaixe): so as caixas de conteudo entram na conta, e o membro do grupo fora
       dela anda junto. ent le so as chaves de CHAVES_DO_ENCAIXE */
    function argumentosDoEncaixe(ent, mexidos, grupos, presos, antes) {
      const dentro = new Set(ent.conteudo);
      const so = {};
      Object.keys(ent.caixas).forEach(function (k) { if (dentro.has(k)) so[k] = ent.caixas[k]; });
      const junto = {};
      grupos.forEach(function (g) {
        g.forEach(function (k) { if (tem(ent.caixas, k) && !tem(so, k)) junto[k] = ent.caixas[k]; });
      });
      return { caixas: so, mexidos: mexidos, W: ent.largura, H: ent.altura, tolerancia: ent.tolerancia,
        kv_caixas: ent.kv_caixas, kv_tamanho: ent.kv_tamanho, grupos: grupos, acompanham: junto, presos: presos,
        antes: antes };
    }
    /* o encaixe que o motor faz no mover do arraste (vapt/layout/edicao.py editar, a ultima edicao): ids andam fx, fy
       (as fracoes que a pagina grava, ja com o encaixe leve) vezes o W e o H do motor, como aplicar faz, e normalizar
       roda sobre as entradas. O grupo da edicao e a lista dela. Os presos ficam vazios: o mover tira do quadro os eixos
       em que anda, e no eixo parado o motor nao encaixa (antes), entao os presos nunca mudam o encaixe do mover */
    function encaixeDoArraste(ent, ids, fx, fy) {
      const dx = fx * ent.largura;
      const dy = fy * ent.altura;
      const mexidos = ids.filter(function (k) { return tem(ent.caixas, k); });
      const caixas = {};
      const antes = {};
      Object.keys(ent.caixas).forEach(function (k) { caixas[k] = ent.caixas[k]; });
      mexidos.forEach(function (k) {
        const c = ent.caixas[k];
        antes[k] = c;
        caixas[k] = [c[0] + dx, c[1] + dy, c[2] + dx, c[3] + dy];
      });
      const agora = { largura: ent.largura, altura: ent.altura, tolerancia: ent.tolerancia, conteudo: ent.conteudo,
        caixas: caixas, kv_caixas: ent.kv_caixas, kv_tamanho: ent.kv_tamanho };
      return normalizar(argumentosDoEncaixe(agora, mexidos, mexidos.length > 1 ? [mexidos] : [], [], antes));
    }
    /* a linha guia do arraste: a linha de cada eixo em que o motor vai encaixar o elemento ou o grupo, no formato de
       guias ({x: {valor}, y: {valor}}, null no eixo sem encaixe). O grupo encaixa uma vez por eixo. null quando
       nenhum dos ids e conteudo do motor (grafismo, foto, fundo): o motor nao os encaixa, eles ficam onde o encaixe
       leve da pagina os deixou, e a guia certa e a do encaixe leve */
    function guiaDoArraste(ent, ids, fx, fy) {
      if (!ids.some(function (k) { return tem(ent.caixas, k) && ent.conteudo.indexOf(k) >= 0; })) return null;
      const melhor = { x: null, y: null };
      encaixeDoArraste(ent, ids, fx, fy).alinhados.forEach(function (a) {
        melhor[a.eixo] = { valor: a.valor, linha: a.linha, elementos: a.elementos };
      });
      return melhor;
    }
    /* a guia que a pagina desenha: a do motor em cada eixo em que ele encaixa. No eixo em que o motor nao encaixa, o
       no fica onde o encaixe leve o deixou, e a guia desse eixo e a do encaixe leve (leve). motor null (nenhum
       arrastado no conteudo do motor): so a leve */
    function guiaComLeve(motor, leve) {
      if (!motor) return leve;
      return { x: motor.x || leve.x, y: motor.y || leve.y };
    }
    return { normalizar: normalizar, argumentosDoEncaixe: argumentosDoEncaixe, guiaDoArraste: guiaDoArraste,
      guiaComLeve: guiaComLeve, resolver: resolver, geometria: geometria, designDe: designDe, vistasDoDesign: vistasDoDesign,
      pendenciasP2: pendenciasP2, membros: membros, tamanhoDe: tamanhoDe, tamanhoXY: tamanhoXY,
      faixaDoEixo: faixaDoEixo, faixaDoFator: faixaDoFator, naFaixa: naFaixa, fracao: fracao,
      DIGITADOS_APARAR: DIGITADOS_APARAR, interpretarFormatos: interpretarFormatos, observacaoLimpa: observacaoLimpa };
  })();
  // ESPELHO, fim
  const SELOS = {
    // F7 (4.10): a proposta diz quem propos e o que falta, sem a palavra que assusta
    proposta: 'Proposta do Vapt, ainda sem a sua confirmação',
    escala_pura: 'Escala pura, medida',
    devolvido: 'Sem proposta ainda',
    kv: 'Mestre do KV'
  };
  /* decisao 164: nenhum formato e devolvido ao designer sem sugestao; o formato que a derivacao devolve chega com as
     versoes da galeria do motor, e so cai nos fantasmas quando a galeria nao montou nenhuma */
  const SELOS_CURTOS = { proposta: 'Proposta', escala_pura: 'Escala pura', devolvido: 'Sem proposta ainda',
    galeria: 'Versões para escolher', confirmada: 'Confirmada' };
  const SELO_VARIANTE = 'ainda sem a sua confirmação';
  /* as marcas discretas da variante: o codigo do aviso do motor vira um nome curto; o texto inteiro vai no title. Os
     codigos e os nomes vem da tabela (vapt/vocabulario/motivos.py MARCAS_DA_GALERIA e MARCA_GERAL) */
  const MARCAS = V.marcas_da_galeria;
  const MARCA_FALHA = 'Pede ajuste';
  /* M7b, D5: o piso que o DA furou com a edicao dele; o valor vai no texto, e a marca nao e de alerta */
  const MARCA_DO_DA = 'Decisão do DA';
  const MARCA_GERAL = V.marca_geral;
  const APOIO = 'apoio de desenho, não gravado';
  const SEM_REGRA = 'sem regra';
  const POR = { camada: 'da própria camada', grupo: 'herdada da pasta', decisao_10: 'pela sugestão para camada coberta' };
  /* M7c, S4 (decisao 190, Q4): a frase que pede sugestoes ao Claude (vapt/tela/funcoes.py FRASE_PEDIR_SUGESTOES). A
     tela nunca chama o Claude; ela so mostra a sugestao que o Vapt conferiu.
     F5 (S7): a frase vem com o botao que copia o pedido. O que vai para a area de transferencia continua sendo
     "quero sugestões", a frase que a skill sugerir-funcoes conhece */
  const FRASE_PEDIR_SUGESTOES = 'Quer sugestões de função? Copie o pedido e cole no chat do Claude.';
  const PEDIDO_SUGESTOES = 'quero sugestões';
  const BOTAO_COPIAR_PEDIDO = 'Copiar o pedido';
  const PEDIDO_COPIADO = 'Copiado. Cole no chat do Claude.';
  const PEDIDO_NAO_COPIADO = 'Não deu para copiar. Escreva ao Claude: ' + PEDIDO_SUGESTOES;
  /* decisoes 190 (Q7) e 192, mantidas pela 229 (2): o risco da miniatura (vapt/tela/funcoes.py AVISO_MINIATURA).
     F5 (S8): o texto de 11/12 */
  const AVISO_MINIATURA = 'O Claude recebe uma miniatura do KV sem as camadas de texto. Uma letra desenhada, em imagem ou em forma, pode ir junto, porque o Vapt não a reconhece como texto.';
  // F5 (S10): a caixa da explicacao das funcoes, sem funcao sob o mouse ou com o foco
  const LER_FUNCAO = 'Passe o mouse numa função para ver o que ela faz.';
  /* F5 (2.1): os grupos de funcao que abrem primeiro para cada tipo de camada (os tipos do laudo). O tipo fora daqui
     (pasta, prancheta, outro) mostra todos os grupos abertos */
  const CLASSES_DO_TIPO = {
    texto: ['texto'],
    pixel: ['base', 'marca'], smart_embutido: ['base', 'marca'], smart_linkado: ['base', 'marca'],
    forma: ['base', 'marca'], cor_solida: ['base', 'marca'], preenchimento: ['base', 'marca'],
    ajuste: ['global']
  };
  const OUTRAS_FUNCOES = 'Outras funções';
  /* F5 (2.1): uma ordem so dos grupos de funcao, na frente e no "tudo aberto". Imagem e fundo e Marca ficam juntos, e
     Texto vem sempre depois deles */
  const ORDEM_DAS_CLASSES = ['base', 'marca', 'texto', 'global', 'fora', 'indeterminado'];
  /* F5 (2.8): o aviso passageiro quando o Faltam sobe por uma funcao nova. Ele fica parado enquanto o mouse esta sobre
     o Faltam ou sobre o aviso, e some um pouco depois que o mouse sai */
  const MAIS_FALTAM_MS = 7000;
  const MAIS_FALTAM_SAIDA_MS = 2500;
  // F5: o painel vazio do passo 2 fala de varias camadas
  const PASSO2_VAZIO = 'Escolha uma ou mais camadas à esquerda. A função dada a uma pasta passa para as camadas de ' +
    'dentro, e você pode trocar uma camada depois.';
  // a consulta leve do sha256 das sugestoes, so com o passo 2 aberto
  const SUGESTOES_MS = 3000;
  const SO_PARA_VER = 'Nesta janela a tela só mostra. As escolhas ficam para a janela que o Vapt abre para você.';
  /* as funcoes de camada com acento, para o DA; o id cru nunca vai a tela. A tabela vem de
     vapt/vocabulario/funcoes_de_camada.py (ROTULO). F5 (S10): com a linha que explica cada uma (TEXTO), mostrada ao
     passar o mouse e com o foco */
  const FUNCOES = {};
  const FUNCOES_TEXTO = {};
  V.funcoes.forEach(function (f) { FUNCOES[f.id] = f.rotulo; FUNCOES_TEXTO[f.id] = f.texto; });
  /* os identificadores do motor em portugues para o DA. As regras de escala e o que cada uma faz, em palavras de
     designer, vem de vapt/vocabulario/regras_de_escala.py (ROTULO e TEXTO); os tipos de camada sao os do laudo */
  const REGRAS = {};
  const REGRAS_TEXTO = {};
  V.regras.forEach(function (r) { REGRAS[r.id] = r.rotulo; REGRAS_TEXTO[r.id] = r.texto; });
  const TIPOS = {
    texto: 'texto', forma: 'forma', pixel: 'imagem', cor_solida: 'cor sólida', preenchimento: 'preenchimento',
    grupo: 'pasta de camadas', prancheta: 'prancheta', smart_embutido: 'objeto inteligente embutido',
    smart_linkado: 'objeto inteligente linkado', ajuste: 'camada de ajuste', outro: 'outro tipo'
  };
  const ANCORA_X = { esquerda: 'à esquerda', centro: 'no centro', direita: 'à direita' };
  const ANCORA_Y = { topo: 'No topo', meio: 'No meio', base: 'Na base' };
  /* 0.15.0: a ancora dita como o ponto do elemento que fica preso, para nao ser lida como o lugar no quadro */
  const PRESO_Y = { topo: 'pelo alto,', meio: 'pelo meio,', base: 'pela base,' };
  const ANCORA_EXPLICA = 'A âncora é o ponto do elemento que fica preso quando o formato muda. O lugar dele já vem do KV.';
  /* F4 da critica de 10/12 (3.2): a legenda dos desenhos de Tamanho e a frase da explicacao sem regra escolhida */
  const DESENHOS_DO_TAMANHO = 'Os desenhos mostram o elemento num formato estreito e menor que o KV, em pé, e num largo ' +
    'e maior, deitado. Quando o elemento fica menor que a regra, o tracejado mostra que ela pedia mais.';
  const NOTA_PARTE_SOLTA = 'A parte que não encosta na borda do KV não passa do tamanho de Cabe inteiro na peça.';
  const ESCOLHA_UMA_REGRA = 'Escolha uma regra. Passe o mouse num desenho para ler o que ela faz.';
  const SEM_REGRA_AINDA = 'Nenhuma regra escolhida ainda.';
  /* as classes das funcoes como grupos de botoes do passo 2, e a inversa da decisao 10. As duas vem da tabela
     (vapt/vocabulario/funcoes_de_camada.py ROTULOS_DAS_CLASSES e INVERSA_DECISAO_10) */
  const CLASSES_FUNCAO = V.classes;
  const INVERSA = V.inversa_decisao_10;
  /* 0.9.2 (A2): o Design system vem antes das Famílias, porque as famílias dependem dele */
  const PASSOS = { lido: 1, funcoes: 2, design: 3, pecas: 4, formatos: 5 };
  const NOMES_PASSOS = { lido: 'O que eu li', funcoes: 'Funções', design: 'Design system', pecas: 'Famílias',
    formatos: 'Render e aprovação' };
  const AMOSTRA = 'Aa Bb Cc 0123';
  const PASSO_ZOOM = 1.25;
  const MARGEM = 40;
  const MINI = { largura: 216, altura: 104, baixa: 84 };
  /* F7 (4.11): a miniatura da versao e da oferta 1,5 vez mais alta (antes 88 x 64), em cima da frase, com os cartoes
     dois por linha: 104 px de largura (o que cabe na coluna do cartao na galeria de 300 px, tambem com a barra de
     rolagem; a peca deitada fica limitada por ela) e 96 de altura; na janela baixa, de ate 740 px de altura (2048 x 720,
     1280 x 720), 72 de altura. Revisao da F7: o corte voltou aos 740 px aprovados (estava em 800, o que deixava 1280 x
     800 com 72). Com a oferta aberta, 1280 x 800 mostra 2 das 4 versoes da peca em pe ou quadrada inteiras (a lista
     tem 349 e 332 px, e duas linhas de cartoes de 174 pedem 358). O quadro (tela.css, .var-quadro) abraca a
     miniatura: nada e cortado. Cartao e oferta usam a mesma altura, guardada ao montar a galeria (alturaMiniVariante);
     a janela que passa dos 740 px redesenha as duas listas */
  const MINI_VARIANTE = { largura: 104, altura: 96, baixa: 72, janelaBaixa: 740 };
  const miniDaGaleria = { altura: null };
  function alturaMiniVariante() {
    return window.innerHeight <= MINI_VARIANTE.janelaBaixa ? MINI_VARIANTE.baixa : MINI_VARIANTE.altura;
  }
  function caixaMiniVariante(no, palco) {
    if (miniDaGaleria.altura === null) miniDaGaleria.altura = alturaMiniVariante();
    miniDesenhada.set(no, palco);
    caixaMini(no, palco.largura, palco.altura, MINI_VARIANTE.largura, miniDaGaleria.altura);
  }
  // o palco de cada miniatura da galeria e das ofertas, para redesenhar na altura nova
  const miniDesenhada = new WeakMap();
  function redesenharMiniaturas() {
    const nova = alturaMiniVariante();
    if (miniDaGaleria.altura === null || nova === miniDaGaleria.altura) return;
    miniDaGaleria.altura = nova;
    document.querySelectorAll('#variantes .mini-palco, #ofertas .mini-palco').forEach(function (no) {
      const palco = miniDesenhada.get(no);
      if (!palco) return;
      caixaMiniVariante(no, palco);
      desenharPalco(no, palco, { miniatura: true });
    });
  }
  /* decisao 199 (0.10.0): a faixa "Como fica em cada arquivo" mostra cada arquivo legivel, com cerca de 200 px de
     altura, pela mesma conta do "Salvar e seguir"; o "Ver grande" usa o espaco da janela */
  // baixa e baixa_coluna: a altura na tela de ate 800 px de altura, com a faixa embaixo do palco ou na coluna; coluna:
  // a largura de cada arquivo na coluna a direita do palco, na janela de 1500 px ou mais (tela.css)
  // revisao da 0.10.0: abaixo de 1500 px, a coluna vale na janela deitada com o arquivo de edicao em pe ou quadrado (ate
  // 1,2 de largura sobre altura), mais fina (coluna_estreita, com a coluna de 220 px do tela.css)
  const MINI_MEMBRO = { largura: 280, altura: 200, baixa: 100, baixa_coluna: 132, coluna: 226, coluna_estreita: 182,
    janela_coluna: 1500, coluna_ate_proporcao: 1.2 };
  const SELO_IGUAL = 'Igual ao seu';
  const SELO_AJUSTADO = 'Ajustado pelo Vapt';
  const SELO_PEDE = 'Pede ajuste';
  const SELO_SEU = 'Arquivo de edição';
  const SELO_SEM_LAYOUT = 'Sem layout ainda';
  const NAO_EDITA_AQUI = 'Este arquivo segue o layout do arquivo de edição. Edite no palco, e ele acompanha.';
  let estado = null;
  const familiaCss = new Map();
  const previas = new Map();
  const previasSalvas = new Map();
  const vista = { k: null, limpo: false, nomes: false, sangria: false, formato: null, modelo: null, modeloDe: null, variante: null,
    familia: null, grupo: null };
  const metaCsrf = document.querySelector('meta[name="dsd-csrf"]');
  const csrf = metaCsrf ? metaCsrf.content : '';
  const escrita = csrf !== '';
  // revisao da F1 (4.7): na janela so para ver o palco nao responde ao mouse; ali os nomes abrem ligados
  vista.nomes = !escrita;
  /* pedido: o numero do autosave mais novo mandado. aplicado: o numero do autosave cuja resposta a pagina aplicou
     por ultimo (gravarRascunho) */
  const rascunho = { job: null, laudo: null, espera: null, espera_id: null, gravando: null, recusada: false, familias: {},
    tentativas: 0, pedido: 0, aplicado: 0 };
  /* revisao 1 da fase D: as esperas antes de cada nova tentativa do rascunho que nao gravou */
  const REPETIR_RASCUNHO_MS = [1000, 2000, 4000, 8000, 8000];
  // o estado pedido de novo quando as escolhas estao salvas e o servidor ainda mostra outras (mostrarEspera)
  const REPETIR_ESTADO_MS = [2000, 4000, 8000, 16000, 30000];
  const estadoDeNovo = { espera_id: null, vezes: 0 };
  /* as escolhas do passo 2 e do Design system, na forma do rascunho (vapt/tela/funcoes.py) */
  const CAMPOS_P2 = ['funcoes', 'cobertas', 'design', 'design_camadas'];
  const p2 = { funcoes: {}, cobertas: {}, design: {}, design_camadas: {} };
  /* o texto de cada item da lista do passo 2 e o nome do elemento indeterminado, os mesmos do estado */
  const PENDENCIAS_P2 = V.pendencias_do_passo_2;
  /* M7c, S4: a sugestao do Claude que o Vapt conferiu (GET /api/sugestoes), por camada ou pasta. Ela so aparece:
     nunca entra em p2 sem o clique do DA em "Usar". chegou: a leitura nova que espera o "Mostrar" */
  const sug = { sha: null, por: new Map(), chegou: null, lida: false, consultando: false };
  /* as escolhas do passo 1 (revisao do M7a): a prancheta (id do quadro) e o giro por chave do formato na folha */
  const p1 = { quadro: null, rotacoes: {} };
  const giroSemSentido = {}; // quarto de volta escolhido sem o sentido: fica so na tela ate o DA escolher o sentido
  // decisao 209: o segmentado da tabela e estreito; o nome inteiro fica no aria-label. F6 (1.5): o sinal de grau, e
  // cada botao com o desenho do formato ja girado (desenhoDoGiro). O nome falado leva o texto visivel (o comando de voz
  // acha o botao pelo que o DA le)
  const GIROS = [[0, 'Sem giro', 'Sem giro'], [90, '90°', 'Girar 90°'], [180, '180°', 'Girar 180°'],
    [270, '270°', 'Girar 270°']];
  const SENTIDOS = [['horario', 'Horário'], ['anti_horario', 'Anti-horário']];
  const TEXTO_RASCUNHO = {
    pronto: 'Suas escolhas ficam salvas no rascunho',
    pendente: 'Salvando no rascunho', // revisao 2 da fase D: a mudanca que espera a gravacao nunca parece salva
    salvando: 'Salvando no rascunho',
    salvo: 'Salvo no rascunho',
    erro: 'Não foi possível salvar a última escolha. Ela continua na tela, e o Vapt tenta de novo sozinho.',
    erro_parado: 'Não foi possível salvar a última escolha. Ela continua na tela. Faça uma mudança para tentar de novo.',
    // F8 (T4): a janela do Vapt fora (status 0, sem resposta nenhuma). A mudanca nova tenta de novo (mudouRascunho); o
    // caminho de quando a falha continua fica no title (SE_A_FALHA_CONTINUAR)
    sem_resposta: 'O Vapt não está respondendo. Confira se a janela do Vapt está aberta. A próxima escolha tenta de novo.',
    // F8 (T4): a recusa sem motivo do servidor (a da seguranca): tentar de novo nao resolve, e a pagina nao tenta
    recusada: 'O Vapt não aceitou a última escolha. Feche esta janela e peça ao Claude para abrir a tela de novo.',
    // F8 (T4): a recusa com motivo do servidor (o PSD relido): o motivo, com o que fazer, fica no aviso acima dos botoes
    com_motivo: 'A última escolha não foi salva. O motivo está no aviso, acima dos botões.',
    // F8 (T4): a leitura do rascunho na abertura falhou: sem ela nada grava (rascunho.espera fica nulo)
    leitura: 'A tela não conseguiu ler o rascunho. Feche esta janela e peça ao Claude para abrir a tela de novo.',
    outro_laudo: 'O PSD foi lido de novo, e as escolhas antigas ficaram de fora. Comece pelas versões desta leitura.'
  };
  const NOTA_GALERIA_RASCUNHO = 'Escolha uma versão para começar. A escolha fica salva no rascunho.';
  // F1 (4.3, 10/12): a galeria da familia confirmada diz a versao confirmada; trocar de versao tira a confirmacao
  // (escolherNoRascunho)
  function notaGaleriaConfirmada(ordem) {
    return 'Versão ' + ordem + ' confirmada. Trocar de versão pede nova confirmação.';
  }
  /* decisao 215: "Copiar o layout de outra familia". A copia vem do servidor (o ato da janela) e vira edicoes desta
     familia; as frases da tela que falam dela. O Desfazer tira a copia inteira num clique (resposta 2 do Duda) */
  const COPIAR_NOTA = 'Escolha o arquivo de onde vem o layout. Ele vira o ponto de partida deste arquivo, e depois ' +
    'você ajusta aqui.';
  function notaCopiado(orig) { return 'O layout deste arquivo veio do ' + orig + '.'; }
  function notaGaleriaCopiada(orig) {
    return 'Este arquivo segue o layout copiado do ' + orig + '. Para voltar às versões do Vapt, use Desfazer até ' +
      'a cópia sair: ela sai inteira, num clique só.';
  }
  function msgDesfezCopia(orig) {
    return 'A cópia do layout do ' + orig + ' saiu. A família voltou a ser como era antes dela.';
  }
  // revisao 2 da 215: o Desfazer da copia cuja gravacao falhou ainda nao chegou ao servidor
  const MSG_DESFAZER_NAO_SALVO = 'O Desfazer anterior ainda não foi salvo. Espere o Vapt salvar e desfaça de novo.';
  function copiaSemEfeito(orig, arquivo) {
    return 'O layout copiado do ' + orig + ' era do ' + arquivo + ' e deixou de valer aqui, porque o arquivo de ' +
      'edição ou a medida mudou. Use Desfazer para tirar a cópia, ou copie de novo.';
  }
  // a gravacao recusada porque a copia mudou no servidor. A frase vem da tabela (vapt.tela.servidor.MOTIVO_COPIA_MUDOU)
  const MSG_COPIA_MUDOU = V.textos.copia_mudou;
  // os atos que mudam a estrutura da familia: com a janela deles aberta, nada vai ao rascunho sozinho (decisao 215, M5)
  const ATOS_DA_ESTRUTURA = ['familia_arquivo', 'familia_separar', 'familia_juntar', 'familia_copiar'];
  /* edicao por familia (fatia 4) */
  const ed = { previa: null, pedido: 0, selecionado: null, tecla: 0, arraste: null, esperaQuebra: null,
    /* M7b, D1: os elementos escolhidos juntos (o selecionado e o ultimo deles) e o modo "Escolher vários" */
    selecao: [], varios: false,
    /* 0.9.4 (Linhas do DA): os membros da previa em que o texto editado passa da borda, medidos no palco */
    bordas: { previa: null, formatos: {} },
    /* M7b, D2: por onde alinhar no quadro (a margem ou a area segura de cada arquivo) e o ultimo alinhamento pedido,
       para a linha no palco e a frase quando a previa volta */
    referencia: 'margem', alinhou: null,
    /* 0.9.4: o texto escrito no palco (duplo clique, F2 ou Enter no texto escolhido): { id, familia, valor, erro,
       aplicando }, ou null com o campo fechado */
    noPalco: null,
    /* revisao 1 da fase D: o tamanho de cada um quando o grupo de tamanhos diferentes foi escolhido (o 100 do campo) */
    baseGrupo: null,
    /* revisao da F8: a familia cujo Desfazer da copia nao gravou e ficou sem previa (gravarODesfazerDaCopia); a
       gravacao que da certo depois a pede */
    previaDevida: null };
  /* M7b, D2: os botoes de alinhar no quadro, o alvo de cada um e a frase depois do alinhamento */
  const ALINHAR = { 'ed-al-esquerda': 'margem_esquerda', 'ed-al-centro': 'centro_horizontal',
    'ed-al-direita': 'margem_direita', 'ed-al-topo': 'topo', 'ed-al-meio': 'centro_vertical', 'ed-al-base': 'base' };
  const FRASE_ALINHAR = { margem_esquerda: 'Encostou à esquerda', centro_horizontal: 'Ficou no centro da largura',
    margem_direita: 'Encostou à direita', topo: 'Encostou no topo', centro_vertical: 'Ficou no meio da altura',
    base: 'Encostou na base' };
  const FRASE_REFERENCIA = { margem: ', pela margem de cada arquivo desta família.',
    area_segura: ', pela área segura de cada arquivo desta família.' };
  /* 0.12.0: o alinhamento das linhas do texto (os tres botoes depois de Quebrar linha) e como a tela o diz */
  const ALINHAR_TEXTO = { 'ed-tx-esquerda': 'esquerda', 'ed-tx-centro': 'centro', 'ed-tx-direita': 'direita' };
  // os nomes dos alinhamentos vem da tabela (vapt.derivacao.diferenca.ALINHAMENTOS_DO_TEXTO)
  const ROTULO_ALINHAMENTO = V.alinhamentos_do_texto;
  const ALINHAR_TEXTO_TITULO = { esquerda: 'Alinhar o texto à esquerda', centro: 'Alinhar o texto ao centro',
    direita: 'Alinhar o texto à direita' };
  const ALINHAR_SO_UM = 'Para alinhar o texto, escolha um elemento só.';
  const ALINHAR_SEM_TEXTO = 'Este elemento não tem texto para alinhar.';
  const ALINHAR_COMO_IMAGEM = 'Texto como imagem: o alinhamento não muda aqui.';
  const ALINHAR_EM_CAIXA = 'Este texto está numa caixa de texto do Photoshop. Por enquanto, o alinhamento muda aqui ' +
    'só no texto de ponto.';
  const ALINHAR_VARIOS_TEXTOS = 'Este elemento tem mais de um texto. O alinhamento muda aqui só no elemento com um texto.';
  const ALINHAR_SEM_FONTE = 'A fonte deste texto não está no job. Sem ela, a tela não mostra o alinhamento.';
  const RETANGULO_MIN_PX = 3; // retangulo menor que isto, em px da tela, e so um clique
  /* M7b, C3: a quebra de linha mudada pede a previa (e a medida no Vapt) so depois de 300 ms sem clique */
  const ESPERA_QUEBRA_MS = 300;
  const PASSO_SETA = 1;
  const PASSO_SETA_LONGO = 10;
  const FATOR_TECLA = 1.05;
  const JUNTAR_TECLAS_MS = 800;
  const ESCALA_MIN = 0.05;
  const ALCA = 10; // lado da alca do canto, em px da tela
  /* decisao 222: a alca do meio de cada borda (a barrinha) achata ou estica um lado so do elemento escolhido. O eixo de
     cada uma (0 largura, 1 altura), o comprimento e a espessura dela em px da tela, e o tamanho minimo do elemento na
     tela para ela aparecer: ao longo da borda ela cabe entre os dois cantos, e atraves as barrinhas das duas bordas
     nunca cobrem o miolo (o clique no meio continua movendo) */
  const LATERAIS = { n: 1, s: 1, e: 0, w: 0 };
  const ALCA_LATERAL = [16, 6];
  const LATERAL_AO_LONGO = 3 * ALCA;
  const LATERAL_ATRAVES = 2 * ALCA;
  const ENCAIXE_PROPORCAO_PX = 6; // px da tela: o arraste da barrinha encaixa na proporcao a menos disto
  const APROXIME_PARA_ESTICAR = 'Aproxime o palco para ver as barrinhas.';
  const NA_PROPORCAO = 'Na proporção';
  const MEIO_PX = 0.5; // arraste menor que isto e so um clique
  /* 0.9.4: o arraste so comeca depois desta distancia, em px da tela. Com o palco em 30%, 1 px de tremor na tela vira
     3 px na peca: sem a folga, o clique tremido (e o segundo clique do duplo clique) gravava um mover */
  const ARRASTE_MIN_PX = 3;
  const CURSOR_PX = 2; // a folga do campo de texto no palco para o cursor depois da ultima letra, em px da tela
  // revisao 0.9.4: o corpo minimo do campo de texto no palco, em px da tela (abaixo dele o palco aproxima antes de
  // abrir o campo). numero-neutro: legibilidade da tela, nao e regra do Vapt
  const CAMPO_CORPO_MIN_PX = 14;
  /* a folga, em px da peca, do elemento que chega a borda: vem do Vapt (estado.edicao.tolerancia_borda_px, que e
     derivacao.enquadramento_tolerancia_px), a mesma da derivacao e do render */
  function bordaPx() {
    return ((estado && estado.edicao) || {}).tolerancia_borda_px || 0;
  }
  const FRASE_GRUPO_MISTO = 'Os elementos escolhidos têm tamanhos diferentes. Em Tamanho, 100% é o tamanho de cada ' +
    'um quando você escolheu o grupo.';
  const APAGAR_SO_UM ='Para apagar, escolha um elemento só. Com vários escolhidos, nenhum é apagado.';
  const FATOR_IGUAL = 0.001;
  const CASAS_FRACAO = 1e6;
  /* M7b, D3: o tamanho por numero. Os limites vem do Vapt (estado.edicao, tela.escala_min e tela.escala_max); a
     folga cobre o arredondamento do fator em 6 casas e vem da tabela (vapt.tela.edicao.FOLGA_ESCALA). ESCALA_PADRAO
     fica como reserva para o estado sem os limites */
  const ESCALA_PADRAO = [0.25, 10];
  const FOLGA_ESCALA = V.folga_escala;
  const POR_CENTO = 100;
  const CASAS_TAMANHO = 10; // o tamanho aparece com uma casa depois da virgula, so quando ela nao e zero
  // as funcoes de texto e de marca, que ficam por cima do fundo (vapt/vocabulario/funcoes_de_camada.py CONTEUDO_DA_TELA)
  const CONTEUDO = V.conteudo;
  const SELO_CONFIRMADA = 'Família confirmada';
  // a marca curta da familia que mudou de formatos, na lista das familias (a frase inteira vem do servidor)
  const MINI_MUDOU = 'Mudou, confirme de novo';
  /* o motivo do motor para o formato com valor de spec a espera do DA, e para o formato que deriva da mestre propria
     cujo formato espera a spec. Os codigos vem da tabela (vapt/vocabulario/motivos.py SPEC_POR_CONFIRMAR e
     MESTRE_POR_CONFIRMAR), e as frases do title tambem (vapt.tela.atos.DICAS_DA_PAGINA) */
  const MOTIVO_SEM_SPEC = V.codigos.SPEC_POR_CONFIRMAR;
  const MOTIVO_SEM_SPEC_DA_MESTRE = V.codigos.MESTRE_POR_CONFIRMAR;
  const FAMILIA_SEM_SPEC = V.textos.familia_sem_spec;
  const FAMILIA_SEM_SPEC_DA_MESTRE = V.textos.familia_sem_spec_da_mestre;
  /* Salvar e seguir (decisao 167): so com todas as familias confirmadas; depois, o proximo passo em palavras */
  const SALVAR = 'Salvar e seguir';
  const SALVO = 'Briefing salvo';
  const DICA_SO_VER = 'Nesta janela nada é gravado.';
  const DICA_PRONTA = 'Tudo confirmado. Pode salvar.';
  /* F2 (T3, 11/12): a dica do passo 2 ou do Design system diz quanto falta e onde; no passo aberto, sem o "no passo".
     Devolve a frase e o lugar do primeiro item */
  function dicaDoPasso2(pend, aberto) {
    const de = function (p) { return pend.filter(function (f) { return (f.ir && f.ir.passo) === p; }); };
    const f2 = de('funcoes'), f3 = de('design');
    const lugar = f2.length && !(aberto === 'design' && f3.length) ? 'funcoes' : 'design';
    const onde = aberto === lugar ? '.' : ', no passo ' + PASSOS[lugar] + '.';
    if (lugar === 'design') {
      const n = new Set(f3.map(function (f) { return f.ir.chave; })).size;
      return { texto: 'Falta regra de escala ou âncora em ' + plural(n, 'função', 'funções') + onde, ir: f3[0].ir };
    }
    const camadas = f2.filter(function (f) { return f.tipo === 'funcao' || f.tipo === 'coberta'; }).length;
    const obs = f2.filter(function (f) { return f.tipo === 'observacao'; }).length;
    const partes = [];
    if (camadas) partes.push(camadas === 1 ? 'Falta a função de 1 camada' : 'Faltam funções em ' + camadas + ' camadas');
    if (obs) partes.push((partes.length ? '' : 'Falta escrever ') + plural(obs, 'observação', 'observações') +
      (partes.length ? ' a escrever' : ''));
    return { texto: (partes.join(' e ') || 'Falta uma escolha em Funções') + onde, ir: f2[0].ir };
  }
  function passoAberto() {
    return Object.keys(PASSOS).find(function (p) { return !document.getElementById('passo-' + p).hidden; }) || 'lido';
  }
  // as dicas que o servidor tambem diz vem da tabela (vapt.tela.atos DICAS_DA_PAGINA e MOTIVOS_DO_SALVAR)
  const DICA_SEM_FORMATOS = V.textos.dica_sem_formatos;
  // 0.25.1 (decisao 232): a frase do que fazer no job sem formato, a mesma do aviso curto e da recusa do servidor
  const ESCREVA_OS_FORMATOS = V.textos.escreva_os_formatos;
  const DICA_QUADRO = 'Escolha a prancheta da peça no passo 1.';
  const DICA_GIRO = V.textos.dica_giro;
  const DICA_MEDIDA = 'Escolha a medida do formato com duas medidas no passo 1.';
  /* decisao 209 (completa a 205): sem o tipo de arquivo o briefing salva, mas o formato nao sai nem e aprovado no
     passo 5; a dica avisa antes, sem travar o botao (o servidor nao recusa salvar por isso) */
  function dicaDoTipo(n) {
    return 'Pode salvar. Para aprovar no passo 5, escolha o tipo de arquivo ' +
      (n === 1 ? 'de 1 formato' : 'de ' + n + ' formatos') + ' no passo 1, em Formatos do job.';
  }
  /* F6 (1.6): com o passo 1 aberto, a dica do rodape nao manda ir ao passo 1. So a pagina muda: a frase do servidor
     fica igual, e nos outros passos ela aparece como sempre */
  function semNoPasso1(t) {
    if (passoAberto() !== 'lido') return t;
    return t.replace(' no passo 1, em ', ' em ').replace(' no passo 1.', '.');
  }
  /* revisao 0.9.3: sem familia, o motivo do servidor ao lado do botao. O comeco da frase vem da tabela
     (vapt.tela.atos.SEM_FAMILIAS) */
  const DICA_SEM_FAMILIAS = V.textos.dica_sem_familias;
  const DICA_GRAVANDO = 'Salvando as suas escolhas. As famílias aparecem logo depois.';
  const DICA_ESPERA_SALVAR = 'As famílias esperam a sua última escolha ser salva.';
  /* curto para caber em duas linhas no rodape a 1280 px (revisao do M7b, fase B) */
  const AVISO_SALVO = 'O briefing está salvo. Cada formato parte agora das famílias que você confirmou. ' +
    'O render e a aprovação ficam no passo 5.';
  let salvoNaTela = false;
  /* 0.9.6: os formatos que o servidor pede para montar de novo (briefing.salvar.layouts_a_refazer) */
  function layoutsARefazer() { return (estado && estado.briefing && estado.briefing.refazer_layout) || []; }
  const DICA_REFAZER = 'Clique em Salvar e seguir para montar os layouts que faltam.';
  function avisoSemLayout(n) {
    return 'O briefing está salvo, mas ' + (n === 1 ? '1 formato ficou' : n + ' formatos ficaram') +
      ' sem layout. O motivo de cada um está no passo 5.';
  }
  let p2Mudou = false;
  const ajustes = new WeakMap();
  const mundos = new WeakMap(); // o mundo de cada palco desenhado, para marcar camadas por cima
  const regua = document.createElement('canvas').getContext('2d');

  function el(tag, texto, classe) {
    const e = document.createElement(tag);
    if (texto !== undefined && texto !== null) e.textContent = String(texto);
    if (classe) e.className = classe;
    return e;
  }
  function limpar(no) { while (no.firstChild) no.removeChild(no.firstChild); }
  /* o unico GET da tela: pedir() le o JSON e carregarImagem() le a imagem pela mesma chamada */
  function buscar(rota) {
    return fetch(rota, { credentials: 'same-origin', cache: 'no-store' }).then(function (r) {
      if (!r.ok) throw new Error('rota ' + r.status);
      return r;
    });
  }
  function pedir(rota) {
    return buscar(rota).then(function (r) { return r.json(); });
  }
  /* a imagem de /render/<id> e /final/<id> pedida sempre de novo ao servidor. A URL e a mesma para o formato, e o
     Chromium reaproveita na mesma pagina a imagem que ja carregou para ela, mesmo com no-store: depois de um render
     novo, o DA veria o master ou o arquivo final de antes. O fetch sem cache vira um blob local (a CSP aceita img-src
     blob:), solto quando a imagem carrega ou falha. A falha do pedido chega a imagem como o erro dela */
  function carregarImagem(img, rota) {
    buscar(rota).then(function (r) { return r.blob(); }).then(function (b) {
      const url = URL.createObjectURL(b);
      const soltar = function () { URL.revokeObjectURL(url); };
      img.addEventListener('load', soltar, { once: true });
      img.addEventListener('error', soltar, { once: true });
      img.src = url;
    }).catch(function () { img.dispatchEvent(new Event('error')); });
  }
  /* o unico POST da tela. aoFechar (revisao 2 da fase D): o pedido sobrevive ao fechamento da janela (keepalive) */
  function enviar(rota, dados, aoFechar) {
    return fetch(rota, {
      method: 'POST', credentials: 'same-origin', cache: 'no-store', keepalive: !!aoFechar,
      headers: { 'Content-Type': 'application/json', 'X-Vapt-CSRF': csrf },
      body: JSON.stringify(dados)
    }).then(function (r) {
      if (!r.ok) {
        /* revisao 0.9.3: a recusa que o DA resolve vem com {codigo, motivo} (vapt.tela.servidor.Recusa): o codigo
           decide (V.recusas), e o motivo e o texto em portugues para o DA. A recusa de seguranca vem sem corpo. O erro
           leva o status, o codigo e o motivo, quando ha */
        const erro = new Error('rota ' + r.status);
        erro.status = r.status;
        return r.text().then(function (t) {
          try {
            const d = JSON.parse(t);
            if (d && typeof d.motivo === 'string') erro.motivo = d.motivo;
            if (d && typeof d.codigo === 'string') erro.codigo = d.codigo;
          } catch (e) { /* sem corpo */ }
          throw erro;
        }, function () { throw erro; });
      }
      return r.status === 204 ? null : r.json();
    }, function () {
      const erro = new Error('rede');
      erro.status = 0;
      throw erro;
    });
  }
  /* revisao 0.9.3: o aviso do rodape, ao lado de "Salvar e seguir": o motivo da recusa do ato ou da gravacao que
     falhou, em frase legivel em qualquer largura. O selo continua; este aviso fica perto do botao */
  // F8 (T4): comeca como o selo do rodape na mesma falha (TEXTO_RASCUNHO.sem_resposta)
  const AVISO_SEM_CONEXAO = 'O Vapt não está respondendo. Confira se a janela do Vapt está aberta. ' +
    'Se ela foi fechada, peça ao Claude para abrir a tela de novo.';
  const AVISO_RECUSA_SEM_MOTIVO = 'O Vapt não aceitou este clique. Feche esta janela e peça ao Claude para abrir ' +
    'a tela de novo.';
  const AVISO_ERRO_DO_VAPT = 'O Vapt teve um erro ao registrar o clique. Peça ajuda ao Claude e diga qual ' +
    'foi o seu último clique.';
  function motivoDoErro(e) {
    if (e && e.motivo) return e.motivo;
    if (!e || !e.status) return AVISO_SEM_CONEXAO;
    if (e.status >= 500) return AVISO_ERRO_DO_VAPT;
    return AVISO_RECUSA_SEM_MOTIVO;
  }
  /* revisao adversarial 0.9.3 (UX 1): o aviso da recusa de um ato vale para aquele clique. A mudanca nova do DA, a
     troca de passo e a gravacao que deu certo tiram ele; o aviso da gravacao que falhou fica ate ela gravar */
  function tirarAvisoDeAto() {
    if (!rascunho.avisoNoRodape) avisarNoRodape('');
  }
  function avisarNoRodape(texto) {
    const n = document.getElementById('aviso-acoes');
    if (!n) return;
    n.textContent = texto || '';
    n.hidden = !texto;
    n.title = texto || '';
  }

  /* ---------------------------------------------------------------- rascunho (decisoes 164 e 167) */
  function marcarRascunho(situacao) {
    const antes = raiz.dataset.rascunho;
    raiz.dataset.rascunho = situacao;
    const selo = document.getElementById('selo');
    selo.textContent = situacao === 'erro' ? textoDoErro() : TEXTO_RASCUNHO[situacao];
    // 0.9.2 (B6): na janela estreita (desde a 0.13.0, abaixo de 1100 px) o selo e um ponto, e a frase fica no title
    selo.title = situacao === 'erro' ? tituloDoErro() : selo.textContent;
    selo.dataset.estado = situacao;
    // "Confirmar família" segue o rascunho gravado: desliga no erro e volta quando ele grava
    if ((antes === 'erro') !== (situacao === 'erro') && typeof atualizarBotaoFamilia === 'function' && vista.familia) {
      atualizarBotaoFamilia();
    }
    // 0.38.0 (n 248 (1)): a caixa do painel que dizia que a escolha nao foi salva acompanha o "Salvo no rascunho"
    if (situacao === 'salvo') painelDepoisDeSalvar();
  }
  /* F8 (T4): a falha da gravacao mora so no selo do rodape. A frase segue o que aconteceu: a leitura da abertura que
     falhou, a recusa com motivo do servidor (o motivo fica no aviso acima dos botoes, com o que fazer), a janela do
     Vapt fora (status 0), a recusa sem motivo e o erro do Vapt (5xx). O selo so diz que o Vapt tenta sozinho enquanto
     ha tentativa por vir; depois delas, o erro do Vapt volta ao "Faca uma mudanca" de sempre */
  const SE_A_FALHA_CONTINUAR = 'Se a falha continuar, feche esta janela e peça ao Claude para abrir a tela de novo.';
  function textoDoErro() {
    const e = rascunho.erro || {};
    if (rascunho.leituraFalhou) return TEXTO_RASCUNHO.leitura;
    if (rascunho.recusada && rascunho.avisoNoRodape) return TEXTO_RASCUNHO.com_motivo;
    if (e.status === 0) return TEXTO_RASCUNHO.sem_resposta;
    if (e.status >= 400 && e.status < 500 && !e.motivo) return TEXTO_RASCUNHO.recusada;
    return rascunho.tentativas >= REPETIR_RASCUNHO_MS.length ? TEXTO_RASCUNHO.erro_parado : TEXTO_RASCUNHO.erro;
  }
  function tituloDoErro() {
    const t = textoDoErro();
    return t === TEXTO_RASCUNHO.sem_resposta ? t + ' ' + SE_A_FALHA_CONTINUAR : t;
  }
  function lerRascunho() {
    if (!escrita) return Promise.resolve(null);
    document.getElementById('nota-galeria').textContent = NOTA_GALERIA_RASCUNHO;
    return pedir('/api/rascunho').then(function (r) {
      rascunho.job = r.job_id;
      rascunho.laudo = r.laudo_sha256;
      rascunho.espera = r.espera_ms;
      rascunho.familias = (r.rascunho && r.rascunho.familias) || {};
      CAMPOS_P2.forEach(function (k) { p2[k] = (r.rascunho && r.rascunho[k]) || {}; });
      p1.quadro = (r.rascunho && r.rascunho.quadro) || null;
      p1.rotacoes = (r.rascunho && r.rascunho.rotacoes) || {};
      rascunho.erro = null;
      rascunho.leituraFalhou = false;
      marcarRascunho(r.de_outro_laudo ? 'outro_laudo' : 'pronto');
    }).catch(function (e) {
      rascunho.erro = e;
      // F8 (T4): na abertura (rascunho.espera ainda nulo) nenhuma mudanca grava, e o selo diz como sair; na releitura
      // (a copia que mudou, o Salvar recusado) nada tenta sozinho, e o selo nao promete tentativa
      if (rascunho.espera === null) rascunho.leituraFalhou = true;
      else rascunho.tentativas = REPETIR_RASCUNHO_MS.length;
      marcarRascunho('erro');
    });
  }
  /* os campos da familia que so o servidor grava (vapt.tela.rascunho.CAMPOS_DO_SERVIDOR). A pagina os guarda para
     mostrar e nunca os manda no autosave: eles voltam na resposta dele (aplicarCamposDoServidor) */
  const CAMPOS_DO_SERVIDOR = V.campos_do_servidor || [];
  function corpoDoRascunho() {
    const familias = {};
    Object.keys(rascunho.familias).forEach(function (g) {
      const f = rascunho.familias[g];
      if (!f || typeof f !== 'object') { familias[g] = f; return; }
      const da = {};
      Object.keys(f).forEach(function (k) { if (CAMPOS_DO_SERVIDOR.indexOf(k) < 0) da[k] = f[k]; });
      familias[g] = da;
    });
    const corpo = { job_id: rascunho.job, laudo_sha256: rascunho.laudo, familias: familias };
    CAMPOS_P2.forEach(function (k) { if (Object.keys(p2[k]).length) corpo[k] = p2[k]; });
    if (p1.quadro) corpo.quadro = p1.quadro;
    if (Object.keys(p1.rotacoes).length) corpo.rotacoes = p1.rotacoes;
    return corpo;
  }
  /* a familia f deixa de estar confirmada na pagina. E o unico lugar da pagina que tira a confirmacao: ela so nasce
     do ato "Confirmar família" da janela, e o servidor confere a que a pagina manda (vapt.tela.rascunho) */
  function tirarConfirmacao(f) {
    f.confirmada = false;
    delete f.confirmacao;
  }
  /* os avisos da familia que vem dos campos do servidor: a copia, o layout mudado e o arquivo trocado */
  const CAMPOS_DOS_AVISOS = ['copiado_de', 'layout_mudou', 'arquivo_trocado'];
  /* a resposta do autosave traz os campos do servidor de cada familia, lidos com a regra da confirmacao do GET
     (rascunho.sem_confirmacao_velha). Eles ficam no lugar dos da pagina. A confirmacao so fica na familia que a pagina
     ainda tem confirmada; a que o servidor nao conta mais deixa de estar confirmada aqui tambem. A familia aberta
     redesenha o cabecalho e o aviso quando a copia ou um aviso dela mudou */
  function aplicarCamposDoServidor(familias) {
    if (!familias || typeof familias !== 'object') return;
    let tirou = false;
    let redesenhar = false;
    Object.keys(familias).forEach(function (g) {
      const f = rascunho.familias[g];
      const r = familias[g];
      if (!f || typeof f !== 'object' || !r || typeof r !== 'object') return;
      const avisos = function () {
        return JSON.stringify(CAMPOS_DOS_AVISOS.map(function (k) { return f[k] === undefined ? null : f[k]; }));
      };
      const antes = avisos();
      CAMPOS_DO_SERVIDOR.forEach(function (k) {
        if (k === 'confirmacao') return;
        if (r[k] === undefined) delete f[k]; else f[k] = r[k];
      });
      if (f.confirmada && r.confirmacao === undefined) { tirarConfirmacao(f); tirou = true; }
      else if (f.confirmada) f.confirmacao = r.confirmacao;
      if (g === vista.familia && avisos() !== antes) redesenhar = true;
    });
    if (redesenhar && vista.grupo) { montarCabecalho(vista.grupo); mostrarAvisoDaFamilia(vista.grupo); }
    if ((tirou || redesenhar) && vista.familia) { atualizarSelo(); atualizarBotaoFamilia(); }
  }
  function gravarRascunho() {
    rascunho.espera_id = null;
    estadoDeNovo.vezes = 0;
    marcarRascunho('salvando');
    // o passo 2 ou o Design system mudou: depois de gravado, o servidor monta o passo 3 de novo (o GET do estado)
    const refazer = p2Mudou;
    p2Mudou = false;
    let gravou = false;
    // revisao 0.9.3: do envio ate o estado novo chegar, a pagina sabe que o servidor ainda nao viu estas escolhas
    if (refazer) rascunho.refazendo = (rascunho.refazendo || 0) + 1;
    const fim = function () { if (refazer) rascunho.refazendo -= 1; };
    // revisao 2 da 215: o Desfazer da copia que vai nesta gravacao (copia_desfeita, por familia)
    const desfeitas = {};
    Object.keys(rascunho.familias).forEach(function (g) {
      const f = rascunho.familias[g];
      if (f && f.copia_desfeita) desfeitas[g] = f.copia_desfeita;
    });
    const pedido = ++rascunho.pedido;
    // a gravacao em voo fica em rascunho.gravando ate o fim: o ato espera por ela (gravarAntesDoAto)
    const emVoo = enviar('/api/rascunho', corpoDoRascunho())
      .then(function (resposta) {
        gravou = true;
        // os campos do servidor que a gravacao deixou (a copia desfeita volta com os avisos de antes dela). Vale a
        // resposta mais nova que a ultima aplicada, mesmo com um pedido mais novo em voo ou que falhou. A de um pedido
        // mais velho que a ultima aplicada traz os campos de antes e fica de fora
        const vale = pedido > rascunho.aplicado;
        if (vale) {
          rascunho.aplicado = pedido;
          aplicarCamposDoServidor(resposta && resposta.familias);
        }
        rascunho.tentativas = 0;
        rascunho.recusada = false;
        rascunho.erro = null;
        if (rascunho.espera_id === null) marcarRascunho('salvo');
        // a escolha nova gravou: o aviso do rodape (da gravacao que falhou ou da recusa de um ato) ficou velho
        rascunho.avisoNoRodape = false;
        rascunho.falha = null;
        avisarNoRodape('');
        // revisao 2 da 215: o Desfazer da copia gravou. copia_desfeita sai da familia (o servidor ja tirou a copia, e
        // a hora dela nao vale mais la), e a frase do Desfazer que esperava a gravacao tambem sai. Ele so sai com a
        // resposta aplicada: e ela que traz a copia de antes. A resposta que fica de fora deixa o campo como esta, e
        // a resposta mais nova ja aplicada, que o levou tambem, ja o tirou
        if (vale) {
          Object.keys(desfeitas).forEach(function (g) {
            const f = rascunho.familias[g];
            if (f && f.copia_desfeita === desfeitas[g]) delete f.copia_desfeita;
          });
        }
        if (document.getElementById('ed-mensagem').textContent === MSG_DESFAZER_NAO_SALVO) mensagem('');
      })
      .then(function () { return refazer ? refazerPasso3().then(function (x) { fim(); return x; }, function (e) { fim(); throw e; }) : conferirSalvo(); })
      .then(function () { return Object.keys(desfeitas).length && !refazer ? avisosDoServidor() : null; })
      .then(function () {
        atualizarSalvar();
        redesenharEspera();
        /* revisao da F8: o Desfazer da copia que nao gravou deixou a familia sem previa, e a Area segura esperando
           por ela. A gravacao que da certo depois (a tentativa sozinha ou a mudanca seguinte) pede a previa */
        if (ed.previaDevida && ed.previaDevida === vista.familia && !rascunho.desfazendo &&
            !document.getElementById('passo-pecas').hidden) mostrarFormato(vista.formato);
        return true;
      })
      .catch(function (e) {
        if (!gravou) fim();
        if (gravou) {
          // gravou, e o estado novo nao chegou: a pagina pede de novo na proxima gravacao
          if (refazer) p2Mudou = true;
          atualizarSalvar();
          return true;
        }
        if (refazer) p2Mudou = true;
        // a recusa com motivo do servidor (a copia que mudou inclusive) nao passa gravando de novo; a falha sem motivo
        // (rede, erro do servidor) pode passar: o ato que esperava esta gravacao tenta mais uma vez (gravarAntesDoAto)
        rascunho.recusada = !!(e && e.motivo);
        // decisao 215 (M5): a copia do layout mudou no servidor (o ato da janela gravou outra): a pagina le o rascunho
        // gravado de novo, e o que ela tinha antes da copia sai
        if (e && e.codigo === V.recusas.COPIA_MUDOU) return copiaMudou();
        // revisao 0.9.3: o motivo do servidor vale para o DA, e gravar de novo sozinho nao resolve. F8 (T4): a recusa
        // sem motivo (4xx) tambem nao passa tentando de novo, e o selo dela manda abrir a tela de novo
        if (e && (e.motivo || (e.status >= 400 && e.status < 500))) rascunho.tentativas = REPETIR_RASCUNHO_MS.length;
        rascunho.erro = e;
        // o aviso vem antes do selo: o selo da recusa com motivo aponta para ele
        avisoDoRascunho(e);
        marcarRascunho('erro');
        repetirRascunho();
        // revisao adversarial 0.9.3 (D1): o rodape e a espera das Familias mostram a falha, nunca "Salvando"
        atualizarSalvar();
        redesenharEspera();
        return false;
      })
      .then(function (ok) {
        if (rascunho.gravando === emVoo) rascunho.gravando = null;
        return ok;
      }, function (e) {
        if (rascunho.gravando === emVoo) rascunho.gravando = null;
        throw e;
      });
    rascunho.gravando = emVoo;
    return emVoo;
  }
  /* o ato confirma o que esta gravado: antes dele, a gravacao que ja saiu (rascunho.gravando) volta, e depois vai a
     que espera na fila ou a que nao gravou, ate nada ficar por gravar. Assim o pedido do ato nunca chega ao servidor
     antes da ultima escolha do DA. Devolve false quando uma delas nao gravou: o ato nao vai */
  function gravarAntesDoAto() {
    if (rascunho.gravando) {
      // a mudanca feita com a gravacao em voo continua marcada (espera_id), mas o relogio dela para: ela vai logo
      // depois da gravacao em voo, nunca junto com ela, e a gravacao em voo nao diz "Salvo" sem ela
      clearTimeout(rascunho.espera_id);
      return rascunho.gravando.then(function (ok) {
        // a gravacao em voo falhou sem motivo (rede, erro do servidor): o ato tenta gravar mais uma vez, como no
        // clique feito com a pagina ja em erro, e so nao vai se essa tambem falhar
        if (ok !== false || !rascunho.recusada) return gravarAntesDoAto();
        // a gravacao em voo foi recusada: o ato nao vai, e a mudanca marcada volta a esperar, como antes do clique
        if (rascunho.espera_id !== null) {
          clearTimeout(rascunho.espera_id);
          rascunho.espera_id = setTimeout(gravarRascunho, rascunho.espera);
        }
        return false;
      });
    }
    if (rascunho.espera_id === null && raiz.dataset.rascunho !== 'erro') return Promise.resolve(true);
    clearTimeout(rascunho.espera_id);
    return gravarRascunho().then(function (ok) { return ok === false ? false : gravarAntesDoAto(); });
  }
  /* decisao 215 (M5): o servidor recusou a gravacao porque a copia do layout desta familia mudou la (a pagina mandou
     a familia de antes da copia). A pagina le o rascunho gravado e o passo 3 de novo, volta a familia e diz o que
     aconteceu; a escolha recusada nao conta como gravada */
  function copiaMudou() {
    const gid = vista.familia;
    rascunho.tentativas = 0;
    // a previa em voo e a frase da ultima edicao sao da familia recusada
    ++ed.pedido;
    ed.ultimaEdicao = null;
    ed.alinhou = null;
    return lerRascunho().then(refazerPasso3).then(function () {
      if (gid) irParaFamilia(gid);
      atualizarSalvar();
      mensagem(MSG_COPIA_MUDOU);
      avisarNoRodape(MSG_COPIA_MUDOU);
      return false;
    }, function (e) {
      // F8 (T4): nada tenta sozinho depois daqui; o selo nao promete tentativa
      rascunho.erro = e;
      rascunho.tentativas = REPETIR_RASCUNHO_MS.length;
      marcarRascunho('erro');
      return false;
    });
  }
  /* revisao 0.9.3: a escolha que nao gravou aparece no rodape, ao lado de "Salvar e seguir", com o motivo do servidor
     quando ele vem */
  function avisoDoRascunho(e) {
    // F8 (T4): o aviso acima dos botoes fica so para a recusa com motivo do servidor, que diz o que fazer. A rede, o
    // erro do Vapt e a recusa sem motivo ficam so no selo do rodape, sem cobrir os botoes. rascunho.falha guarda so o
    // motivo do servidor (a espera das Familias o mostra)
    if (!(e && e.motivo)) { rascunho.falha = null; return; }
    rascunho.falha = e.motivo;
    rascunho.avisoNoRodape = true;
    avisarNoRodape(RASCUNHO_NAO_SALVO + ' ' + e.motivo);
  }
  /* revisao adversarial 0.9.3 (D1): a ultima escolha nao gravou (recusada, ou as tentativas sozinhas ainda nao
     deram certo). Enquanto isso, a pagina nao diz que esta salvando nem que esta tudo pronto: o servidor nao viu a
     escolha, e o estado dele pode ser de antes dela */
  const RASCUNHO_NAO_SALVO = 'A sua última escolha não foi salva.';
  function rascunhoNaoSalvo() {
    return !!(escrita && raiz.dataset.rascunho === 'erro');
  }
  /* o rascunho que nao gravou (revisao 1 da fase D): a pagina tenta de novo sozinha, com esperas maiores a cada vez;
     a mudanca nova do DA tambem tenta. Enquanto isso, "Confirmar família" fica desligado */
  function repetirRascunho() {
    if (rascunho.espera_id !== null || rascunho.tentativas >= REPETIR_RASCUNHO_MS.length) return;
    rascunho.espera_id = setTimeout(gravarRascunho, REPETIR_RASCUNHO_MS[rascunho.tentativas]);
    rascunho.tentativas += 1;
  }
  /* o passo 3 montado de novo com o passo 2 do rascunho: as familias, as previas e o KV do passo 2, sem abrir a tela
     de novo; enquanto o passo 2 nao fecha, o passo 3 espera e diz o que falta */
  function refazerPasso3() {
    return pedir('/api/estado').then(aplicarEstado);
  }
  /* 0.18.0 (pedido do Duda): a mudanca que nao muda o briefing (a escolha desfeita, o mesmo valor de novo) nao deixa
     o "Salvar e seguir" ligado. Com um briefing ja gravado, depois do rascunho gravado o servidor diz de novo se o
     salvar mudaria alguma coisa (briefing.salvar.situacao_na_tela); sem briefing gravado, nada a conferir */
  function conferirSalvo() {
    if (salvoNaTela || !(estado && estado.briefing && estado.briefing.em)) return null;
    return pedir('/api/estado').then(function (e) {
      // outra mudanca chegou enquanto o servidor respondia: a proxima gravacao confere de novo
      if (rascunho.espera_id !== null) return;
      estado.briefing = e.briefing;
      salvoNaTela = !!(e.briefing && e.briefing.salvo);
    }, function () { /* sem resposta, o botao fica ligado, como antes */ });
  }
  /* o estado novo do servidor inteiro na pagina: o passo 1, a arvore do passo 2 quando a prancheta mudou, o passo 3 e
     os avisos (depois de um ato ou do rascunho gravado com escolha que muda o layout) */
  function aplicarEstado(e) {
    const quadroAntes = estado.funcoes && estado.funcoes.decisoes ? estado.funcoes.decisoes.quadro : null;
    estado.orientacoes = e.orientacoes;
    estado.passo_2 = e.passo_2;
    estado.passo_3 = e.passo_3;
    estado.devolucoes = e.devolucoes;
    estado.funcoes.palco_kv = e.funcoes.palco_kv;
    estado.lido = e.lido;
    estado.faltam = e.faltam;
    estado.confirmadas = e.confirmadas;
    estado.briefing = e.briefing;
    estado.aviso_atualizacao = e.aviso_atualizacao;
    salvoNaTela = !!(e.briefing && e.briefing.salvo);
    previas.clear();
    previasSalvas.clear();
    trocarPainel(e);
    if ((e.funcoes.decisoes || {}).quadro !== quadroAntes) {
      // a prancheta escolhe as camadas do passo 2: a arvore e o Design system sao montados de novo
      estado.funcoes = e.funcoes;
      p2idx.por = new Map();
      p2idx.filhos = new Map();
      p2idx.atual = null;
      p2idx.escolhidas = [];
      p2idx.ancora = null;
      iniciarPasso2(e.funcoes);
    }
    document.getElementById('aviso-passo-2').hidden = !!(e.passo_3 && e.passo_3.passo_2_aplicado);
    limpar(document.getElementById('orientacoes'));
    limpar(document.getElementById('composicoes'));
    if (!document.getElementById('passo-pecas').hidden) iniciarPecas(null);
    mostrarAvisos(e);
    atualizarArvore();
    atualizarFaltam();
    if (!document.getElementById('passo-design').hidden) montarDesign();
    // M7c, S4: o ato pode ter mudado o que a tela mostra como sugestao
    if (sug.lida) lerSugestoes();
    return Promise.resolve(montarLido(e.lido)).then(sincronizarConfirmacoes);
  }
  /* as familias que o servidor deixou de contar como confirmadas (um formato entrou ou saiu, ou voltou de outra
     familia, com a tela aberta) deixam de estar confirmadas na pagina tambem: o DA pode confirmar de novo, e Salvar e
     seguir espera. So tira a confirmacao, nunca poe, e as edicoes que esperam a gravacao ficam */
  function sincronizarConfirmacoes() {
    if (!escrita) return null;
    return pedir('/api/rascunho').then(function (r) {
      const gravadas = (r.rascunho && r.rascunho.familias) || {};
      Object.keys(rascunho.familias).forEach(function (g) {
        const f = rascunho.familias[g];
        if (f && f.confirmada && !(gravadas[g] && gravadas[g].confirmada)) tirarConfirmacao(f);
      });
      if (vista.familia) atualizarBotaoFamilia();
      atualizarSalvar();
    }).catch(function () { return null; });
  }
  /* revisao 2 da 215: depois do Desfazer da copia gravado, o aviso de arquivo trocado que voltou com ele vem do
     servidor (servidor._gravar_rascunho pede as frases de novo no proximo estado). So a frase de cada familia muda, no
     lugar; sem resposta, fica a frase de antes */
  function avisosDoServidor() {
    return pedir('/api/estado').then(function (e) {
      if (semAvisos(e.orientacoes) === semAvisos(estado.orientacoes)) trocarAvisos(e.orientacoes || []);
    }).catch(function () { return null; });
  }
  /* as familias do estado sem a frase de cada uma: a frase que muda sozinha nao redesenha o passo 3 */
  function semAvisos(orientacoes) {
    return JSON.stringify(orientacoes, function (k, v) { return k === 'aviso' || k === 'reconfirmar' ? undefined : v; });
  }
  /* a faixa de avisos do servidor: a tela que nao se atualizou, o render que a janela anterior deixou pela metade e o
     briefing salvo de outra versao dos arquivos */
  function mostrarAvisos(e) {
    const no = document.getElementById('avisos-tela');
    limpar(no);
    const textos = [];
    if (e.aviso_atualizacao) textos.push(e.aviso_atualizacao);
    if (e.render_inacabado && e.render_inacabado.texto) textos.push(e.render_inacabado.texto);
    ((e.briefing && e.briefing.avisos) || []).forEach(function (t) { textos.push(t); });
    textos.forEach(function (t) { no.appendChild(el('p', t, 'aviso-tela')); });
    no.hidden = !textos.length;
  }
  /* cada mudanca recomeca a espera: o rascunho vai ao servidor quando o DA para de mexer */
  function mudouRascunho() {
    if (!escrita || rascunho.espera === null) return;
    // decisao 215 (M5): com a janela de um ato da estrutura aberta, a mudanca so fica marcada; ela vai ao rascunho se
    // o DA cancelar, e sai se o ato for feito (era de antes dele)
    if (rascunho.atoAberto) { rascunho.pendente = true; return; }
    // o briefing salvo deixa de valer para a tela: a mudanca nova pede outro Salvar e seguir
    if (salvoNaTela || layoutsARefazer().length) {
      salvoNaTela = false;
      if (estado && estado.briefing) estado.briefing = Object.assign({}, estado.briefing, { refazer_layout: [], sem_layout: [] });
      atualizarSalvar();
    }
    // F8 (T4): a mudanca nova vai gravar: a frase da falha velha sai (o selo diz "Salvando"); se esta tambem falhar,
    // a falha volta
    const vinhaDoErro = raiz.dataset.rascunho === 'erro';
    rascunho.avisoNoRodape = false;
    tirarAvisoDeAto();
    clearTimeout(rascunho.espera_id);
    rascunho.tentativas = 0; // a mudanca nova tenta de novo, tambem depois das tentativas sozinhas
    marcarRascunho('pendente');
    rascunho.espera_id = setTimeout(gravarRascunho, rascunho.espera);
    // F8 (T4): a dica do rodape e a espera das Familias deixam a falha velha junto com o selo
    if (vinhaDoErro) {
      rascunho.falha = null;
      atualizarSalvar();
      redesenharEspera();
    }
  }
  /* a janela que fecha com o rascunho por gravar (revisao 2 da fase D): a espera, a gravacao em andamento ou a que
     falhou vao ao servidor na hora, por um pedido que sobrevive ao fechamento (keepalive), com o mesmo cookie, o mesmo
     cabecalho do CSRF e o mesmo corpo da gravacao de sempre. Quando a ultima gravacao falhou, ou o corpo passa do que
     o pedido que sobrevive leva, o navegador pergunta antes de fechar */
  const KEEPALIVE_MAX = 60000; // bytes: o Chromium leva ate 64 KiB nos pedidos que sobrevivem ao fechamento
  function gravarAoFechar() {
    const situacao = raiz.dataset.rascunho;
    if (!escrita || rascunho.espera === null || rascunho.fechando ||
        (situacao !== 'pendente' && situacao !== 'salvando' && situacao !== 'erro')) return true;
    rascunho.fechando = true; // beforeunload e pagehide: um pedido so
    clearTimeout(rascunho.espera_id);
    rascunho.espera_id = null;
    const corpo = corpoDoRascunho();
    if (JSON.stringify(corpo).length > KEEPALIVE_MAX) return false;
    try {
      enviar('/api/rascunho', corpo, true).catch(function () { return null; });
    } catch (e) {
      return false;
    }
    if (situacao === 'erro') return false;
    raiz.dataset.rascunho = 'salvando';
    return true;
  }
  window.addEventListener('beforeunload', function (ev) {
    if (gravarAoFechar()) return;
    // o DA pode ficar na pagina: as tentativas sozinhas continuam, e a proxima vez que ele fechar manda de novo
    rascunho.fechando = false;
    repetirRascunho();
    ev.preventDefault();
    ev.returnValue = '';
  });
  window.addEventListener('pagehide', function () { gravarAoFechar(); });
  function escolherNoRascunho(vid) {
    if (!escrita || !vista.familia) return;
    const f = rascunho.familias[vista.familia] || { versao: null, confirmada: false, edicoes: [] };
    if (f.versao === vid) return;
    f.versao = vid;
    tirarConfirmacao(f);
    rascunho.familias[vista.familia] = f;
    mudouRascunho();
    if (typeof atualizarBotaoFamilia === 'function') atualizarBotaoFamilia();
    atualizarCartoes();
  }

  /* ---------------------------------------------------------------- cronometro da mestre (M7b, C5)
     cada clique ou tecla manda ao servidor um sinal com a familia aberta no passo 3 (ou nenhuma, fora dele) e as
     edicoes e as quebras mudadas desde o sinal anterior. Sai no maximo um sinal por segundo; o que espera leva o
     atraso do ultimo clique. O servidor mede com o relogio dele (vapt/tela/cronometro.py), e nada aparece na tela */
  const SINAL_MS = 1000;
  const cron = { pendente: null, ultimoEnvio: -Infinity, espera: null };
  function familiaDoSinal() {
    return !document.getElementById('passo-pecas').hidden && vista.familia ? vista.familia : null;
  }
  /* M7c, S4: com o passo 2 aberto, o sinal leva tambem passo_2 e se havia sugestao do Claude a vista */
  function passo2DoSinal() {
    if (document.getElementById('passo-funcoes').hidden) return null;
    return { passo_2: true, sugestao: sug.por.size > 0 };
  }
  function chaveDoSinal(familia, p) { return String(familia) + '|' + (p ? (p.sugestao ? 's' : 'p') : ''); }
  function anotarSinal(familia, edicoes, quebras) {
    if (!escrita) return;
    const p = familia === null ? passo2DoSinal() : null;
    const chave = chaveDoSinal(familia, p);
    // a familia (ou o passo 2) mudou: o sinal da anterior sai antes, com o tempo dela
    if (cron.pendente && cron.pendente.chave !== chave) enviarSinal();
    if (!cron.pendente) cron.pendente = { familia: familia, passo: p, chave: chave, edicoes: 0, quebras: 0, em: 0 };
    cron.pendente.edicoes += edicoes;
    cron.pendente.quebras += quebras;
    cron.pendente.em = performance.now();
    raiz.dataset.sinal = 'esperando';
    const falta = cron.ultimoEnvio + SINAL_MS - performance.now();
    if (falta <= 0) enviarSinal();
    else if (!cron.espera) cron.espera = setTimeout(enviarSinal, falta);
  }
  function enviarSinal() {
    clearTimeout(cron.espera);
    cron.espera = null;
    const p = cron.pendente;
    if (!p) return;
    cron.pendente = null;
    const agora = performance.now();
    cron.ultimoEnvio = agora;
    raiz.dataset.sinal = 'enviando';
    const corpo = { familia: p.familia, edicoes: p.edicoes, quebras: p.quebras,
      atraso_ms: Math.max(0, Math.round(agora - p.em)) };
    if (p.passo) { corpo.passo_2 = true; corpo.sugestao = p.passo.sugestao; }
    // a medicao nunca atrapalha o DA: o sinal recusado ou perdido so fica de fora
    enviar('/api/medicao', corpo).catch(function () { return null; }).then(function () {
      if (!cron.pendente && !cron.espera) raiz.dataset.sinal = 'enviado';
    });
  }
  function contarNoCronometro(tipo) {
    anotarSinal(familiaDoSinal(), tipo === 'edicoes' ? 1 : 0, tipo === 'quebras' ? 1 : 0);
  }
  /* o sinal sai depois dos tratadores do clique: o clique na aba de uma familia ja conta para ela */
  ['pointerdown', 'click', 'keydown'].forEach(function (tipo) {
    document.addEventListener(tipo, function () {
      setTimeout(function () { anotarSinal(familiaDoSinal(), 0, 0); }, 0);
    }, true);
  });

  /* ---------------------------------------------------------------- confirmacao na janela (decisao 159) */
  function confirmarNaJanela(p) {
    const d = document.getElementById('confirmacao');
    const titulo = document.getElementById('confirmacao-titulo');
    const sim = d.querySelector('[data-resposta=sim]');
    const nao = d.querySelector('[data-resposta=nao]');
    titulo.textContent = p.titulo;
    document.getElementById('confirmacao-texto').textContent = p.texto;
    sim.textContent = p.sim;
    nao.textContent = p.nao;
    // 0.38.0 (n 248 (7)): o Confirmar desligado e o aviso embaixo dos botoes sao so da janela do arquivo final que nao
    // abriu (finalNaoAbriu); cada janela nova comeca sem eles
    const aviso = document.getElementById('confirmacao-aviso');
    function semAviso() { sim.disabled = false; aviso.textContent = ''; aviso.hidden = true; }
    semAviso();
    // revisao do 0.9.2: o Confirmar e a acao primaria da janela; o que tira algo do job vai na cor de aviso
    sim.classList.toggle('botao-perigo', !!p.perigo);
    // o que o ato mostra alem do texto (M7b, B5): os formatos do render, o arquivo final de cada formato a aprovar
    const extra = document.getElementById('confirmacao-extra');
    limpar(extra);
    extra.hidden = !p.extra;
    if (p.extra) extra.appendChild(p.extra);
    d.classList.toggle('confirmacao-larga', !!p.larga);
    const antes = document.activeElement;
    return new Promise(function (resolver) {
      let respondido = false;
      function fim(resposta) {
        if (respondido) return; // uma resposta por pedido, mesmo com Esc e clique juntos
        respondido = true;
        d.removeEventListener('cancel', aoCancelar);
        sim.removeEventListener('click', aoSim);
        nao.removeEventListener('click', aoNao);
        if (d.open) d.close();
        limpar(extra);
        extra.hidden = true;
        semAviso();
        d.classList.remove('confirmacao-larga');
        if (antes && antes.focus) antes.focus();
        resolver(resposta);
      }
      function aoCancelar(ev) { ev.preventDefault(); fim(false); }
      function aoSim() { fim(true); }
      function aoNao() { fim(false); }
      d.addEventListener('cancel', aoCancelar);
      sim.addEventListener('click', aoSim);
      nao.addEventListener('click', aoNao);
      d.showModal();
      titulo.focus(); // nenhuma resposta em foco: Enter nao confirma nada
    });
  }
  /* depois de um ato feito: o estado novo do servidor redesenha o passo 1 e a lista do que falta */
  function recarregarEstado() {
    return pedir('/api/estado').then(function (e) {
      // o ato de spec pode mudar os formatos e as familias: so entao o estado inteiro volta, como depois do rascunho
      // gravado; nos outros atos o palco fica onde o DA estava, e so a frase da familia muda (a familia confirmada)
      if (semAvisos(e.orientacoes) !== semAvisos(estado.orientacoes)) return aplicarEstado(e);
      trocarAvisos(e.orientacoes || []);
      estado.lido = e.lido;
      estado.faltam = e.faltam;
      estado.briefing = e.briefing;
      estado.aviso_atualizacao = e.aviso_atualizacao;
      // revisao do 0.9.2: a espera das Familias segue o ato (os formatos escritos mudam o texto do servidor mesmo sem
      // familia nenhuma ainda), para nao contradizer a lista do que as familias pedem
      estado.passo_3 = e.passo_3;
      salvoNaTela = !!(e.briefing && e.briefing.salvo);
      trocarPainel(e);
      if (!estado.orientacoes.length && !document.getElementById('passo-pecas').hidden) iniciarPecas(null);
      mostrarAvisos(e);
      atualizarFaltam();
      if (!document.getElementById('passo-design').hidden) montarDesign();
      // revisao do S4: depois de qualquer ato, as sugestoes de novo
      if (sug.lida) lerSugestoes();
      return Promise.resolve(montarLido(e.lido)).then(sincronizarConfirmacoes);
    });
  }
  const depoisDoAto = {};
  /* o ato leva o que a janela mostra: o servidor confere contra o rascunho gravado, no pedido e no Confirmar. Na
     familia, as edicoes e as quebras de linha (a quebra e edicao da familia; a quebra que nao gravou nunca e
     confirmada as cegas) */
  function comVista(nome, dados) {
    if (nome === 'familia') {
      const f = rascunho.familias[dados.familia];
      return Object.assign({}, dados, { edicoes: (f && f.edicoes) || [], quebras: (f && f.quebras) || [] });
    }
    if (nome === 'salvar') return { rascunho: corpoDoRascunho() };
    if (nome === 'familia_copiar') {
      // decisao 215: as duas familias como a pagina as mostra (a sem entrada no rascunho vai vazia)
      const v = function (gid) {
        const f = rascunho.familias[gid];
        return { versao: (f && f.versao) || null, edicoes: (f && f.edicoes) || [], quebras: (f && f.quebras) || [] };
      };
      return Object.assign({}, dados, { vista: { de: v(dados.de), para: v(dados.familia) } });
    }
    return dados;
  }
  /* decisao 215 (M5): a janela de um ato da estrutura abre. As previas em voo ficam de fora (elas sao da familia de
     antes do ato), e a mudanca que chegar enquanto ela esta aberta nao vai ao rascunho sozinha (mudouRascunho) */
  function abrirAtoDaEstrutura() {
    const emVoo = raiz.dataset.previa === 'pedindo';
    ++ed.pedido;
    rascunho.atoAberto = true;
    rascunho.pendente = false;
    // a mudanca feita enquanto o rascunho de antes gravava ja tem hora para ir: ela espera a janela, como as outras
    if (rascunho.espera_id !== null) {
      clearTimeout(rascunho.espera_id);
      rascunho.espera_id = null;
      rascunho.pendente = true;
    }
    return emVoo;
  }
  /* a janela fechou sem o ato: a mudanca que esperou vai ao rascunho, e a previa jogada fora e pedida de novo */
  function soltarAtoDaEstrutura(emVoo) {
    if (!rascunho.atoAberto) return;
    rascunho.atoAberto = false;
    const desfez = rascunho.desfazendo === DESFEITA_NA_JANELA;
    if (desfez) rascunho.desfazendo = null;
    if (rascunho.pendente) { rascunho.pendente = false; mudouRascunho(); }
    // o Desfazer da copia feito com a janela aberta grava agora, e a previa vem depois dele (gravarODesfazerDaCopia)
    if (desfez && rascunho.espera_id !== null) { gravarODesfazerDaCopia(); return; }
    if (emVoo && vista.familia && editavel()) pedirPrevia();
  }
  /* revisao 0.9.3: o botao clicado mostra que esta trabalhando enquanto o Vapt confere o pedido (desligado,
     aria-busy; o "Salvar e seguir" diz "Conferindo"), e volta quando a janela abre ou a recusa chega */
  const TRABALHANDO = 'Conferindo';
  function trabalhando(b, sim) {
    if (!b) return;
    if (sim) {
      b.dataset.desligadoAntes = b.disabled ? '1' : '';
      // revisao adversarial 0.9.3 (UX 2): o botao desligado perde o foco; ele volta quando a conferencia acaba
      b.dataset.tinhaFoco = document.activeElement === b ? '1' : '';
      b.disabled = true;
      b.setAttribute('aria-busy', 'true');
      b.classList.add('trabalhando');
      if (b.id === 'salvar-seguir') b.textContent = TRABALHANDO;
      return;
    }
    if (b.getAttribute('aria-busy') !== 'true') return;
    b.removeAttribute('aria-busy');
    b.classList.remove('trabalhando');
    b.disabled = b.dataset.desligadoAntes === '1';
    delete b.dataset.desligadoAntes;
    if (b.id === 'salvar-seguir') atualizarSalvar();
    const tinhaFoco = b.dataset.tinhaFoco === '1';
    delete b.dataset.tinhaFoco;
    if (!tinhaFoco || !b.isConnected) return;
    // o foco volta ao botao; desligado, ao aviso do rodape (que diz por que), para o teclado nao cair no inicio
    const av = document.getElementById('aviso-acoes');
    if (!b.disabled) b.focus();
    else if (av && !av.hidden) { av.tabIndex = -1; av.focus(); }
    else if (raiz.dataset.estadoAto === 'erro' && raiz.dataset.rascunho === 'erro') {
      // F8 (T4): a falha de gravacao nao vai mais ao aviso; o foco vai ao selo do rodape, que diz o que houve
      const selo = document.getElementById('selo');
      selo.tabIndex = -1;
      selo.focus();
    }
  }
  function pedirAto(nome, dados, aoRecusar, origem) {
    /* aoRecusar (revisao do M3): quem chama sabe dizer ao DA por que o motor recusou o pedido (403 antes da janela);
       entao o aviso fica com ele, sem a frase de tentar de novo, que nao resolve. aoRecusar(erro) recebe o erro do
       pedido e devolve true quando mostrou a recusa; com false, ela vai ao rodape. origem: o botao clicado (revisao
       0.9.3), que mostra o trabalho e perto do qual a recusa aparece */
    let recusado = false;
    let erroDoPedido = null;
    let estrutura = null; // decisao 215 (M5): a janela aberta de um ato da estrutura
    raiz.dataset.estadoAto = '';
    if (!rascunho.avisoNoRodape) avisarNoRodape('');
    trabalhando(origem, true);
    // o rascunho que espera, ou que nao gravou, vai antes: o ato confirma o que esta gravado. Sem gravar, o ato nao
    // vai (revisao 1 da fase D). A gravacao que ja saiu tambem volta antes do pedido (gravarAntesDoAto)
    return gravarAntesDoAto().then(function (gravou) {
      if (gravou === false) throw new Error('rascunho');
      // decisao 215 (M5, revisao): a trava do ato da estrutura vale desde o pedido. O servidor confere a vista contra o
      // rascunho gravado, e a mudanca feita enquanto ele confere so vai ao rascunho se a janela fechar sem o ato
      if (ATOS_DA_ESTRUTURA.indexOf(nome) >= 0) estrutura = { emVoo: abrirAtoDaEstrutura() };
      return enviar('/api/ato/pedir', { ato: nome, dados: comVista(nome, dados || {}) }).catch(function (e) {
        recusado = !!(e && e.status === 403);
        erroDoPedido = e;
        throw e;
      });
    }).then(function (p) {
      trabalhando(origem, false);
      // 0.9.1: a janela do texto como imagem lista as camadas atingidas
      // decisao 199 (5): o "Confirmar familia" abre "Conferir os N arquivos", com a lista dos arquivos
      const extra = nome === 'texto_como_imagem' ? extraDoTextoComoImagem(dados) :
        (nome === 'spec_valores' ? extraDoLoteDeSpecs(dados) : (nome === 'familia' ? extraDaFamilia() : null));
      const perigo = !!(dados && dados.acao === 'remover');
      return confirmarNaJanela(Object.assign({}, p, extra ? { extra: extra,
        larga: nome === 'familia' } : {},
        nome === 'familia' ? { sim: simDaFamilia(p.sim) } : {},
        { perigo: perigo })).then(function (sim) {
        if (!sim) {
          if (estrutura) soltarAtoDaEstrutura(estrutura.emVoo);
          return enviar('/api/ato/cancelar', { pedido: p.pedido }).then(function () { raiz.dataset.estadoAto = 'cancelado'; });
        }
        const chave = JSON.stringify(dados || {});
        let resposta = null;
        return enviar('/api/ato/confirmar', { pedido: p.pedido, resposta: 'confirmar' })
          .then(function (r) { resposta = r; return recarregarEstado(); })
          .then(function () { return depoisDoAto[nome] ? depoisDoAto[nome](dados, resposta) : null; })
          .then(function () {
            raiz.dataset.estadoAto = 'feito';
            /* o botao clicado foi redesenhado: o foco volta ao botao novo do mesmo ato, para o teclado seguir dali */
            const novo = Array.from(document.querySelectorAll('button[data-ato]')).find(function (b) {
              return b.dataset.ato === nome && b.dataset.dados === chave;
            });
            if (novo) novo.focus();
          });
      });
    }).catch(function (e) {
      raiz.dataset.estadoAto = 'erro';
      if (estrutura) soltarAtoDaEstrutura(estrutura.emVoo);
      const motivo = (erroDoPedido && erroDoPedido.motivo) || (e && e.motivo) || null;
      // aoRecusar diz se mostrou a recusa do pedido no lugar dela (o 403 sem corpo, ou o codigo que ele conhece)
      if (recusado && aoRecusar && aoRecusar(erroDoPedido)) { trabalhando(origem, false); return; }
      // revisao 0.9.3: o motivo que o servidor deu, no rodape; nunca "Tente de novo" quando nao resolve
      const selo = document.getElementById('selo');
      if (e && e.message === 'rascunho') {
        /* F8 (T4): a frase do clique fica no selo enquanto o aviso diz o motivo do servidor ou o Vapt ainda tenta
           sozinho; sem isso (a janela do Vapt fora, as tentativas acabadas) o selo segue com o que fazer
           (textoDoErro). O title leva as duas */
        const tenta = rascunho.tentativas < REPETIR_RASCUNHO_MS.length && !(rascunho.erro && rascunho.erro.status === 0);
        if (rascunho.avisoNoRodape || tenta) selo.textContent = CLIQUE_SEM_GRAVAR;
        selo.title = CLIQUE_SEM_GRAVAR + ' ' + tituloDoErro();
        trabalhando(origem, false);
        return;
      }
      const texto = motivo || motivoDoErro(erroDoPedido || e);
      avisarNoRodape(texto);
      /* revisao da 0.10.0: o "Salvar e seguir" recusado pode ter tirado a confirmacao de uma familia (o layout de um
         arquivo saiu diferente do confirmado). A tela le o rascunho de novo: o botao "Confirmar familia" volta, o
         rodape deixa de dizer "Tudo confirmado", e a familia diz quais arquivos mudaram */
      if (nome === 'salvar' && motivo) {
        lerRascunho().then(function () {
          atualizarBotaoFamilia(); atualizarSalvar();
          if (vista.grupo) { atualizarSelo(); mostrarAvisoDaFamilia(vista.grupo); }
          if (ed.previa && vista.grupo) { montarMembros(ed.previa); montarResumo(ed.previa); }
        });
      }
      // revisao adversarial 0.9.3 (UX 3): o motivo e anunciado uma vez, pelo aviso do rodape (role=alert); o selo
      // (role=status) diz so que o clique nao foi registrado, com o motivo no title
      selo.textContent = SELO_CLIQUE_RECUSADO;
      selo.title = texto;
      // o aviso ja esta na tela: o foco do teclado pode ir a ele quando o botao fica desligado
      trabalhando(origem, false);
    });
  }
  const SELO_CLIQUE_RECUSADO = 'O clique não foi registrado. O motivo está no rodapé.';
  const CLIQUE_SEM_GRAVAR = 'O clique não foi registrado porque a sua última escolha não foi salva.';
  const SALVO_SEM_LAYOUT = 'O briefing está salvo, mas o Vapt não conseguiu montar os layouts. Clique em Salvar e ' +
    'seguir de novo. Se continuar, fale com a Trezion.';
  function ligarAtos() {
    if (!escrita) return;
    document.addEventListener('click', function (ev) {
      const b = ev.target && ev.target.closest ? ev.target.closest('button[data-ato]') : null;
      if (!b || b.disabled || !b.dataset.ato) return;
      ev.preventDefault();
      let dados = {};
      try { dados = b.dataset.dados ? JSON.parse(b.dataset.dados) : {}; } catch (e) { return; }
      pedirAto(b.dataset.ato, dados, undefined, b);
    });
  }
  /* 0.13.0 (P2): Enter aciona o "Salvar e seguir" pelo mesmo caminho do clique (o clique do botao, que vai a
     ligarAtos). So quando o Enter nao tem outro dono: nenhuma janela ou painel aberto (tambem o editor de texto, o
     controle da quebra e o texto escrito no palco, mesmo com o foco solto), o foco fora de campo, botao, aba, link e do
     palco, sem tecla junto, e o botao ligado, visivel e sem outro ato conferindo. No botao em foco vale o Enter do
     proprio botao. Revisao da 0.13.0: a tecla aparece quando o Enter vale, e o Enter vale como o clique (a tarefa em
     curso no passo 5 nao muda o botao, entao tambem nao muda o Enter; o pedido e a janela de confirmacao seguem iguais
     aos do clique) */
  const DONOS_DO_ENTER = 'input, textarea, select, button, a[href], summary, [contenteditable], [role=button], ' +
    '[role=tab], [role=dialog], dialog, .area-palco, .barra-edicao, .editor-texto, .editor-quebra, .lista-faltam';
  function enterTemDono(alvo) {
    if (!alvo || alvo === document.body || alvo === document.documentElement) return false;
    if (alvo.isContentEditable) return true;
    if (alvo.closest && alvo.closest(DONOS_DO_ENTER)) return true;
    return alvo.tabIndex >= 0;
  }
  function ligarEnterDoSalvar() {
    if (!escrita) return;
    document.addEventListener('keydown', function (ev) {
      if (ev.key !== 'Enter' || ev.defaultPrevented || ev.repeat || ev.isComposing || ev.keyCode === 229) return;
      if (ev.shiftKey || ev.ctrlKey || ev.altKey || ev.metaKey) return;
      if (document.querySelector('dialog[open]')) return;
      if (!document.getElementById('ed-ajuda-painel').hidden || !document.getElementById('lista-faltam').hidden) return;
      if (!document.getElementById('editor-texto').hidden || controleAberto() || ed.noPalco) return;
      if (enterTemDono(ev.target) || enterTemDono(document.activeElement)) return;
      const b = document.getElementById('salvar-seguir');
      if (!b || b.disabled || b.hidden || b.getAttribute('aria-busy') === 'true' || !b.getClientRects().length) return;
      if (document.querySelector('button[aria-busy="true"]')) return;
      ev.preventDefault();
      b.click();
    });
  }

  function semSublinhado(v) { return String(v).replace(/_/g, ' '); }
  function nomeFuncao(f) { return f ? (FUNCOES[f] || semSublinhado(f)) : 'sem função'; }
  function nomeRegra(r) { return r ? (REGRAS[r] || semSublinhado(r)) : SEM_REGRA; }
  function nomeTipo(t) { return t ? (TIPOS[t] || semSublinhado(t)) : TIPOS.outro; }
  function nomeAncora(a) { return a ? a.map(semSublinhado).join(', ') : 'sem âncora'; }
  function dimensao(l, a) { return l + 'x' + a; }
  function plural(n, um, varios) { return n + ' ' + (n === 1 ? um : varios); }
  function item(lista, texto, classe) { const li = el('li', texto, classe); lista.appendChild(li); return li; }
  function botao(texto, classe) { const b = el('button', texto, classe); b.type = 'button'; return b; }
  function previa(fid) {
    if (previas.has(fid)) return previas.get(fid);
    const p = pedir('/api/previa/' + encodeURIComponent(fid));
    previas.set(fid, p);
    p.catch(function () { previas.delete(fid); });
    return p;
  }
  /* a previa do passo 5: o servidor leva nela o layout salvo do formato (salvo), que muda depois de cada ato. A marca do
     layout (f.layout, do painel) diz quando pedir de novo */
  function previaSalva(f) {
    const guardada = previasSalvas.get(f.id);
    if (guardada && guardada.marca === f.layout) return guardada.promessa;
    const p = pedir('/api/previa/' + encodeURIComponent(f.id));
    previasSalvas.set(f.id, { marca: f.layout, promessa: p });
    p.catch(function () { previasSalvas.delete(f.id); });
    return p;
  }
  /* setas movem entre as abas de uma lista (role=tablist), Home e End vao as pontas. Revisao da F7: na lista em grade
     (a galeria de duas por linha), Esquerda e Direita andam uma aba e Cima e Baixo andam uma linha, pelas colunas da
     grade de agora; sem aba na linha de cima ou de baixo, a seta nao troca nada */
  function colunasDaGrade(lista) {
    const c = getComputedStyle(lista).gridTemplateColumns;
    return c && c !== 'none' ? c.trim().split(/\s+/).length : 1;
  }
  function navegarComSetas(lista, emGrade) {
    lista.addEventListener('keydown', function (ev) {
      const abas = Array.from(lista.querySelectorAll('[role=tab]'));
      const i = abas.indexOf(document.activeElement);
      if (i < 0) return;
      const linha = emGrade ? colunasDaGrade(lista) : 1;
      let j = null;
      if (ev.key === 'ArrowRight' || (ev.key === 'ArrowDown' && linha === 1)) j = (i + 1) % abas.length;
      else if (ev.key === 'ArrowLeft' || (ev.key === 'ArrowUp' && linha === 1)) j = (i - 1 + abas.length) % abas.length;
      else if (ev.key === 'ArrowDown') j = i + linha < abas.length ? i + linha : i;
      else if (ev.key === 'ArrowUp') j = i - linha >= 0 ? i - linha : i;
      else if (ev.key === 'Home') j = 0;
      else if (ev.key === 'End') j = abas.length - 1;
      if (j === null) return;
      ev.preventDefault();
      if (j === i) return;
      abas[j].focus();
      abas[j].click();
    });
  }

  /* ---------------------------------------------------------------- passos */
  function mostrarPasso(id) {
    document.querySelectorAll('#passos [role=tab]').forEach(function (b) {
      const sim = b.dataset.passo === id;
      b.setAttribute('aria-selected', sim ? 'true' : 'false');
      b.tabIndex = sim ? 0 : -1;
    });
    Object.keys(PASSOS).forEach(function (p) {
      document.getElementById('passo-' + p).hidden = p !== id;
    });
    document.getElementById('passo-atual').textContent = 'Passo ' + PASSOS[id] + ' de ' + Object.keys(PASSOS).length;
    document.getElementById('passos-trilho').dataset.n = String(PASSOS[id]); // os tracos do progresso no rodape
    document.getElementById('confirmar-familia').hidden = id !== 'pecas';
    if (id === 'funcoes') desenharKv();
    if (id === 'design') desenharKvDesign();
    if (id === 'pecas' && !document.querySelector('#orientacoes [role=tab]')) iniciarPecas(null);
    if (id === 'pecas') reajustar(document.getElementById('palco'));
    if (id === 'formatos') montarPainel();
    tirarAvisoDeAto();
    atualizarSalvar();
  }

  /* ---------------------------------------------------------------- falta N */
  function fecharFaltam() {
    document.getElementById('lista-faltam').hidden = true;
    document.getElementById('faltam').setAttribute('aria-expanded', 'false');
  }
  /* rola ate o lugar, marca por um instante e poe o foco no primeiro controle dele (ou no indicado) */
  function chegarEm(idAlvo, idFoco) {
    // F6 (1.3): todo caminho que leva a caixa dos formatos sem folha (o Ir do servidor, a faixa, o rodape, o cartao
    // vazio e a lista das Familias) abre a caixa antes de rolar ate ela
    if (idAlvo === 'digitados' || idAlvo === 'digitados-campo' || idFoco === 'digitados-campo') abrirDigitados(false);
    const alvo = idAlvo ? document.getElementById(idAlvo) : null;
    if (!alvo) return;
    const calmo = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    alvo.scrollIntoView({ block: 'start', behavior: calmo ? 'auto' : 'smooth' });
    alvo.classList.remove('chegou-aqui');
    void alvo.offsetWidth; // a marca recomeca a cada chegada
    alvo.classList.add('chegou-aqui');
    setTimeout(function () { alvo.classList.remove('chegou-aqui'); }, 1500);
    // o foco pode vir como id ou como o proprio botao (o "Ver na tabela" sem lote, montarResumoDaSpec)
    const foco = idFoco ? (typeof idFoco === 'string' ? document.getElementById(idFoco) : idFoco) :
      alvo.querySelector('button:not(:disabled), textarea:not(:disabled), input:not(:disabled)');
    if (foco && !foco.disabled) foco.focus({ preventScroll: true });
  }
  /* o "Ir até aqui" de cada item: o passo e, quando o servidor diz, o lugar dentro dele (C3: no passo 1, o alvo e o
     foco vem no item, vapt.tela.estado.ir_no_lido) */
  function irPara(ir) {
    ir = ir || {};
    if (ir.passo === 'pecas' && ir.formato) irParaFormato(ir.formato);
    else if (ir.passo === 'pecas' && ir.familia) irParaFamilia(ir.familia);
    else if (ir.passo === 'funcoes' && ir.camada !== undefined) irParaCamada(ir.camada);
    else if (ir.passo === 'design' && ir.chave) irParaDesign(ir.chave);
    else {
      mostrarPasso(ir.passo || 'lido');
      if (ir.alvo) chegarEm(ir.alvo, ir.foco);
    }
  }
  /* F2 (T2, 11/12): os pedidos do passo 2 e do Design system que se repetem por camada ou por funcao viram uma linha
     so no Faltam. So a lista aberta muda: o numero do botao e das abas conta cada pendencia, e a lista do espelho
     (pendenciasP2) fica igual */
  function titulo(um, varios) { return function (n) { return plural(n, um, varios); }; }
  const TITULOS_DO_GRUPO = {
    funcao: titulo('camada sem função', 'camadas sem função'),
    coberta: titulo('camada escondida no KV sem decisão', 'camadas escondidas no KV sem decisão'),
    observacao: titulo('observação a escrever', 'observações a escrever'),
    regra: titulo('função sem regra de escala', 'funções sem regra de escala'),
    ancora: titulo('função sem âncora', 'funções sem âncora')
  };
  /* a lista em linhas: cada linha e um item, ou os itens do mesmo pedido do mesmo passo, na posicao do primeiro */
  function linhasDoFaltam(itens) {
    const linhas = [], doPedido = {};
    itens.forEach(function (f) {
      const chave = f.tipo && TITULOS_DO_GRUPO[f.tipo] ? ((f.ir && f.ir.passo) || '') + '|' + f.tipo : null;
      if (chave && doPedido[chave]) { doPedido[chave].push(f); return; }
      const linha = [f];
      if (chave) doPedido[chave] = linha;
      linhas.push(linha);
    });
    return linhas;
  }
  function botaoDoFaltam(texto, classe, ir) {
    const b = botao(texto, classe);
    b.addEventListener('click', function () {
      fecharFaltam();
      irPara(ir);
    });
    return b;
  }
  // F5 (2.8): o numero que o Faltam mostra agora, para o aviso "Mais N" comparar
  let faltamAgora = 0;
  function montarFaltam(lista) {
    faltamAgora = lista.length;
    const botaoFaltam = document.getElementById('faltam');
    const ol = document.getElementById('itens-faltam');
    botaoFaltam.textContent = lista.length === 1 ? 'Falta 1' : 'Faltam ' + lista.length;
    botaoFaltam.classList.toggle('zero', !lista.length);
    /* revisao da F2: a lista e refeita a cada gravacao do rascunho; o grupo aberto continua aberto e o foco volta ao
       mesmo controle (o grupo, o papel do botao e o nome), quando ele ainda existe */
    const abertos = new Set(Array.from(ol.querySelectorAll('.ver-grupo[aria-expanded="true"]')).map(function (b) {
      return b.dataset.grupo;
    }));
    const ativo = ol.contains(document.activeElement) ? document.activeElement : null;
    const focoAntes = ativo ? { grupo: ativo.dataset.grupo || '', papel: ativo.className, texto: ativo.textContent } : null;
    limpar(ol);
    if (!lista.length) item(ol, 'Nada falta no que a tela mostra.', 'vazio');
    /* 0.9.2 (M6): a lista na ordem dos passos, com o nome do passo em cima do primeiro item de cada um */
    const ordem = lista.map(function (f, i) { return [f, i]; }).sort(function (a, b) {
      const pa = PASSOS[(a[0].ir && a[0].ir.passo) || 'lido'] || 9, pb = PASSOS[(b[0].ir && b[0].ir.passo) || 'lido'] || 9;
      return pa - pb || a[1] - b[1];
    });
    let passoAntes = null;
    linhasDoFaltam(ordem.map(function (par) { return par[0]; })).forEach(function (grupo) {
      const f = grupo[0];
      const passo = (f.ir && f.ir.passo) || 'lido';
      const li = el('li');
      if (passo !== passoAntes) {
        li.classList.add('abre-grupo');
        li.appendChild(el('span', 'Passo ' + PASSOS[passo] + ', ' + NOMES_PASSOS[passo], 'grupo-item'));
        passoAntes = passo;
      }
      if (grupo.length === 1) {
        li.appendChild(el('span', f.texto, 'texto-item'));
        if (f.detalhe) li.appendChild(el('span', f.detalhe, 'detalhe-item'));
        li.appendChild(botaoDoFaltam('Ir até aqui', 'ir', f.ir));
      } else {
        // F2 (T2, 11/12): o mesmo pedido em varias camadas numa linha so, com a lista dos nomes embaixo
        const chave = passo + '-' + f.tipo;
        li.classList.add('varios');
        li.appendChild(el('span', TITULOS_DO_GRUPO[f.tipo](grupo.length), 'texto-item'));
        const primeira = botaoDoFaltam('Ir até a primeira', 'ir', f.ir);
        const ver = botao(null, 'ver-grupo');
        const sub = el('div', null, 'sub-faltam');
        sub.id = 'sub-faltam-' + chave;
        primeira.dataset.grupo = ver.dataset.grupo = chave;
        ver.setAttribute('aria-controls', sub.id);
        const mostrar = function (aberta) {
          sub.hidden = !aberta;
          ver.setAttribute('aria-expanded', aberta ? 'true' : 'false');
          ver.textContent = (aberta ? 'Esconder as ' : 'Ver as ') + grupo.length;
        };
        ver.addEventListener('click', function () { mostrar(sub.hidden); });
        mostrar(abertos.has(chave));
        grupo.forEach(function (x) {
          const b = botaoDoFaltam(x.detalhe || 'Camada sem nome', 'ir-um', x.ir);
          b.dataset.grupo = chave;
          sub.appendChild(b);
        });
        li.appendChild(primeira);
        li.appendChild(ver);
        li.appendChild(sub);
      }
      ol.appendChild(li);
    });
    if (focoAntes) {
      const igual = Array.from(ol.querySelectorAll('button')).find(function (b) {
        return (b.dataset.grupo || '') === focoAntes.grupo && b.className === focoAntes.papel &&
          (b.classList.contains('ir-um') ? b.textContent === focoAntes.texto : true);
      }) || ol.querySelector('button');
      if (igual) igual.focus({ preventScroll: true });
    }
    ultimaFaltam = lista;
    marcarAbas(lista);
  }
  /* 0.9.2 (M9): cada aba diz se o passo esta feito ou se falta algo nele; o nome da aba nao muda */
  let ultimaFaltam = [];
  function marcarAbas(lista) {
    const conta = {};
    lista.forEach(function (f) { const p = (f.ir && f.ir.passo) || 'lido'; conta[p] = (conta[p] || 0) + 1; });
    const ids = estado ? idsDasFamilias() : [];
    const semConfirmar = ids.filter(function (id) { const f = rascunho.familias[id]; return !(f && f.confirmada); }).length;
    if (escrita && ids.length) conta.pecas = Math.max(conta.pecas || 0, semConfirmar);
    document.querySelectorAll('#passos [role=tab]').forEach(function (b) {
      const p = b.dataset.passo;
      const n = conta[p] || 0;
      let situacao = '';
      // o visto so quando o passo tem o que fazer e esta feito: o Design system espera as funcoes, as Familias
      // esperam existir, e o passo 1 espera ter formato
      const pronto = p === 'pecas' ? ids.length > 0 :
        p === 'design' ? !conta.funcoes && !!p2idx.opcoes && vistasDoDesign().length > 0 :
        p === 'funcoes' ? p2idx.nos.length > 0 :
        p === 'lido' ? !!(estado && estado.lido && estado.lido.specs.formatos.length) : false;
      if (n) situacao = 'falta';
      else if (escrita && estado && pronto) situacao = 'feito';
      if (situacao) b.dataset.estado = situacao; else delete b.dataset.estado;
      // F1 (T5, 10/12): a aba das Familias diz as confirmadas sobre o total
      if (p === 'pecas') {
        let prog = b.querySelector('.aba-progresso');
        if (!prog) { prog = el('span', null, 'aba-progresso'); b.appendChild(prog); }
        prog.textContent = escrita && ids.length ? ' ' + (ids.length - semConfirmar) + ' de ' + ids.length : '';
      }
      const nome = NOMES_PASSOS[p] || b.firstChild.textContent;
      if (situacao === 'falta') b.setAttribute('aria-label', nome + ', ' + (n === 1 ? 'falta 1' : 'faltam ' + n));
      else if (situacao === 'feito') b.setAttribute('aria-label', nome + ', feito');
      else b.removeAttribute('aria-label');
    });
  }
  function ligarFaltam() {
    const botaoFaltam = document.getElementById('faltam');
    const caixa = document.getElementById('lista-faltam');
    botaoFaltam.addEventListener('click', function () {
      caixa.hidden = !caixa.hidden;
      botaoFaltam.setAttribute('aria-expanded', caixa.hidden ? 'false' : 'true');
      if (!caixa.hidden) { const p = caixa.querySelector('button'); if (p) p.focus(); }
    });
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && !caixa.hidden) { fecharFaltam(); botaoFaltam.focus(); }
    });
  }

  /* ---------------------------------------------------------------- passo 1 */
  function lista(no, itens, vazio) {
    limpar(no);
    if (!itens.length) { no.appendChild(el('p', vazio, 'vazio-calmo')); return; }
    const ul = el('ul');
    itens.forEach(function (t) { item(ul, t[0], t[1]); });
    no.appendChild(ul);
  }
  /* botao de ato: o nome do ato e os dados vao no proprio botao; sem a escrita, o botao fica desligado */
  function botaoAto(texto, ato, dados, classe) {
    const b = botao(texto, classe || 'botao');
    b.dataset.ato = ato;
    b.dataset.dados = JSON.stringify(dados);
    if (!escrita) b.disabled = true;
    return b;
  }
  /* 0.9.1, texto como imagem: a fonte que falta pode ir como imagem por decisao do DA (os pixels do PSD, sem editar o
     texto nem quebrar a linha). O botao pede a confirmacao na janela, que lista as camadas atingidas (nomes so por
     textContent). A declarada vira um cartao com "Desfazer"; a que um arquivo enviado derrubou mostra o aviso e
     "Tirar a declaração" */
  const COMO_IMAGEM_BOTAO = 'Não tenho esta fonte: usar o texto como imagem';
  /* a nota antes do clique: o que acontece se o DA decidir, no numero certo de camadas (revisao do 0.9.1) */
  function efeitoComoImagem(n) {
    return 'Se você usar o texto como imagem, ' +
      (n === 1 ? 'a camada vai pelos pixels do PSD e escala' : 'as ' + n + ' camadas vão pelos pixels do PSD e escalam') +
      ' como imagem, sem editar o texto nem quebrar linha.';
  }
  function montarTextoComoImagem(fo, l) {
    l.fontes_que_faltam.forEach(function (f) {
      const art = el('article', null, 'fonte-falta');
      art.appendChild(el('p', 'Falta ou não confere: ' + f.fonte_ps + ', ' + plural(f.camadas, 'camada', 'camadas'), 'fonte-falta-texto'));
      if (f.declaravel) {
        const inicio = f.situacao === 'divergente' ? 'O arquivo desta fonte não confere com o PSD, e o job espera aqui. ' :
          'Sem o arquivo desta fonte, o job espera aqui. ';
        art.appendChild(el('p', inicio + efeitoComoImagem(f.camadas), 'nota'));
        const b = botaoAto(COMO_IMAGEM_BOTAO, 'texto_como_imagem', { nome_ps: f.fonte_ps, acao: 'declarar' }, 'botao botao-como-imagem');
        b.dataset.camadas = JSON.stringify(f.camadas_nomes || []);
        art.appendChild(b);
      }
      fo.appendChild(art);
    });
    (l.textos_como_imagem || []).forEach(function (t) {
      const art = el('article', null, 'fonte-como-imagem');
      const topo = el('div', null, 'decisao-topo');
      topo.appendChild(el('span', t.fonte_ps, 'decisao-nome'));
      topo.appendChild(el('span', 'Texto como imagem, por decisão sua', 'selo-texto-imagem'));
      art.appendChild(topo);
      art.appendChild(el('p', plural(t.camadas.length, 'camada vai', 'camadas vão') + ' pelos pixels do PSD: ' +
        t.camadas.join(', '), 'nota'));
      art.appendChild(botaoAto('Desfazer', 'texto_como_imagem', { nome_ps: t.fonte_ps, acao: 'desfazer' }));
      fo.appendChild(art);
    });
    (l.declaracoes_caidas || []).forEach(function (c) {
      const art = el('article', null, 'fonte-falta');
      art.appendChild(el('p', c.texto, 'fonte-falta-texto'));
      art.appendChild(botaoAto('Tirar a declaração', 'texto_como_imagem', { nome_ps: c.fonte_ps, acao: 'desfazer' }));
      fo.appendChild(art);
    });
  }
  /* o que a janela do texto como imagem mostra: as camadas atingidas, pelo nome do PSD (so textContent) */
  function extraDoTextoComoImagem(dados) {
    if (!dados || dados.acao !== 'declarar') return null;
    const b = Array.from(document.querySelectorAll('button[data-ato="texto_como_imagem"]')).find(function (x) {
      return x.dataset.dados === JSON.stringify(dados);
    });
    let nomes = [];
    try { nomes = b && b.dataset.camadas ? JSON.parse(b.dataset.camadas) : []; } catch (e) { nomes = []; }
    if (!nomes.length) return null;
    const corpo = el('div', null, 'registro-extra');
    const bloco = el('section', null, 'registro-grupo');
    const topo = el('div', null, 'registro-grupo-topo');
    topo.appendChild(el('h3', 'Camadas que vão como imagem'));
    topo.appendChild(el('span', String(nomes.length), 'registro-conta'));
    bloco.appendChild(topo);
    const ul = el('ul', null, 'formatos-do-ato');
    nomes.forEach(function (n) { ul.appendChild(el('li', n || 'Camada sem nome', 'chip chip-neutro')); });
    bloco.appendChild(ul);
    corpo.appendChild(bloco);
    return corpo;
  }
  /* 0.9.2, formatos digitados: sem folha de spec, o DA escreve a largura e a altura de cada formato. A pagina le o
     texto a cada tecla com o mesmo parser do motor (vapt.specs.digitados.interpretar; as regras, os limites e as
     mensagens vem do motor em lido.specs.digitados), mostra a previa e o erro na hora, e o motor confere de novo no
     pedido e no Confirmar. O campo fica no HTML: o que o DA escreveu nao se perde quando o passo 1 e redesenhado */
  // o leitor do texto esta no ESPELHO; o aparar serve tambem ao campo vazio
  const DIGITADOS_APARAR = ESPELHO.DIGITADOS_APARAR;
  const DIGITADOS_ERROS_VISIVEIS = 3;
  let digitadosRegras = null;
  function medidaNaTela(l, a) { return l + ' x ' + a; }
  function fraseDasMedidas(ms) {
    const nomes = ms.map(function (m) { return medidaNaTela(m[0], m[1]); });
    return nomes.length === 1 ? nomes[0] : nomes.slice(0, -1).join(', ') + ' e ' + nomes[nomes.length - 1];
  }
  // o espelho de vapt.specs.digitados.interpretar, no ESPELHO
  function interpretarFormatos(texto, r) { return ESPELHO.interpretarFormatos(texto, r); }
  function mensagemDigitado(e, r) {
    const campos = { trecho: e.trecho || '', largura: e.largura, altura: e.altura, min: r.lado_min,
      max: e.codigo === 'demais' ? r.max : r.lado_max };
    let t = (r.mensagens || {})[e.codigo] || (r.mensagens || {}).recusado || '';
    Object.keys(campos).forEach(function (k) {
      t = t.split('{' + k + '}').join(campos[k] === null || campos[k] === undefined ? '' : String(campos[k]));
    });
    return t;
  }
  /* o que a pagina confere antes do pedido, alem do parser: a lista do DA, a folha e o teto */
  function conferirDigitados(texto) {
    const r = digitadosRegras;
    const lido = interpretarFormatos(texto, r);
    if (lido.erros.length) return lido;
    const naLista = (r.lista || []).map(function (x) { return x.largura + 'x' + x.altura; });
    const naFolha = (r.da_folha || []).map(function (x) { return x[0] + 'x' + x[1]; });
    lido.medidas.forEach(function (m) {
      const k = m[0] + 'x' + m[1];
      if (naLista.indexOf(k) >= 0) lido.erros.push({ codigo: 'ja_na_lista', trecho: null, largura: m[0], altura: m[1] });
      else if (naFolha.indexOf(k) >= 0) lido.erros.push({ codigo: 'ja_na_folha', trecho: null, largura: m[0], altura: m[1] });
    });
    if (!lido.erros.length && naLista.length + lido.medidas.length > r.max) {
      lido.erros.push({ codigo: 'demais', trecho: null, largura: null, altura: null });
    }
    return lido;
  }
  function mostrarErroDigitados(textos) {
    const caixa = document.getElementById('digitados-erro');
    const campo = document.getElementById('digitados-campo');
    limpar(caixa);
    const vistos = textos.slice(0, DIGITADOS_ERROS_VISIVEIS);
    vistos.forEach(function (t) { caixa.appendChild(el('p', t)); });
    if (textos.length > vistos.length) caixa.appendChild(el('p', 'e mais ' + (textos.length - vistos.length)));
    campo.setAttribute('aria-invalid', textos.length ? 'true' : 'false');
    campo.setAttribute('aria-describedby', textos.length ? 'digitados-erro digitados-previa' : 'digitados-previa');
  }
  function lerCampoDigitados() {
    const campo = document.getElementById('digitados-campo');
    const bloco = document.getElementById('digitados');
    const botaoAcr = document.getElementById('digitados-acrescentar');
    const previaNo = document.getElementById('digitados-previa');
    if (!digitadosRegras) return;
    const texto = campo.value;
    const vazio = texto.replace(DIGITADOS_APARAR, '') === '';
    const parse = interpretarFormatos(texto, digitadosRegras);
    // o resultado do parser fica no bloco, para o teste conferir que a pagina e o motor leem igual
    bloco.dataset.medidas = JSON.stringify(parse.medidas);
    bloco.dataset.codigos = JSON.stringify(parse.erros.map(function (e) { return e.codigo; }));
    const lido = conferirDigitados(texto);
    const erros = vazio ? [] : lido.erros;
    mostrarErroDigitados(erros.map(function (e) { return mensagemDigitado(e, digitadosRegras); }));
    previaNo.textContent = (!erros.length && lido.medidas.length) ?
      (lido.medidas.length === 1 ? 'Vai entrar: ' : 'Vão entrar: ') + fraseDasMedidas(lido.medidas) + '.' : '';
    botaoAcr.disabled = !escrita || vazio || erros.length > 0 || !lido.medidas.length;
    campo.style.height = 'auto';
    campo.style.height = Math.min(campo.scrollHeight, campo.dataset.alturaMax ? Number(campo.dataset.alturaMax) : campo.scrollHeight) + 'px';
  }
  function acrescentarDigitados() {
    const campo = document.getElementById('digitados-campo');
    const b = document.getElementById('digitados-acrescentar');
    if (b.disabled) return;
    /* C3: a recusa do servidor com o codigo dos digitados traz o motivo certo (a medida ja na folha, por exemplo); o
       403 sem corpo mostra a frase de sempre. As outras recusas com motivo vao ao rodape */
    pedirAto('formatos_digitados', { acao: 'acrescentar', texto: campo.value }, function (e) {
      if (e && e.codigo && e.codigo !== V.recusas.FORMATO_DIGITADO) return false;
      mostrarErroDigitados([e && e.motivo ? e.motivo : mensagemDigitado({ codigo: 'recusado' }, digitadosRegras)]);
      return true;
    });
  }
  function ligarDigitados() {
    const campo = document.getElementById('digitados-campo');
    if (!campo) return;
    if (!escrita) campo.disabled = true;
    // o campo cresce ate 4 linhas, depois rola
    const linha = parseFloat(getComputedStyle(campo).lineHeight) || 20;
    campo.dataset.alturaMax = String(Math.round(linha * 4 + 16));
    campo.addEventListener('input', lerCampoDigitados);
    campo.addEventListener('keydown', function (ev) {
      // Enter acrescenta; Shift+Enter quebra a linha (a lista colada de uma planilha vem com quebras)
      if (ev.key === 'Enter' && !ev.shiftKey && !ev.isComposing) { ev.preventDefault(); acrescentarDigitados(); }
    });
    document.getElementById('digitados-acrescentar').addEventListener('click', acrescentarDigitados);
  }
  function montarDigitados(d) {
    if (!d) return;
    digitadosRegras = d;
    // revisao do 0.9.2: a lista gravada que nao se le (ou de outro job) aparece como aviso, sem sumir em silencio
    // F6 (1.3): o aviso fica fora da caixa, que pode estar fechada
    const raizDig = document.getElementById('digitados-lugar');
    let aviso = document.getElementById('digitados-problema');
    if (!aviso && raizDig) {
      aviso = el('p', null, 'decisao-nota aviso');
      aviso.id = 'digitados-problema';
      aviso.setAttribute('role', 'alert');
      raizDig.insertBefore(aviso, raizDig.firstChild);
    }
    if (aviso) {
      aviso.textContent = d.problema || '';
      aviso.hidden = !d.problema;
    }
    const bloco = document.getElementById('digitados-lista-bloco');
    const ul = document.getElementById('digitados-lista');
    limpar(ul);
    bloco.hidden = !d.lista.length;
    d.lista.forEach(function (x) {
      const li = el('li', null, 'digitados-item' + (x.na_folha ? ' coberto' : ''));
      const topo = el('div', null, 'digitados-item-topo');
      topo.appendChild(el('span', x.medida, 'digitados-medida'));
      if (x.na_folha) topo.appendChild(el('span', 'Agora vem da folha de spec', 'selo-digitado-coberto'));
      else topo.appendChild(el('span', x.quando ? 'Escrito por você em ' + x.quando : 'Escrito por você', 'opcao-detalhe'));
      if (x.teste) topo.appendChild(el('span', 'Teste', 'chip chip-neutro'));
      const b = botaoAto(x.na_folha ? 'Tirar da lista' : 'Remover', 'formatos_digitados',
        { acao: 'remover', largura: x.largura, altura: x.altura });
      b.setAttribute('aria-label', (x.na_folha ? 'Tirar da lista o formato ' : 'Remover o formato ') + x.medida);
      topo.appendChild(b);
      li.appendChild(topo);
      if (x.na_folha) {
        li.appendChild(el('p', 'A folha de spec trouxe o mesmo formato, e vale a folha. Se a folha sair do job, o formato escrito por você volta.', 'nota'));
      }
      ul.appendChild(li);
    });
    lerCampoDigitados();
  }
  /* 0.15.0, tipo de arquivo: a folha que so traz a medida (uma planilha com a coluna do formato) nao diz se o arquivo
     final sai em JPEG ou PNG, e sem isso o formato nao pode ser aprovado. O DA escolhe para todos de uma vez ou para
     cada formato; o motor confere e grava na confirmacao da janela (ato spec_tipos). Decisao 209: a escolha fica na
     coluna Tipo da tabela "Formatos do job" (montarFormatos) */
  // as escolhas e o nome de cada tipo vem da tabela (vapt/vocabulario/tipos_de_arquivo.py COMBINACOES e NA_TELA)
  const TIPOS_DE_ARQUIVO = V.tipos_de_arquivo.combinacoes;
  const NOMES_DOS_TIPOS = V.tipos_de_arquivo.na_tela;
  function nomeDosTipos(ts) { return ts.map(function (t) { return NOMES_DOS_TIPOS[t]; }).join(' e '); }
  function mesmosTipos(a, b) {
    return a.length === b.length && b.every(function (t) { return a.indexOf(t) >= 0; });
  }
  depoisDoAto.formatos_digitados = function (d) {
    const campo = document.getElementById('digitados-campo');
    if (d && d.acao === 'acrescentar') {
      campo.value = '';
      lerCampoDigitados();
      // F6 (1.3): a caixa segue aberta depois de acrescentar, para o DA escrever o proximo
      digitadosVista.aberta = true;
      mostrarDigitados();
      campo.focus();
      return;
    }
    // depois do Remover, o foco vai ao proximo item da lista ou ao campo. F6 (1.3): com a caixa fechada (a lista fica
    // fora dela), o foco vai ao link que a abre, nunca a um campo escondido
    const botoes = Array.from(document.querySelectorAll('#digitados-lista button[data-ato]'));
    if (botoes.length) botoes[0].focus();
    else if (!document.getElementById('digitados').hidden) campo.focus();
    else document.getElementById('digitados-abrir').focus();
  };
  /* 0.9.2 (A4): onde cada bloqueio se resolve na tela, pela etapa que parou. As fontes vao a coluna das fontes (o
     arquivo ou o texto como imagem); as specs, a Valores de spec. O bloqueio sem botao na tela diz isso, sem comando */
  const RESOLVER_AQUI = 'Resolver aqui';
  const SEM_ACAO_NA_TELA = 'Este bloqueio não se resolve nesta tela. Conte ao Claude, no chat, o que aparece aqui.';
  function destinoDoBloqueio(fase) {
    if (fase === 'fontes' || fase === 'laudo-fontes') {
      return { passo: 'lido', alvo: 'fontes', foco: null };
    }
    if (fase === 'specs') return { passo: 'lido', alvo: 'bloco-specs', foco: null };
    return null;
  }
  function itensDeBloqueio(l) {
    const itens = [];
    l.bloqueios.forEach(function (b) { itens.push({ titulo: b.descricao, texto: b.texto, camadas: [], ir: destinoDoBloqueio(b.fase) }); });
    l.camadas_bloqueadas.forEach(function (c) {
      itens.push({ titulo: 'Camada que não pôde ser lida', texto: (c.motivos || []).join('; '), camadas: [c.nome], ir: null });
    });
    (l.paradas || []).forEach(function (p) { itens.push({ titulo: null, texto: p.texto, camadas: p.camadas, ir: null }); });
    return itens;
  }
  function montarBloqueios(l) {
    const no = document.getElementById('lido-bloqueios');
    limpar(no);
    const itens = itensDeBloqueio(l);
    // sem bloqueio, o bloco sai: "Nenhum bloqueio" parecia dizer que nada faltava, mesmo sem formato
    document.getElementById('bloco-bloqueios').hidden = !itens.length;
    if (!itens.length) return itens;
    const ul = el('ul', null, 'paradas');
    itens.forEach(function (t) {
      const li = el('li', null, 'parada');
      if (t.titulo) li.appendChild(el('span', t.titulo, 'parada-titulo'));
      li.appendChild(el('span', t.texto, 'parada-texto'));
      if (t.camadas && t.camadas.length) li.appendChild(el('span', t.camadas.join(', '), 'parada-camadas'));
      if (t.ir) {
        const b = botao(RESOLVER_AQUI, 'ir');
        b.addEventListener('click', function () { irPara(t.ir); });
        li.appendChild(b);
      } else if ((t.texto || '').indexOf('Claude') < 0) {
        // o texto do servidor que ja diz o caminho (Conte ao Claude) nao ganha a mesma frase de novo
        li.appendChild(el('span', SEM_ACAO_NA_TELA, 'parada-sem-acao'));
      }
      ul.appendChild(li);
    });
    no.appendChild(ul);
    return itens;
  }
  /* 0.9.2 (A4, A3): a faixa do topo do passo 1 com o que trava o job e com o que falta para as familias aparecerem,
     cada linha com o botao para o lugar. Sem nada disso, a faixa sai */
  function montarFaixaDoLido(l, bloqueios) {
    const no = document.getElementById('faixa-lido');
    limpar(no);
    const linhas = [];
    if (bloqueios.length) {
      const primeiro = bloqueios.find(function (b) { return b.ir; }) || bloqueios[0];
      linhas.push({ classe: 'bloqueio',
        titulo: bloqueios.length === 1 ? 'O job está parado em 1 bloqueio' : 'O job está parado em ' + bloqueios.length + ' bloqueios',
        texto: (primeiro.titulo ? primeiro.titulo + '. ' : '') + primeiro.texto,
        botao: primeiro.ir ? RESOLVER_AQUI : 'Ver os bloqueios',
        ir: primeiro.ir || { passo: 'lido', alvo: 'bloco-bloqueios', foco: null } });
    }
    if (!l.specs.formatos.length) {
      const semFolha = !l.specs.folhas;
      linhas.push({ classe: 'formatos', titulo: 'O job ainda não tem formato',
        texto: semFolha ? 'As famílias saem dos formatos. Sem folha de spec, escreva a largura e a altura de cada formato em pixels.' :
          (l.specs.sem_formatos || 'As folhas de spec não trazem medida em pixels que o Vapt consiga usar.'),
        // F6 (1.3): sem folha, a caixa dos formatos fica aberta e em destaque logo abaixo, e o botao da faixa seria a
        // terceira chamada para o mesmo lugar (com a caixa e o rodape): a faixa so diz o que falta
        botao: semFolha ? null : 'Ver os valores de spec',
        ir: semFolha ? null : { passo: 'lido', alvo: 'bloco-specs', foco: null } });
    }
    linhas.forEach(function (x) {
      const linha = el('div', null, 'faixa-linha ' + x.classe);
      const textos = el('div', null, 'faixa-textos');
      textos.appendChild(el('p', x.titulo, 'faixa-titulo'));
      textos.appendChild(el('p', x.texto, 'faixa-texto'));
      linha.appendChild(textos);
      if (x.botao) {
        const b = botao(x.botao, 'botao' + (x.classe === 'formatos' ? ' botao-primario' : ''));
        b.addEventListener('click', function () { irPara(x.ir); });
        linha.appendChild(b);
      }
      no.appendChild(linha);
    });
    no.hidden = !linhas.length;
  }
  function montarLinkados(lks) {
    const no = document.getElementById('lido-linkados');
    limpar(no);
    if (!lks.length) { no.appendChild(el('p', 'O PSD não tem arquivos linkados.', 'vazio-calmo')); return; }
    lks.forEach(function (x) {
      const art = el('article', null, 'decisao' + (x.confirmado ? ' feita' : ''));
      const topo = el('div', null, 'decisao-topo');
      topo.appendChild(el('span', x.nome || 'Linkado sem nome', 'decisao-nome'));
      topo.appendChild(el('span', x.confirmado ? 'Arquivo confirmado' : 'Escolha o arquivo', 'decisao-estado'));
      art.appendChild(topo);
      if (!x.candidatos.length) {
        art.appendChild(el('p', 'Nenhum arquivo enviado tem o nome deste linkado. Envie o arquivo da arte junto com o job.', 'decisao-nota aviso'));
      }
      const ul = el('ul', null, 'opcoes-lista');
      x.candidatos.forEach(function (c) {
        const li = el('li', null, 'opcao-linha');
        const info = el('span', null, 'opcao-info');
        info.appendChild(el('span', c.nome, 'opcao-nome'));
        info.appendChild(el('span', c.mesmo_tamanho ? 'mesmo tamanho do arquivo do PSD' : 'tamanho diferente do arquivo do PSD',
          c.mesmo_tamanho ? 'opcao-detalhe' : 'opcao-detalhe aviso'));
        li.appendChild(info);
        if (x.confirmado && x.arquivo === c.arquivo) li.appendChild(el('span', 'Em uso', 'opcao-em-uso'));
        else li.appendChild(botaoAto(x.confirmado ? 'Usar este' : 'Usar este arquivo', 'linkado',
          { unique_id: x.unique_id, arquivo: c.arquivo }));
        ul.appendChild(li);
      });
      art.appendChild(ul);
      no.appendChild(art);
    });
  }
  /* 0.9.6: os valores de spec em lote (decisao 198, 3). F6 (1.4, 12/12): os valores ficam a vista na linha de cada
     formato, com um "Confirmar" por linha, e "Confirmar os N" em cima da tabela abre a janela com todos os valores do
     lote. Nada vem marcado: cada botao e um clique do DA, e a confirmacao continua na janela (decisoes 159 e 198), que
     lista cada valor (ato spec_valores, o mesmo de antes, com a lista da linha ou a lista inteira). O valor com
     leituras diferentes e o formato com duas medidas ficam fora do lote, com a escolha um por um na propria linha. Os
     textos da folha entram so por textContent */
  function valoresDoLote(lista) { return lista.filter(function (v) { return v.em_lote; }); }
  function idsDosValores(vs) { return vs.map(function (v) { return v.valor_id; }); }
  /* o texto do botao de cima, que conta so os valores do lote (o mesmo numero da frase do topo, montarResumoDaSpec) */
  function textoConfirmarTodos(n) { return n === 1 ? 'Confirmar o valor' : 'Confirmar os ' + n; }
  /* a linha cujo "Confirmar" abriu a janela ({grupo, seguintes}: o grupo dela e os das linhas de baixo), para o foco
     seguir dali depois da janela (depoisDoAto.spec_valores); null quando foi o "Confirmar os N" de cima */
  let specDaLinha = null;
  /* a barra de lote no cabecalho da tabela: o "Confirmar os N" da spec (#spec-lote, so enquanto ha valor em lote), o
     tipo de arquivo de todos os formatos que recebem a escolha (decisao 205; 0.17.3, tambem os ja escolhidos) e o giro
     dos que faltam (decisao 198) */
  function montarBarraDeLote(no, s) {
    const lote = valoresDoLote(s.lista || []);
    // 0.17.3: o tipo em lote vale para todos os formatos que recebem a escolha (a folha nao diz o tipo), com ou sem
    // escolha antes, para o DA trocar todos de uma vez tambem
    const escolhem = s.sem_tipo || [];
    const faltamGiro = s.formatos.filter(function (f) { return !giroCompleto(giroDe(f)); });
    if (!lote.length && escolhem.length < 2 && !faltamGiro.length) return;
    const barra = el('div', null, 'lote-barra');
    barra.setAttribute('role', 'group');
    barra.setAttribute('aria-label', 'Para todos os formatos');
    if (lote.length) {
      const g = el('div', null, 'lote-grupo');
      g.id = 'spec-lote';
      g.appendChild(el('span', 'Spec', 'lote-rotulo'));
      const conf = botaoAto(textoConfirmarTodos(lote.length), 'spec_valores', { valor_ids: idsDosValores(lote) },
        'botao botao-primario');
      conf.id = 'spec-lote-confirmar';
      conf.setAttribute('aria-label', textoConfirmarTodos(lote.length) + ', ' +
        plural(lote.length, 'valor de spec', 'valores de spec'));
      conf.addEventListener('click', function () { specDaLinha = null; });
      g.appendChild(conf);
      barra.appendChild(g);
    }
    if (escolhem.length > 1) {
      // 0.17.3: tres botoes de lote com o nome inteiro ("Todos em JPEG"), para nao parecer a escolha de uma linha. A
      // acao em lote nao e escolha: sem aria-pressed, que so a linha de cada formato reflete. Com todos ja no mesmo
      // tipo, o botao dele fica desligado e diz por que. So vao no pedido os formatos que mudam: o que ja esta no
      // tipo nao grava a mesma escolha de novo, que trocaria a hora da confirmacao, a impressao do formato e
      // derrubaria o render e a aprovacao dele sem nada mudar (revisao da 0.17.3)
      const g = el('div', null, 'lote-grupo');
      g.id = 'tipo-lote';
      g.setAttribute('role', 'group');
      g.setAttribute('aria-label', 'Tipo de arquivo de todos os formatos');
      g.appendChild(el('span', 'Tipo', 'lote-rotulo'));
      TIPOS_DE_ARQUIVO.forEach(function (ts) {
        const nome = 'Todos em ' + nomeDosTipos(ts);
        const mudam = escolhem.filter(function (x) { return !mesmosTipos(x.tipos || [], ts); });
        const chaves = mudam.map(function (x) { return x.chave; });
        const b = !mudam.length ? botao(nome, 'botao') :
          botaoAto(nome, 'spec_tipos', { formatos: chaves, tipos: ts }, 'botao');
        b.dataset.tipos = ts.join(' ');
        // o nome falado comeca pelo texto visivel (o comando de voz acha o botao pelo que o DA le)
        b.setAttribute('aria-label', nome + ', ' + plural(mudam.length || escolhem.length, 'formato', 'formatos'));
        if (!mudam.length) {
          b.disabled = true;
          b.title = 'Todos os formatos já estão em ' + nomeDosTipos(ts) + '.';
        } else if (mudam.length < escolhem.length) {
          b.title = 'Muda ' + (mudam.length === 1 ? 'o formato que não está' : 'os ' + mudam.length + ' formatos que não estão') +
            ' em ' + nomeDosTipos(ts) + '. Os outros já estão.';
        }
        g.appendChild(b);
      });
      barra.appendChild(g);
    }
    if (faltamGiro.length) montarGiroEmLote(barra, s, faltamGiro);
    no.appendChild(barra);
  }
  /* a janela do lote lista cada valor marcado, por formato (so textContent) */
  function extraDoLoteDeSpecs(dados) {
    const lista = ((estado && estado.lido && estado.lido.specs && estado.lido.specs.lista) || []);
    const por = {};
    lista.forEach(function (v) { por[v.valor_id] = v; });
    const corpo = el('div', null, 'registro-extra');
    const grupos = [];
    ((dados && dados.valor_ids) || []).forEach(function (i) {
      const v = por[i];
      if (!v) return;
      let g = grupos.find(function (x) { return x.id === v.grupo; });
      if (!g) { g = { id: v.grupo, nome: v.grupo_nome, valores: [] }; grupos.push(g); }
      g.valores.push(v);
    });
    if (!grupos.length) return null;
    grupos.forEach(function (g) {
      const bloco = el('section', null, 'registro-grupo');
      const topo = el('div', null, 'registro-grupo-topo');
      topo.appendChild(el('h3', g.nome));
      topo.appendChild(el('span', plural(g.valores.length, 'valor', 'valores'), 'registro-conta'));
      bloco.appendChild(topo);
      const ul = el('ul', null, 'spec-lista-janela');
      // F6: o valor num bloco so, que desce inteiro para a linha de baixo (o DA confere o valor sem ele partir)
      g.valores.forEach(function (v) {
        const li = el('li', v.campo + ': ');
        li.appendChild(el('span', v.descricao, 'spec-janela-valor'));
        ul.appendChild(li);
      });
      bloco.appendChild(ul);
      corpo.appendChild(bloco);
    });
    return corpo;
  }
  /* o valor fora do lote, na propria linha do formato: as leituras diferentes com "Usar este valor" (ato spec_valor
     com a leitura), ou o valor do formato com duas medidas com "Confirmar valor" */
  function idDoAvulso(v) { return 'spec-avulso-' + v.valor_id; }
  function avulsoNaLinha(v) {
    const caixa = el('div', null, 'spec-avulso');
    caixa.id = idDoAvulso(v); // o "Ir até o valor" da frase do topo leva aqui (montarResumoDaSpec)
    caixa.appendChild(el('span', v.campo, 'spec-valor-campo'));
    if (v.leituras.length) {
      // F6: o valor com mais de uma leitura pode vir de uma folha so (dois pesos no mesmo trecho), entao a nota nao fala
      // de folhas
      caixa.appendChild(el('span', 'Este valor tem mais de uma leitura. Escolha o que vale.', 'cel-nota'));
      const ul = el('ul', null, 'spec-leituras');
      v.leituras.forEach(function (lei) {
        const li = el('li', null, 'spec-leitura');
        const info = el('span', null, 'opcao-info');
        info.appendChild(el('span', lei.descricao, 'opcao-nome'));
        if (lei.trecho && lei.trecho !== lei.descricao) info.appendChild(el('span', lei.trecho, 'opcao-detalhe'));
        li.appendChild(info);
        li.appendChild(botaoAto('Usar este valor', 'spec_valor', { valor_id: v.valor_id, leitura: lei.indice }, 'botao botao-mini'));
        ul.appendChild(li);
      });
      caixa.appendChild(ul);
    } else {
      const linha = el('div', null, 'spec-leitura');
      const info = el('span', null, 'opcao-info');
      info.appendChild(el('span', v.descricao, 'opcao-nome'));
      if (v.trecho && v.trecho !== v.descricao) info.appendChild(el('span', v.trecho, 'opcao-detalhe'));
      linha.appendChild(info);
      linha.appendChild(botaoAto('Confirmar valor', 'spec_valor', { valor_id: v.valor_id }, 'botao botao-mini'));
      caixa.appendChild(linha);
    }
    return caixa;
  }
  /* a coluna Spec: o chip dos confirmados quando nada espera; senao os valores do lote a vista, um por linha (o nome
     do campo e o valor da folha), o "Confirmar" da linha (a janela so com os valores dela) e os valores de escolha um
     por um (F6, 1.4) */
  function montarCelulaDaSpec(td, linha, i, s) {
    const sp = linha.spec || { lote: [], avulsos: [], a_confirmar: 0, confirmados: 0 };
    if (!sp.a_confirmar) {
      if (sp.confirmados) td.appendChild(el('span', plural(sp.confirmados, 'confirmado', 'confirmados'), 'chip chip-pronto'));
      // sem folha nenhuma, a frase do topo ja diz; a celula fica vazia, sem repetir a falta em cada linha
      else if (s.folhas) td.appendChild(el('span', 'sem valor na folha', 'cel-nota'));
      return;
    }
    if (sp.lote.length) {
      const ul = el('ul', null, 'spec-na-linha');
      sp.lote.forEach(function (v) {
        // o nome do campo em cima e o valor embaixo, em todas as linhas; o ": " fica no texto, como na janela
        const li = el('li', null, 'spec-valor');
        li.dataset.valor = v.valor_id;
        li.appendChild(el('span', v.campo + ': ', 'spec-valor-campo'));
        li.appendChild(el('span', v.descricao, 'spec-valor-texto'));
        ul.appendChild(li);
      });
      td.appendChild(ul);
      // com valor fora do lote na mesma linha, o botao diz quantos confirma, para o DA nao achar que confirmou tudo
      const n = sp.lote.length;
      const texto = sp.avulsos.length ? (n === 1 ? 'Confirmar o valor' : 'Confirmar os ' + n) : 'Confirmar';
      const b = botaoAto(texto, 'spec_valores', { valor_ids: idsDosValores(sp.lote) }, 'botao botao-mini spec-confirmar-linha');
      const deQuem = linha.grupo === 'geral' ? (n === 1 ? 'o valor geral da folha' : 'os ' + n + ' valores gerais da folha') :
        (n === 1 ? 'o valor de ' : 'os ' + n + ' valores de ') + linha.nome;
      b.setAttribute('aria-label', 'Confirmar ' + deQuem);
      // revisao da F6: guarda o grupo da linha e os das linhas de baixo. A linha do formato da folha fora do briefing
      // some depois de confirmada, e o indice da tabela antiga apontaria para a linha errada
      b.addEventListener('click', function () {
        const tr = b.closest('tr');
        const seguintes = [];
        for (let x = tr && tr.nextElementSibling; x; x = x.nextElementSibling) seguintes.push(x.dataset.grupo);
        specDaLinha = { grupo: linha.grupo, seguintes: seguintes };
      });
      td.appendChild(b);
    }
    sp.avulsos.forEach(function (v) { td.appendChild(avulsoNaLinha(v)); });
  }
  /* a coluna Tipo (decisao 205): o segmentado JPEG, PNG, JPEG e PNG quando a folha nao diz (ato spec_tipos, pela
     janela), o texto "JPEG, da folha" quando ela diz, e a nota onde o tipo ainda nao se aplica */
  function montarCelulaDoTipo(td, linha) {
    if (linha.sem_medida) { td.appendChild(el('span', NOTA_CONFIRME_A_MEDIDA, 'cel-nota')); return; }
    const t = linha.tipo;
    if (!t) return;
    if (t.escolhe) {
      const seg = segmentado('Tipo de arquivo de ' + linha.nome);
      TIPOS_DE_ARQUIVO.forEach(function (ts) {
        // o tipo ja escolhido e so o indicador, sem ato: o clique nele nao abre a janela nem grava a mesma escolha
        // de novo (montarTiposDeArquivo, antes da decisao 209, pulava o igual)
        const atual = mesmosTipos(t.tipos, ts);
        const b = atual ? botao(nomeDosTipos(ts), 'botao-vista') :
          botaoAto(nomeDosTipos(ts), 'spec_tipos', { formatos: [linha.chave], tipos: ts }, 'botao-vista');
        b.setAttribute('aria-pressed', atual ? 'true' : 'false');
        b.setAttribute('aria-label', 'O formato ' + linha.nome + ' em ' + nomeDosTipos(ts));
        seg.appendChild(b);
      });
      td.appendChild(seg);
      return;
    }
    if (t.da_folha) { td.appendChild(el('span', t.texto + ', da folha', 'cel-texto')); return; }
    // F6: o tipo so aparece depois da spec da linha, e a nota diz o que o DA faz antes; sem nada a escolher, a celula
    // diz isso, para o "Pronto" ao lado nao parecer esquecimento
    if (linha.spec && linha.spec.a_confirmar) td.appendChild(el('span', 'Confirme a spec antes.', 'cel-nota'));
    else td.appendChild(el('span', 'Nada a escolher', 'cel-nota'));
  }
  /* ---------------------------------------------------------------- passo 1: giro e prancheta (revisao do M7a) */
  function giroDe(f) {
    if (Object.prototype.hasOwnProperty.call(giroSemSentido, f.chave)) return { graus: giroSemSentido[f.chave], sentido: null };
    // o rascunho primeiro; sem ele, o giro que o briefing ja tem (o servidor manda os dois juntos em f.rotacao)
    return p1.rotacoes[f.chave] || f.rotacao || null;
  }
  function giroCompleto(g) { return !!g && (g.graus === 0 || g.graus === 180 || !!g.sentido); }
  /* uma escolha do passo 1 muda o layout de todas as familias, como o passo 2 (mudouP2) */
  function mudouP1() {
    p2Mudou = true;
    tirarConfirmacoes();
    mudouRascunho();
  }
  function escolherGiro(f, graus, sentido) {
    const quarto = graus === 90 || graus === 270;
    if (quarto && !sentido) {
      // o quarto de volta pede o sentido: ate a escolha, o giro fica so na tela e o formato segue sem giro gravado
      giroSemSentido[f.chave] = graus;
      if (p1.rotacoes[f.chave]) { delete p1.rotacoes[f.chave]; mudouP1(); }
    } else {
      delete giroSemSentido[f.chave];
      const novo = { graus: graus, sentido: quarto ? sentido : null };
      const antes = p1.rotacoes[f.chave];
      if (!(antes && antes.graus === novo.graus && antes.sentido === novo.sentido)) {
        p1.rotacoes[f.chave] = novo;
        mudouP1();
      }
    }
    montarFormatos(estado.lido.specs, f.chave + '|' + graus + '|' + (sentido || ''));
    atualizarSalvar();
  }
  /* 0.9.6 (revisao adversarial, pedido 3 do Duda): o giro em lote. "Sem giro nos que faltam" e um clique do DA
     (nada vem marcado, decisoes 31 e 170) e vale so para os formatos ainda sem giro em que a folha nao fala de giro. O
     formato em que a folha fala de giro fica para a escolha um por um, como o veiculo pede */
  function formatosSemGiro(s) {
    return s.formatos.filter(function (f) { return !giroCompleto(giroDe(f)) && !f.giro_da_folha; });
  }
  function montarGiroEmLote(barra, s, faltam) {
    const livres = formatosSemGiro(s);
    const g = el('div', null, 'lote-grupo');
    g.appendChild(el('span', 'Giro', 'lote-rotulo'));
    const b = botao(livres.length === 1 ? 'Sem giro no formato que falta' : (livres.length ? 'Sem giro nos ' +
      livres.length + ' formatos que faltam' : 'Sem giro nos que faltam'), 'botao');
    b.id = 'giro-lote';
    b.disabled = !escrita || !livres.length;
    b.addEventListener('click', function () {
      const agora = formatosSemGiro(estado.lido.specs);
      if (!agora.length) return;
      agora.forEach(function (f) {
        delete giroSemSentido[f.chave];
        p1.rotacoes[f.chave] = { graus: 0, sentido: null };
      });
      mudouP1();
      montarFormatos(estado.lido.specs, null);
      atualizarSalvar();
      const t = document.getElementById('t-formatos-job');
      if (t) { t.tabIndex = -1; t.focus({ preventScroll: true }); }
      const selo = document.getElementById('selo');
      if (selo) selo.textContent = plural(agora.length, 'formato ficou', 'formatos ficaram') + ' sem giro.';
    });
    g.appendChild(b);
    const fora = faltam.length - livres.length;
    if (fora) {
      g.appendChild(el('span', fora === 1 ? 'A folha fala do giro de 1 formato: escolha na linha dele.' :
        'A folha fala do giro de ' + fora + ' formatos: escolha na linha de cada um.', 'cel-nota'));
    }
    barra.appendChild(g);
  }
  function botaoGiro(texto, pressionado, chave, acao, rotulo, desenho) {
    const b = botaoOpcao(desenho ? '' : texto, pressionado, acao, 'botao-vista' + (desenho ? ' giro-opcao' : ''));
    b.dataset.giro = chave;
    if (desenho) {
      b.appendChild(desenho);
      b.appendChild(el('span', texto, 'giro-texto'));
    }
    if (rotulo) b.setAttribute('aria-label', rotulo);
    return b;
  }
  /* F6 (1.5): o desenho pequeno do formato ja girado, na proporcao do formato, com o arco do quanto ele gira (um quarto
     de volta no 90°, meia volta no 180°, tres quartos no 270°; nenhum em Sem giro). A faixa grossa e o alto da peca:
     em 0 ela fica em cima, em 180 embaixo. No quarto de volta o desenho deita o formato, e a faixa e a ponta da seta so
     aparecem no sentido escolhido (o desenho nunca escolhe o sentido pelo DA). Tudo em pixel inteiro, com o fio de 1
     px, para os quatro desenhos terem o mesmo peso */
  const GIRO_SVG = 'http://www.w3.org/2000/svg';
  const GIRO_CAIXA = 24; // o lado do desenho, em px
  const GIRO_PECA = 11; // o lado maior da peca dentro do arco
  const GIRO_RAIO = 9.5;
  function noDoGiro(tag, attrs, classe) {
    const n = document.createElementNS(GIRO_SVG, tag);
    Object.keys(attrs).forEach(function (k) { n.setAttribute(k, attrs[k]); });
    if (classe) n.setAttribute('class', classe);
    return n;
  }
  function desenhoDoGiro(f, graus, sentido) {
    const svg = noDoGiro('svg', { width: GIRO_CAIXA, height: GIRO_CAIXA, viewBox: '0 0 ' + GIRO_CAIXA + ' ' + GIRO_CAIXA,
      'aria-hidden': 'true', focusable: 'false' }, 'giro-desenho');
    const c = GIRO_CAIXA / 2;
    const quarto = graus === 90 || graus === 270;
    const k = GIRO_PECA / Math.max(f.largura || 1, f.altura || 1);
    let w = Math.max(4, Math.round((f.largura || 1) * k));
    let h = Math.max(4, Math.round((f.altura || 1) * k));
    if (quarto) { const t = w; w = h; h = t; }
    const x = c - Math.round(w / 2);
    const y = c - Math.round(h / 2);
    svg.appendChild(noDoGiro('rect', { x: x + 0.5, y: y + 0.5, width: w - 1, height: h - 1, rx: 1 }, 'giro-peca'));
    // o lado onde o alto da peca fica depois do giro: 0 em cima, 90 a direita, 180 embaixo, 270 a esquerda
    const sinal = sentido === 'anti_horario' ? -1 : 1;
    if (!quarto || sentido) {
      const lado = (((graus * sinal) % 360) + 360) % 360;
      const faixa = lado === 0 ? [x, y, w, 2] : lado === 90 ? [x + w - 2, y, 2, h] : lado === 180 ? [x, y + h - 2, w, 2] :
        [x, y, 2, h];
      svg.appendChild(noDoGiro('rect', { x: faixa[0], y: faixa[1], width: faixa[2], height: faixa[3] }, 'giro-alto'));
    }
    if (graus) {
      // o arco comeca no alto e corre no sentido do giro (o horario, quando o sentido ainda nao foi escolhido)
      const ang = function (g) { return (g - 90) * Math.PI / 180; };
      const fim = graus * sinal;
      const px = function (g) { return (c + GIRO_RAIO * Math.cos(ang(g))).toFixed(2); };
      const py = function (g) { return (c + GIRO_RAIO * Math.sin(ang(g))).toFixed(2); };
      svg.appendChild(noDoGiro('path', { d: 'M ' + px(0) + ' ' + py(0) + ' A ' + GIRO_RAIO + ' ' + GIRO_RAIO + ' 0 ' +
        (graus > 180 ? 1 : 0) + ' ' + (sinal > 0 ? 1 : 0) + ' ' + px(fim) + ' ' + py(fim) }, 'giro-arco'));
      if (sentido) {
        // a ponta da seta no fim do arco, na direcao em que ele corre
        const a = ang(fim);
        const ex = c + GIRO_RAIO * Math.cos(a), ey = c + GIRO_RAIO * Math.sin(a);
        const tx = -Math.sin(a) * sinal, ty = Math.cos(a) * sinal;
        const nx = Math.cos(a), ny = Math.sin(a);
        const pts = [[ex + tx * 2.6, ey + ty * 2.6], [ex - tx * 1.2 + nx * 2.2, ey - ty * 1.2 + ny * 2.2],
          [ex - tx * 1.2 - nx * 2.2, ey - ty * 1.2 - ny * 2.2]];
        svg.appendChild(noDoGiro('polygon', { points: pts.map(function (p) { return p[0].toFixed(2) + ',' + p[1].toFixed(2); }).join(' ') },
          'giro-ponta'));
      }
    }
    return svg;
  }
  /* a coluna Giro: Sem giro, 90°, 180° e 270°, cada um com o desenho (nada vem marcado; "Sem giro" e escolha do DA
     como os outros) e, no quarto de volta, o sentido (o rascunho so grava com ele, escolherGiro); a dica da folha em
     cinza, so referencia (revisao do M7a) */
  function montarCelulaDoGiro(td, f, nome) {
    const g = giroDe(f);
    const seg = segmentado('Giro de ' + nome);
    seg.classList.add('giro-seg');
    GIROS.forEach(function (x) {
      const marcado = !!g && g.graus === x[0];
      seg.appendChild(botaoGiro(x[1], marcado, f.chave + '|' + x[0] + '|', function () {
        escolherGiro(f, x[0], null);
      }, x[2], desenhoDoGiro(f, x[0], marcado ? g.sentido : null)));
    });
    td.appendChild(seg);
    if (g && (g.graus === 90 || g.graus === 270)) {
      const sent = segmentado('Sentido do giro de ' + nome);
      sent.classList.add('giro-seg', 'giro-sentido');
      SENTIDOS.forEach(function (x) {
        sent.appendChild(botaoGiro(x[1], g.sentido === x[0], f.chave + '|' + g.graus + '|' + x[0], function () {
          escolherGiro(f, g.graus, x[0]);
        }, null, desenhoDoGiro(f, g.graus, x[0])));
      });
      td.appendChild(sent);
      if (!g.sentido) td.appendChild(el('span', 'Escolha o sentido, como o veículo pede.', 'cel-nota cel-aviso'));
    }
    if (f.giro_da_folha) td.appendChild(el('span', 'folha: ' + f.giro_da_folha, 'cel-nota'));
  }
  /* decisao 209: a tabela "Formatos do job", um lugar so para as decisoes por formato do passo 1. Cada linha e um
     formato: a spec (decisao 198, 3), o tipo de arquivo (decisao 205) e o giro (revisao do M7a). A spec e o tipo
     passam pelo ato e pela janela (pedirAto); o giro grava no rascunho sem janela (mudouP1) e so chega ao briefing no
     "Salvar e seguir". O estado de cada linha vem do motor (specs.linhas, vapt.tela.estado.linhas_de_specs); a pagina
     so poe por cima o giro que ela guarda ate o rascunho gravar */
  const NOMES_DO_QUE_FALTA = { medida: 'medida', spec: 'spec', tipo: 'tipo', giro: 'giro' };
  const NOTA_CONFIRME_A_MEDIDA = 'confirme a medida';
  function segmentado(rotulo) {
    const g = el('div', null, 'segmentado seg-compacto');
    g.setAttribute('role', 'group');
    g.setAttribute('aria-label', rotulo);
    return g;
  }
  function formatoDaLinha(s, linha) {
    if (!linha.chave) return null;
    return s.formatos.find(function (f) { return f.chave === linha.chave; }) || null;
  }
  /* o que falta na linha agora: a medida, a spec e o tipo vem do motor; o giro vem da pagina, porque a escolha ainda
     a caminho do rascunho ja conta */
  function faltamDaLinha(linha, f) {
    const fora = (linha.faltam || []).filter(function (x) { return x !== 'giro'; });
    if (f && !giroCompleto(giroDe(f))) fora.push('giro');
    return fora;
  }
  function chipDoEstado(faltam) {
    if (!faltam.length) return el('span', 'Pronto', 'chip chip-pronto');
    return el('span', 'Falta: ' + faltam.map(function (x) { return NOMES_DO_QUE_FALTA[x] || x; }).join(', '), 'chip chip-falta');
  }
  function cabecalhoDaTabela() {
    const thead = el('thead');
    const tr = el('tr');
    // F6 (1.4): os cabecalhos so dizem o que e cada coluna
    [['Formato', 'formato'], ['Spec', 'spec'], ['Tipo de arquivo', 'tipo'], ['Giro', 'giro'], ['Estado', 'estado']]
      .forEach(function (c) {
        const th = el('th', null, 'col-' + c[1]);
        th.setAttribute('scope', 'col');
        th.appendChild(el('span', c[0]));
        tr.appendChild(th);
      });
    thead.appendChild(tr);
    return thead;
  }
  function linhaDaTabela(s, linha, i) {
    const f = formatoDaLinha(s, linha);
    const tr = el('tr', null, 'linha-spec');
    tr.dataset.grupo = linha.grupo;
    if (f) tr.dataset.formato = f.id;
    const tdF = el('td', null, 'cel-formato');
    // F8: a medida do formato (1080 x 1920) fica numa linha so; o nome da linha geral segue quebrando
    tdF.appendChild(el('span', linha.nome, f ? 'formato-nome formato-medida' : 'formato-nome'));
    if (linha.origem) tdF.appendChild(el('span', linha.origem, 'formato-origem'));
    // F6: a linha geral traz medidas que nao sao formatos do job; a nota diz de onde vem o que ela confirma
    if (linha.grupo === 'geral') tdF.appendChild(el('span', 'Valores que a folha dá para todos os formatos.', 'formato-origem'));
    tr.appendChild(tdF);
    const tdS = el('td', null, 'cel-spec');
    montarCelulaDaSpec(tdS, linha, i, s);
    tr.appendChild(tdS);
    const tdT = el('td', null, 'cel-tipo');
    montarCelulaDoTipo(tdT, linha);
    tr.appendChild(tdT);
    const tdG = el('td', null, 'cel-giro');
    if (f) {
      montarCelulaDoGiro(tdG, f, linha.nome);
      tr.dataset.giro = giroCompleto(giroDe(f)) ? 'feito' : 'falta';
    } else if (linha.sem_medida) tdG.appendChild(el('span', NOTA_CONFIRME_A_MEDIDA, 'cel-nota'));
    tr.appendChild(tdG);
    const faltam = faltamDaLinha(linha, f);
    const tdE = el('td', null, 'cel-estado');
    tdE.appendChild(chipDoEstado(faltam));
    tr.appendChild(tdE);
    tr.classList.toggle('pronta', !faltam.length);
    return tr;
  }
  function montarFormatos(s, foco) {
    const no = document.getElementById('lido-formatos');
    limpar(no);
    const linhas = s.linhas || [];
    if (!s.formatos.length && !s.folhas) return; // F6 (1.3): sem folha, a caixa aberta logo abaixo e o caminho
    if (!s.formatos.length) {
      // 0.9.2 (A3): o estado normal do job novo, num cartao neutro com a saida ao lado do texto
      const vazio = el('div', null, 'vazio-formatos');
      vazio.appendChild(el('p', 'As specs do job ainda não têm nenhum formato com medida em pixels.', 'vazio-titulo'));
      if (s.sem_formatos) vazio.appendChild(el('p', s.sem_formatos, 'nota'));
      const ir = botao(s.folhas ? 'Ver os valores de spec' : 'Escrever os formatos', 'botao');
      ir.addEventListener('click', function () {
        if (s.folhas) chegarEm('bloco-specs', null); else chegarEm('digitados', 'digitados-campo');
      });
      vazio.appendChild(ir);
      no.appendChild(vazio);
      if (!linhas.length) return;
    }
    const cabeca = el('div', null, 'formatos-cabeca');
    const titulo = el('h3', 'Formatos do job', 'subtitulo');
    titulo.id = 't-formatos-job';
    cabeca.appendChild(titulo);
    // F6 (1.2 e 1.4): a frase do que espera o DA fica no alto de Valores de spec (montarResumoDaSpec), e a nota da
    // janela saiu: a janela continua, e o DA a ve quando clica
    no.appendChild(cabeca);
    montarBarraDeLote(no, s);
    const tabela = el('table', null, 'formatos-tabela');
    tabela.appendChild(el('caption', 'Formatos do job: a spec, o tipo de arquivo e o giro de cada um', 'visualmente-oculto'));
    tabela.appendChild(cabecalhoDaTabela());
    const tbody = el('tbody');
    linhas.forEach(function (linha, i) { tbody.appendChild(linhaDaTabela(s, linha, i)); });
    tabela.appendChild(tbody);
    no.appendChild(tabela);
    if (foco) {
      const b = Array.from(no.querySelectorAll('button[data-giro]')).find(function (x) { return x.dataset.giro === foco; });
      if (b) b.focus();
    }
  }
  /* F6 (1.1, 12/12): a prancheta e uma escolha clara. Cada cartao tem a previa grande, o circulo de escolha (vazio;
     cheio na escolhida) e a frase do que o clique faz. Nada vem marcado, nem com uma prancheta so: o DA escolhe
     sempre (o servidor pede a escolha com qualquer quadro). A oculta no PSD fica mais apagada, com o selo, e continua
     clicavel. O cartao inteiro e o botao com data-quadro, e a previa .peca fica dentro dele */
  const QUADRO_USAR = 'Usar esta prancheta';
  const QUADRO_ESCOLHIDO = 'Prancheta escolhida';
  const QUADRO_OCULTA = 'oculta no PSD';
  // um cartao so e sempre uma prancheta: a pasta do topo so vira cartao com duas ou mais (quadros.min_candidatos)
  function notaDosQuadros(n) {
    return n === 1 ? 'O PSD tem uma prancheta. Clique no cartão para a peça sair dela.' :
      'Cada cartão é uma prancheta do PSD ou uma pasta do topo dele. Escolha de qual a peça sai. As outras ficam de fora.';
  }
  // a previa cabe no cartao mais estreito (260 px menos o recuo), mais baixa abaixo de 1360 px de largura
  const PREVIA_BAIXA = '(max-width: 1359px)';
  function montarQuadros(qs) {
    const bloco = document.getElementById('bloco-quadros');
    const no = document.getElementById('lido-quadros');
    limpar(no);
    bloco.hidden = !qs.length;
    no.classList.toggle('um', qs.length === 1); // um cartao so fica deitado, na largura toda
    const nota = bloco.querySelector('.bloco-nota');
    if (nota && qs.length) nota.textContent = notaDosQuadros(qs.length);
    const baixa = !!(window.matchMedia && window.matchMedia(PREVIA_BAIXA).matches);
    const escolhido = p1.quadro || (qs.find(function (q) { return q.escolhido; }) || {}).id;
    qs.forEach(function (q) {
      const sim = escolhido === q.id;
      const b = botaoOpcao('', sim, function () {
        if (p1.quadro !== q.id) {
          p1.quadro = q.id;
          mudouP1();
        }
        montarQuadros(estado.lido.quadros || []);
        const novo = no.querySelector('[data-quadro="' + q.id + '"]');
        if (novo) novo.focus();
        atualizarSalvar();
      }, 'quadro' + (q.visivel ? '' : ' oculta'));
      b.dataset.quadro = q.id;
      // revisao da F6: o nome falado fica fixo, a prancheta e a medida (e o selo na oculta). O desenho da previa, o
      // circulo e a frase da escolha ficam fora dele: o estado vem do aria-pressed, e o nome nao muda com o clique
      const medida = (q.nome || 'Prancheta sem nome') + ', ' + dimensao(q.largura, q.altura);
      b.setAttribute('aria-label', medida + (q.visivel ? '' : ', ' + QUADRO_OCULTA));
      const caixa = el('span', null, 'quadro-previa');
      caixa.setAttribute('aria-hidden', 'true');
      const mini = el('span', null, 'mini-palco');
      caixaMini(mini, q.largura, q.altura, 232, baixa ? 108 : 148);
      caixa.appendChild(mini);
      if (!q.visivel) caixa.appendChild(el('span', QUADRO_OCULTA, 'selo-oculta'));
      b.appendChild(caixa);
      const texto = el('span', null, 'quadro-texto');
      texto.setAttribute('aria-hidden', 'true');
      texto.appendChild(el('span', null, 'quadro-circulo'));
      const linhas = el('span', null, 'quadro-linhas');
      linhas.appendChild(el('span', sim ? QUADRO_ESCOLHIDO : QUADRO_USAR, 'quadro-acao'));
      linhas.appendChild(el('span', medida, 'quadro-medida'));
      texto.appendChild(linhas);
      b.appendChild(texto);
      no.appendChild(b);
      if (q.palco && q.palco.pecas && q.palco.pecas.length) desenharPalco(mini, q.palco, { miniatura: true });
      else mini.appendChild(el('span', 'sem prévia', 'quadro-sem-previa'));
    });
    if (qs.length && !escrita) no.appendChild(el('p', SO_PARA_VER, 'nota'));
  }

  /* M7c, S4: a frase do pedido de sugestoes, com o que o DA escreve destacado (a tela nunca chama o Claude) */
  /* F5 (S7): a frase e o botao que copia "quero sugestões"; o aviso "Copiado" fica ate o painel mudar */
  const pedidoCopia = { estado: null };
  function frasePedirSugestoes(classe) {
    const caixa = el('div', null, 'pedir-sugestoes ' + classe);
    const frase = el('p', FRASE_PEDIR_SUGESTOES, 'pedir-frase');
    frase.id = 'pedir-frase';
    caixa.appendChild(frase);
    const linha = el('div', null, 'pedir-linha');
    const b = botao(BOTAO_COPIAR_PEDIDO, 'botao copiar-pedido');
    b.id = 'copiar-pedido';
    b.setAttribute('aria-describedby', 'pedir-frase');
    const aviso = el('span', '', 'pedido-copiado');
    aviso.setAttribute('role', 'status');
    const mostrar = function () {
      aviso.textContent = pedidoCopia.estado === 'ok' ? PEDIDO_COPIADO : pedidoCopia.estado === 'falhou' ? PEDIDO_NAO_COPIADO : '';
      aviso.classList.toggle('falhou', pedidoCopia.estado === 'falhou');
      caixa.classList.toggle('copiado', pedidoCopia.estado === 'ok');
    };
    b.addEventListener('click', function () {
      copiarTexto(PEDIDO_SUGESTOES).then(function (ok) { pedidoCopia.estado = ok ? 'ok' : 'falhou'; mostrar(); });
    });
    mostrar();
    linha.appendChild(b);
    linha.appendChild(aviso);
    caixa.appendChild(linha);
    return caixa;
  }
  /* a area de transferencia pela API do navegador; sem ela (ou recusada), o campo escondido com o copiar antigo */
  function copiarTexto(t) {
    const antigo = function () {
      const campo = document.createElement('textarea');
      campo.value = t;
      campo.setAttribute('readonly', '');
      campo.setAttribute('aria-hidden', 'true');
      campo.className = 'copia-escondida';
      document.body.appendChild(campo);
      const foco = document.activeElement;
      campo.select();
      let ok = false;
      try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      campo.remove();
      if (foco && foco.focus) foco.focus();
      return ok;
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(t).then(function () { return true; }, function () { return antigo(); });
    }
    return Promise.resolve(antigo());
  }
  /* F6 (1.2, 12/12): no lugar dos quatro numeros, a frase do que espera o DA, com o botao que leva a tabela. O numero
     da frase e o do lote (os valores com em_lote), o mesmo do "Confirmar os N" em cima da tabela. O valor com leituras
     diferentes so aparece quando existe, com o que o DA faz; o formato com duas medidas tambem. O "so registro" sai
     da vista: o motor nunca pede confirmacao dele */
  /* revisao da F6: o nome da linha entra na frase com cada medida ("300 x 600", "640 x 320 px") num trecho que nao
     parte; o texto fica o mesmo */
  function medidasInteiras(no, nome) {
    const re = /\d+ x \d+(?: px)?/g;
    let ultimo = 0;
    let m;
    while ((m = re.exec(nome)) !== null) {
      if (m.index > ultimo) no.appendChild(document.createTextNode(nome.slice(ultimo, m.index)));
      no.appendChild(el('span', m[0], 'resumo-nome'));
      ultimo = m.index + m[0].length;
    }
    if (ultimo < nome.length) no.appendChild(document.createTextNode(nome.slice(ultimo)));
  }
  function montarResumoDaSpec(sp, s) {
    limpar(sp);
    if (!s.tem_rascunho || !s.folhas) { sp.appendChild(el('p', 'O job não tem folha de spec.', 'vazio-calmo')); return; }
    const lista = s.lista || [];
    const lote = valoresDoLote(lista).length;
    // o valor com mais de uma leitura (de duas folhas, ou da mesma folha) e o valor do formato com duas medidas: os
    // dois ficam fora do lote. As tres linhas somam o numero do Faltam ("Mais" depois da primeira)
    const diferentes = lista.filter(function (v) { return !v.em_lote && v.leituras && v.leituras.length; });
    const outros = lista.filter(function (v) { return !v.em_lote && !(v.leituras && v.leituras.length); });
    const caixa = el('div', null, 'resumo-spec');
    const textos = el('div', null, 'resumo-textos');
    if (!lote && !diferentes.length && !outros.length) {
      // a frase so diz o que nao espera o DA: a pagina sem texto e a folha so com registro tambem chegam aqui
      textos.appendChild(el('p', 'Nenhum valor de spec espera a sua confirmação.', 'resumo-linha'));
      caixa.appendChild(textos);
      sp.appendChild(caixa);
      return;
    }
    const mais = function (t, antes) { return antes ? 'Mais ' + t : t; };
    if (lote) {
      textos.appendChild(el('p', lote === 1 ? '1 valor de spec espera a sua confirmação.' :
        lote + ' valores de spec esperam a sua confirmação.', 'resumo-linha resumo-principal'));
    }
    if (diferentes.length) {
      // com um valor so, numa linha de formato, a frase diz qual linha; senao, a tabela
      const n = diferentes.length;
      const linhaDele = n === 1 && diferentes[0].grupo !== 'geral' ?
        (s.linhas || []).find(function (x) { return x.grupo === diferentes[0].grupo; }) : null;
      const linha = el('div', null, 'resumo-linha resumo-aviso');
      const texto = el('span', mais(n === 1 ? '1 valor tem mais de uma leitura. ' :
        n + ' valores têm mais de uma leitura. ', lote), 'resumo-aviso-texto');
      if (linhaDele) {
        texto.appendChild(document.createTextNode('Escolha o que vale na linha do '));
        medidasInteiras(texto, linhaDele.nome);
        texto.appendChild(document.createTextNode('.'));
      } else texto.appendChild(document.createTextNode('Escolha o que vale na tabela.'));
      linha.appendChild(texto);
      const ate = botao('Ir até o valor', 'botao botao-mini resumo-ir-valor');
      ate.addEventListener('click', function () { chegarEm(idDoAvulso(diferentes[0]), null); });
      linha.appendChild(ate);
      textos.appendChild(linha);
    }
    if (outros.length) {
      const n = outros.length;
      const formatos = new Set(outros.map(function (v) { return v.grupo; })).size;
      const deQuem = formatos === 1 ? 'de um formato com duas medidas' : 'de formatos com duas medidas';
      textos.appendChild(el('p', mais(n === 1 ? '1 valor depende ' + deQuem + '. Escolha a medida na tabela, depois confirme o valor.' :
        n + ' valores dependem ' + deQuem + '. Escolha a medida na tabela, depois confirme os valores.',
      lote || diferentes.length), 'resumo-linha' + (lote || diferentes.length ? '' : ' resumo-principal')));
    }
    caixa.appendChild(textos);
    // o botao so leva a tabela; com valor no lote, o foco ja chega no "Confirmar os N". Revisao da F6: sem lote, o
    // foco vai ao primeiro botao de escolha da tabela (o valor com mais de uma leitura ou o do formato com duas
    // medidas), nunca aos lotes de tipo e de giro, que gravam sem janela; sem ele, ao titulo da tabela
    const ir = botao('Ver na tabela', 'botao');
    ir.id = 'resumo-spec-ir';
    ir.addEventListener('click', function () {
      if (lote) { chegarEm('lido-formatos', 'spec-lote-confirmar'); return; }
      const escolha = document.querySelector('#lido-formatos .spec-avulso button:not(:disabled)');
      if (escolha) { chegarEm('lido-formatos', escolha); return; }
      const titulo = document.getElementById('t-formatos-job');
      if (titulo) titulo.tabIndex = -1;
      chegarEm('lido-formatos', 't-formatos-job');
    });
    caixa.appendChild(ir);
    sp.appendChild(caixa);
  }
  /* F6 (1.3, 12/12): a tabela vem antes da caixa dos formatos sem folha. Com formato no job, a caixa fica fechada
     atras do link "Acrescentar formato sem folha de spec", que a abre; "Fechar" a fecha de novo e o texto escrito fica no
     campo. Sem formato nenhum, ela fica aberta e em destaque, sem o link nem o Fechar. A lista "Formatos que você
     escreveu" fica sempre a vista, fora da caixa */
  const digitadosVista = { fechavel: false, aberta: false };
  function mostrarDigitados() {
    const caixa = document.getElementById('digitados');
    const abrir = document.getElementById('digitados-abrir');
    const fechar = document.getElementById('digitados-fechar');
    const aberta = !digitadosVista.fechavel || digitadosVista.aberta;
    caixa.hidden = !aberta;
    abrir.hidden = aberta; // so aparece com a caixa fechada, e entao diz aria-expanded false (no HTML)
    fechar.hidden = !digitadosVista.fechavel;
  }
  function abrirDigitados(foco) {
    if (!digitadosVista.fechavel || digitadosVista.aberta) return;
    digitadosVista.aberta = true;
    mostrarDigitados();
    if (!foco) return;
    // revisao da F6: na janela que so mostra, o campo fica desligado e o foco iria ao corpo da pagina; vai ao Fechar
    const campo = document.getElementById('digitados-campo');
    (campo.disabled ? document.getElementById('digitados-fechar') : campo).focus();
  }
  function ligarAbrirDigitados() {
    document.getElementById('digitados-abrir').addEventListener('click', function () { abrirDigitados(true); });
    document.getElementById('digitados-fechar').addEventListener('click', function () {
      digitadosVista.aberta = false;
      mostrarDigitados();
      document.getElementById('digitados-abrir').focus();
    });
  }
  function montarLido(l) {
    montarFaixaDoLido(l, montarBloqueios(l));
    montarLinkados(l.linkados);
    const s = l.specs;
    montarResumoDaSpec(document.getElementById('lido-specs'), s);
    montarDigitados(s.digitados);
    // 0.9.2 (A3): sem formato nenhum, o bloco dos formatos escritos e o primeiro passo; com a folha, fica discreto
    const blocoDig = document.getElementById('digitados');
    const soDaFolha = s.formatos.length > 0 && !s.formatos.some(function (f) { return f.digitado; });
    blocoDig.classList.toggle('em-destaque', !s.formatos.length && !s.folhas);
    blocoDig.classList.toggle('secundario', soDaFolha);
    digitadosVista.fechavel = s.formatos.length > 0;
    mostrarDigitados();
    // decisao 209: a spec, o tipo e o giro de cada formato numa tabela so
    montarFormatos(s);
    montarQuadros(l.quadros || []);
    const fo = document.getElementById('fontes');
    limpar(fo);
    if (!l.fontes.length) fo.appendChild(el('p', 'O job não tem fonte enviada.', 'vazio-calmo'));
    montarTextoComoImagem(fo, l);
    l.fontes.forEach(function (f) {
      const c = el('article', null, 'especime');
      // F6 (1.7): o nome tecnico saiu; sem familia nem estilo, o titulo usa o que houver, uma vez so
      c.appendChild(el('p', [f.familia, f.estilo].filter(Boolean).join(' ') || f.nome_ps || 'Fonte enviada', 'nome-fonte'));
      // a amostra ja medida (a mesma fonte, de um desenho anterior) volta na hora, com a nota; a primeira vez nasce com a
      // amostra de sempre, que montarAmostra troca depois da medida
      const medida = amostrasMedidas.get(f.id);
      const p = el('p', medida && medida.familia === f.familia_css ? medida.texto : AMOSTRA, 'amostra');
      p.id = 'amostra-' + f.id;
      // 0.9.2 (M10): a letra que a fonte nao tem cai numa sem serifa do sistema, nunca na serifada do navegador
      p.style.fontFamily = '"' + f.familia_css + '", sans-serif';
      c.appendChild(p);
      if (medida && medida.familia === f.familia_css && medida.nota) c.appendChild(el('p', medida.nota, 'amostra-nota'));
      fo.appendChild(c);
    });
    return Promise.all(l.fontes.map(function (f) {
      return document.fonts.load('22px "' + f.familia_css + '"').catch(function () { return null; });
    })).then(function (r) {
      l.fontes.forEach(montarAmostra);
      return r;
    });
  }
  /* F6 (1.7, 12/12): a amostra usa so as letras que a fonte tem. Cada letra e medida com a mesma conta da 0.9.2 (M10):
     medida com duas quedas diferentes, ela so muda de largura quando cai fora da fonte. A amostra junta pares de
     maiuscula e minuscula ("Aa Bb Cc") e numeros; sem pares, as maiusculas ou as minusculas que houver. Quando falta um
     conjunto inteiro, uma linha curta diz qual */
  const AMOSTRA_MAIUSCULAS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  const AMOSTRA_NUMEROS = '0123456789';
  // a letra repetida aumenta a diferenca: numa letra so, a queda mono e a serifada podem ficar a menos de 0,5 px
  // (o F, por exemplo); a terceira queda tira o empate que ainda sobrar
  const AMOSTRA_REPETE = 20;
  function letraNaFonte(f, c) {
    const largura = function (queda) {
      regua.font = '40px "' + f.familia_css + '", ' + queda;
      return regua.measureText(c.repeat(AMOSTRA_REPETE)).width;
    };
    const mono = largura('monospace');
    return Math.abs(mono - largura('serif')) <= 0.5 && Math.abs(mono - largura('sans-serif')) <= 0.5;
  }
  function textoDaAmostra(f) {
    const tem = function (c) { return letraNaFonte(f, c); };
    const maiusculas = AMOSTRA_MAIUSCULAS.split('').filter(tem);
    const minusculas = AMOSTRA_MAIUSCULAS.toLowerCase().split('').filter(tem);
    const numeros = AMOSTRA_NUMEROS.split('').filter(tem);
    const pares = maiusculas.filter(function (c) { return minusculas.indexOf(c.toLowerCase()) >= 0; })
      .slice(0, 3).map(function (c) { return c + c.toLowerCase(); });
    let partes = pares.length ? pares : [maiusculas.slice(0, 5).join(''), minusculas.slice(0, 5).join('')];
    partes = partes.concat([numeros.slice(0, 4).join('')]).filter(Boolean);
    // a nota do conjunto que falta; sem maiusculas nem minusculas, "letras" uma vez so
    const falta = [];
    if (!maiusculas.length && !minusculas.length) falta.push('letras');
    else if (!maiusculas.length) falta.push('letras maiúsculas');
    else if (!minusculas.length) falta.push('letras minúsculas');
    if (!numeros.length) falta.push('números');
    return { texto: partes.join(tem(' ') ? ' ' : ''), falta: falta };
  }
  /* a amostra medida de cada fonte (por f.id, com a familia_css medida): o cartao e refeito a cada estado novo (cada
     Confirmar, giro ou prancheta), e a amostra volta na hora, sem piscar nem medir de novo a mesma fonte */
  const amostrasMedidas = new Map();
  function montarAmostra(f) {
    const p = document.getElementById('amostra-' + f.id);
    if (!p || !regua) return; // sem a regua, fica a amostra de sempre, com que o cartao nasceu
    const guardada = amostrasMedidas.get(f.id);
    if (guardada && guardada.familia === f.familia_css) return; // o cartao ja nasceu com ela (montarLido)
    const a = textoDaAmostra(f);
    const velha = p.parentNode.querySelector('.amostra-nota');
    if (velha) velha.remove();
    if (!a.texto) {
      // a fonte que nao respondeu a medida: a amostra de sempre, com o aviso de antes (nao fica guardada: a proxima vez
      // mede de novo)
      p.textContent = AMOSTRA;
      p.parentNode.appendChild(el('p', 'Algumas letras desta amostra não estão na fonte e aparecem numa fonte do sistema.', 'amostra-nota'));
      return;
    }
    const nota = a.falta.length ? 'Esta fonte não tem ' + a.falta.join(' nem ') + '.' : '';
    amostrasMedidas.set(f.id, { familia: f.familia_css, texto: a.texto, nota: nota });
    p.textContent = a.texto;
    if (nota) p.parentNode.appendChild(el('p', nota, 'amostra-nota'));
  }

  /* ---------------------------------------------------------------- passo 2: funcoes (fatia 3) */
  /* F5 (2.5): escolhidas e a lista das camadas (ou pastas) escolhidas; atual fica com a ultima clicada, e
     ancora e o ponto de partida do Shift. outras: o "Outras funções" aberto na escolha de agora */
  const p2idx = { nos: [], por: new Map(), filhos: new Map(), opcoes: null, atual: null, design: null, escolhidas: [],
    ancora: null, varios: false, outras: null };
  function iniciarPasso2(f) {
    const d = f.decisoes || { nos: [], opcoes: { funcoes: [], regras: [], ancora_x: [], ancora_y: [], cobertas: [] } };
    p2idx.nos = d.nos;
    p2idx.opcoes = d.opcoes;
    d.nos.forEach(function (n) {
      p2idx.por.set(n.camada, n);
      if (!p2idx.filhos.has(n.pai)) p2idx.filhos.set(n.pai, []);
      p2idx.filhos.get(n.pai).push(n);
    });
    montarArvore();
    detalhar(null);
    montarDesign();
  }

  /* ---------------------------------------------------------------- sugestao do Claude (M7c, S4; decisao 190, Q4)
     a pagina le a rota leve na partida, depois de cada ato e a cada SUGESTOES_MS com o passo 2 aberto. A primeira
     leitura aparece direto; quando o sha256 muda depois, a faixa "Chegaram as sugestoes" espera o "Mostrar", e nada do
     que o DA escolheu muda. Sem sugestao para o job e o KV de agora, ela some na hora */
  function sugestaoDe(lid) { return sug.por.get(Number(lid)) || null; }
  function redesenharSugestoes() {
    atualizarArvore();
    redetalhar();
  }
  function aplicarSugestoes(r) {
    sug.sha = r.sha256 || null;
    sug.por = new Map();
    (r.sugestoes || []).forEach(function (x) { sug.por.set(x.layer_id, x); });
    sug.chegou = null;
    document.getElementById('sugestoes-chegaram').hidden = true;
    raiz.dataset.sugestoes = sug.sha ? 'mostradas' : 'nenhuma';
    redesenharSugestoes();
  }
  function lerSugestoes() {
    if (sug.consultando) return Promise.resolve(null);
    sug.consultando = true;
    return pedir('/api/sugestoes').then(function (r) {
      sug.consultando = false;
      if (!r || typeof r !== 'object') return;
      const sha = r.sha256 || null;
      if (!sug.lida || !sha) {
        // a primeira leitura, ou nenhuma sugestao agora: a tela segue direto, sem esperar clique
        sug.lida = true;
        if (!sha || sha !== sug.sha) aplicarSugestoes(r);
        return;
      }
      if (sha === sug.sha) {
        if (sug.chegou) { sug.chegou = null; document.getElementById('sugestoes-chegaram').hidden = true; }
        return;
      }
      if (sug.chegou && sug.chegou.sha256 === sha) return;
      sug.chegou = r;
      raiz.dataset.sugestoes = 'chegaram';
      document.getElementById('sugestoes-chegaram').hidden = false;
      // revisao do S4: com a faixa a vista, o painel sem camada aberta deixa de pedir as sugestoes que ja chegaram
      if (!p2idx.escolhidas.length) detalhar(null);
    }).catch(function () { sug.consultando = false; });
  }
  function ligarSugestoes() {
    document.getElementById('mostrar-sugestoes').addEventListener('click', function () {
      if (sug.chegou) aplicarSugestoes(sug.chegou);
    });
    lerSugestoes();
    setInterval(function () {
      if (!document.getElementById('passo-funcoes').hidden && !document.hidden) lerSugestoes();
    }, SUGESTOES_MS);
  }
  function quadroDaSugestao(n) {
    const s = sugestaoDe(n.camada);
    if (!s) return null;
    const lid = String(n.camada);
    const own = p2.funcoes[lid] || null;
    const box = el('section', null, 'sugestao');
    box.dataset.sugestao = lid;
    box.setAttribute('aria-label', 'Sugestão do Claude');
    const topo = el('p', null, 'sugestao-fonte');
    topo.appendChild(el('span', 'Sugestão do Claude', 'sugestao-selo'));
    box.appendChild(topo);
    [[s.funcao, 'Sugestão'], [s.alternativa, 'Alternativa']].forEach(function (par, i) {
      const linha = el('div', null, 'sugestao-linha' + (i ? ' alternativa' : ''));
      const info = el('span', null, 'sugestao-info');
      info.appendChild(el('span', par[1], 'sugestao-rotulo'));
      info.appendChild(el('span', maiuscula(nomeFuncao(par[0])), 'sugestao-funcao'));
      linha.appendChild(info);
      if (own && own.funcao === par[0]) {
        linha.appendChild(el('span', 'Em uso', 'sugestao-em-uso'));
      } else {
        const b = botao('Usar', 'botao usar');
        b.dataset.usar = par[0];
        b.setAttribute('aria-label', 'Usar ' + nomeFuncao(par[0]));
        if (!escrita) b.disabled = true;
        b.addEventListener('click', function () { escolherFuncao(n, par[0]); });
        linha.appendChild(b);
      }
      box.appendChild(linha);
    });
    box.appendChild(el('p', 'Nada fica gravado até você clicar em Usar ou escolher outra função abaixo.', 'nota sugestao-nota'));
    return box;
  }
  function geometria(f) { return ESPELHO.geometria(f, p2idx.opcoes); }
  /* a classe da funcao (base, texto, marca, global, fora, indeterminado), para o ponto de cor na lista e nos botoes */
  function classeDe(f) {
    const o = ((p2idx.opcoes && p2idx.opcoes.funcoes) || []).find(function (x) { return x.id === f; });
    return o ? o.classe : '';
  }
  function maiuscula(t) { return t ? t.charAt(0).toUpperCase() + t.slice(1) : t; }
  // a heranca do motor e o que o Design system pede, no ESPELHO
  function resolver(n) { return ESPELHO.resolver(n, p2, p2idx, INVERSA); }
  // a observacao do indeterminado com a regra de brancos do motor, no ESPELHO
  function observacaoLimpa(t) { return ESPELHO.observacaoLimpa(t); }
  function designDe(chave) { return ESPELHO.designDe(chave, p2); }
  function vistasDoDesign() { return ESPELHO.vistasDoDesign(p2, p2idx, INVERSA); }
  function nomeDaVista(v) {
    if (v.funcao !== 'indeterminado') return maiuscula(nomeFuncao(v.funcao));
    const n = p2idx.por.get(v.raiz);
    return PENDENCIAS_P2.outra_funcao + (n ? n.nome : '');
  }
  function pendenciasP2() { return ESPELHO.pendenciasP2(p2, p2idx, INVERSA, nomeDaVista, PENDENCIAS_P2.textos); }
  /* a lista do passo 2 que a pagina mostra no "Faltam", na arvore, no Design system e nas Familias. Com a pagina
     parada, e a do servidor (estado.passo_2); com uma escolha ainda nao gravada, e a previa do ESPELHO. As duas sao a
     mesma conta sobre as mesmas escolhas (test_tela_espelho.py), e a troca nao muda o que o DA ve */
  function pendenciasDoPasso2() {
    if (!p2idx.opcoes) return [];
    return paginaParada() ? estado.passo_2.pendencias : pendenciasP2();
  }
  /* a pagina parada: nada a gravar (nenhuma mudanca esperando a gravacao, nenhuma que falhou), nenhuma gravacao em
     voo (nem o estado que a pagina pede depois dela) e o estado do servidor saido das mesmas escolhas do passo 2 que
     a pagina mostra. Fora disso, o estado do servidor e de outras escolhas: a lista e a espera das Familias ficam
     com a previa da pagina */
  function paginaParada() {
    if (escrita && (escolhasEmVoo() || rascunhoNaoSalvo() || rascunho.espera_id !== null)) return false;
    const p = estado && estado.passo_2;
    // a lista depende tambem da prancheta: o estado feito com outra prancheta fala de outras camadas
    return !!p && (p.escolhas.quadro || null) === quadroDaPagina() &&
      CAMPOS_P2.every(function (k) { return canonico(p.escolhas[k] || {}) === canonico(p2[k]); });
  }
  // a prancheta que a pagina mostra: a escolhida nela, ou a que o passo 1 marca como escolhida (null sem nenhuma)
  function quadroDaPagina() {
    const qs = (estado && estado.lido && estado.lido.quadros) || [];
    return p1.quadro || (qs.find(function (q) { return q.escolhido; }) || {}).id || null;
  }
  // o JSON com as chaves em ordem: a comparacao das escolhas nao depende da ordem em que as chaves chegaram
  function canonico(v) {
    if (Array.isArray(v)) return '[' + v.map(canonico).join(',') + ']';
    if (v && typeof v === 'object') {
      return '{' + Object.keys(v).filter(function (k) { return v[k] !== undefined; }).sort().map(function (k) {
        return JSON.stringify(k) + ':' + canonico(v[k]);
      }).join(',') + '}';
    }
    return JSON.stringify(v === undefined ? null : v);
  }
  function atualizarFaltam() {
    const doP2 = pendenciasDoPasso2();
    montarFaltam((estado.faltam || []).concat(doP2, doP2.length ? [] : pendenciaDaEspera()));
    atualizarSalvar();
  }
  /* revisao 0.9.3: com o passo 2 e o Design system completos na pagina, o motivo da espera do servidor conta no
     "Faltam" (o "Faltam 0" com as familias em espera contradizia a tela). As specs sem formato e a prancheta ja vem
     na lista do servidor */
  function pendenciaDaEspera() {
    const m = esperaDoServidor();
    if (!m || m.codigo === V.codigos.SEM_FORMATOS || m.codigo === V.codigos.QUADRO_SEM_ESCOLHA) return [];
    // o motivo sem lugar na tela (a regra de bloco, revisao adversarial 0.9.3, D2) leva as Familias, onde a espera
    // diz que o Claude resolve
    // C3: no passo 1, o bloco onde o motivo se resolve vem do servidor (motivo.alvo)
    const ir = irDoMotivo(m) || { passo: 'pecas' };
    if (ir.passo === 'lido' && m.alvo) Object.assign(ir, { alvo: m.alvo }, m.foco ? { foco: m.foco } : {});
    return [{ texto: m.curto ? m.curto + '.' : m.texto, detalhe: m.texto, ir: ir, tipo: 'motivo' }];
  }
  function idsDasFamilias() {
    const ids = [];
    (estado.orientacoes || []).forEach(function (o) { o.grupos.forEach(function (g) { ids.push(g.id); }); });
    return ids;
  }
  function dicaDasFamilias(n) {
    return n === 1 ? 'Falta confirmar 1 família para salvar.' : 'Falta confirmar ' + n + ' famílias para salvar.';
  }
  /* revisao 0.9.3: as escolhas da pagina que ainda nao chegaram ao servidor (gravando, ou gravadas sem o estado novo):
     enquanto isso, a pagina nao contradiz o servidor nem diz que esta tudo pronto */
  function escolhasEmVoo() {
    const s = raiz.dataset.rascunho;
    // revisao adversarial 0.9.3 (D1): a gravacao que falhou nao esta em voo (rascunhoNaoSalvo): p2Mudou fica ligado
    // so para pedir o estado de novo na proxima gravacao
    if (rascunhoNaoSalvo()) return false;
    return !!(escrita && (p2Mudou || rascunho.refazendo > 0 || s === 'pendente' || s === 'salvando'));
  }
  /* revisao 0.9.3: a espera das Familias que vem do servidor, so com a pagina parada (paginaParada): {texto, curto,
     passo, funcoes, ir} do motivo (vapt.tela.estado.espera_e_motivo), ou null. Fora disso o estado do servidor e de
     outras escolhas, e a pagina nao o mistura com a previa dela */
  function esperaDoServidor() {
    const p3 = estado && estado.passo_3;
    if (!p3 || !p3.aguarda_passo_2 || !paginaParada()) return null;
    const m = p3.motivo || {};
    return { texto: m.texto || p3.texto, curto: m.curto || '', passo: m.passo || p3.ir || null,
      funcoes: m.funcoes || [], codigo: m.codigo || null, inteiro: p3.texto, alvo: m.alvo || null,
      foco: m.foco || null, ir: m.ir || null };
  }
  function irDoMotivo(m) {
    if (!m || !m.passo) return null;
    // o motivo de uma camada so ou de um cartao do Design system leva o lugar exato
    if (m.ir) return m.ir;
    if (m.passo === 'design') {
      const v = vistasDoDesign().find(function (x) { return m.funcoes.indexOf(x.funcao) >= 0; });
      return v ? { passo: 'design', chave: v.chave } : { passo: 'design' };
    }
    return { passo: m.passo };
  }
  /* o botao Salvar e seguir e a linha ao lado dele: o que ainda falta, ou o briefing salvo e o proximo passo. Enquanto o
     ato do botao confere (aria-busy), ele continua desligado e com o texto do trabalho */
  function atualizarSalvar() {
    atualizarSalvarAgora();
    const b = document.getElementById('salvar-seguir');
    if (b.getAttribute('aria-busy') === 'true') { b.disabled = true; b.textContent = TRABALHANDO; }
  }
  /* F3 da critica de 10/12 (5.2): o passo 5 diz quando o DA mudou escolhas depois do briefing salvo. O render e a
     aprovacao seguem o briefing salvo (regra); a faixa so diz isso e leva ao Salvar ou ao que falta antes dele */
  const FAIXA_SALVO = 'A tela mudou depois do briefing salvo. O render ainda usa o briefing salvo. ';
  const FAIXA_SALVE = 'Salve de novo para ele usar a mudança.';
  const FAIXA_TERMINE = 'Termine o que falta e salve de novo.';
  let destinoDoSalvar = null;
  function atualizarSalvarAgora() {
    destinoDoSalvar = null;
    atualizarSalvarAgoraSemFaixa();
    atualizarFaixaDoSalvo();
    // a nota do passo 5 depende do "Salvar e seguir" ligado ou nao
    if (estado && estado.painel && !document.getElementById('passo-formatos').hidden) atualizarBotoesDoPainel();
  }
  function atualizarFaixaDoSalvo() {
    const f = document.getElementById('faixa-salvo');
    const b = document.getElementById('salvar-seguir');
    const avisos = (estado && estado.briefing && estado.briefing.avisos) || [];
    // so com briefing salvo (o painel tem formatos); o briefing desatualizado e o layout a refazer tem aviso proprio
    f.hidden = !(escrita && estado && formatosDoPainel().length && !salvoNaTela && !layoutsARefazer().length &&
      !avisos.length);
    if (f.hidden) return;
    const pronto = !b.disabled;
    document.getElementById('faixa-salvo-texto').textContent = FAIXA_SALVO + (pronto ? FAIXA_SALVE : FAIXA_TERMINE);
    const ir = document.getElementById('faixa-salvo-ir');
    const destino = destinoDoSalvar;
    ir.hidden = !pronto && !destino;
    ir.textContent = pronto ? 'Ir até Salvar' : 'Ir até lá';
    ir.onclick = function () {
      if (pronto) { b.scrollIntoView({ block: 'nearest' }); b.focus(); } else if (destino) irPara(destino);
    };
  }
  /* o rodape do briefing salvo: o formato sem layout, todos os formatos aprovados (0.37.0, n 247) ou o salvo */
  function textoDoSalvo() {
    const semLayout = (estado && estado.briefing && estado.briefing.sem_layout) || [];
    if (semLayout.length) return avisoSemLayout(semLayout.length);
    return estado && estado.painel && todosAprovadosNoPainel() ? AVISO_TUDO_APROVADO : AVISO_SALVO;
  }
  function atualizarSalvarAgoraSemFaixa() {
    const b = document.getElementById('salvar-seguir');
    const dica = document.getElementById('dica-acoes');
    const aviso = document.getElementById('salvo');
    const irDica = document.getElementById('dica-ir');
    /* 0.9.6: o briefing gravado com layout que falta (a derivacao que quebrou depois de gravar, ou a de uma versao de
       antes) volta a pedir "Salvar e seguir", com o aviso no rodape; o formato sem layout pelo motivo do motor de agora
       fica dito no aviso de salvo, com o motivo no passo 5. O estado do servidor manda: nada some no proximo clique */
    const refazer = layoutsARefazer();
    const semLayout = salvoNaTela ? ((estado && estado.briefing && estado.briefing.sem_layout) || []) : [];
    aviso.hidden = !salvoNaTela && !refazer.length;
    aviso.textContent = salvoNaTela ? textoDoSalvo() : (refazer.length ? SALVO_SEM_LAYOUT : '');
    dica.classList.remove('pronta', 'bloqueia');
    dica.removeAttribute('title');
    irDica.hidden = true;
    b.removeAttribute('title');
    if (estado) marcarAbas(ultimaFaltam);
    if (!escrita || !estado) { b.disabled = true; dica.textContent = DICA_SO_VER; return; }
    b.dataset.ato = 'salvar';
    b.dataset.dados = '{}';
    if (salvoNaTela) { b.disabled = true; b.textContent = SALVO; dica.textContent = ''; return; }
    b.textContent = SALVAR;
    const semConfirmar = idsDasFamilias().filter(function (id) {
      const f = rascunho.familias[id];
      return !(f && f.confirmada);
    }).length;
    const pendP2 = pendenciasDoPasso2();
    const p2falta = pendP2.length;
    const lido = estado.lido || { specs: { formatos: [] }, quadros: [] };
    const semFormatos = !lido.specs.formatos.length;
    const semQuadro = (lido.quadros || []).length > 0 && !p1.quadro && !lido.quadros.some(function (q) { return q.escolhido; });
    const semGiro = lido.specs.formatos.some(function (f) { return !giroCompleto(giroDe(f)); });
    /* o formato da folha com duas medidas, sem a escolha do DA: o servidor recusa salvar (formato_sem_medida) */
    const semMedida = (lido.specs.sem_medida || []).length > 0;
    const semTipo = (lido.specs.sem_tipo || []).filter(function (x) { return !(x.tipos || []).length; }).length;
    const semFamilias = !idsDasFamilias().length;
    /* 0.9.2 (A6): o motivo em tinta, junto do botao, e o "Ir até lá" leva ao lugar onde ele se resolve */
    let destino = null;
    /* F2 (T3, 11/12): no passo 2 ou no Design system com pendencia ali, a dica fala dele primeiro. So a frase muda de
       ordem: o botao trava pelas mesmas razoes */
    const aberto = passoAberto();
    const p2aqui = pendP2.some(function (f) { return f.ir && f.ir.passo === aberto; });
    if (p2aqui && (aberto === 'funcoes' || aberto === 'design')) {
      const d = dicaDoPasso2(pendP2, aberto);
      dica.textContent = d.texto;
      destino = d.ir;
    } else if (semFormatos) {
      dica.textContent = semNoPasso1(DICA_SEM_FORMATOS);
      destino = lido.specs.folhas ? { passo: 'lido', alvo: 'bloco-specs' } : { passo: 'lido', alvo: 'digitados', foco: 'digitados-campo' };
    } else if (semMedida) { dica.textContent = semNoPasso1(DICA_MEDIDA); destino = { passo: 'lido', alvo: 'bloco-specs' }; }
    else if (semQuadro) { dica.textContent = semNoPasso1(DICA_QUADRO); destino = { passo: 'lido', alvo: 'bloco-quadros' }; }
    else if (semGiro) { dica.textContent = semNoPasso1(DICA_GIRO); destino = { passo: 'lido', alvo: 'lido-formatos' }; }
    else if (p2falta) { const d = dicaDoPasso2(pendP2, aberto); dica.textContent = d.texto; destino = d.ir; }
    else if (semFamilias) {
      // revisao 0.9.3: sem familia nenhuma, nunca "Tudo confirmado"; o motivo e o do servidor, e o "Ir até lá" leva ao
      // passo dele
      const m = esperaDoServidor();
      // revisao adversarial 0.9.3 (D1): a escolha que nao gravou; o motivo inteiro fica no aviso acima do rodape
      // F8 (T4): a falha ja esta no selo, a esquerda; a dica diz so o que ela segura
      if (rascunhoNaoSalvo()) { dica.textContent = DICA_ESPERA_SALVAR; dica.title = DICA_ESPERA_SALVAR; }
      else if (!paginaParada()) dica.textContent = DICA_GRAVANDO;
      else if (m) {
        // curto no rodape (cabe em duas linhas a 1024 px); a frase inteira no title, na espera e no Design system
        dica.textContent = DICA_SEM_FAMILIAS + (m.curto ? m.curto + '.' : m.texto);
        dica.title = DICA_SEM_FAMILIAS + m.texto;
        destino = irDoMotivo(m);
      }
      else dica.textContent = DICA_SEM_FAMILIAS.trim();
    } else if (semConfirmar) {
      dica.textContent = dicaDasFamilias(semConfirmar);
      const gid = idsDasFamilias().find(function (id) { const f = rascunho.familias[id]; return !(f && f.confirmada); });
      // ja na familia que falta, o botao ao lado (Confirmar família) e o caminho; o "Ir até lá" so leva a outra
      if (gid && !(vista.familia === gid && !document.getElementById('passo-pecas').hidden)) destino = { passo: 'pecas', familia: gid };
    } else if (refazer.length) { dica.textContent = DICA_REFAZER; dica.classList.add('pronta'); }
    else if (semTipo) { dica.textContent = semNoPasso1(dicaDoTipo(semTipo)); destino = { passo: 'lido', alvo: 'lido-formatos' }; }
    else { dica.textContent = DICA_PRONTA; dica.classList.add('pronta'); }
    b.disabled = !!(semConfirmar || p2falta || semFormatos || semQuadro || semGiro || semMedida || semFamilias);
    if (b.disabled) {
      dica.classList.add('bloqueia');
      b.title = dica.title || dica.textContent;
    }
    if (destino) {
      irDica.hidden = false;
      irDica.onclick = function () { irPara(destino); };
    }
    destinoDoSalvar = destino;
  }
  /* o passo 2 ou o Design system mudou: as familias confirmadas voltam a pedir confirmacao (o servidor faz o mesmo,
     vapt.tela.rascunho.gravar), e o passo 3, montado com o passo 2 de quando a tela abriu (vapt.tela.estado),
     avisa que ainda mostra o de antes */
  function tirarConfirmacoes() {
    document.getElementById('aviso-passo-2').hidden = false;
    Object.keys(rascunho.familias).forEach(function (g) {
      const f = rascunho.familias[g];
      if (f && f.confirmada) tirarConfirmacao(f);
    });
    if (typeof atualizarBotaoFamilia === 'function' && vista.familia) atualizarBotaoFamilia();
  }
  /* revisao 0.9.3 (relato do KV A): a escolha do Design system tambem pede o estado de novo depois de gravada. Antes,
     so a escolha de funcao ligava p2Mudou, e quem fazia o Design system por ultimo via nas Familias a espera velha */
  function mudouDesign() {
    p2Mudou = true;
    tirarConfirmacoes();
    mudouRascunho();
  }
  function mudouP2() {
    mudouDesign();
    atualizarArvore();
    atualizarFaltam();
    if (p2idx.escolhidas.length) redetalhar();
    montarDesign();
  }
  /* camada (ou pasta) da lista do passo 2: {layer_id: tipo} dos itens de Funcoes (sem funcao, coberta sem decisao,
     indeterminado sem observacao) */
  function faltasDaArvore() {
    const m = new Map();
    pendenciasDoPasso2().forEach(function (x) { if (x.ir && x.ir.passo === 'funcoes') m.set(x.ir.camada, x.tipo); });
    return m;
  }
  function descricaoDoNo(n, faltas) {
    const tipo = faltas.get(n.camada);
    if (tipo === 'observacao') return maiuscula(nomeFuncao('indeterminado')) + ', falta a observação';
    if (tipo === 'coberta') return 'Coberta no KV, espera a sua decisão';
    if (tipo === 'funcao') return 'Sem função';
    if (!n.folha) {
      const own = p2.funcoes[String(n.camada)];
      if (own) return maiuscula(nomeFuncao(own.funcao)) + ', passa para dentro';
      const herdada = n.pai === null ? null : resolver(p2idx.por.get(n.pai));
      return herdada ? maiuscula(nomeFuncao(herdada.funcao)) + ', da pasta de cima' : 'Sem função';
    }
    const r = resolver(n);
    if (r) {
      if (r.por === 'camada') return maiuscula(nomeFuncao(r.funcao));
      if (r.por === 'decisao_10') return maiuscula(nomeFuncao(r.funcao)) + ', camada coberta';
      const raiz = p2idx.por.get(r.raiz);
      return maiuscula(nomeFuncao(r.funcao)) + ', da pasta ' + (raiz ? raiz.nome : '');
    }
    return n.coberta && !p2.funcoes[String(n.camada)] ? 'Coberta no KV, espera a sua decisão' : 'Sem função';
  }
  function montarArvore() {
    const nav = document.getElementById('arvore');
    limpar(nav);
    if (!p2idx.nos.length) { nav.appendChild(el('p', 'O PSD não tem camadas para desdobrar.', 'vazio-calmo')); return; }
    function ramo(pai) {
      const ul = el('ul');
      (p2idx.filhos.get(pai) || []).forEach(function (n) {
        const li = el('li', null, n.folha ? 'camada' : 'pasta');
        const b = botao();
        b.dataset.camada = String(n.camada);
        b.appendChild(el('span', n.nome || 'Camada sem nome', 'nome'));
        b.appendChild(el('span', '', 'funcao'));
        const marcaSug = el('span', '', 'sugestao-arvore');
        marcaSug.hidden = true;
        b.appendChild(marcaSug);
        b.addEventListener('click', function (ev) { clicarNaLista(n.camada, ev); });
        // F5 (2.4): o nome sob o mouse ou com o foco fica marcado no KV; ao sair, voltam as escolhidas
        b.addEventListener('mouseenter', function () { passarNaCamada(n); });
        b.addEventListener('focus', function () { passarNaCamada(n); });
        b.addEventListener('mouseleave', marcarEscolhidas);
        b.addEventListener('blur', marcarEscolhidas);
        li.appendChild(b);
        if (p2idx.filhos.has(n.camada)) li.appendChild(ramo(n.camada));
        ul.appendChild(li);
      });
      return ul;
    }
    nav.appendChild(ramo(null));
    /* F5: a arvore e montada de novo quando a prancheta muda, mas o no #arvore e o mesmo. As
       teclas sao ligadas uma vez so, para a seta nao andar dois nomes */
    if (!nav.dataset.teclas) {
      nav.dataset.teclas = '1';
      nav.addEventListener('keydown', teclaNaLista);
      document.addEventListener('keydown', escDoPasso2);
    }
    atualizarEscolherVarias();
    atualizarArvore();
    aplicarEscolha(false, true);
  }
  function nomesAVista() {
    return Array.from(document.querySelectorAll('#arvore button[data-camada]')).filter(function (x) {
      return !x.closest('li[hidden]');
    });
  }
  /* setas sobem e descem na lista, como no painel de camadas. Com uma camada so, a seta escolhe o nome novo. Na escolha
     de varias, a seta so leva o foco, e Enter ou Espaco poe ou tira (o Escolher várias ligado). Shift com seta estende
     o trecho a partir do ponto de partida, com a mesma conta do Shift com clique */
  function teclaNaLista(ev) {
    if (ev.key !== 'ArrowDown' && ev.key !== 'ArrowUp') return;
    const bs = nomesAVista();
    const i = bs.indexOf(document.activeElement);
    if (i < 0) return;
    ev.preventDefault();
    const j = Math.max(0, Math.min(bs.length - 1, i + (ev.key === 'ArrowDown' ? 1 : -1)));
    bs[j].focus();
    const lid = Number(bs[j].dataset.camada);
    if (ev.shiftKey && escrita) { clicarNaLista(lid, { shiftKey: true }); return; }
    if (variasAtiva()) return;
    escolherNo(lid);
  }
  function variasAtiva() { return p2idx.varios || p2idx.escolhidas.length > 1; }
  /* F5: Esc volta a uma camada so de qualquer ponto do passo 2 (a lista, o painel ou o proprio
     botao), e desliga o Escolher várias. Fica de fora quando o foco esta num campo de escrever ou o Faltam esta aberto */
  function escDoPasso2(ev) {
    if (ev.key !== 'Escape' || ev.defaultPrevented || !variasAtiva()) return;
    if (document.getElementById('passo-funcoes').hidden) return;
    const lista = document.getElementById('lista-faltam');
    if (lista && !lista.hidden) return;
    const a = document.activeElement;
    if (a && /^(TEXTAREA|INPUT|SELECT)$/.test(a.tagName)) return;
    const lugar = !a || a === document.body || !!a.closest('#arvore, #detalhe, .arvore-ferramentas, #palco-kv');
    if (!lugar) return;
    ev.preventDefault();
    voltarAUma();
  }
  function voltarAUma() {
    p2idx.varios = false;
    atualizarEscolherVarias();
    const lid = p2idx.atual;
    escolherNo(lid);
    const b = lid === null ? null : document.querySelector('#arvore button[data-camada="' + lid + '"]');
    if (b && !b.closest('li[hidden]')) b.focus();
  }
  /* F5 (2.5): o botao "Escolher várias" embaixo do filtro, como o "Escolher vários" do passo 4. A dica ao
     lado diz o atalho do teclado e, ligado, o que o clique faz */
  // a dica quebra a linha, quando precisa, antes do "(Cmd no Mac)", nunca no meio dele
  const DICA_VARIAS = ['Ou clique com Shift ou Ctrl', '(Cmd no Mac).'];
  const DICA_VARIAS_LIGADO = 'Cada clique põe ou tira uma camada.';
  // o botao e a dica moram no tela.html; o clique e ligado uma vez, na partida
  function ligarEscolherVarias() {
    const b = document.getElementById('arvore-varias');
    if (!b) return;
    // na janela so de ver nada se escolhe em lote: o botao e a dica do atalho saem
    if (!escrita) { b.parentNode.hidden = true; return; }
    b.addEventListener('click', function () {
      p2idx.varios = !p2idx.varios;
      atualizarEscolherVarias();
      // desligar volta a uma camada so, a ultima clicada; ligar so muda o que a lista diz ao leitor de tela
      if (!p2idx.varios && p2idx.escolhidas.length > 1) escolherNo(p2idx.atual);
      else aplicarEscolha(false);
    });
    atualizarEscolherVarias();
  }
  function atualizarEscolherVarias() {
    const b = document.getElementById('arvore-varias');
    if (!b) return;
    b.setAttribute('aria-pressed', p2idx.varios ? 'true' : 'false');
    const dica = document.getElementById('arvore-varias-dica');
    limpar(dica);
    if (p2idx.varios) dica.textContent = DICA_VARIAS_LIGADO;
    else {
      dica.appendChild(document.createTextNode(DICA_VARIAS[0] + ' '));
      dica.appendChild(el('span', DICA_VARIAS[1], 'sem-quebra'));
    }
  }
  /* o clique na lista: sozinho escolhe uma; Ctrl (ou o Escolher várias ligado) poe ou tira; Shift escolhe da ultima
     clicada ate esta, na ordem da lista a vista */
  function clicarNaLista(lid, ev) {
    const soma = ev && (ev.ctrlKey || ev.metaKey);
    if (ev && ev.shiftKey && escrita) {
      const bs = Array.from(document.querySelectorAll('#arvore button[data-camada]')).filter(function (x) {
        return !x.closest('li[hidden]');
      }).map(function (x) { return Number(x.dataset.camada); });
      const de = p2idx.ancora === null ? -1 : bs.indexOf(p2idx.ancora), ate = bs.indexOf(lid);
      if (de < 0 || ate < 0) { escolherNo(lid); return; }
      /* F5: a pasta no meio do trecho fica de fora, porque a funcao dela passaria para camadas
         fora do trecho. A pasta entra so quando o trecho comeca ou termina nela */
      p2idx.escolhidas = bs.slice(Math.min(de, ate), Math.max(de, ate) + 1).filter(function (x) {
        const n = p2idx.por.get(x);
        return !!n && (n.folha || x === p2idx.ancora || x === lid);
      });
      p2idx.atual = lid;
      aplicarEscolha(true);
      return;
    }
    if ((soma || p2idx.varios) && escrita) {
      const i = p2idx.escolhidas.indexOf(lid);
      if (i >= 0) p2idx.escolhidas.splice(i, 1); else p2idx.escolhidas.push(lid);
      p2idx.ancora = lid;
      p2idx.atual = p2idx.escolhidas.length ? p2idx.escolhidas[p2idx.escolhidas.length - 1] : null;
      aplicarEscolha(true);
      return;
    }
    escolherNo(lid);
  }
  function nosEscolhidos() {
    return p2idx.escolhidas.map(function (lid) { return p2idx.por.get(lid); }).filter(Boolean);
  }
  /* F5: aria-current fica so na camada atual. Na escolha de varias (ou com o Escolher várias
     ligado), cada nome da lista diz se esta escolhido por aria-pressed, que o leitor de tela anuncia quando muda */
  function aplicarEscolha(mudou, soLista) {
    const quer = new Set(p2idx.escolhidas.map(String));
    const varias = variasAtiva();
    document.querySelectorAll('#arvore button[data-camada]').forEach(function (x) {
      const sim = quer.has(x.dataset.camada);
      if (sim && x.dataset.camada === String(p2idx.atual)) x.setAttribute('aria-current', 'true');
      else x.removeAttribute('aria-current');
      if (varias) x.setAttribute('aria-pressed', sim ? 'true' : 'false'); else x.removeAttribute('aria-pressed');
    });
    if (soLista) return;
    if (mudou) { p2idx.outras = null; pedidoCopia.estado = null; }
    redetalhar();
    /* F5 (2.4): o redesenho volta a marcar as escolhidas. O nome com o foco (ou, sem foco na lista, sob o mouse) que
       saiu da escolha segue marcado no KV, porque o foco e o mouse continuam nele */
    const foco = document.activeElement;
    const b = foco && foco.matches('#arvore button[data-camada]') ? foco :
      document.querySelector('#arvore button[data-camada]:hover');
    const n = b ? p2idx.por.get(Number(b.dataset.camada)) : null;
    if (n && p2idx.escolhidas.indexOf(n.camada) < 0) passarNaCamada(n);
  }
  // o painel da direita conforme a escolha: nenhuma, uma ou varias
  function redetalhar() {
    const ns = nosEscolhidos();
    if (ns.length > 1) detalharVarias(ns); else detalhar(ns[0] || null);
  }
  function camadasEscolhidas() {
    let out = [];
    nosEscolhidos().forEach(function (n) { out = out.concat(camadasDentro(n)); });
    return out;
  }
  function marcarEscolhidas() {
    const area = document.getElementById('palco-kv');
    if (area) area.classList.remove('passando');
    marcarNoKv('palco-kv', camadasEscolhidas(), null);
  }
  function passarNaCamada(n) {
    const area = document.getElementById('palco-kv');
    if (!area) return;
    marcarNoKv('palco-kv', camadasDentro(n), null);
    // a marca de passagem e tracejada quando a camada nao esta entre as escolhidas
    area.classList.toggle('passando', p2idx.escolhidas.indexOf(n.camada) < 0);
  }
  function atualizarArvore() {
    const faltas = faltasDaArvore();
    document.querySelectorAll('#arvore button[data-camada]').forEach(function (b) {
      const n = p2idx.por.get(Number(b.dataset.camada));
      b.querySelector('.funcao').textContent = descricaoDoNo(n, faltas);
      b.classList.toggle('falta', faltas.has(n.camada));
      b.classList.toggle('propria', !!p2.funcoes[b.dataset.camada]);
      const resolvida = resolver(n);
      const classe = resolvida ? classeDe(resolvida.funcao) : '';
      if (classe) b.dataset.classe = classe; else delete b.dataset.classe;
      // M7c, S4: a sugestao do Claude ao lado, so enquanto o DA nao escolheu a funcao desta camada ou pasta
      const s = sugestaoDe(b.dataset.camada);
      const marca = b.querySelector('.sugestao-arvore');
      const mostrar = !!s && !p2.funcoes[b.dataset.camada];
      marca.hidden = !mostrar;
      marca.textContent = mostrar ? 'Sugestão: ' + nomeFuncao(s.funcao) : '';
    });
    filtrarArvore(faltas);
  }
  /* 0.9.2 (M5): a busca pelo nome e o filtro das camadas sem funcao so escondem linhas; a pasta fica a vista enquanto
     alguma camada dentro dela passa. A contagem diz quantas faltam no PSD inteiro */
  const filtroArvore = { texto: '', soFalta: false };
  function semAcento(t) { return String(t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
  function filtrarArvore(faltas) {
    faltas = faltas || faltasDaArvore();
    const nav = document.getElementById('arvore');
    const busca = semAcento(filtroArvore.texto.trim());
    const ativo = !!busca || filtroArvore.soFalta;
    let visiveis = 0;
    function passa(li) {
      const b = li.querySelector(':scope > button');
      const n = b ? p2idx.por.get(Number(b.dataset.camada)) : null;
      let algum = false;
      li.querySelectorAll(':scope > ul > li').forEach(function (f) { if (passa(f)) algum = true; });
      // a pasta com indeterminado sem observacao conta como camada que falta
      const proprio = !!n && (n.folha || faltas.get(n.camada) === 'observacao') &&
        (!busca || semAcento(n.nome).indexOf(busca) >= 0) && (!filtroArvore.soFalta || faltas.has(n.camada));
      const pastaPassa = !!n && !n.folha && !!busca && semAcento(n.nome).indexOf(busca) >= 0 && !filtroArvore.soFalta;
      const sim = !ativo || proprio || algum || pastaPassa;
      li.hidden = !sim;
      if (sim && n && (n.folha || proprio)) visiveis += 1;
      return sim;
    }
    nav.querySelectorAll(':scope > ul > li').forEach(passa);
    const total = p2idx.nos.filter(function (n) { return n.folha; }).length;
    const faltam = p2idx.nos.filter(function (n) {
      const t = faltas.get(n.camada);
      return n.folha && (t === 'funcao' || t === 'coberta');
    }).length;
    const semObs = p2idx.nos.filter(function (n) { return faltas.get(n.camada) === 'observacao'; }).length;
    const conta = document.getElementById('arvore-conta');
    if (conta) conta.textContent = (faltam ? faltam + ' de ' + total + ' sem função' : 'Todas com função') +
      (semObs ? ', ' + semObs + ' sem observação' : '');
    let vazio = nav.querySelector('.arvore-vazia');
    if (ativo && !visiveis) {
      if (!vazio) { vazio = el('p', '', 'arvore-vazia'); nav.appendChild(vazio); }
      vazio.textContent = filtroArvore.soFalta && !busca ? 'Todas as camadas têm função.' : 'Nenhuma camada com esse nome.';
    } else if (vazio) vazio.remove();
  }
  function ligarFiltroDaArvore() {
    const campo = document.getElementById('arvore-busca');
    const so = document.getElementById('arvore-so-falta');
    if (!campo || !so) return;
    campo.addEventListener('input', function () { filtroArvore.texto = campo.value; filtrarArvore(); });
    campo.addEventListener('keydown', function (ev) {
      // seta para baixo leva a primeira camada que ficou a vista
      if (ev.key !== 'ArrowDown') return;
      const b = Array.from(document.querySelectorAll('#arvore button[data-camada]')).find(function (x) { return x.offsetParent; });
      if (b) { ev.preventDefault(); b.focus(); }
    });
    so.addEventListener('click', function () {
      filtroArvore.soFalta = !filtroArvore.soFalta;
      so.setAttribute('aria-pressed', filtroArvore.soFalta ? 'true' : 'false');
      filtrarArvore();
    });
  }
  function escolherNo(lid) {
    const mudou = !(p2idx.escolhidas.length === 1 && p2idx.escolhidas[0] === lid);
    p2idx.atual = lid;
    p2idx.ancora = lid;
    p2idx.escolhidas = lid === null || lid === undefined ? [] : [lid];
    aplicarEscolha(mudou);
  }
  function irParaCamada(lid) {
    mostrarPasso('funcoes');
    escolherNo(lid);
    const b = document.querySelector('#arvore button[data-camada="' + lid + '"]');
    // a camada escondida pela busca ou pelo filtro volta a vista: o "Ir até aqui" nunca leva a uma linha invisivel
    if (b && b.closest('li[hidden]')) {
      filtroArvore.texto = '';
      filtroArvore.soFalta = false;
      document.getElementById('arvore-busca').value = '';
      document.getElementById('arvore-so-falta').setAttribute('aria-pressed', 'false');
      filtrarArvore();
    }
    if (b) { b.scrollIntoView({ block: 'nearest' }); b.focus(); }
  }
  function camadasDentro(n) {
    if (n.folha) return [n.camada];
    let out = [];
    (p2idx.filhos.get(n.camada) || []).forEach(function (f) { out = out.concat(camadasDentro(f)); });
    return out;
  }
  function escolherFuncao(n, f) { aplicarFuncao([n], f); }
  /* F5 (2.5): a funcao vale para todas as escolhidas, com uma gravacao so no fim. A camada coberta entra junto: a
     funcao propria resolve a pendencia dela */
  function aplicarFuncao(ns, f) {
    let semObs = false;
    mudouP2ComAviso(function () {
      ns.forEach(function (n) {
        const lid = String(n.camada);
        // o indeterminado grava mesmo sem a observacao, e a falta dela entra na lista do passo 2 e trava seguir
        const obs = f === 'indeterminado' ? observacaoLimpa((p2.funcoes[lid] || {}).observacao) : '';
        if (f === 'indeterminado' && !obs) semObs = true;
        p2.funcoes[lid] = { funcao: f, observacao: obs || null };
      });
    });
    if (ns.length === 1 && semObs) {
      const t = document.getElementById('observacao');
      if (t) t.focus();
    }
  }
  /* F5 (2.8): o Faltam subiu porque a funcao nova pede tamanho e ancora no Design system. O aviso fica um
     instante perto do Faltam, fora dele e da contagem da lista */
  function chaveDaPendencia(x) { return x.tipo + '|' + (x.detalhe || '') + '|' + JSON.stringify(x.ir || null); }
  /* F5: todo ato que da funcao (o clique na grade, o Usar da sugestao e as duas decisoes da camada
     coberta) passa por aqui, para o aviso do Faltam valer em todos */
  function mudouP2ComAviso(fazer) {
    const antes = pendenciasDoPasso2(), faltamAntes = faltamAgora;
    fazer();
    mudouP2();
    avisarMais(antes, faltamAntes);
  }
  /* o numero do aviso e o quanto o Faltam subiu, no maximo o numero de pedidos novos de tamanho e ancora */
  function avisarMais(antes, faltamAntes) {
    const ja = new Set(antes.map(chaveDaPendencia));
    const novas = pendenciasDoPasso2().filter(function (x) {
      return (x.tipo === 'regra' || x.tipo === 'ancora') && !ja.has(chaveDaPendencia(x));
    });
    const n = Math.min(faltamAgora - faltamAntes, novas.length);
    if (n > 0) mostrarMais(n);
  }
  /* o aviso e uma regiao viva que existe desde a partida, vazia e transparente. O texto entra um quadro depois de ela
     aparecer, para o leitor de tela anunciar; ao sumir, o texto sai */
  const maisFaltam = { tempo: null, segura: false };
  function ligarMaisFaltam() {
    const topo = document.querySelector('.topo-direita');
    if (!topo || document.getElementById('mais-faltam')) return;
    const b = el('p', '', 'mais-faltam');
    b.id = 'mais-faltam';
    b.setAttribute('role', 'status');
    topo.appendChild(b);
    const f = document.getElementById('faltam');
    const segurar = function () { maisFaltam.segura = true; clearTimeout(maisFaltam.tempo); };
    const soltar = function () {
      maisFaltam.segura = false;
      if (b.classList.contains('visivel')) agendarFimDoMais(MAIS_FALTAM_SAIDA_MS);
    };
    [f, b].forEach(function (x) {
      x.addEventListener('mouseenter', segurar);
      x.addEventListener('mouseleave', soltar);
    });
    // o Faltam aberto mostra a lista inteira: o aviso sai da frente
    f.addEventListener('click', esconderMais);
  }
  function agendarFimDoMais(ms) {
    clearTimeout(maisFaltam.tempo);
    if (!maisFaltam.segura) maisFaltam.tempo = setTimeout(esconderMais, ms);
  }
  function esconderMais() {
    clearTimeout(maisFaltam.tempo);
    const b = document.getElementById('mais-faltam');
    if (!b) return;
    b.classList.remove('visivel', 'entrando');
    b.textContent = '';
  }
  function mostrarMais(n) {
    const b = document.getElementById('mais-faltam');
    if (!b) return;
    const texto = 'Mais ' + n + ': a função nova pede tamanho e âncora no passo 3.';
    // a ponta do balao fica embaixo do meio do Faltam
    const f = document.getElementById('faltam');
    const topo = b.parentNode.getBoundingClientRect(), r = f.getBoundingClientRect();
    b.style.setProperty('--ponta', Math.round(topo.right - (r.left + r.width / 2)) + 'px');
    b.textContent = '';
    b.classList.remove('entrando');
    void b.offsetWidth;
    b.classList.add('visivel', 'entrando');
    requestAnimationFrame(function () { b.textContent = texto; });
    agendarFimDoMais(MAIS_FALTAM_MS);
  }
  function botaoOpcao(texto, pressionado, acao, classe) {
    const b = botao(texto, classe || 'opcao');
    b.setAttribute('aria-pressed', pressionado ? 'true' : 'false');
    if (!escrita) b.disabled = true;
    b.addEventListener('click', acao);
    return b;
  }
  function chaveDoControle(x) {
    return x.id || x.dataset.funcao || (x.dataset.usar ? 'usar:' + x.dataset.usar : '') || x.textContent;
  }
  function detalhar(n) {
    const d = document.getElementById('detalhe');
    const foco = document.activeElement && d.contains(document.activeElement) ? document.activeElement : null;
    const chaveFoco = foco ? chaveDoControle(foco) : null;
    limpar(d);
    marcarEscolhidas();
    if (!n) {
      d.appendChild(el('p', 'Passo 2', 'sobretitulo'));
      d.appendChild(el('h2', 'Funções da peça'));
      d.appendChild(el('p', PASSO2_VAZIO, 'nota'));
      // M7c, S4: quantas tem sugestao, ou a frase para pedir ao Claude
      if (sug.por.size) {
        d.appendChild(el('p', plural(sug.por.size, 'pasta ou camada tem', 'pastas ou camadas têm') +
          ' sugestão do Claude, marcada na lista à esquerda. Nada muda sem o seu clique.', 'nota sugestao-resumo'));
      } else if (escrita && !sug.chegou) {
        // com sugestoes chegadas a espera do "Mostrar", a faixa ja diz o que fazer (revisao do S4)
        d.appendChild(frasePedirSugestoes('passo-pedido'));
      }
      if (sug.por.size || (escrita && !sug.chegou)) d.appendChild(el('p', AVISO_MINIATURA, 'nota aviso-miniatura'));
      if (!escrita) d.appendChild(el('p', SO_PARA_VER, 'nota'));
      return;
    }
    const lid = String(n.camada);
    const own = p2.funcoes[lid] || null;
    d.appendChild(el('p', n.folha ? maiuscula(nomeTipo(n.tipo)) : 'Pasta de camadas, ' +
      plural(camadasDentro(n).length, 'camada dentro', 'camadas dentro'), 'sobretitulo'));
    d.appendChild(el('h2', n.nome || 'Camada sem nome'));
    if (n.folha && n.coberta && !own) {
      const box = el('section', null, 'coberta');
      box.appendChild(el('h3', 'Camada coberta no KV', 'subtitulo'));
      const sug = n.coberta.sugestao;
      if (INVERSA[sug]) {
        box.appendChild(el('p', 'Ela fica escondida por outras camadas. A sugestão do Vapt é ' + nomeFuncao(sug) +
          ', e nada fica gravado até você decidir.', 'nota'));
        const linha = el('div', null, 'opcoes-coberta');
        linha.setAttribute('role', 'group');
        linha.setAttribute('aria-label', 'Decisão da camada coberta');
        const a = botaoOpcao('Usar ' + nomeFuncao(sug), p2.cobertas[lid] === 'aceita', function () {
          mudouP2ComAviso(function () { p2.cobertas[lid] = 'aceita'; });
        });
        a.dataset.coberta = 'aceita';
        const i = botaoOpcao('Usar ' + nomeFuncao(INVERSA[sug]), p2.cobertas[lid] === 'inverte', function () {
          mudouP2ComAviso(function () { p2.cobertas[lid] = 'inverte'; });
        });
        i.dataset.coberta = 'inverte';
        linha.appendChild(a);
        linha.appendChild(i);
        box.appendChild(linha);
        box.appendChild(el('p', 'Ou dê outra função abaixo.', 'nota'));
      } else {
        box.appendChild(el('p', 'Ela fica escondida por outras camadas. Dê a função dela abaixo.', 'nota'));
      }
      d.appendChild(box);
    }
    const herdada = n.pai === null ? null : resolver(p2idx.por.get(n.pai));
    const herda = herdada && !(n.folha && n.coberta);
    const estadoTxt = own ? (n.folha ? 'Função escolhida para esta camada.' : 'Esta função passa para as camadas de dentro.') :
      (herda ? 'Herdada da pasta: ' + nomeFuncao(herdada.funcao) + '. Escolha abaixo para trocar só aqui.' :
        'Sem função ainda.');
    d.appendChild(el('p', estadoTxt, 'estado-funcao'));
    const quadroSug = quadroDaSugestao(n);
    if (quadroSug) d.appendChild(quadroSug);
    const escolhida = own ? own.funcao : null;
    montarGrade(d, [n], escolhida);
    if (escolhida === 'indeterminado') {
      const campo = el('div', null, 'campo');
      const rotulo = el('label', 'O que esta camada faz na peça');
      rotulo.htmlFor = 'observacao';
      const t = document.createElement('textarea');
      t.id = 'observacao';
      t.rows = 3;
      t.maxLength = 2000;
      t.value = (own && own.observacao) || '';
      if (!escrita) t.disabled = true;
      const ajuda = el('p', 'Nenhuma das funções serve? Explique com suas palavras.', 'nota ajuda');
      const erro = el('p', 'Escreva a observação. Sem ela não dá para salvar e seguir.', 'erro-campo');
      erro.id = 'observacao-erro';
      // os brancos da observacao sao os do motor: o aviso e a lista do passo 2 dizem o mesmo
      erro.hidden = !!observacaoLimpa(t.value);
      t.setAttribute('aria-describedby', 'observacao-erro');
      t.addEventListener('input', function () {
        const v = observacaoLimpa(t.value);
        erro.hidden = !!v;
        p2.funcoes[lid] = { funcao: 'indeterminado', observacao: v || null };
        mudouDesign();
        atualizarArvore();
        atualizarFaltam();
        montarDesign();
      });
      campo.appendChild(rotulo);
      campo.appendChild(t);
      campo.appendChild(ajuda);
      campo.appendChild(erro);
      d.appendChild(campo);
    }
    if (own) {
      // F5: "escolher" agora e pegar camadas na lista; o botao diz que tira a funcao
      const tirar = botao(herda ? 'Voltar a herdar da pasta' : 'Tirar a função', 'botao tirar');
      if (!escrita) tirar.disabled = true;
      tirar.addEventListener('click', function () { delete p2.funcoes[lid]; mudouP2(); });
      d.appendChild(tirar);
    }
    devolverFoco(d, chaveFoco);
  }
  /* o painel foi redesenhado: o foco volta ao mesmo controle, para o teclado seguir dali. Quando o controle some (o
     "Tirar a função" sai depois do clique), o foco fica no titulo do painel e nao cai no comeco da pagina */
  function devolverFoco(d, chaveFoco) {
    if (!chaveFoco) return;
    const alvo = Array.from(d.querySelectorAll('button, textarea')).find(function (x) {
      return chaveDoControle(x) === chaveFoco;
    });
    if (alvo) { alvo.focus(); return; }
    const titulo = d.querySelector('h2');
    if (titulo) { titulo.tabIndex = -1; titulo.focus(); }
  }
  /* F5 (2.1): os grupos que combinam com o tipo das camadas escolhidas. frente e null para todos abertos
     (pasta, prancheta, tipo "outro"); fora diz que alguma escolhida ja tem funcao propria de fora desses grupos. Nesse
     caso o resto abre, mas a ordem fica a mesma: a grade nao pula depois do clique */
  function classesDaFrente(ns) {
    const frente = new Set();
    let todas = false;
    ns.forEach(function (n) {
      const cs = n.folha ? CLASSES_DO_TIPO[n.tipo] : null;
      if (!cs) { todas = true; return; }
      cs.forEach(function (c) { frente.add(c); });
    });
    if (todas) return { frente: null, fora: false };
    const fora = ns.some(function (n) {
      const o = p2.funcoes[String(n.camada)];
      return !!o && !frente.has(classeDe(o.funcao));
    });
    return { frente: frente, fora: fora };
  }
  function classesEmOrdem() {
    const pos = function (c) { const i = ORDEM_DAS_CLASSES.indexOf(c[0]); return i < 0 ? 99 : i; };
    return CLASSES_FUNCAO.slice().sort(function (a, b) { return pos(a) - pos(b); });
  }
  /* a grade das funcoes: a explicacao num lugar fixo em cima (S10), os grupos do tipo primeiro e o resto atras do
     "Outras funções" (2.1). Nenhuma funcao some: as de tras ficam no painel, so escondidas.
     F5: a caixa da explicacao empilha todas as linhas no mesmo lugar e mostra uma so. A altura e a
     da linha mais longa na largura de agora, e a grade nao desce quando o mouse passa de uma funcao para outra */
  function montarGrade(d, ns, escolhida) {
    const caixa = el('div', null, 'grade-funcoes');
    const explica = el('div', null, 'explica-funcao');
    /* a caixa fica dentro da regiao viva do painel: o leitor de tela anunciaria cada troca de linha. Ele ja le a
       explicacao pelo aria-describedby de cada funcao */
    explica.setAttribute('aria-hidden', 'true');
    const linhas = new Map();
    const linha = function (chave, t) {
      const p = el('p', t, 'explica-linha');
      linhas.set(chave, p);
      explica.appendChild(p);
    };
    linha('', LER_FUNCAO);
    (p2idx.opcoes.funcoes || []).forEach(function (f) { linha(f.id, FUNCOES_TEXTO[f.id] || ''); });
    const ver = function (chave) {
      if (!linhas.has(chave)) chave = '';
      linhas.forEach(function (p, k) { p.classList.toggle('atual', k === chave); });
      explica.classList.toggle('lendo', chave !== '');
    };
    const padrao = function () { ver(escolhida || ''); };
    padrao();
    caixa.appendChild(explica);
    // como nas regras de Tamanho: ao sair do mouse vale o botao com foco; ao sair do foco, o botao sob o mouse
    const voltar = function (ev) {
      const outro = ev.type === 'blur' ? caixa.querySelector('.opcao[data-funcao]:hover') :
        caixa.contains(document.activeElement) ? document.activeElement : null;
      if (outro && outro.dataset.funcao) { ver(outro.dataset.funcao); return; }
      padrao();
    };
    const r = classesDaFrente(ns);
    const secao = function (c, fs) {
      const sec = el('div', null, 'classe-funcao');
      sec.dataset.classe = c[0];
      sec.appendChild(el('h3', c[1], 'subtitulo'));
      const grade = el('div', null, 'opcoes-funcao');
      grade.setAttribute('role', 'group');
      grade.setAttribute('aria-label', c[1]);
      fs.forEach(function (f) {
        const b = botaoOpcao(maiuscula(nomeFuncao(f.id)), escolhida === f.id, function () { aplicarFuncao(ns, f.id); });
        b.dataset.funcao = f.id;
        const texto = el('span', FUNCOES_TEXTO[f.id] || '');
        texto.id = 'texto-funcao-' + f.id;
        texto.hidden = true;
        b.appendChild(texto);
        b.setAttribute('aria-describedby', texto.id);
        b.addEventListener('mouseenter', function () { ver(f.id); });
        b.addEventListener('focus', function () { ver(f.id); });
        b.addEventListener('mouseleave', voltar);
        b.addEventListener('blur', voltar);
        grade.appendChild(b);
      });
      sec.appendChild(grade);
      return sec;
    };
    const atras = [];
    classesEmOrdem().forEach(function (c) {
      const fs = (p2idx.opcoes.funcoes || []).filter(function (f) { return f.classe === c[0]; });
      if (!fs.length) return;
      if (!r.frente || r.frente.has(c[0])) caixa.appendChild(secao(c, fs));
      else atras.push([c, fs]);
    });
    if (atras.length) {
      const resto = el('div', null, 'outras-funcoes');
      resto.id = 'outras-funcoes';
      const n = atras.reduce(function (t, x) { return t + x[1].length; }, 0);
      const abrir = botao(null, 'abrir-outras');
      abrir.id = 'abrir-outras';
      abrir.setAttribute('aria-controls', resto.id);
      abrir.appendChild(el('span', OUTRAS_FUNCOES, 'abrir-outras-nome'));
      // o espaco fica no nome que o leitor de tela le: "Outras funções (14)"
      abrir.appendChild(document.createTextNode(' '));
      abrir.appendChild(el('span', '(' + n + ')', 'abrir-outras-conta'));
      /* o resto abre sozinho quando a camada ja tem funcao de fora (2.1) e, nesta escolha, fica aberto: tirar a funcao
         de fora nao fecha a grade embaixo do mouse. Escolher outra camada volta ao comeco (aplicarEscolha) */
      if (p2idx.outras === null && r.fora) p2idx.outras = true;
      const aberto = function () { return p2idx.outras === true; };
      const pintar = function () {
        resto.hidden = !aberto();
        abrir.setAttribute('aria-expanded', aberto() ? 'true' : 'false');
      };
      abrir.addEventListener('click', function () { p2idx.outras = !aberto(); pintar(); });
      atras.forEach(function (x) { resto.appendChild(secao(x[0], x[1])); });
      pintar();
      caixa.appendChild(abrir);
      caixa.appendChild(resto);
    }
    d.appendChild(caixa);
  }
  // "Logo, Faixa escondida e Texto de apoio."
  function listaDeNomes(nomes) {
    if (nomes.length < 2) return nomes.join('');
    return nomes.slice(0, -1).join(', ') + ' e ' + nomes[nomes.length - 1];
  }
  /* F5 (2.5): o painel com varias camadas (ou pastas) escolhidas. Um clique numa funcao vale para todas */
  function detalharVarias(ns) {
    const d = document.getElementById('detalhe');
    const foco = document.activeElement && d.contains(document.activeElement) ? document.activeElement : null;
    const chaveFoco = foco ? chaveDoControle(foco) : null;
    limpar(d);
    marcarEscolhidas();
    const pastas = ns.filter(function (n) { return !n.folha; }).length;
    const camadas = ns.length - pastas;
    const partes = [];
    if (camadas) partes.push(plural(camadas, 'camada', 'camadas'));
    if (pastas) partes.push(plural(pastas, 'pasta', 'pastas'));
    d.appendChild(el('p', 'Escolha de várias', 'sobretitulo'));
    d.appendChild(el('h2', partes.join(' e ') + (ns.length > 1 ? ' escolhidas' : ' escolhida')));
    // F5: os nomes em texto corrido (as pilulas pareciam botoes) e, logo embaixo, a saida
    const nomeDe = function (n) { return n.nome || (n.folha ? 'Camada sem nome' : 'Pasta sem nome'); };
    // os nomes na ordem da lista, de cima para baixo, seja qual for a ordem dos cliques
    const naLista = ns.slice().sort(function (a, b) { return p2idx.nos.indexOf(a) - p2idx.nos.indexOf(b); });
    d.appendChild(el('p', listaDeNomes(naLista.map(nomeDe)) + '.', 'nomes-escolhidas'));
    d.appendChild(el('p', p2idx.varios ? 'Para voltar a uma camada só, desligue Escolher várias ou aperte Esc.' :
      'Para voltar a uma camada só, clique num nome ou aperte Esc.', 'nota nota-varias'));
    // a coberta ja decidida pelo "Usar ..." nao tem mais pendencia
    const cobertas = ns.filter(function (n) {
      const lid = String(n.camada);
      return n.folha && n.coberta && !p2.funcoes[lid] && !p2.cobertas[lid];
    });
    if (cobertas.length) {
      const box = el('section', null, 'coberta');
      box.appendChild(el('h3', 'Camada coberta no KV', 'subtitulo'));
      box.appendChild(el('p', (cobertas.length === 1 ? 'Uma das escolhidas, ' + nomeDe(cobertas[0]) +
        ', fica atrás de outras no KV.' : 'Algumas das escolhidas ficam atrás de outras no KV: ' +
        listaDeNomes(cobertas.map(nomeDe)) + '.') +
        ' A função que você escolher abaixo resolve a pendência.', 'nota'));
      d.appendChild(box);
    }
    const proprias = ns.map(function (n) { return p2.funcoes[String(n.camada)] || null; });
    const usadas = new Set(proprias.map(function (o) { return o ? o.funcao : ''; }));
    const escolhida = usadas.size === 1 && proprias[0] ? proprias[0].funcao : null;
    const estadoTxt = escolhida ? 'Todas com a função ' + nomeFuncao(escolhida) + '.' :
      proprias.some(Boolean) ? 'Hoje elas têm funções diferentes. Um clique abaixo dá a mesma função a todas.' :
        'Um clique numa função vale para todas as escolhidas.';
    d.appendChild(el('p', estadoTxt, 'estado-funcao'));
    montarGrade(d, ns, escolhida);
    if (escolhida === 'indeterminado') {
      d.appendChild(el('p', 'Cada uma pede a sua observação. Escolha uma camada por vez na lista para escrever.', 'nota ajuda'));
    }
    if (proprias.some(Boolean)) {
      const tirar = botao('Tirar a função de todas', 'botao tirar');
      if (!escrita) tirar.disabled = true;
      tirar.addEventListener('click', function () {
        ns.forEach(function (n) { delete p2.funcoes[String(n.camada)]; });
        mudouP2();
      });
      d.appendChild(tirar);
    }
    devolverFoco(d, chaveFoco);
  }

  /* ---------------------------------------------------------------- KV no palco, com as camadas marcadas */
  let kvDesenhado = false;
  function desenharKv() {
    const area = document.getElementById('palco-kv');
    if (kvDesenhado) { reajustar(area); return; }
    kvDesenhado = true;
    desenharPalco(area, estado.funcoes.palco_kv, { usarVista: false, semRotulos: true }).then(function () {
      if (p2idx.escolhidas.length) marcarEscolhidas();
    });
  }
  let kvDesign = false;
  function desenharKvDesign() {
    const area = document.getElementById('palco-ds');
    if (kvDesign) { reajustar(area); marcarDesign(); return; }
    kvDesign = true;
    desenharPalco(area, estado.funcoes.palco_kv, { usarVista: false, semRotulos: true }).then(marcarDesign);
  }
  /* as camadas escolhidas ficam marcadas no KV; com a ancora, um ponto no lugar dela em cada elemento */
  function marcarNoKv(id, camadas, ancora, raizes) {
    const area = document.getElementById(id);
    const g = area ? mundos.get(area) : null;
    if (!g) return;
    g.mundo.querySelectorAll('.marca-peca, .ponto-ancora').forEach(function (x) { x.remove(); });
    const quer = new Set(camadas.map(Number));
    const caixas = new Map();
    let marcadas = 0;
    g.pecas.forEach(function (p) {
      if (!quer.has(p.camada)) return;
      marcadas += 1;
      const m = el('div', null, 'marca-peca');
      g.pos(m, p.caixa);
      g.mundo.appendChild(m);
      const r = raizes ? raizes.get(p.camada) : 0;
      const c = caixas.get(r);
      caixas.set(r, c ? [Math.min(c[0], p.caixa[0]), Math.min(c[1], p.caixa[1]), Math.max(c[2], p.caixa[2]),
        Math.max(c[3], p.caixa[3])] : p.caixa.slice());
    });
    area.dataset.marcadas = String(marcadas);
    area.dataset.ancoras = '0';
    if (!ancora || !ancora.x || !ancora.y) return;
    const fx = { esquerda: 0, centro: 0.5, direita: 1 }[ancora.x], fy = { topo: 0, meio: 0.5, base: 1 }[ancora.y];
    caixas.forEach(function (c) {
      const ponto = el('div', null, 'ponto-ancora');
      const x = c[0] + (c[2] - c[0]) * fx, y = c[1] + (c[3] - c[1]) * fy;
      g.pos(ponto, [x, y, x, y]);
      ponto.style.setProperty('--k', String(1 / (g.k() || 1)));
      g.mundo.appendChild(ponto);
    });
    area.dataset.ancoras = String(caixas.size);
  }

  /* ---------------------------------------------------------------- design system: regra e ancora (fatia 3) */
  function irParaDesign(chave) {
    p2idx.design = chave;
    mostrarPasso('design');
    montarDesign();
    const b = document.querySelector('#resumo-design [data-chave="' + chave + '"] button');
    if (!b) return;
    // revisao adversarial 0.9.3 (UX 4): o cartao em conflito vem com o aviso do motivo logo acima, os dois no alto
    const av = document.getElementById('aviso-design');
    const art = b.closest('article');
    if (av && !av.hidden && art && av.nextElementSibling === art) av.scrollIntoView({ block: 'start' });
    else b.scrollIntoView({ block: 'nearest' });
    b.focus({ preventScroll: true });
  }
  function gravarDesign(v, campo, valor) {
    const alvo = v.funcao === 'indeterminado' ? p2.design_camadas : p2.design;
    const k = v.funcao === 'indeterminado' ? String(v.raiz) : v.funcao;
    const d = alvo[k] || { regra: null, x: null, y: null };
    if (campo === 'ancora') { d.x = valor[0]; d.y = valor[1]; } else d.regra = valor;
    alvo[k] = d;
    p2idx.design = v.chave;
    mudouDesign();
    atualizarFaltam();
    // o foco volta ao botao de mesma marca no cartao refeito (montarDesign, marcaDoFoco)
    montarDesign();
  }
  /* 0.15.0 (decisoes-v1.md, 206): a ancora sugerida pelo lugar do elemento no KV. A ancora e o ponto do elemento que
     fica preso quando o formato muda; o lugar dele ja vem do KV. A sugestao segue a regra da familia no motor
     (vapt.derivacao.familia._ancora): em cada eixo, fica presa a borda do elemento mais perto da borda do KV; quando
     as duas margens empatam (ate ancora_empate do lado maior, o limite do motor), o centro. A funcao com varios
     elementos fica com o que vale para a maioria deles e, no empate, com o do maior. E sugestao, tracejada: so o
     clique do DA em Usar grava */
  function ladoPelaBorda(c0, c1, total, nomes, empate) {
    const antes = c0, depois = total - c1;
    if (Math.abs(antes - depois) <= empate) return nomes[1];
    return antes < depois ? nomes[0] : nomes[2];
  }
  function votoDaMaioria(votos) {
    const conta = new Map();
    votos.forEach(function (x) {
      const c = conta.get(x.valor) || { n: 0, area: 0 };
      c.n += 1;
      c.area = Math.max(c.area, x.area);
      conta.set(x.valor, c);
    });
    let melhor = null;
    conta.forEach(function (c, valor) {
      if (!melhor || c.n > melhor.n || (c.n === melhor.n && c.area > melhor.area)) melhor = { valor: valor, n: c.n, area: c.area };
    });
    return melhor ? melhor.valor : null;
  }
  function ancoraDoKv(v) {
    const m = estado && estado.funcoes && estado.funcoes.palco_kv;
    if (!m || !m.largura || !m.altura || !p2idx.opcoes) return null;
    const quer = new Set(v.camadas.map(Number));
    const caixas = new Map();
    (m.pecas || []).forEach(function (p) {
      if (!quer.has(p.camada) || !p.caixa) return;
      // a caixa que o DA ve: a camada cortada pelo quadro do KV. A caixa da peca e a camada inteira e passa do canvas
      // quando sangra; o motor mede a ancora na caixa visivel (familia._ancora)
      const rc = p.recorte || [0, 0, m.largura, m.altura];
      const vis = [Math.max(p.caixa[0], rc[0], 0), Math.max(p.caixa[1], rc[1], 0),
        Math.min(p.caixa[2], rc[2], m.largura), Math.min(p.caixa[3], rc[3], m.altura)];
      if (vis[2] <= vis[0] || vis[3] <= vis[1]) return;
      const r = resolver(p2idx.por.get(p.camada));
      const k = r ? r.raiz : 0;
      const c = caixas.get(k);
      caixas.set(k, c ? [Math.min(c[0], vis[0]), Math.min(c[1], vis[1]), Math.max(c[2], vis[2]),
        Math.max(c[3], vis[3])] : vis);
    });
    if (!caixas.size) return null;
    const xs = p2idx.opcoes.ancora_x || [], ys = p2idx.opcoes.ancora_y || [];
    const fr = Number(p2idx.opcoes.ancora_empate);
    if (xs.length !== 3 || ys.length !== 3 || !(fr >= 0)) return null; // numero-neutro: a grade de tres por tres
    const empate = fr * Math.max(m.largura, m.altura);
    const vx = [], vy = [];
    caixas.forEach(function (c) {
      const area = Math.max(0, c[2] - c[0]) * Math.max(0, c[3] - c[1]);
      vx.push({ valor: ladoPelaBorda(c[0], c[2], m.largura, xs, empate), area: area });
      vy.push({ valor: ladoPelaBorda(c[1], c[3], m.altura, ys, empate), area: area });
    });
    const x = votoDaMaioria(vx), y = votoDaMaioria(vy);
    return x && y ? { x: x, y: y } : null;
  }
  /* a sugestao so aparece na funcao sem ancora escolhida */
  function ancoraSugerida(v, d) {
    if (d && d.x && d.y) return null;
    return ancoraDoKv(v);
  }
  /* a ancora dita como o ponto que fica preso ("preso pelo alto, à esquerda"), nunca como lugar no quadro */
  function nomeDoPreso(a) { return 'preso ' + (PRESO_Y[a.y] || a.y) + ' ' + (ANCORA_X[a.x] || a.x); }
  function usarTodasAsAncoras(lista) {
    lista.forEach(function (par) {
      const v = par[0], a = par[1];
      const alvo = v.funcao === 'indeterminado' ? p2.design_camadas : p2.design;
      const k = v.funcao === 'indeterminado' ? String(v.raiz) : v.funcao;
      const d = alvo[k] || { regra: null, x: null, y: null };
      d.x = a.x;
      d.y = a.y;
      alvo[k] = d;
    });
    mudouDesign();
    atualizarFaltam();
    montarDesign();
    const b = document.querySelector('#resumo-design .funcao-ds button');
    if (b) b.focus();
  }
  /* F4 da critica de 10/12 (3.2): a escala de cada regra de Tamanho, a mesma conta de vapt.derivacao.escala.escala
     (test_tela_design_com_desenho confere as duas). Serve so ao desenho do botao: a derivacao segue no motor */
  function escalaDaRegra(regra, wm, hm, wf, hf) {
    if (regra === 'largura') return wf / wm;
    if (regra === 'altura') return hf / hm;
    if (regra === 'lado_curto') return Math.min(wf, hf) / Math.min(wm, hm);
    if (regra === 'lado_longo') return Math.max(wf, hf) / Math.max(wm, hm);
    if (regra === 'raiz_area') return Math.sqrt((wf * hf) / (wm * hm));
    if (regra === 'constante') return 1;
    if (regra === 'contain') return Math.min(wf / wm, hf / hm);
    if (regra === 'cover') return Math.max(wf / wm, hf / hm);
    return null;
  }
  /* F4, revisao da 0.32.0: os elementos da funcao no KV do passo, como o motor os ve (vapt.derivacao.elementos): as
     camadas da mesma raiz (a pasta a que o DA deu a funcao) viram um elemento so, com a uniao das caixas que o DA ve
     (a camada cortada pelo quadro do KV, como em ancoraDoKv). Sangra o lado que encosta na borda do KV ate a folga do
     motor; texto e marca nunca sangram. conteudo: o que o solver protege (solver.conteudo_da_derivacao: texto, marca,
     sujeito e indeterminado). Sem palco, null */
  const CLASSES_SEM_SANGRIA = ['texto', 'marca'];
  const FUNCOES_DE_CONTEUDO = ['sujeito', 'indeterminado'];
  function geometriaDaVista(v) {
    const kv = estado && estado.funcoes ? estado.funcoes.palco_kv : null;
    if (!kv || !kv.largura || !kv.altura) return null;
    const W = kv.largura, H = kv.altura;
    const tol = Number(p2idx.opcoes && p2idx.opcoes.sangria_tolerancia) || 0;
    const classe = classeDe(v.funcao);
    const semSangria = CLASSES_SEM_SANGRIA.indexOf(classe) >= 0;
    const conteudo = semSangria || FUNCOES_DE_CONTEUDO.indexOf(v.funcao) >= 0;
    const quer = new Set(v.camadas.map(Number));
    const caixas = new Map();
    (kv.pecas || []).forEach(function (p) {
      if (!quer.has(p.camada) || !p.caixa) return;
      const rc = p.recorte || [0, 0, W, H];
      const k = [Math.max(p.caixa[0], rc[0], 0), Math.max(p.caixa[1], rc[1], 0), Math.min(p.caixa[2], rc[2], W),
        Math.min(p.caixa[3], rc[3], H)];
      if (k[2] <= k[0] || k[3] <= k[1]) return;
      const r = resolver(p2idx.por.get(p.camada));
      const raiz = r ? r.raiz : p.camada;
      const c = caixas.get(raiz);
      caixas.set(raiz, c ? [Math.min(c[0], k[0]), Math.min(c[1], k[1]), Math.max(c[2], k[2]), Math.max(c[3], k[3])] : k);
    });
    const elementos = [];
    caixas.forEach(function (k) {
      elementos.push({ caixa: k, sangra: { esq: !semSangria && k[0] <= tol, topo: !semSangria && k[1] <= tol,
        dir: !semSangria && k[2] >= W - tol, base: !semSangria && k[3] >= H - tol } });
    });
    return { w: W, h: H, conteudo: conteudo, elementos: elementos, fracaoForte: Number(p2idx.opcoes &&
      p2idx.opcoes.escala_conteudo_forte) || 1 };
  }
  /* F4 (3.1 e 3.2), revisao da 0.32.0 (decisao do Duda em 11/12: o desenho com as forcas do Vapt): o desenho de cada
     regra de Tamanho. Cada elemento da funcao num formato estreito, em pe (1:3, com 2/3 da area do KV), e num largo,
     deitado (3:1, com 3/2 da area): com a area do KV, pela area e tamanho fixo saiam iguais. As forcas sao as do
     solver (vapt.derivacao.solver), sem margens finas, alinhamentos nem os vizinhos:
     - obrigatorias: o lado que nao sangra fica dentro da peca, o que sangra continua passando da borda;
     - forte: o conteudo fica com pelo menos escala_conteudo_forte da regra;
     - medias: o ponto da ancora no mesmo lugar relativo (a escolhida, senao a sugerida pelo KV, senao o centro) e a
       margem do KV ate cada borda que nao sangra, proporcional ao formato. Por elas, a imagem e o grafismo soltos nao
       passam do tamanho de contain;
     - fraca: a regra.
     Quando o elemento fica menor que a regra, o tracejado mostra que ela pedia mais (cortado no quadro). E ilustracao
     da regra, sem formato do job */
  const QUADROS_DO_DESENHO = [[1 / 3, 2 / 3], [3, 3 / 2]]; // [largura / altura, area / area do KV]
  const FRACAO_X = { esquerda: 0, centro: 0.5, direita: 1 };
  const FRACAO_Y = { topo: 0, meio: 0.5, base: 1 };
  let recortesDoDesenho = 0;
  /* os limites de um eixo para o tamanho (e = lado do elemento no KV, total = lado do KV, f = lado do quadro, fr =
     fracao da ancora, a e b = o lado do comeco e do fim sangram): com o ponto da ancora preso, as obrigatorias dao
     [min, max] e a margem do KV da margem; sem a ancora, o que cabe da cabe */
  function limitesDoEixo(c0, e, total, f, fr, a, b) {
    const P = (c0 + fr * e) / total * f;
    const l = { min: 0, max: Infinity, margem: Infinity, cabe: a || b ? Infinity : f / e, P: P };
    if (fr > 0) {
      const t = P / fr / e;
      if (a) l.min = Math.max(l.min, t); else { l.max = Math.min(l.max, t); l.margem = Math.min(l.margem, f / total); }
    }
    if (fr < 1) {
      const t = (f - P) / (1 - fr) / e;
      if (b) l.min = Math.max(l.min, t); else { l.max = Math.min(l.max, t); l.margem = Math.min(l.margem, f / total); }
    }
    return l;
  }
  /* o comeco do elemento num eixo: o ponto da ancora no lugar, ou o mais perto dele que as obrigatorias deixam */
  function inicioNoEixo(l, tam, f, fr, a, b) {
    const lo = Math.max(a ? -Infinity : 0, b ? f - tam : -Infinity);
    const hi = Math.min(a ? 0 : Infinity, b ? Infinity : f - tam);
    const x = l.P - fr * tam;
    return lo > hi ? lo : Math.min(hi, Math.max(lo, x));
  }
  /* a escala de um elemento no quadro, pelas forcas acima */
  function escalaNoQuadro(sr, lx, ly, conteudo, forte) {
    const min = Math.max(lx.min, ly.min), max = Math.min(lx.max, ly.max);
    const margem = Math.min(lx.margem, ly.margem), cabe = Math.min(lx.cabe, ly.cabe);
    let s = Math.min(sr, margem);
    if (conteudo) s = Math.max(s, forte * sr);
    s = Math.max(s, min);
    // a ancora (media) so cede a uma forca maior: o conteudo que nao cabe preso nela anda ate caber
    if (s > max) s = conteudo ? Math.max(min, Math.min(s, cabe)) : Math.max(min, max);
    return s;
  }
  function desenhoDaRegra(geo, regra, a) {
    const svg = noSvg('svg', { 'class': 'desenho-regra', 'aria-hidden': 'true', focusable: 'false' });
    const lado = Math.sqrt(geo.w * geo.h);
    const quadros = QUADROS_DO_DESENHO.map(function (q) {
      return [lado * Math.sqrt(q[1] * q[0]), lado * Math.sqrt(q[1] / q[0])];
    });
    const vao = lado * 0.22;
    const alto = Math.max(quadros[0][1], quadros[1][1]);
    svg.setAttribute('viewBox', '0 0 ' + (quadros[0][0] + vao + quadros[1][0]) + ' ' + alto);
    const fx = a && a.x in FRACAO_X ? FRACAO_X[a.x] : 0.5;
    const fy = a && a.y in FRACAO_Y ? FRACAO_Y[a.y] : 0.5;
    let x = 0;
    quadros.forEach(function (q, i) {
      const wf = q[0], hf = q[1], y = (alto - hf) / 2, nome = i ? 'largo' : 'estreito';
      const sr = escalaDaRegra(regra, geo.w, geo.h, wf, hf);
      const id = 'recorte-regra-' + (++recortesDoDesenho);
      const cp = noSvg('clipPath', { id: id });
      cp.appendChild(noSvg('rect', { x: x, y: y, width: wf, height: hf }));
      svg.appendChild(cp);
      svg.appendChild(noSvg('rect', { x: x, y: y, width: wf, height: hf, 'class': 'desenho-quadro', 'data-quadro': nome }));
      const g = noSvg('g', { 'clip-path': 'url(#' + id + ')' });
      if (sr) geo.elementos.forEach(function (el) {
        const c = el.caixa, ew = c[2] - c[0], eh = c[3] - c[1], sg = el.sangra;
        const lx = limitesDoEixo(c[0], ew, geo.w, wf, fx, sg.esq, sg.dir);
        const ly = limitesDoEixo(c[1], eh, geo.h, hf, fy, sg.topo, sg.base);
        const s = escalaNoQuadro(sr, lx, ly, geo.conteudo, geo.fracaoForte);
        g.appendChild(noSvg('rect', { x: x + inicioNoEixo(lx, ew * s, wf, fx, sg.esq, sg.dir),
          y: y + inicioNoEixo(ly, eh * s, hf, fy, sg.topo, sg.base), width: ew * s, height: eh * s,
          'class': 'desenho-elemento', 'data-quadro': nome }));
        // a regra pedia mais: o tamanho dela, tracejado, preso pelo ponto da ancora
        if (s < sr * (1 - 1e-9)) {
          g.appendChild(noSvg('rect', { x: x + lx.P - fx * ew * sr, y: y + ly.P - fy * eh * sr, width: ew * sr,
            height: eh * sr, 'class': 'desenho-pedido', 'data-quadro': nome }));
        }
      });
      svg.appendChild(g);
      svg.appendChild(noSvg('rect', { x: x, y: y, width: wf, height: hf, 'class': 'desenho-borda' }));
      x += wf + vao;
    });
    return svg;
  }
  /* decisao do Duda em 11/12: a nota do limite da imagem e do grafismo soltos, no Tamanho da funcao que tem lado sem
     sangria e nao e conteudo */
  function temParteSolta(geo) {
    return !!geo && !geo.conteudo && geo.elementos.some(function (el) {
      return !(el.sangra.esq && el.sangra.topo && el.sangra.dir && el.sangra.base);
    });
  }
  /* F4 (3.3): o estado da funcao no cartao fechado, com o que falta dito */
  function estadoDaVista(v, d) {
    const falta = [];
    if (!d.regra) falta.push('o tamanho');
    if (!(d.x && d.y)) falta.push('a âncora');
    const n = plural(v.camadas.length, 'camada', 'camadas');
    if (!falta.length) return n + ', pronta';
    return n + ', ' + (falta.length > 1 ? 'faltam ' + falta.join(' e ') : 'falta ' + falta[0]);
  }
  function montarDesign() {
    const s = document.getElementById('resumo-design');
    if (!s || !p2idx.opcoes) return;
    const rolagem = s.scrollTop;
    // revisao da 0.32.0: a lista e refeita a cada estado (gravacao, resposta do servidor); o foco volta ao botao de
    // mesma marca no mesmo cartao, para o teclado e o leitor de tela nao perderem o lugar
    const foco = document.activeElement;
    const marca = foco && foco !== s && s.contains(foco) && foco.closest('[data-chave]') && !foco.dataset.usarAncoras ?
      { chave: foco.closest('[data-chave]').dataset.chave, sel: marcaDoFoco(foco), semUsar: marcaDoFoco(foco, true) } :
      null;
    limpar(s);
    s.appendChild(el('p', 'Passo ' + PASSOS.design, 'sobretitulo'));
    s.appendChild(el('h1', 'Design system'));
    s.appendChild(el('p', 'Para cada função, escolha como o tamanho muda de uma peça para outra e o ponto que fica preso.',
      'nota'));
    // F4 (3.2 e 3.4): a legenda dos desenhos e a frase da ancora uma vez, no alto, e nao em cada cartao
    s.appendChild(el('p', DESENHOS_DO_TAMANHO + ' ' + ANCORA_EXPLICA, 'nota legenda-design'));
    // revisao 0.9.3: o motivo do servidor que se resolve aqui (o bloco com regras diferentes, no KV A), no alto
    const avDs = el('p', null, 'aviso-design');
    avDs.id = 'aviso-design';
    avDs.setAttribute('role', 'status');
    avDs.hidden = true;
    s.appendChild(avDs);
    const vistas = vistasDoDesign();
    if (!vistas.length) {
      const vazio = el('div', null, 'vazio-design');
      vazio.appendChild(el('p', 'Nenhuma função com tamanho para decidir ainda.', 'vazio-titulo'));
      vazio.appendChild(el('p', 'Dê as funções das camadas no passo 2, e elas aparecem aqui.', 'nota'));
      const ir = botao('Ir para Funções', 'botao');
      ir.addEventListener('click', function () { mostrarPasso('funcoes'); });
      vazio.appendChild(ir);
      s.appendChild(vazio);
      marcarDesign();
      return;
    }
    if (!vistas.some(function (v) { return v.chave === p2idx.design; })) p2idx.design = vistas[0].chave;
    // 0.15.0: as ancoras sugeridas pelo KV de uma vez, so nas funcoes ainda sem ancora
    const sugeridas = vistas.map(function (v) { return [v, ancoraSugerida(v, designDe(v.chave))]; })
      .filter(function (par) { return par[1]; });
    if (sugeridas.length > 1) {
      const todas = el('div', null, 'sugestao ancoras-do-kv');
      todas.appendChild(el('p', 'O Vapt sugere a âncora de ' + sugeridas.length + ' funções pelo lugar de cada uma no KV. ' +
        'Abra cada função para ver a sugestão tracejada na grade.', 'nota sugestao-nota'));
      const b = botao('Usar as ' + sugeridas.length + ' âncoras sugeridas', 'botao usar');
      b.dataset.usarAncoras = '1';
      if (!escrita) b.disabled = true;
      b.addEventListener('click', function () { usarTodasAsAncoras(sugeridas); });
      todas.appendChild(b);
      s.appendChild(todas);
    }
    vistas.forEach(function (v, i) {
      const d = designDe(v.chave) || {};
      const pronta = !!(d.regra && d.x && d.y);
      // F4 (3.3): um cartao aberto por vez. Os fechados mostram so o nome e o que falta; o corpo deles fica no DOM,
      // escondido, com a grade e a sugestao da ancora
      const aberta = v.chave === p2idx.design;
      const art = el('article', null, 'funcao-ds' + (aberta ? ' atual' : '') + (pronta ? ' feita' : ''));
      art.dataset.chave = v.chave;
      art.style.setProperty('--i', String(i));
      const topo = botao(null, 'funcao-ds-topo');
      topo.setAttribute('aria-expanded', aberta ? 'true' : 'false');
      topo.setAttribute('aria-controls', 'corpo-ds-' + v.chave);
      // revisao da 0.32.0: o cartao aberto so fecha quando outro abre; o topo dele diz isso (aria-disabled), sem sair
      // do teclado
      if (aberta) topo.setAttribute('aria-disabled', 'true');
      topo.dataset.topo = '1';
      topo.appendChild(el('span', nomeDaVista(v), 'decisao-nome'));
      const est = el('span', estadoDaVista(v, d), 'decisao-estado');
      // o estado do cartao em conflito com o motivo do servidor (avisoDoDesign troca um pelo outro)
      est.dataset.estado = est.textContent;
      est.dataset.conflito = plural(v.camadas.length, 'camada', 'camadas') + ', confira o aviso';
      topo.appendChild(est);
      topo.addEventListener('click', function () {
        if (aberta) return;
        p2idx.design = v.chave;
        montarDesign();
        const a = document.querySelector('#resumo-design [data-chave="' + v.chave + '"]');
        if (!a) return;
        a.scrollIntoView({ block: 'nearest' });
        const t = a.querySelector('.funcao-ds-topo');
        if (t) t.focus({ preventScroll: true });
      });
      art.appendChild(topo);
      const corpo = el('div', null, 'funcao-ds-corpo');
      corpo.id = 'corpo-ds-' + v.chave;
      corpo.hidden = !aberta;
      const blocoRegra = el('div', null, 'bloco-ds');
      blocoRegra.appendChild(el('h3', 'Tamanho', 'subtitulo'));
      // F4 (3.2): a explicacao de qualquer regra ao passar o mouse ou o foco no botao; fora dele, a da regra escolhida.
      // Revisao da 0.32.0: o leitor de tela le a explicacao uma vez, pelo aria-describedby de cada botao (sem title
      // nem aria-live); a janela so de ver nao pede escolha
      const textoDaRegra = function () {
        return d.regra ? (REGRAS_TEXTO[d.regra] || '') : escrita ? ESCOLHA_UMA_REGRA : SEM_REGRA_AINDA;
      };
      const explica = el('p', textoDaRegra(), 'nota explica explica-regra');
      blocoRegra.appendChild(explica);
      const regras = el('div', null, 'regras');
      regras.setAttribute('role', 'group');
      regras.setAttribute('aria-label', 'Regra de escala: ' + nomeDaVista(v));
      const mostrar = function (r) { explica.textContent = REGRAS_TEXTO[r] || ''; explica.classList.add('lendo'); };
      // ao sair do mouse vale o botao com foco; ao sair do foco, o botao sob o mouse; sem nenhum, a regra escolhida
      const voltar = function (ev) {
        const outro = ev.type === 'blur' ? regras.querySelector('.regra:hover') :
          regras.contains(document.activeElement) ? document.activeElement : null;
        if (outro && outro.dataset.regra) { mostrar(outro.dataset.regra); return; }
        explica.textContent = textoDaRegra();
        explica.classList.remove('lendo');
      };
      const geo = geometriaDaVista(v);
      if (temParteSolta(geo)) blocoRegra.insertBefore(el('p', NOTA_PARTE_SOLTA, 'nota nota-parte-solta'), explica);
      const ancora = d.x && d.y ? { x: d.x, y: d.y } : ancoraDoKv(v);
      (p2idx.opcoes.regras || []).forEach(function (r) {
        const b = botaoOpcao('', d.regra === r, function () { gravarDesign(v, 'regra', r); }, 'opcao regra');
        b.dataset.regra = r;
        if (geo) b.appendChild(desenhoDaRegra(geo, r, ancora));
        b.appendChild(el('span', maiuscula(nomeRegra(r)), 'regra-nome'));
        const texto = el('span', REGRAS_TEXTO[r] || '');
        texto.id = 'texto-regra-' + v.chave + '-' + r;
        texto.hidden = true;
        b.appendChild(texto);
        b.setAttribute('aria-describedby', texto.id);
        b.addEventListener('mouseenter', function () { mostrar(r); });
        b.addEventListener('focus', function () { mostrar(r); });
        b.addEventListener('mouseleave', voltar);
        b.addEventListener('blur', voltar);
        regras.appendChild(b);
      });
      blocoRegra.appendChild(regras);
      corpo.appendChild(blocoRegra);
      const blocoAncora = el('div', null, 'bloco-ds bloco-ancora');
      blocoAncora.appendChild(el('h3', 'Âncora', 'subtitulo'));
      const sug = ancoraSugerida(v, d);
      const grade = el('div', null, 'grade-ancora');
      grade.setAttribute('role', 'group');
      grade.setAttribute('aria-label', 'Ponto que fica preso: ' + nomeDaVista(v));
      (p2idx.opcoes.ancora_y || []).forEach(function (y) {
        (p2idx.opcoes.ancora_x || []).forEach(function (x) {
          const b = botaoOpcao('', d.x === x && d.y === y, function () { gravarDesign(v, 'ancora', [x, y]); }, 'ponto');
          b.dataset.x = x;
          b.dataset.y = y;
          const nome = maiuscula(nomeDoPreso({ x: x, y: y }));
          const eSug = !!sug && sug.x === x && sug.y === y;
          if (eSug) b.classList.add('sugerido');
          b.setAttribute('aria-label', nome + (eSug ? ', sugerido pelo KV' : ''));
          b.title = nome;
          grade.appendChild(b);
        });
      });
      blocoAncora.appendChild(grade);
      if (sug) {
        const caixaSug = el('div', null, 'ancora-sugerida');
        caixaSug.appendChild(el('p', 'Sugestão pelo lugar no KV: fica ' + nomeDoPreso(sug) + '.', 'nota explica'));
        const usar = botao('Usar', 'botao usar');
        usar.dataset.usarAncora = v.chave;
        // o foco volta a celula marcada depois que o card e refeito (gravarDesign acha o botao por x e y)
        usar.dataset.x = sug.x;
        usar.dataset.y = sug.y;
        usar.setAttribute('aria-label', 'Usar a âncora sugerida em ' + nomeDaVista(v) + ': ' + nomeDoPreso(sug));
        if (!escrita) usar.disabled = true;
        usar.addEventListener('click', function () { gravarDesign(v, 'ancora', [sug.x, sug.y]); });
        caixaSug.appendChild(usar);
        blocoAncora.appendChild(caixaSug);
      } else {
        blocoAncora.appendChild(el('p', d.x && d.y ? 'Fica preso ' + PRESO_Y[d.y] + ' ' + (ANCORA_X[d.x] || d.x) + '.' :
          'Escolha um ponto.', 'nota explica'));
      }
      corpo.appendChild(blocoAncora);
      art.appendChild(corpo);
      s.appendChild(art);
    });
    // 0.9.2 (A2): com tudo escolhido aqui e no passo 2, o proximo passo e o das familias
    const prontas = vistas.every(function (v) { const d = designDe(v.chave) || {}; return d.regra && d.x && d.y; });
    const naoFeita = pendenciasDoPasso2().find(function (x) { return x.ir.passo === 'funcoes'; });
    const semFuncao = !!naoFeita;
    if (prontas) {
      const fim = el('div', null, 'design-fim');
      fim.id = 'design-fim';
      fim.appendChild(el('p', !semFuncao ? 'Tudo escolhido. As famílias usam estas regras no próximo passo.' :
        naoFeita.tipo === 'observacao' ? 'Tudo escolhido aqui. Ainda falta escrever uma observação, no passo 2.' :
          'Tudo escolhido aqui. Ainda falta função em alguma camada, no passo 2.', 'nota'));
      const ir = botao(semFuncao ? 'Ir para Funções' : 'Ir para Famílias', 'botao botao-primario');
      ir.addEventListener('click', function () {
        if (naoFeita) irPara(naoFeita.ir); else mostrarPasso('pecas');
      });
      fim.appendChild(ir);
      s.appendChild(fim);
    }
    s.scrollTop = rolagem;
    if (marca) {
      const art = s.querySelector('[data-chave="' + marca.chave + '"]');
      const botoes = art ? Array.from(art.querySelectorAll('button')) : [];
      const novo = botoes.find(function (b) { return marcaDoFoco(b) === marca.sel; }) ||
        botoes.find(function (b) { return marcaDoFoco(b, true) === marca.semUsar; });
      if (novo) novo.focus({ preventScroll: true });
    }
    avisoDoDesign();
    marcarDesign();
  }
  /* a marca de um botao do cartao: a regra, o ponto da ancora, o Usar da sugestao ou o topo. Sem o Usar (semUsar), o
     Usar e a celula de mesmo ponto ficam com a mesma marca: o clique no Usar leva o foco a celula escolhida */
  function marcaDoFoco(b, semUsar) {
    return [b.dataset.regra, b.dataset.x, b.dataset.y, b.dataset.topo, semUsar ? '' : b.dataset.usarAncora || ''].join('|');
  }
  /* revisao 0.9.3: o aviso do Design system segue a espera do servidor (sem montar a lista de novo): o texto no alto,
     os cartoes das funcoes do motivo marcados e o "Tudo escolhido" fora da vista enquanto o servidor recusa */
  function avisoDoDesign() {
    const av = document.getElementById('aviso-design');
    if (!av) return;
    const m = esperaDoServidor();
    const aqui = !!(m && m.passo === 'design' && m.codigo !== V.codigos.PASSO_2_INCOMPLETO);
    av.textContent = aqui ? m.texto : '';
    av.hidden = !aqui;
    Array.from(document.querySelectorAll('#resumo-design article.funcao-ds')).forEach(function (a) {
      const v = vistasDoDesign().find(function (x) { return x.chave === a.dataset.chave; });
      const conflito = aqui && !!v && m.funcoes.indexOf(v.funcao) >= 0;
      a.classList.toggle('em-conflito', conflito);
      // revisao da 0.32.0: o cartao fechado em conflito diz para conferir o aviso, e nao "pronta"
      const est = a.querySelector('.funcao-ds-topo .decisao-estado');
      if (est && est.dataset.estado) est.textContent = conflito ? est.dataset.conflito : est.dataset.estado;
    });
    // revisao adversarial 0.9.3 (UX 4): o aviso fica logo acima do cartao em conflito, junto do controle que resolve:
    // o aberto, se estiver em conflito (0.32.0, um cartao aberto por vez), senao o primeiro; a 1024 px, o "Ir para o
    // Design system" mostra os dois juntos (irParaDesign)
    const primeiro = document.querySelector('#resumo-design article.funcao-ds.atual.em-conflito') ||
      document.querySelector('#resumo-design article.funcao-ds.em-conflito');
    if (primeiro && av.nextElementSibling !== primeiro) primeiro.parentNode.insertBefore(av, primeiro);
    const fim = document.getElementById('design-fim');
    if (fim) fim.hidden = aqui;
  }
  /* revisao 0.9.3: o estado novo chegou e nada esta em voo: a espera das Familias, o aviso do Design system e o
     "Faltam" seguem o servidor */
  function redesenharEspera() {
    if (!estado) return;
    atualizarArvore();
    atualizarFaltam();
    avisoDoDesign();
    if (!document.getElementById('passo-pecas').hidden && !(estado.orientacoes || []).length) iniciarPecas(null);
  }
  function marcarDesign() {
    const v = vistasDoDesign().find(function (x) { return x.chave === p2idx.design; });
    if (!v) { marcarNoKv('palco-ds', [], null); return; }
    const raizes = new Map();
    v.camadas.forEach(function (c) { const r = resolver(p2idx.por.get(c)); raizes.set(c, r ? r.raiz : 0); });
    marcarNoKv('palco-ds', v.camadas, designDe(v.chave), raizes);
  }

  /* ---------------------------------------------------------------- composicoes */
  function formatosDoGrupo(g) {
    return g.composicoes.reduce(function (n, c) { return n.concat(c.formatos); }, []);
  }
  function contarFormatos(o) {
    return o.grupos.reduce(function (n, g) { return n + formatosDoGrupo(g).length; }, 0);
  }
  function seloDoGrupo(g) {
    const fs = formatosDoGrupo(g);
    if (g.escala_pura) return 'escala_pura';
    if (fs.some(function (x) { return x.situacao === 'derivado'; })) return 'proposta';
    if (fs.some(function (x) { return x.variantes > 0; })) return 'galeria';
    return 'devolvido';
  }
  function variantesDe(m) { return (m && m.galeria && m.galeria.variantes) || []; }
  /* o que o formato mostra primeiro: a primeira versao da galeria, quando ha, ou o modelo do palco */
  function vistaInicial(m) { const vs = variantesDe(m); return vs.length ? vs[0].palco : m; }
  /* F1 (4.2, 10/12): a versao que o cartao da familia mostra, pela regra do palco (mostrarFormato): a escolhida no
     rascunho; sem ela, a primeira que nao pede ajuste, e so entao a primeira. null sem galeria */
  function versaoDoCartao(g, m) {
    const vs = variantesDe(m);
    if (!vs.length) return null;
    const escolhida = (rascunho.familias[g.id] || {}).versao;
    return vs.find(function (x) { return x.id === escolhida; }) ||
      vs.find(function (x) { return !(x.falhas && x.falhas.length); }) || vs[0];
  }
  /* F1 (4.3): o selo do cartao; a familia confirmada no rascunho leva "Confirmada" */
  function tipoDoCartao(g) {
    const f = rascunho.familias[g.id];
    return f && f.confirmada ? 'confirmada' : seloDoGrupo(g);
  }
  /* os cartoes da orientacao aberta: {gid: {g, mini, selo}} (orientacao) */
  const cartoes = {};
  /* F1 (4.2 e 4.3): o selo e a miniatura de cada cartao seguem o rascunho (a versao escolhida e a confirmacao). A
     miniatura so e desenhada de novo quando a versao muda */
  function pintarCartao(c) {
    // revisao da F1: o cartao que saiu da tela (o passo 3 refeito, a orientacao trocada) sai da lista e nao pede previa
    if (!c.mini.isConnected) { delete cartoes[c.g.id]; return Promise.resolve(null); }
    const tipo = tipoDoCartao(c.g);
    c.selo.textContent = SELOS_CURTOS[tipo];
    c.selo.className = 'selo mini-selo selo-' + tipo;
    // a previa que falhou nao e pedida de novo a cada edicao; ela volta quando a orientacao e montada de novo
    if (c.falhou) return Promise.resolve(null);
    const fs = formatosDoGrupo(c.g);
    return previa(c.g.arquivo_de_edicao || fs[0].id).then(function (m) {
      const v = versaoDoCartao(c.g, m);
      const vid = v ? v.id : '';
      c.mini.classList.remove('carregando');
      if (c.mini.dataset.desenhado === '1' && c.mini.dataset.variante === vid) return null;
      c.mini.dataset.desenhado = '1';
      c.mini.dataset.variante = vid;
      return desenharPalco(c.mini, v ? v.palco : m, { miniatura: true });
    }).catch(function () { c.falhou = true; c.mini.classList.remove('carregando'); });
  }
  function atualizarCartoes() {
    Object.keys(cartoes).forEach(function (gid) { pintarCartao(cartoes[gid]); });
    if (vista.familia && document.querySelector('#variantes [role=tab]')) travarGaleria();
    if (estado) marcarAbas(ultimaFaltam); // T5: a aba conta a confirmacao que a troca de versao tirou
  }
  /* uma caixa com a proporcao do quadro, dentro de largura x altura */
  function caixaMini(no, l, a, largura, altura) {
    const k = Math.min(largura / l, altura / a);
    no.style.width = Math.max(8, l * k) + 'px';
    no.style.height = Math.max(8, a * k) + 'px';
  }
  function onde(fid) {
    for (const o of estado.orientacoes) {
      for (const g of o.grupos) {
        if (formatosDoGrupo(g).some(function (x) { return x.id === fid; })) return { orientacao: o.id, grupo: g.id, formato: fid };
      }
    }
    return null;
  }
  function irParaFormato(fid) {
    mostrarPasso('pecas');
    iniciarPecas(onde(fid));
  }
  function irParaFamilia(gid) {
    mostrarPasso('pecas');
    const o = (estado.orientacoes || []).find(function (x) { return x.grupos.some(function (g) { return g.id === gid; }); });
    if (o) iniciarPecas({ orientacao: o.id, grupo: gid, formato: null });
    atualizarSalvar();
  }
  function selecionar(lista, b) {
    Array.from(lista.querySelectorAll('[role=tab]')).forEach(function (x) {
      x.setAttribute('aria-selected', x === b ? 'true' : 'false');
      x.tabIndex = x === b ? 0 : -1;
    });
  }
  function iniciarPecas(alvo) {
    const no = document.getElementById('orientacoes');
    limpar(no);
    if (!estado.orientacoes.length) {
      document.getElementById('palco').dataset.pronto = '1';
      // sem familia (o passo 3 espera o passo 2): nada de familia antiga no palco
      ['palco', 'cabecalho-familia'].forEach(function (id) { limpar(document.getElementById(id)); });
      ['galeria', 'membros', 'variante-palco', 'barra-edicao', 'editor-texto', 'editor-quebra', 'texto-borda'].forEach(function (id) {
        document.getElementById(id).hidden = true;
      });
      vista.familia = null;
      vista.grupo = null;
      document.getElementById('confirmar-familia').disabled = true;
      const espera = estado.passo_3 && estado.passo_3.aguarda_passo_2;
      document.getElementById('nome-palco').textContent = espera ? estado.passo_3.texto : 'O briefing não tem formato.';
      mostrarEspera(espera ? estado.passo_3.texto : 'O briefing não tem formato.');
      return;
    }
    document.getElementById('passo-pecas').classList.remove('esperando');
    document.getElementById('espera-familias').hidden = true;
    let inicial = null;
    estado.orientacoes.forEach(function (o, i) {
      const b = botao();
      b.setAttribute('role', 'tab');
      b.dataset.id = o.id;
      b.appendChild(document.createTextNode(o.rotulo + ' '));
      b.appendChild(el('span', contarFormatos(o), 'contagem'));
      b.setAttribute('aria-label', o.rotulo + ', ' + plural(contarFormatos(o), 'arquivo', 'arquivos'));
      b.addEventListener('click', function () { selecionar(no, b); orientacao(o, null); });
      no.appendChild(b);
      if ((alvo && alvo.orientacao === o.id) || (!alvo && i === 0)) inicial = [b, o];
    });
    if (!inicial) inicial = [no.firstChild, estado.orientacoes[0]];
    selecionar(no, inicial[0]);
    orientacao(inicial[1], alvo);
  }
  /* 0.9.2 (A1): o passo das familias sem familia nenhuma. O texto do servidor diz por que; a lista mostra o que as
     familias pedem, cada condicao feita ou faltando, pelo que a pagina ja sabe (os formatos do passo 1, o passo 2 e o
     Design system como estao na tela); o botao leva a primeira que falta. Trilho, controles e palco saem */
  function condicoesDasFamilias() {
    const l = estado.lido || { specs: { formatos: [] }, quadros: [] };
    const pend = pendenciasDoPasso2();
    const funcoes = pend.filter(function (x) { return x.ir.passo === 'funcoes'; });
    const design = pend.filter(function (x) { return x.ir.passo === 'design'; });
    // o indeterminado sem observacao tem funcao: o Design system dele ja aparece
    const nObs = funcoes.filter(function (x) { return x.tipo === 'observacao'; }).length;
    const nSem = funcoes.length - nObs;
    const nFormatos = l.specs.formatos.length;
    const lista = [{ nome: 'Formatos com medida em pixels', feito: nFormatos > 0,
      estado: nFormatos ? plural(nFormatos, 'formato no job', 'formatos no job') :
        (l.specs.folhas ? 'As folhas não trazem medida em pixels. Veja Valores de spec, no passo 1.' :
          ESCREVA_OS_FORMATOS),
      botao: l.specs.folhas ? 'Ir para Valores de spec' : 'Escrever os formatos',
      ir: l.specs.folhas ? { passo: 'lido', alvo: 'bloco-specs' } : { passo: 'lido', alvo: 'digitados', foco: 'digitados-campo' } }];
    if ((l.quadros || []).length) {
      const temQuadro = !!p1.quadro || l.quadros.some(function (q) { return q.escolhido; });
      lista.push({ nome: 'Prancheta da peça', feito: temQuadro, estado: temQuadro ? 'Escolhida' : 'Escolha no passo 1 de qual prancheta a peça sai.',
        botao: 'Escolher a prancheta', ir: { passo: 'lido', alvo: 'bloco-quadros' } });
    }
    const partes = [];
    if (nSem) partes.push(nSem === 1 ? '1 camada sem função' : nSem + ' camadas sem função');
    if (nObs) partes.push(nObs === 1 ? '1 observação a escrever' : nObs + ' observações a escrever');
    lista.push({ nome: 'Função de cada camada', feito: !funcoes.length,
      estado: funcoes.length ? partes.join(' e ') + ', no passo 2' : 'Todas as camadas têm função',
      botao: 'Ir para Funções', ir: funcoes.length ? funcoes[0].ir : { passo: 'funcoes' } });
    const nDesign = vistasDoDesign().filter(function (v) { return design.some(function (x) { return x.ir.chave === v.chave; }); }).length;
    lista.push({ nome: 'Tamanho e âncora de cada função', feito: !design.length && !nSem,
      estado: design.length ? (nDesign === 1 ? '1 função sem tamanho ou âncora, no passo 3' : nDesign + ' funções sem tamanho ou âncora, no passo 3') :
        (nSem ? 'Depois das funções, no passo 3' : 'Todas as funções têm tamanho e âncora'),
      botao: 'Ir para o Design system', ir: design.length ? design[0].ir : { passo: 'design' } });
    /* revisao 0.9.3 (paridade com o servidor): a lista toda feita na pagina e o servidor ainda esperando. O item do
       passo do motivo vira "Falta", com o nome curto do motivo; o motivo de outro lugar entra como item proprio. A
       lista nunca fica toda verde junto com a espera */
    const m = esperaDoServidor();
    // o motivo sem passo na tela (a regra de bloco, revisao adversarial 0.9.3, D2) tambem entra, sem botao
    if (m && lista.every(function (c) { return c.feito; })) {
      const nomes = { funcoes: 'Função de cada camada', design: 'Tamanho e âncora de cada função' };
      const botoes = { lido: 'Ir para O que eu li', funcoes: 'Ir para Funções', design: 'Ir para o Design system',
        pecas: 'Ir para Famílias' };
      const ir = irDoMotivo(m);
      const alvo = lista.find(function (c) { return c.nome === nomes[m.passo]; });
      const curto = m.curto || 'O Vapt ainda recusa as escolhas';
      if (alvo) Object.assign(alvo, { feito: false, estado: curto + '. ' + m.texto, botao: botoes[m.passo], ir: ir });
      else lista.push({ nome: 'Conferência do Vapt', feito: false, estado: curto + '. ' + m.texto,
        botao: botoes[m.passo] || 'Ir até lá', ir: ir });
    }
    return lista;
  }
  /* as escolhas salvas e o estado do servidor ainda de outras: o job estava ocupado quando a pagina pediu o estado
     depois da gravacao, e o servidor ficou com o de antes. A pagina pede de novo sozinha, com esperas maiores a cada
     vez, e o botao das Familias pede na hora */
  const ESPERA_SEM_ESTADO_NOVO = 'As suas escolhas estão salvas, e o Vapt ainda não montou as famílias com elas.';
  const ESPERA_TENTA_SOZINHO = 'Ele tenta de novo sozinho em alguns segundos.';
  const ATUALIZAR_AS_FAMILIAS = 'Atualizar as famílias';
  const ESPERA_CLIQUE = 'Clique em ' + ATUALIZAR_AS_FAMILIAS + ' para tentar de novo.';
  function repetirEstado() {
    if (estadoDeNovo.espera_id !== null || estadoDeNovo.vezes >= REPETIR_ESTADO_MS.length) return;
    estadoDeNovo.espera_id = setTimeout(function () {
      estadoDeNovo.espera_id = null;
      estadoDeNovo.vezes += 1;
      // uma escolha nova chegou no meio: a gravacao dela pede o estado, e a espera sai sem a frase de que ele tenta
      // sozinho
      if (paginaParada() || escolhasEmVoo() || rascunhoNaoSalvo() || rascunho.espera_id !== null) {
        redesenharEspera();
        return;
      }
      pedirEstadoDeNovo();
    }, REPETIR_ESTADO_MS[estadoDeNovo.vezes]);
  }
  function pedirEstadoDeNovo() {
    const ir = document.getElementById('espera-ir');
    ir.disabled = true;
    const fim = function () { ir.disabled = false; atualizarSalvar(); redesenharEspera(); };
    return refazerPasso3().then(fim, fim);
  }
  function mostrarEspera(texto) {
    document.getElementById('passo-pecas').classList.add('esperando');
    const caixa = document.getElementById('espera-familias');
    caixa.hidden = false;
    document.getElementById('espera-texto').textContent = texto;
    const ol = document.getElementById('espera-checklist');
    limpar(ol);
    const lista = condicoesDasFamilias();
    lista.forEach(function (c, i) {
      const li = el('li', null, 'espera-item ' + (c.feito ? 'feito' : 'falta'));
      const marca = el('span', c.feito ? '✓' : String(i + 1), 'espera-marca');
      marca.setAttribute('aria-hidden', 'true');
      li.appendChild(marca);
      const t = el('span', null, 'espera-item-textos');
      t.appendChild(el('span', c.nome, 'espera-item-nome'));
      t.appendChild(el('span', (c.feito ? 'Feito. ' : 'Falta. ') + c.estado, 'espera-item-estado'));
      li.appendChild(t);
      ol.appendChild(li);
    });
    const ir = document.getElementById('espera-ir');
    const primeira = lista.find(function (c) { return !c.feito; });
    // revisao adversarial 0.9.3 (D1): a ultima escolha nao gravou; o servidor nao a viu, e as familias esperam por ela
    // F8 (T4): a falha mora no selo do rodape; aqui fica so o que as familias esperam. O motivo do servidor (o PSD
    // relido) fica, porque diz o que fazer
    if (rascunhoNaoSalvo()) {
      document.getElementById('espera-texto').textContent = rascunho.falha ? RASCUNHO_NAO_SALVO + ' ' + rascunho.falha +
        ' As famílias aparecem aqui depois que ela for salva.' : DICA_ESPERA_SALVAR;
    }
    // o item sem lugar na tela (a regra de bloco, D2) fica sem botao: o texto diz que o Claude resolve
    ir.hidden = !(primeira && primeira.ir);
    if (primeira) {
      if (primeira.ir) {
        ir.textContent = primeira.botao;
        ir.onclick = function () { irPara(primeira.ir); };
      }
    } else if (!paginaParada() && !rascunhoNaoSalvo() && (escolhasEmVoo() || rascunho.espera_id !== null)) {
      // tudo feito na tela e o rascunho ainda gravando: as familias chegam sozinhas quando ele grava
      ir.hidden = true;
      document.getElementById('espera-texto').textContent = 'Tudo pronto. As famílias aparecem aqui assim que as suas escolhas forem salvas.';
    } else if (!paginaParada() && !rascunhoNaoSalvo()) {
      // as escolhas estao salvas, e o estado do servidor ainda e de outras (o job ocupado o deixou como estava): a
      // pagina pede o estado de novo sozinha, e o botao pede na hora
      repetirEstado();
      document.getElementById('espera-texto').textContent = ESPERA_SEM_ESTADO_NOVO + ' ' +
        (estadoDeNovo.espera_id !== null ? ESPERA_TENTA_SOZINHO : ESPERA_CLIQUE);
      ir.hidden = false;
      ir.textContent = ATUALIZAR_AS_FAMILIAS;
      ir.onclick = function () { pedirEstadoDeNovo(); };
    } else if (!rascunhoNaoSalvo()) {
      // tudo feito e o Vapt ainda recusa: o texto do servidor diz o motivo concreto, e o botao leva ao passo dele
      // (revisao do 0.9.2: o botao ficava escondido, e o DA sem saida); sem passo na tela, sem botao
      const passo = estado.passo_3 && estado.passo_3.ir;
      const destino = passo === 'design' ? 'design' : 'funcoes';
      ir.hidden = !passo;
      ir.textContent = destino === 'design' ? 'Ir para o Design system' : 'Ir para Funções';
      ir.onclick = function () { mostrarPasso(destino); };
    }
  }
  function orientacao(o, alvo) {
    const no = document.getElementById('composicoes');
    limpar(no);
    Object.keys(cartoes).forEach(function (k) { delete cartoes[k]; });
    const baixa = window.innerHeight <= 800;
    let inicial = null;
    o.grupos.forEach(function (g, i) {
      const fs = formatosDoGrupo(g);
      const medidas = g.composicoes.map(function (c) { return dimensao(c.largura, c.altura); });
      const b = botao(null, 'miniatura');
      b.setAttribute('role', 'tab');
      b.dataset.grupo = g.id;
      b.setAttribute('aria-label', 'Família ' + medidas.join(' e ') + ', ' + plural(fs.length, 'arquivo', 'arquivos'));
      b.style.animationDelay = (i * 45) + 'ms';
      const quadro = el('div', null, 'mini-quadro');
      const mini = el('div', null, 'mini-palco carregando');
      const c0 = g.composicoes[0];
      const altura = baixa ? MINI.baixa : MINI.altura;
      caixaMini(mini, c0.largura, c0.altura, MINI.largura - 24, altura - 20);
      quadro.appendChild(mini);
      b.appendChild(quadro);
      const linha = el('div', null, 'mini-texto');
      linha.appendChild(el('span', medidas.join(', '), 'mini-medidas'));
      linha.appendChild(el('span', plural(fs.length, 'arquivo', 'arquivos'), 'mini-arquivos'));
      b.appendChild(linha);
      const selo = el('span', null, 'selo mini-selo');
      b.appendChild(selo);
      b.dataset.rotulo = b.getAttribute('aria-label');
      marcarMudou(b, g);
      b.addEventListener('click', function () { selecionar(no, b); grupo(g, null); });
      no.appendChild(b);
      cartoes[g.id] = { g: g, mini: mini, selo: selo };
      pintarCartao(cartoes[g.id]);
      if ((alvo && alvo.grupo === g.id) || (!alvo && i === 0)) inicial = [b, g];
    });
    if (!inicial && o.grupos.length) inicial = [no.firstChild, o.grupos[0]];
    if (inicial) {
      selecionar(no, inicial[0]);
      grupo(inicial[1], alvo);
    }
  }
  /* a familia que ganhou ou perdeu formatos desde que o DA mexeu nela: a marca curta na aba e, na familia aberta, a
     frase inteira acima do palco; a marca e a frase saem quando o servidor deixa de mandar o aviso (a familia
     confirmada) */
  function marcarMudou(b, g) {
    b.classList.toggle('mudou', !!g.aviso);
    b.setAttribute('aria-label', b.dataset.rotulo + (g.aviso ? '. ' + MINI_MUDOU : ''));
    const velha = b.querySelector('.mini-mudou');
    if (velha) velha.remove();
    if (g.aviso) b.appendChild(el('span', MINI_MUDOU, 'mini-mudou'));
  }
  /* a frase da familia acima do palco: a que mudou de formatos, a do arquivo de edicao que saiu dela (reconfirmar, do
     servidor) e a do layout mudado */
  function mostrarAvisoDaFamilia(g) {
    const aviso = document.getElementById('aviso-familia');
    const texto = [g.aviso || '', g.reconfirmar || '', avisoDoLayoutMudado(g.id)].filter(Boolean).join(' ');
    aviso.textContent = texto;
    aviso.hidden = !texto;
  }
  /* revisao da 0.10.0: a familia que perdeu a confirmacao no "Salvar e seguir" porque o layout de um arquivo saiu
     diferente do confirmado (layout_mudou, gravado pelo servidor) diz quais arquivos foram, ate o DA confirmar de novo */
  function avisoDoLayoutMudado(gid) {
    const f = (rascunho.familias || {})[gid];
    const fs = (f && !f.confirmada && f.layout_mudou) || [];
    if (!fs.length) return '';
    const nomes_ = fs.map(nomeDoArquivo);
    return (nomes_.length === 1 ? 'O layout do ' + nomes_[0] : 'O layout dos arquivos ' + listaDeNomes(nomes_)) +
      ' ficou diferente do que você confirmou. Confira os arquivos e confirme a família de novo.';
  }
  /* o estado novo com as mesmas familias e so outra frase em alguma: a frase muda no lugar, sem redesenhar o passo 3
     nem tirar o DA da familia em que ele esta */
  function trocarAvisos(orientacoes) {
    const novos = {};
    const reconfirmar = {};
    orientacoes.forEach(function (o) {
      o.grupos.forEach(function (g) { novos[g.id] = g.aviso || ''; reconfirmar[g.id] = g.reconfirmar || ''; });
    });
    const lista = document.getElementById('composicoes');
    (estado.orientacoes || []).forEach(function (o) {
      o.grupos.forEach(function (g) {
        g.aviso = novos[g.id] || '';
        g.reconfirmar = reconfirmar[g.id] || '';
        const b = lista.querySelector('[data-grupo="' + g.id + '"]');
        if (b) marcarMudou(b, g);
        if (vista.familia === g.id) mostrarAvisoDaFamilia(g);
      });
    });
  }
  /* ------------------------------------------------ o arquivo de edicao da familia (decisao 199; 0.10.0)
     Cada familia tem um arquivo de edicao, o unico que vai ao palco e aceita edicao; os outros aparecem na faixa "Como
     fica em cada arquivo", so para ver, e seguem o layout aprovado nele. A escolha e do servidor (o gravado no
     rascunho, senao o maior em pe), e so os atos da janela a trocam */
  function arquivoDeEdicao(g) {
    const grupo_ = g || vista.grupo;
    if (!grupo_) return null;
    return grupo_.arquivo_de_edicao || formatosDoGrupo(grupo_)[0].id;
  }
  function noArquivoDeEdicao() { return !!vista.grupo && vista.formato === arquivoDeEdicao(); }
  function formatoDaFamilia(fid) {
    return vista.grupo ? formatosDoGrupo(vista.grupo).find(function (x) { return x.id === fid; }) || null : null;
  }
  /* o arquivo girado aparece em pe, como o publico ve, com a etiqueta do giro (nº139 e nº180: o giro e da entrega).
     Revisao da 0.10.0: a etiqueta usa a mesma frase do passo 5, com o sentido do giro ("girado 270 graus") */
  function grausDoGiro(x) { return x ? ((x.rotacao_graus || 0) % 360 + 360) % 360 : 0; }
  function etiquetaDoGiro(x) {
    const g = grausDoGiro(x);
    return g ? 'girado ' + g + ' graus na entrega' : '';
  }
  /* revisao da 0.10.0: o nome do arquivo para o DA, como o passo 5 e o cartao da familia o dizem: a medida da entrega
     (o servidor manda em x.nome, com o id so quando duas medidas sao iguais) e o giro. O id interno fica so nos
     data-atributos */
  function medidaDoArquivo(x, fid) { return x ? (x.nome || dimensao(x.largura, x.altura)) : fid; }
  /* F3 da critica de 10/12 (4.5): o botao da janela de confirmar diz o que confirma; sem a previa, o do servidor */
  function simDaFamilia(padrao) {
    const r = previaDaJanela();
    if (!r) return padrao;
    return r.membros.length === 1 ? 'Confirmar a família ' + nomeDoArquivo(r.membros[0].formato) :
      'Confirmar os ' + r.membros.length + ' arquivos';
  }
  function nomeDoArquivo(fid) {
    const x = formatoDaFamilia(fid) || formatoDoJob(fid);
    // x.nome (estado.nomes_dos_arquivos) ja traz o giro; so a medida montada aqui ganha o giro
    if (x && x.nome) return x.nome;
    const g = grausDoGiro(x);
    return medidaDoArquivo(x, fid) + (g ? ' girado ' + g + ' graus' : '');
  }
  function formatoDoJob(fid) {
    let achado = null;
    ((estado && estado.orientacoes) || []).forEach(function (o) {
      o.grupos.forEach(function (g) {
        formatosDoGrupo(g).forEach(function (x) { if (x.id === fid) achado = x; });
      });
    });
    return achado;
  }
  function plural0100(n) { return n === 1 ? 'O outro arquivo segue este layout.' : 'Os outros ' + n + ' arquivos seguem este layout.'; }
  function familiaSemEdicao(gid) {
    const f = rascunho.familias[gid];
    return !(f && ((f.edicoes && f.edicoes.length) || (f.quebras && f.quebras.length)));
  }
  function montarCabecalho(g) {
    const no = document.getElementById('cabecalho-familia');
    limpar(no);
    const fs = formatosDoGrupo(g);
    const ref = arquivoDeEdicao(g);
    const x = fs.find(function (f) { return f.id === ref; });
    const texto = el('p', null, 'cabecalho-texto');
    texto.appendChild(document.createTextNode('Você edita o '));
    const nome = el('strong', medidaDoArquivo(x, ref), 'cabecalho-arquivo');
    nome.dataset.formato = ref;
    texto.appendChild(nome);
    texto.appendChild(document.createTextNode('.' + (fs.length > 1 ? ' ' + plural0100(fs.length - 1) : '')));
    no.appendChild(texto);
    const giro = etiquetaDoGiro(x);
    if (giro) no.appendChild(el('span', giro, 'etiqueta-giro'));
    if (g.separado_por_tamanho) {
      // decisao 208 (revisao da 163): a regra do tamanho separou este grupo do maior; a frase diz de onde e quanto o
      // conteudo copiado ficaria, e o mesmo "Juntar de volta" o devolve (a regra nao separa de novo)
      no.appendChild(el('span', fraseDoTamanho(g.separado_por_tamanho), 'cabecalho-nota'));
      no.appendChild(botaoAto('Juntar de volta', 'familia_juntar', { familia: g.id }, 'botao botao-vista'));
    } else if (g.separado_de) {
      no.appendChild(el('span', 'Este arquivo saiu de outra família e tem o layout próprio.', 'cabecalho-nota'));
      no.appendChild(botaoAto('Juntar de volta', 'familia_juntar', { familia: g.id }, 'botao botao-vista'));
    }
    const copia = vista.familia === g.id ? copiaValendo() : copiaDa(g.id);
    if (copia) no.appendChild(el('span', notaCopiado(nomeDoArquivo(copia.arquivo)), 'cabecalho-nota nota-copiado'));
    montarTrocar(g, no);
    montarCopiar(g, no);
  }
  /* decisao 215: a copia gravada na familia (as edicoes 'caixa' do ato e o copiado_de do servidor), ou null */
  function copiaDa(gid) {
    const f = rascunho.familias[gid];
    if (!(f && f.copiado_de && (f.edicoes || []).some(function (e) { return e.acao === 'caixa'; }))) return null;
    return f.copiado_de;
  }
  /* a copia que vale no palco da familia aberta: a previa diz quando ela ficou sem efeito (o arquivo de edicao ou a
     medida mudou), e entao as versoes do Vapt voltam a valer */
  function copiaValendo() {
    const c = copiaDa(vista.familia);
    return c && !(ed.previa && ed.previa.copia_sem_efeito) ? c : null;
  }
  /* ---------------------------------------------------------------- decisao 219 (caminho C)
     Os apagados de uma familia confirmada viram oferta nas outras: um bloco abaixo dos cartoes, "Do que voce ja
     confirmou", uma oferta por familia de origem, com a miniatura do cartao do palco sem os elementos, a frase com os
     nomes do palco e o botao "Apagar aqui tambem". O clique grava apagados comuns, como se o DA tivesse apagado a mao;
     a galeria, os ids das versoes e os arquivos do job nao mudam. Nada e automatico. As funcoes que viajam vem da
     tabela (vapt/vocabulario/funcoes_de_camada.py QUE_VIAJAM) */
  const FUNCOES_QUE_VIAJAM = V.funcoes_que_viajam;
  const OFERTAS_TITULO = 'Do que você já confirmou';
  // F8 (sobra d): a nota concorda com um elemento ou com varios
  const OFERTA_NOTA = 'Saem de todos os arquivos desta família.';
  const OFERTA_NOTA_UM = 'Sai de todos os arquivos desta família.';
  const OFERTA_BOTAO = 'Apagar aqui também';
  // as familias que esta pagina confirmou pelo ato (o ato so rele o rascunho, e estado.confirmadas e da montagem)
  const confirmadasNaPagina = new Set();
  const ofertasNaTela = { chave: null };
  function grupoDoEstado(gid) {
    for (const o of ((estado && estado.orientacoes) || [])) {
      for (const g of o.grupos) { if (g.id === gid) return { orientacao: o.id, grupo: g }; }
    }
    return null;
  }
  /* a familia fora da oferta, como origem e como destino (a regra da copia, Editor.fora_da_copia); sem o campo, fora */
  function foraDoC(gid) {
    const x = grupoDoEstado(gid);
    return !x || x.grupo.fora_do_c !== false;
  }
  /* a proporcao do arquivo de edicao da familia, em pe como o publico ve (a composicao, nunca o giro da entrega) */
  function proporcaoDa(gid) {
    const x = grupoDoEstado(gid);
    if (!x) return null;
    const ref = arquivoDeEdicao(x.grupo);
    const c = x.grupo.composicoes.find(function (y) { return y.formatos.some(function (f) { return f.id === ref; }); });
    return c && c.largura && c.altura ? c.largura / c.altura : null;
  }
  /* a origem conta so confirmada no rascunho e pelo servidor (estado.confirmadas), ou confirmada nesta pagina pelo
     ato; sincronizarConfirmacoes ja tira da pagina a confirmacao que o servidor tirou */
  function origemConfirmada(gid) {
    const f = rascunho.familias[gid];
    if (!(f && f.confirmada)) return false;
    return confirmadasNaPagina.has(gid) || ((estado && estado.confirmadas) || []).indexOf(gid) >= 0;
  }
  /* recebe a familia aberta no arquivo de edicao, com galeria, sem edicao, sem quebra, sem confirmacao e sem copia.
     So escolher um cartao nao e edicao */
  function recebeOferta(gid, vs) {
    if (!escrita || !gid || gid !== vista.familia || !noArquivoDeEdicao() || !(vs && vs.length)) return false;
    const f = rascunho.familias[gid] || {};
    return !f.confirmada && !(f.edicoes || []).length && !(f.quebras || []).length && !copiaDa(gid) && !foraDoC(gid);
  }
  /* as ofertas para a familia gid sobre o palco do cartao (sem efeito colateral): [{origens: [{familia, arquivo}],
     ids, nomes}], uma por conjunto de elementos, na ordem: a mesma orientacao, a proporcao mais perto, a confirmada
     por ultimo. Entram so os apagar do DA que o palco ainda mostra (o palco da versao ja vem sem os tirados) e cujas
     funcoes viajam */
  function ofertasDeApagados(gid, palco) {
    if (!palco) return [];
    const noPalco = {};
    (palco.elementos || []).forEach(function (e) { noPalco[e.id] = e; });
    const xd = grupoDoEstado(gid);
    const rd = proporcaoDa(gid);
    const origens = [];
    Object.keys(rascunho.familias).forEach(function (o) {
      if (o === gid || !origemConfirmada(o) || foraDoC(o)) return;
      const ids = [];
      (rascunho.familias[o].edicoes || []).forEach(function (e) {
        const x = e.acao === 'apagar' ? noPalco[e.elemento] : null;
        if (x && ids.indexOf(x.id) < 0 && FUNCOES_QUE_VIAJAM.indexOf(x.funcao) >= 0) ids.push(x.id);
      });
      if (!ids.length) return;
      const xo = grupoDoEstado(o);
      const ro = proporcaoDa(o);
      const em = Date.parse(((rascunho.familias[o].confirmacao) || {}).em || '') || 0;
      origens.push({ familia: o, arquivo: arquivoDeEdicao(xo.grupo), ids: ids,
        chave: [xd && xd.orientacao === xo.orientacao ? 0 : 1, rd && ro ? Math.abs(Math.log(rd / ro)) : Infinity, -em, o] });
    });
    origens.sort(function (a, b) {
      for (let i = 0; i < a.chave.length; i++) {
        if (a.chave[i] < b.chave[i]) return -1;
        if (a.chave[i] > b.chave[i]) return 1;
      }
      return 0;
    });
    const porConjunto = {};
    const saida = [];
    origens.forEach(function (o) {
      const k = o.ids.slice().sort().join(' ');
      if (!porConjunto[k]) {
        porConjunto[k] = { origens: [], ids: o.ids, nomes: o.ids.map(function (id) { return nomeCurto(noPalco[id]); }) };
        saida.push(porConjunto[k]);
      }
      porConjunto[k].origens.push({ familia: o.familia, arquivo: o.arquivo });
    });
    return saida;
  }
  /* "a, b e c" */
  function listaComE(xs) {
    return xs.length < 2 ? xs.join('') : xs.slice(0, -1).join(', ') + ' e ' + xs[xs.length - 1];
  }
  function ondeApagou(oferta) {
    return listaComE(oferta.origens.map(function (o) { return 'no ' + nomeDoArquivo(o.arquivo); }));
  }
  function fraseDaOferta(oferta) {
    const onde = ondeApagou(oferta);
    return 'N' + onde.slice(1) + ', você apagou ' + listaComE(oferta.nomes) + '.';
  }
  function fraseDoAceite(oferta) {
    return (oferta.ids.length === 1 ? 'Saiu ' : 'Saíram ') + listaComE(oferta.nomes) + ', como ' + ondeApagou(oferta) +
      '. Desfazer traz de volta.';
  }
  function palcoSem(m, ids) {
    return Object.assign({}, m, {
      elementos: m.elementos.filter(function (e) { return ids.indexOf(e.id) < 0; }),
      pecas: m.pecas.filter(function (p) { return ids.indexOf(p.elemento) < 0; })
    });
  }
  /* o cartao que esta no palco: o escolhido, senao o primeiro sem falha, senao o primeiro (como mostrarFormato) */
  function cartaoDoPalco(vs) {
    return vs.find(function (x) { return x.id === vista.variante; }) ||
      vs.find(function (x) { return !(x.falhas && x.falhas.length); }) || vs[0] || null;
  }
  function blocoDasOfertas() {
    let no = document.getElementById('ofertas');
    if (!no) {
      no = el('section', null, 'ofertas');
      no.id = 'ofertas';
      no.setAttribute('aria-labelledby', 't-ofertas');
      no.hidden = true;
      document.getElementById('galeria').appendChild(no);
    }
    return no;
  }
  /* o bloco das ofertas da familia aberta, refeito so quando o que ele mostra muda. Ele vale so com a previa do arquivo
     aberto (vista.modeloDe): na troca de familia, vista.formato muda na hora e vista.modelo so quando a previa nova
     chega, e no meio o bloco some, para nao oferecer a galeria da familia de antes */
  function montarOfertas() {
    const no = blocoDasOfertas();
    const vs = vista.modelo && vista.modeloDe === vista.formato && vista.formato === arquivoDeEdicao()
      ? variantesDe(vista.modelo) : [];
    const v = recebeOferta(vista.familia, vs) ? cartaoDoPalco(vs) : null;
    const lista = v ? ofertasDeApagados(vista.familia, v.palco) : [];
    const chave = JSON.stringify([vista.familia, v ? v.id : null, lista.map(function (o) {
      return [o.origens, o.ids, o.nomes];
    })]);
    if (chave === ofertasNaTela.chave) return;
    ofertasNaTela.chave = chave;
    limpar(no);
    no.hidden = !lista.length;
    if (!lista.length) return;
    no.appendChild(el('h3', OFERTAS_TITULO, 'ofertas-titulo')).id = 't-ofertas';
    lista.forEach(function (oferta) {
      // a familia e o cartao de onde a oferta saiu: o clique so vale neles (aceitarOferta)
      oferta.familia = vista.familia;
      oferta.formato = vista.formato;
      oferta.cartao = v.id;
      const item = el('div', null, 'oferta');
      item.dataset.origens = oferta.origens.map(function (o) { return o.familia; }).join(' ');
      item.dataset.elementos = oferta.ids.join(' ');
      const quadro = el('div', null, 'var-quadro oferta-quadro');
      const mini = el('div', null, 'mini-palco');
      const semEles = palcoSem(v.palco, oferta.ids);
      caixaMiniVariante(mini, semEles);
      quadro.appendChild(mini);
      item.appendChild(quadro);
      const texto = el('div', null, 'oferta-texto');
      texto.appendChild(el('p', fraseDaOferta(oferta), 'oferta-frase'));
      texto.appendChild(el('p', oferta.ids.length === 1 ? OFERTA_NOTA_UM : OFERTA_NOTA, 'oferta-nota'));
      const b = botao(OFERTA_BOTAO, 'botao botao-vista oferta-botao');
      b.addEventListener('click', function () { aceitarOferta(oferta); });
      texto.appendChild(b);
      item.appendChild(texto);
      no.appendChild(item);
      desenharPalco(mini, semEles, { miniatura: true });
    });
  }
  /* o clique: os apagar de uma vez, numa gravacao e numa previa so (como N apagar a mao, sem gravar N vezes). A versao
     do palco fica gravada, tambem na familia que so olhou o cartao */
  /* o bloco refeito tira do DOM o botao que tinha o foco: o teclado volta ao cartao escolhido da galeria (o tabindex
     da lista), senao a linha da mensagem, para nao cair no inicio da pagina */
  function devolverFocoDaOferta(tinha) {
    if (!tinha || (document.activeElement && document.activeElement !== document.body &&
      document.activeElement.isConnected)) return;
    const cartao = document.querySelector('#variantes [role=tab][aria-selected=true]');
    if (cartao && !document.getElementById('galeria').hidden) { cartao.focus({ preventScroll: true }); return; }
    const msg = document.getElementById('ed-mensagem');
    msg.tabIndex = -1;
    msg.focus({ preventScroll: true });
  }
  function aceitarOferta(oferta) {
    if (!editavel()) return null;
    if (!noArquivoDeEdicao()) { mensagem(NAO_EDITA_AQUI, true); return null; }
    const tinhaFoco = document.getElementById('ofertas').contains(document.activeElement);
    // a oferta ainda vale na familia como ela esta agora (nada mudou desde o desenho do bloco): a mesma familia, o
    // mesmo arquivo com a previa dele ja na tela e o mesmo cartao. Na troca de familia, o bloco da de antes pode
    // continuar na tela ate a previa nova chegar; o clique nele nao grava nada
    const atual = oferta.familia === vista.familia && oferta.formato === vista.formato &&
      vista.modeloDe === vista.formato;
    const vs = atual ? variantesDe(vista.modelo) : [];
    const v = recebeOferta(vista.familia, vs) ? cartaoDoPalco(vs) : null;
    const k = JSON.stringify(oferta.ids);
    if (!v || v.id !== oferta.cartao ||
      !ofertasDeApagados(vista.familia, v.palco).some(function (o) { return JSON.stringify(o.ids) === k; })) {
      montarOfertas();
      devolverFocoDaOferta(tinhaFoco);
      return null;
    }
    const f = familiaAtual();
    ed.selecionado = null;
    ed.selecao = [];
    fecharControle();
    oferta.ids.forEach(function (id) {
      f.edicoes.push({ elemento: id, acao: 'apagar' });
      contarNoCronometro('edicoes');
    });
    if (temGaleria()) f.versao = versaoDaFamilia() || v.id;
    tirarConfirmacao(f);
    marcarBordaNoPalco();
    mostrarBorda();
    mensagem(fraseDoAceite(oferta));
    mudouRascunho();
    atualizarBotaoFamilia();
    devolverFocoDaOferta(tinhaFoco);
    return pedirPrevia();
  }
  /* "Copiar layout de outra familia" (decisao 215), no molde do "Trocar arquivo de edicao": um botao por familia da
     mesma orientacao que o servidor oferece (copiar_de), pelo nome do arquivo de edicao dela, sem porcentagem. A janela
     do servidor diz o que acontece e quanto o conteudo muda */
  function montarCopiar(g, no) {
    const origens = g.copiar_de || [];
    if (!origens.length || !escrita) return;
    const d = el('details', null, 'copiar-layout');
    d.appendChild(el('summary', 'Copiar layout de outra família', 'botao botao-vista'));
    const caixa = el('div', null, 'trocar-lista copiar-lista');
    caixa.appendChild(el('p', COPIAR_NOTA, 'nota'));
    origens.forEach(function (o) {
      const b = botaoAto(null, 'familia_copiar', { familia: g.id, de: o.familia }, 'botao botao-vista trocar-opcao');
      b.dataset.formato = o.arquivo;
      b.appendChild(el('span', 'Copiar do ' + nomeDoArquivo(o.arquivo), 'trocar-nome'));
      caixa.appendChild(b);
    });
    d.appendChild(caixa);
    no.appendChild(d);
  }
  /* a frase do motivo (decisao 208): o arquivo de referencia pelo nome que o DA ve (a medida da entrega e o giro,
     nunca a medida em pe da composicao) e o percentual inteiro da copia; com mais de um arquivo no grupo, a faixa do
     menor ao arquivo de edicao. A janela do "Juntar de volta" diz o mesmo (atos.quanto_do_tamanho) */
  function fraseDoTamanho(t) {
    const maior = Math.round(t.escala * 100);
    const menor = Math.round((typeof t.escala_menor === 'number' ? t.escala_menor : t.escala) * 100);
    const quanto = menor === maior ? 'com ' + maior + '% do tamanho' : 'entre ' + menor + '% e ' + maior + '% do tamanho';
    const de = t.arquivo && formatoDoJob(t.arquivo) ? nomeDoArquivo(t.arquivo) : t.de;
    return 'O Vapt separou este grupo do ' + de + ': copiado, o conteúdo ficaria ' + quanto + '.';
  }
  /* "Trocar arquivo de edicao" (decisao 199, 1; resposta 2 do Duda): so na familia sem edicao, com um clique por
     arquivo; a janela do servidor confirma. Com edicao, o botao some e o title diz por que */
  function montarTrocar(g, no) {
    const fs = formatosDoGrupo(g);
    const ref = arquivoDeEdicao(g);
    if (fs.length < 2 || !escrita) return;
    const d = el('details', null, 'trocar-arquivo');
    const s = el('summary', 'Trocar arquivo de edição', 'botao botao-vista');
    d.appendChild(s);
    const caixa = el('div', null, 'trocar-lista');
    if (!familiaSemEdicao(g.id)) {
      s.setAttribute('aria-disabled', 'true');
      s.title = 'Só dá para trocar o arquivo de edição antes de editar a família. Desfaça as edições para trocar.';
      caixa.appendChild(el('p', s.title, 'nota'));
    } else {
      caixa.appendChild(el('p', 'Escolha o arquivo em que você quer editar esta família.', 'nota'));
      fs.forEach(function (x) {
        if (x.id === ref) return;
        const b = botaoAto(null, 'familia_arquivo', { familia: g.id, arquivo: x.id }, 'botao botao-vista trocar-opcao');
        b.dataset.formato = x.id;
        b.appendChild(el('span', medidaDoArquivo(x, x.id), 'trocar-nome'));
        const giro = etiquetaDoGiro(x);
        if (giro) b.appendChild(el('span', giro, 'etiqueta-giro'));
        caixa.appendChild(b);
      });
    }
    d.appendChild(caixa);
    no.appendChild(d);
  }
  function grupo(g, alvo) {
    // F8 (sobra b): a frase embaixo da barra e da familia de antes; a remontagem da mesma familia a deixa
    if (vista.familia !== g.id) {
      mensagem('');
      /* revisao da 0.38.0: a previa em voo e da familia de antes. Ela fica de fora, como em abrirAtoDaEstrutura: com o
         palco da familia nova em falha, ela traria de volta os cartoes e a barra de outra familia */
      ++ed.pedido;
      if (raiz.dataset.previa === 'pedindo') raiz.dataset.previa = '';
    }
    montarCabecalho(g);
    // decisao 199: a familia abre sempre no arquivo de edicao; os outros arquivos ficam na faixa, so para ver
    const fid = arquivoDeEdicao(g);
    // cada familia abre na versao do rascunho ou, sem ela, na primeira versao limpa
    vista.familia = g.id;
    vista.grupo = g;
    marcarFaixa();
    vista.variante = (rascunho.familias[g.id] || {}).versao || null;
    // o id da familia segue os formatos dela; quando eles mudaram, a frase do servidor diz o que entrou ou saiu
    mostrarAvisoDaFamilia(g);
    ed.previa = null;
    seguraSemPrevia();
    ed.selecionado = null;
    ed.selecao = [];
    fecharEditorTexto();
    fecharControle();
    mostrarBorda();
    mostrarFormato(fid);
  }
  function mostrarSelo(texto, tipo) {
    const selo = document.getElementById('selo-palco');
    selo.textContent = texto;
    // F7 (4.10): o selo pode ser cortado com reticencias; o texto inteiro fica no title
    if (texto) selo.title = texto; else selo.removeAttribute('title');
    selo.className = 'selo selo-' + tipo;
  }
  /* F1 (4.4, 10/12): a faixa no meio do palco enquanto a previa nao chega: diz o que esta montando, avisa quando demora e,
     se a previa nao vem, oferece tentar de novo. O desenho do palco (desenharPalco, limpar) a tira */
  const ESPERA_LONGA_MS = 5000;
  let esperaLonga = null;
  function faixaDeEspera(area, fid, tipo) {
    let f = document.getElementById('espera-palco');
    if (!f || f.parentNode !== area) {
      if (f) f.remove();
      f = el('div', null, 'espera-palco');
      f.id = 'espera-palco';
      f.setAttribute('role', 'status');
      f.appendChild(el('p', null, 'espera-palco-texto'));
      const b = botao('Tentar de novo', 'botao');
      b.id = 'espera-palco-tentar';
      // revisao da F1: o botao tenta o arquivo da faixa de agora (f.dataset.formato), e nao o de quando ela nasceu
      b.addEventListener('click', function () {
        mostrarFormato(f.dataset.formato).then(function () {
          // o botao saiu com a faixa: o foco vai ao primeiro elemento do palco
          const palco = document.getElementById('palco');
          const alvo = palco.dataset.pronto === '1' ? palco.querySelector('.rotulo[tabindex]') : null;
          if (alvo) alvo.focus({ preventScroll: true });
        });
      });
      f.appendChild(b);
      area.appendChild(f);
    }
    f.hidden = false;
    f.dataset.tipo = tipo;
    f.dataset.formato = fid;
    const nome = nomeDoArquivo(fid);
    f.querySelector('.espera-palco-texto').textContent = tipo === 'erro' ? 'A prévia não veio.' :
      (tipo === 'longa' ? 'Ainda montando. Você pode abrir outra família enquanto isso.' : 'Montando a prévia do ' + nome + '.');
    f.querySelector('#espera-palco-tentar').hidden = tipo !== 'erro';
  }
  function mostrarFormato(fid) {
    const area = document.getElementById('palco');
    area.dataset.pronto = '';
    area.dataset.formato = fid;
    vista.formato = fid;
    // F1 (4.4): o nome da peca no topo desde o clique, e a faixa ate a previa chegar
    const nomeAntes = document.getElementById('nome-palco');
    nomeAntes.textContent = nomeDoArquivo(fid);
    nomeAntes.dataset.formato = fid;
    // revisao da F7: o selo da familia de antes sai junto com o nome dela; a confirmada ja mostra o dela, e as outras
    // ficam sem selo ate a previa chegar (sem ela, nenhum selo e melhor que o de outra familia)
    if (familiaConfirmada()) mostrarSelo(SELO_CONFIRMADA, 'confirmada'); else mostrarSelo('', 'neutro');
    // revisao da F1: o desenho de antes fica apagado, o palco volta ao topo (a faixa fica na vista) e o tempo da
    // espera longa e so o desta chamada
    area.classList.add('montando');
    area.scrollTop = 0;
    area.scrollLeft = 0;
    faixaDeEspera(area, fid, 'montando');
    clearTimeout(esperaLonga);
    esperaLonga = setTimeout(function () {
      if (vista.formato === fid && area.dataset.pronto === '' && document.getElementById('espera-palco')) {
        faixaDeEspera(area, fid, 'longa');
      }
    }, ESPERA_LONGA_MS);
    // decisao 219: ate a previa de fid chegar, vista.modelo ainda e o do arquivo de antes; o bloco das ofertas some
    vista.modeloDe = null;
    montarOfertas();
    // revisao da 0.38.0: o "Confirmar família" deixa a familia de antes ja no clique (botaoDaFamilia)
    if (vista.familia) botaoDaFamilia();
    vista.k = null;
    ed.kDaEdicao = null;
    return previa(fid).then(function (m) {
      if (vista.formato !== fid) return null;
      vista.modelo = m;
      vista.modeloDe = fid;
      // revisao da 0.10.0: o nome do arquivo para o DA (a medida e o giro); o id fica so no data-atributo
      const nomePalco = document.getElementById('nome-palco');
      nomePalco.textContent = nomeDoArquivo(fid);
      nomePalco.dataset.formato = fid;
      const dv = document.getElementById('devolucao');
      dv.hidden = !m.devolucao;
      dv.textContent = m.devolucao ? (m.devolucao.texto || 'O Vapt ainda não chegou a uma proposta para este formato.') : '';
      const vs = variantesDe(m);
      // com versoes, o motivo vai ao topo da galeria e a faixa da devolucao sai de cima do palco
      dv.hidden = !m.devolucao || vs.length > 0;
      document.getElementById('motivo-galeria').textContent = vs.length ? dv.textContent : '';
      montarGaleria(fid, vs);
      if (vs.length) {
        // a escolhida no grupo; sem ela, a primeira que nao pede ajuste (a ordem do motor), e so entao a primeira
        const v = vs.find(function (x) { return x.id === vista.variante; }) ||
          vs.find(function (x) { return !(x.falhas && x.falhas.length); }) || vs[0];
        return escolherVariante(fid, v);
      }
      area.dataset.variante = '';
      mostrarSelo(SELOS[m.selo] || '', m.selo);
      seloDaConfirmada();
      descreverVariante(null);
      return desenharPalco(area, m, { usarVista: true }).then(function () { return depoisDoDesenho(fid); });
    }).then(function () {
      if (vista.formato === fid) {
        area.dataset.pronto = '1';
        area.classList.remove('montando');
        clearTimeout(esperaLonga);
        document.querySelector('#passo-pecas .controles').hidden = false;
      }
    }).catch(function () {
      if (vista.formato !== fid) return;
      area.dataset.pronto = 'erro';
      clearTimeout(esperaLonga);
      faixaDeEspera(area, fid, 'erro');
      /* 0.39.0 (n 249 (8)): o desenho apagado e da familia de antes e sai. Fica o fundo pontilhado com a faixa "A
         prévia não veio." e o Tentar de novo; o desenho volta com o palco (desenharPalco) */
      Array.from(area.children).forEach(function (n) { if (n.id !== 'espera-palco') n.remove(); });
      /* 0.38.0 (n 248 (2)): sem o palco, a barra, os cartoes de "Como fica em cada arquivo" e a galeria podem ser da
         familia de antes, com botoes que nao fazem nada; eles saem ate o Tentar de novo trazer o palco (a barra volta
         em depoisDoDesenho, os cartoes em montarMembros e a galeria em montarGaleria) */
      ['barra-edicao', 'membros', 'galeria'].forEach(function (id) { document.getElementById(id).hidden = true; });
      /* revisao da 0.39.0 (n 249 (8)): a linha da versao acima do palco e a faixa da devolucao tambem eram da familia
         de antes e saem; voltam com a previa (descreverVariante e o bloco da devolucao, acima) */
      ['variante-palco', 'devolucao'].forEach(function (id) {
        const no = document.getElementById(id);
        limpar(no);
        no.hidden = true;
      });
      document.getElementById('motivo-galeria').textContent = '';
      /* revisao da 0.38.0: o "Confirmar família" segue a familia aberta e fica desligado sem o palco dela
         (botaoDaFamilia); a medida e os botoes da vista eram do desenho de antes e saem ate o palco voltar */
      botaoDaFamilia();
      document.getElementById('medida-palco').textContent = '';
      document.querySelector('#passo-pecas .controles').hidden = true;
    });
  }

  /* ---------------------------------------------------------------- galeria de versoes (so previa, nada gravado) */
  /* os textos de uma lista de avisos, cada frase uma vez so (revisao da 0.9.5): o motor avisa por par e por
     conferencia, e a mesma frase repetida esconde o que o DA precisa decidir */
  function frasesUnicas(lista) {
    const vistas = [];
    lista.forEach(function (f) { if (vistas.indexOf(f.texto) < 0) vistas.push(f.texto); });
    return vistas.join(' ');
  }
  function marcasDa(v) {
    const marcas = [];
    if (v.falhas && v.falhas.length) {
      marcas.push([MARCA_FALHA, frasesUnicas(v.falhas), 'forte']);
    }
    if (v.decisoes_do_da && v.decisoes_do_da.length) {
      marcas.push([MARCA_DO_DA, frasesUnicas(v.decisoes_do_da), 'do-da']);
    }
    (v.avisos || []).forEach(function (a) { marcas.push([MARCAS[a.codigo] || MARCA_GERAL, a.texto, '']); });
    return marcas;
  }
  function montarGaleria(fid, vs) {
    const aside = document.getElementById('galeria');
    const lista = document.getElementById('variantes');
    limpar(lista);
    aside.hidden = !vs.length;
    miniDaGaleria.altura = alturaMiniVariante(); // a medida da vez, a mesma para os cartoes e as ofertas
    vs.forEach(function (v, i) {
      const b = botao(null, 'variante');
      b.setAttribute('role', 'tab');
      b.setAttribute('aria-selected', 'false');
      b.setAttribute('aria-controls', 'palco');
      b.setAttribute('aria-label', 'Versão ' + v.ordem + ': ' + v.descricao);
      b.tabIndex = -1;
      b.dataset.variante = v.id;
      b.style.animationDelay = (i * 45) + 'ms';
      const quadro = el('div', null, 'var-quadro');
      const mini = el('div', null, 'mini-palco');
      caixaMiniVariante(mini, v.palco);
      quadro.appendChild(mini);
      b.appendChild(quadro);
      const texto = el('div', null, 'var-texto');
      texto.appendChild(el('span', 'Versão ' + v.ordem, 'var-numero'));
      // F7 (4.11): a frase fica em ate duas linhas no cartao; a inteira vai no title (e no nome falado, acima)
      const frase = texto.appendChild(el('span', v.descricao, 'var-descricao'));
      frase.title = v.descricao;
      const marcas = marcasDa(v);
      if (marcas.length) {
        const caixa = el('span', null, 'var-marcas');
        marcas.forEach(function (x) {
          const s = el('span', x[0], 'marca-aviso' + (x[2] ? ' ' + x[2] : ''));
          s.title = x[1];
          caixa.appendChild(s);
        });
        texto.appendChild(caixa);
      }
      b.appendChild(texto);
      b.addEventListener('click', function () {
        // decisao 215: com a copia valendo, escolher outra versao nao muda nada que se veja; a galeria fica travada (o
        // clique e as setas, que clicam a aba) ate o Desfazer tirar a copia
        if (copiaValendo()) { mensagem(notaGaleriaCopiada(nomeDoArquivo(copiaValendo().arquivo))); return; }
        // revisao da F1: enquanto a previa da familia nova monta, a galeria ainda e a do arquivo de antes; o clique nela
        // nao grava nada na familia nova
        if (vista.formato !== fid) return;
        // F8 (sobra b): a frase embaixo da barra era da versao de antes
        if (vista.variante !== v.id) mensagem('');
        escolherNoRascunho(v.id); // so o clique do DA vai ao rascunho; a primeira versao do motor, nao
        ed.previa = null;
        seguraSemPrevia();
        escolherVariante(fid, v);
      });
      lista.appendChild(b);
      desenharPalco(mini, v.palco, { miniatura: true });
    });
    travarGaleria();
    // decisao 219: as ofertas dos apagados de outra familia, abaixo dos cartoes
    montarOfertas();
  }
  /* decisao 215: a galeria travada enquanto a copia vale (os cartoes desligados, com a nota de por que); o Desfazer que
     tira a copia, ou a copia que ficou sem efeito, a destrava */
  function travarGaleria() {
    const c = vista.familia ? copiaValendo() : null;
    document.querySelectorAll('#variantes [role=tab]').forEach(function (b) {
      if (c) b.setAttribute('aria-disabled', 'true'); else b.removeAttribute('aria-disabled');
    });
    const nota = document.getElementById('nota-galeria');
    if (c) nota.textContent = notaGaleriaCopiada(nomeDoArquivo(c.arquivo));
    else if (escrita) {
      const f = vista.familia ? rascunho.familias[vista.familia] : null;
      const v = f && f.confirmada && f.versao ? variantesDe(vista.modelo).find(function (x) { return x.id === f.versao; }) : null;
      nota.textContent = v ? notaGaleriaConfirmada(v.ordem) : NOTA_GALERIA_RASCUNHO;
    }
  }
  function descreverVariante(v) {
    const no = document.getElementById('variante-palco');
    limpar(no);
    no.hidden = !v;
    if (!v) {
      /* revisao da 0.10.0: na familia de dois arquivos ou mais, a linha acima do palco ja fica a vista desde a
         abertura, com a frase de quem edita. Assim a linha "Com as suas edicoes" da primeira edicao toma o lugar dela,
         e o palco, que guarda a exibicao de antes da primeira edicao (0.9.5), nunca perde a base da peca */
      if (vista.grupo && formatosDoGrupo(vista.grupo).length > 1 && noArquivoDeEdicao()) {
        no.hidden = false;
        no.appendChild(el('span', 'Você edita este arquivo, e os outros arquivos da família seguem este layout.',
          'var-palco-descricao'));
      }
      return;
    }
    no.appendChild(el('span', 'Versão ' + v.ordem, 'var-numero'));
    no.appendChild(el('span', v.descricao, 'var-palco-descricao'));
    marcasDa(v).forEach(function (x) { no.appendChild(el('span', x[1], 'var-palco-aviso' + (x[2] ? ' ' + x[2] : ''))); });
  }
  /* a versao escolhida vai ao palco com o selo de proposta; a vista (Ajustar ou o zoom) continua a do formato */
  function escolherVariante(fid, v) {
    const area = document.getElementById('palco');
    if (vista.formato !== fid) return Promise.resolve(null);
    vista.variante = v.id;
    area.dataset.pronto = '';
    area.dataset.variante = v.id;
    const lista = document.getElementById('variantes');
    const b = Array.from(lista.querySelectorAll('[role=tab]')).find(function (x) { return x.dataset.variante === v.id; });
    if (b) selecionar(lista, b);
    // decisao 215: com a copia valendo, a versao e so a partida dela; o selo diz de onde veio o layout
    const copia = copiaValendo();
    mostrarSelo(copia ? notaCopiado(nomeDoArquivo(copia.arquivo)) : seloDaVersao(v), 'proposta');
    seloDaConfirmada();
    descreverVariante(v);
    return desenharPalco(area, v.palco, { usarVista: true }).then(function () {
      return depoisDoDesenho(fid);
    }).then(function () {
      if (vista.formato === fid && vista.variante === v.id) area.dataset.pronto = '1';
    });
  }

  /* ---------------------------------------------------------------- palco */
  /* o nome curto do elemento: o da camada, ou a funcao sem ele */
  function nomeCurto(e) { return e.nome || nomeFuncao(e.funcao); }
  function rotuloElemento(e) {
    const partes = [nomeFuncao(e.funcao)];
    if (e.nome) partes.push(e.nome);
    if (e.fantasma) { if (!e.regra) partes.push(SEM_REGRA); } else if (e.regra) partes.push(nomeRegra(e.regra));
    return partes.join(' · ');
  }
  /* F7 (4.8): na linha do escolhido, logo abaixo de Margem e Area segura, a regra que comeca por "pela" ou "pelo" diz
     que e a do tamanho ("tamanho pela área"); o rotulo do elemento (aria-label, title) fica como e */
  function rotuloDoEscolhido(e) {
    const r = rotuloElemento(e);
    const n = !e.fantasma && e.regra ? nomeRegra(e.regra) : '';
    return /^pel[ao] /.test(n) ? r.slice(0, r.length - n.length) + 'tamanho ' + n : r;
  }
  /* 0.9.2 (M2): a etiqueta no palco fica curta, so a funcao e o nome da camada; a regra vai no title e na linha do
     escolhido, embaixo do palco. Menos texto por cima da peca e menos etiqueta encavalada */
  function etiquetaElemento(e) {
    const partes = [maiuscula(nomeFuncao(e.funcao))];
    if (e.nome) partes.push(e.nome);
    return partes.join(' · ');
  }
  /* opcoes.miniatura: o mesmo modelo, so o quadro (sem rotulos nem sangria), no tamanho da caixa da aba */
  function desenharPalco(area, m, opcoes) {
    limpar(area);
    const mini = !!opcoes.miniatura;
    const x0 = m.mundo[0], y0 = m.mundo[1];
    const Wm = m.mundo[2] - x0, Hm = m.mundo[3] - y0;
    const caixa = el('div', null, mini ? null : 'escala');
    const mundo = el('div', null, 'mundo');
    mundo.style.width = Wm + 'px';
    mundo.style.height = Hm + 'px';
    function pos(no, c) {
      no.style.left = (c[0] - x0) + 'px';
      no.style.top = (c[1] - y0) + 'px';
      no.style.width = Math.max(0, c[2] - c[0]) + 'px';
      no.style.height = Math.max(0, c[3] - c[1]) + 'px';
    }
    const quadro = [0, 0, m.largura, m.altura];
    const fundo = el('div', null, 'quadro-fundo');
    pos(fundo, quadro);
    mundo.appendChild(fundo);
    const textos = [];
    m.pecas.forEach(function (p) {
      const rec = el('div', null, 'recorte');
      rec.dataset.camada = String(p.camada);
      if (p.elemento) rec.dataset.elemento = p.elemento;
      pos(rec, p.recorte);
      const no = criarPeca(p, textos);
      if (!no) return;
      if (p.fantasma) no.classList.add('fantasma');
      if (p.opacidade !== null && p.opacidade !== undefined && p.opacidade < 1) no.style.opacity = String(p.opacidade);
      rec.appendChild(no);
      mundo.appendChild(rec);
    });
    const etiquetas = [];
    if (!mini) {
      const lados = [];
      [[x0, y0, m.mundo[2], 0, 'cima'], [x0, m.altura, m.mundo[2], m.mundo[3], 'baixo'], [x0, 0, 0, m.altura, 'esquerda'],
        [m.largura, 0, m.mundo[2], m.altura, 'direita']].forEach(function (c) {
        if (c[2] > c[0] && c[3] > c[1]) { const f = el('div', null, 'fora'); pos(f, c); mundo.appendChild(f); lados.push(c[4]); }
      });
      // 0.13.0 (P1): o tracejado da sangria, so quando a peca passa do formato. Revisao da 0.13.0: so nos lados em que
      // a peca passa (data-sangria), nunca colado ao fio do formato
      caixa.classList.toggle('com-sangria', lados.length > 0);
      if (lados.length) caixa.dataset.sangria = lados.join(' '); else delete caixa.dataset.sangria;
      // F1 (4.1): o botao so aparece quando a peca passa da borda
      if (area.id === 'palco') document.getElementById('ver-sangria').hidden = !lados.length;
      const moldura = el('div', null, 'moldura');
      pos(moldura, quadro);
      mundo.appendChild(moldura);
      (opcoes.semRotulos ? [] : m.elementos).forEach(function (e) {
        const r = el('div', null, 'rotulo' + (e.fantasma ? ' fantasma' : ''));
        pos(r, e.caixa);
        r.dataset.elemento = e.id;
        if (opcoes.editavel) {
          r.classList.add('editavel');
          r.tabIndex = 0;
          r.setAttribute('role', 'button');
          r.setAttribute('aria-label', 'Mexer em ' + rotuloElemento(e));
          if (CONTEUDO.indexOf(e.funcao) >= 0) r.classList.add('de-conteudo'); // o conteudo fica por cima do fundo
          if (e.id === ed.selecionado) r.classList.add('selecionado');
          // 0.9.4: o elemento com um texto so se escreve no palco, pelo duplo clique ou por F2
          if (m.pecas.filter(function (p) {
            return p.elemento === e.id && p.tipo === 'texto' && !p.como_imagem && p.linhas && p.linhas.length;
          }).length === 1) {
            r.setAttribute('aria-keyshortcuts', 'F2');
            r.title = 'Clique duas vezes para escrever no texto.';
          }
        }
        if (e.raiz !== null && e.raiz !== undefined) r.dataset.raiz = String(e.raiz);
        const et = el('span', etiquetaElemento(e), 'etiqueta');
        et.title = rotuloElemento(e);
        // 0.13.0 (P5): o ponto da cor da classe da funcao, como na lista das camadas
        const classe = classeDe(e.funcao);
        if (classe) et.dataset.classe = classe;
        /* 0.9.1: o elemento com texto como imagem por decisao do DA leva o selo na etiqueta */
        if (m.pecas.some(function (p) { return p.elemento === e.id && p.como_imagem; })) {
          et.appendChild(el('span', 'Texto como imagem', 'selo-texto-imagem'));
        }
        r.appendChild(et);
        etiquetas.push([et, e.caixa]);
        mundo.appendChild(r);
      });
      mundo.style.setProperty('--recorte-limpo', 'inset(' + (-y0) + 'px ' + (m.mundo[2] - m.largura) + 'px ' +
        (m.mundo[3] - m.altura) + 'px ' + (-x0) + 'px)');
    }
    caixa.appendChild(mundo);
    area.appendChild(caixa);
    /* o fantasma (decisao 162) e so desenho: o aviso vai uma vez por palco, nunca em cada elemento */
    if (!mini && m.elementos.some(function (e) { return e.fantasma; })) {
      const aviso = el('p', null, 'aviso-apoio');
      const amostra = el('span', null, 'amostra-hachura');
      amostra.setAttribute('aria-hidden', 'true');
      aviso.appendChild(amostra);
      aviso.appendChild(el('span', 'Hachurado: ' + APOIO));
      area.appendChild(aviso);
    }
    if (area.id === 'palco') {
      area.classList.toggle('limpo', vista.limpo);
      area.classList.toggle('sem-nomes', !vista.nomes);
    }
    const medida = document.getElementById('medida-palco');
    function ajustar() {
      if (mini) {
        // a caixa da aba ja tem a proporcao do quadro: a escala leva o quadro a ela, a sangria fica fora
        const k = Math.min(area.clientWidth / m.largura, area.clientHeight / m.altura) || 1;
        mundo.style.left = (x0 * k) + 'px';
        mundo.style.top = (y0 * k) + 'px';
        mundo.style.transform = 'scale(' + k + ')';
        return;
      }
      // revisao da 0.9.5: durante as edicoes o palco guarda a exibicao de antes da primeira (kDaEdicao). A faixa de
      // avisos e o elemento que passa da borda nao mudam o tamanho do desenho, e o que o DA nao mexeu nao parece andar
      // O editor de texto ou o controle da quebra que abre ou fecha muda o espaco de verdade e refaz a exibicao
      if (area.id === 'palco' && ed.kDaEdicao && ed.kDaEdicao.paineis !== paineisDoPalco()) ed.kDaEdicao = null;
      const kEd = opcoes.editavel && ed.kDaEdicao && ed.kDaEdicao.formato === vista.formato ? ed.kDaEdicao.k : null;
      // F1 (4.1, 10/12): fora do zoom, o palco enquadra a peca, e nao o que passa da borda dela; o que passa fica
      // apagado (.fora) e cortado pela beira do palco. "Ver o que passa da borda" (vista.sangria) volta ao mundo inteiro
      const naPeca = area.id === 'palco' && !vista.sangria && !(opcoes.usarVista && vista.k);
      const Wa = naPeca ? m.largura : Wm, Ha = naPeca ? m.altura : Hm;
      let k = opcoes.usarVista && vista.k ? vista.k : (kEd ||
        Math.min((area.clientWidth - MARGEM) / Wa, (area.clientHeight - MARGEM) / Ha));
      if (!(k > 0)) k = 1;
      caixa.style.width = (Wa * k) + 'px';
      caixa.style.height = (Ha * k) + 'px';
      const eraNaPeca = caixa.classList.contains('na-peca');
      caixa.classList.toggle('na-peca', naPeca);
      area.classList.toggle('enquadra-peca', naPeca);
      mundo.style.left = naPeca ? (x0 * k) + 'px' : '';
      mundo.style.top = naPeca ? (y0 * k) + 'px' : '';
      mundo.style.transform = 'scale(' + k + ')';
      // revisao da F1: saindo do Ajustar na peca para o zoom, a vista fica no meio da peca, e nao no canto da sangria
      if (eraNaPeca && !naPeca && opcoes.usarVista && vista.k) {
        const q = mundo.querySelector('.moldura');
        if (q) {
          const rq = q.getBoundingClientRect(), ra = area.getBoundingClientRect();
          area.scrollLeft += (rq.left + rq.width / 2) - (ra.left + area.clientLeft + area.clientWidth / 2);
          area.scrollTop += (rq.top + rq.height / 2) - (ra.top + area.clientTop + area.clientHeight / 2);
        }
      }
      // a etiqueta fica no tamanho da tela; perto da borda direita ela se alinha pela direita, sem passar do palco
      etiquetas.forEach(function (par) {
        const et = par[0];
        const direita = par[1][0] - x0 + et.offsetWidth / k > Wm;
        et.classList.toggle('pela-direita', direita);
        et.style.transform = 'scale(' + (1 / k) + ') translateY(-100%)';
      });
      separarEtiquetas(etiquetas.map(function (par) { return par[0]; }));
      // revisao da 0.38.0: com o palco em erro, o desenho apagado e o de antes; a medida dele nao volta ao topo
      if (opcoes.usarVista && medida && !(area.id === 'palco' && area.dataset.pronto === 'erro')) {
        /* F7 (4.10): o selo ficou mais longo e a medida encolhe primeiro. O tamanho que o nome do arquivo, logo antes,
           ja diz fica fora da vista (continua no texto e no title), e a porcentagem da exibicao aparece */
        const dim = dimensao(m.largura, m.altura);
        const repete = area.id === 'palco' && document.getElementById('nome-palco').textContent.indexOf(dim) === 0;
        limpar(medida);
        medida.appendChild(el('span', dim + ' px, ', repete ? 'medida-repete' : null));
        medida.appendChild(document.createTextNode('exibição em ' + Math.round(k * 100) + '%' +
          (opcoes.usarVista && vista.k ? '' : ', ajustada')));
        medida.title = medida.textContent; // 0.9.2 (M4): na janela estreita a frase termina em reticencias
        area.dataset.vista = opcoes.usarVista && vista.k ? 'zoom' : 'ajustar';
      }
      // 0.9.4: o campo do texto no palco segue o zoom e o tamanho da janela
      if (area.id === 'palco' && ed.noPalco) posicionarCampoNoPalco();
      // decisao 222: o zoom, o Ajustar e a janela que muda refazem as alcas do escolhido com a escala nova (o tamanho
      // dos cantos na tela e quais barrinhas cabem); nunca no meio de um arraste
      if (area.id === 'palco' && !ed.arraste && ed.selecao.length && mundos.get(area) &&
          mundos.get(area).mundo === mundo) marcarSelecao();
    }
    /* revisao 0.9.4: o texto editado cresce alem da caixa do KV (Linhas do DA). O rotulo (moldura, alcas, area de
       clique e etiqueta) cobre a uniao da caixa do elemento com a tinta medida (medirTexto, dataset.caixaTinta): o
       duplo clique na parte nova do texto abre o campo, e o arraste por ali pega o elemento */
    function estenderRotulos() {
      textos.forEach(function (t) {
        if (!t.peca.texto_editado || !t.peca.elemento) return;
        const c = (t.no.dataset.caixaTinta || '').split(',').map(parseFloat);
        if (c.length !== 4 || c.some(function (v) { return !isFinite(v); })) return;
        const r = mundo.querySelector('.rotulo[data-elemento="' + t.peca.elemento + '"]');
        const e = m.elementos.find(function (x) { return x.id === t.peca.elemento; });
        if (!r || !e) return;
        /* 0.9.6 (decisao 196): com a caixa das linhas do DA vinda do motor, o rotulo e a tinta medida, e encolhe
           quando o texto perde linhas. Sem ela (a medida que faltou no motor), a uniao de antes */
        const u = e.caixa_das_linhas ? c.slice() : [Math.min(e.caixa[0], c[0]), Math.min(e.caixa[1], c[1]),
          Math.max(e.caixa[2], c[2]), Math.max(e.caixa[3], c[3])];
        pos(r, u);
        etiquetas.forEach(function (par) { if (par[0].parentNode === r) par[1] = u; });
      });
    }
    ajustes.set(area, ajustar);
    mundos.set(area, { mundo: mundo, pos: pos, pecas: m.pecas, modelo: m, x0: x0, y0: y0, k: function () {
      const t = /scale\(([0-9.e-]+)\)/.exec(mundo.style.transform); return t ? parseFloat(t[1]) : 1; } });
    return document.fonts.ready.then(function () {
      mundo.style.transform = 'none';
      textos.forEach(medirTexto);
      if (!mini) estenderRotulos();
      ajustar();
    });
  }
  function reajustar(area) { const f = ajustes.get(area); if (f) f(); }
  /* os paineis abertos que tiram espaco do palco: o editor de texto e o controle da quebra (revisao da 0.9.5,
     kDaEdicao) */
  function paineisDoPalco() {
    return (document.getElementById('editor-texto').hidden ? '' : 'texto') + (controleAberto() ? ' quebra' : '');
  }
  /* revisao do 0.9.2 (M2): as etiquetas que se cobrem no palco. A do escolhido, a destacada e a do grupo ficam
     primeiro; cada outra tenta o outro lado da caixa e, se ainda cobre uma etiqueta ja posta, sai da vista (o nome
     volta quando o DA escolhe o elemento). Assim o palco nunca mostra texto encavalado */
  function separarEtiquetas(lista) {
    const postas = [];
    /* revisao da 0.13.0: a etiqueta que sairia do palco conta como encavalada. O limite e a area visivel do palco
       somada a caixa da escala (no zoom o mundo passa do palco e rola); assim o nome nunca fica cortado na borda nem
       abre rolagem de lado em Ajustar */
    const escala = lista.length ? lista[0].closest('.escala') : null;
    const area = escala ? escala.parentElement : null;
    let limite = null;
    if (area) {
      const ra = area.getBoundingClientRect(), re = escala.getBoundingClientRect();
      const l = ra.left + area.clientLeft, t = ra.top + area.clientTop;
      limite = { left: Math.min(l, re.left), top: Math.min(t, re.top),
        right: Math.max(l + area.clientWidth, re.right), bottom: Math.max(t + area.clientHeight, re.bottom) };
    }
    function sai(c) {
      return !!limite && (c.left < limite.left - 1 || c.right > limite.right + 1 || c.top < limite.top - 1 ||
        c.bottom > limite.bottom + 1);
    }
    function prioridade(et) {
      const r = et.closest('.rotulo');
      return r && (r.classList.contains('selecionado') || r.classList.contains('destaque') ||
        r.classList.contains('no-grupo')) ? 1 : 0;
    }
    function bate(c) {
      return postas.some(function (p) {
        return Math.min(c.right, p.right) - Math.max(c.left, p.left) > 2 &&
          Math.min(c.bottom, p.bottom) - Math.max(c.top, p.top) > 2;
      });
    }
    lista.forEach(function (et) { et.classList.remove('etiqueta-encoberta'); });
    lista.filter(function (et) { return et.getClientRects().length > 0; })
      .sort(function (a, b) { return prioridade(b) - prioridade(a); })
      .forEach(function (et) {
        et.dataset.lado = et.classList.contains('pela-direita') ? '1' : '';
        let c = et.getBoundingClientRect();
        if ((bate(c) || sai(c)) && !prioridade(et)) {
          // primeiro o outro lado da caixa, depois uma ou duas linhas acima; so entao sai da vista
          const base = et.style.transform;
          const tentativas = [['lado', 0], ['', 1], ['lado', 1], ['', 2], ['lado', 2]];
          const achou = tentativas.some(function (t) {
            et.classList.toggle('pela-direita', t[0] === 'lado' ? !et.dataset.lado : !!et.dataset.lado);
            et.style.transform = base + (t[1] ? ' translateY(-' + (t[1] * 100) + '%)' : '');
            c = et.getBoundingClientRect();
            return !bate(c) && !sai(c);
          });
          if (!achou) {
            et.style.transform = base;
            et.classList.toggle('pela-direita', !!et.dataset.lado);
            et.classList.add('etiqueta-encoberta');
            return;
          }
        }
        postas.push(c);
      });
  }
  function criarPeca(p, textos) {
    const [cx0, cy0, cx1, cy1] = p.caixa;
    function dentro(no, c) {
      no.style.left = (c[0] - p.recorte[0]) + 'px';
      no.style.top = (c[1] - p.recorte[1]) + 'px';
      no.style.width = Math.max(0, c[2] - c[0]) + 'px';
      no.style.height = Math.max(0, c[3] - c[1]) + 'px';
    }
    const desenhoDeImagem = p.tipo === 'imagem' || (p.tipo === 'texto' && p.modo === 'imagem');
    if (desenhoDeImagem && p.asset) {
      const img = document.createElement('img');
      img.className = 'peca';
      img.alt = '';
      img.draggable = false;
      img.src = '/asset/' + encodeURIComponent(p.asset);
      dentro(img, [cx0, cy0, cx1, cy1]);
      if (!p.como_imagem) return img;
      /* 0.9.1: o texto que vai como imagem por decisao do DA leva o selo, e o palco nao edita nem quebra o texto */
      const caixa = el('div', null, 'peca como-imagem');
      dentro(caixa, [cx0, cy0, cx1, cy1]);
      img.className = 'como-imagem-pixels';
      img.style.left = img.style.top = '0px';
      caixa.appendChild(img);
      /* o selo vai na etiqueta do elemento (revisao do 0.9.1): fora dos pixels da camada, e sai no Ver limpo */
      caixa.title = 'Texto como imagem: o texto e a quebra não se mexem aqui.';
      return caixa;
    }
    if (p.tipo === 'texto') {
      const t = el('div', null, 'peca texto');
      const alvo = p.caixa_tinta;
      t.style.left = (alvo[0] - p.recorte[0]) + 'px';
      t.style.top = (alvo[1] - p.recorte[1]) + 'px';
      t.style.width = Math.max(0, alvo[2] - alvo[0]) + 'px';
      t.style.textAlign = { esquerda: 'left', centro: 'center', direita: 'right' }[p.alinhamento] || 'left';
      /* 0.12.0: com o alinhamento do DA, o bloco fica da largura da linha mais longa (nenhuma linha passa da caixa,
         o que no CSS a levaria ao inicio) e cada linha alinha nele; medirTexto deixa o bloco no lugar do KV */
      if (p.alinhamento_kv) t.style.width = 'max-content';
      if (p.texto_editado) {
        t.classList.add('editado');
        /* Linhas do DA (0.9.4): o texto editado nunca quebra sozinho. O bloco fica da largura da linha mais longa,
           cada linha alinhada nele pela justificacao, e medirTexto leva a tinta para a ancora da caixa do KV: a
           caixa cresce em volta dela com o mesmo corpo, como no render */
        t.style.width = 'max-content';
      }
      if (p.faltando && p.faltando.length) t.classList.add('sem-fonte');
      p.linhas.forEach(function (ln) {
        const linha = el('div', null, 'linha');
        linha.appendChild(el('span', null, 'marco'));
        ln.trechos.forEach(function (tr) {
          const s = el('span', tr.texto, 'trecho');
          if (tr.face && familiaCss.has(tr.face)) s.style.fontFamily = '"' + familiaCss.get(tr.face) + '"';
          if (tr.corpo) s.style.fontSize = tr.corpo + 'px';
          if (tr.cor) s.style.color = tr.cor;
          if (tr.tracking && tr.corpo) s.style.letterSpacing = (tr.tracking * tr.corpo / 1000) + 'px';
          linha.appendChild(s);
        });
        if (ln.entrelinha) linha.dataset.entrelinha = String(ln.entrelinha);
        t.appendChild(linha);
      });
      textos.push({ no: t, peca: p, x: alvo[0] - p.recorte[0], y: alvo[1] - p.recorte[1], largura: alvo[2] - alvo[0] });
      return t;
    }
    const v = el('div', null, 'peca sem-imagem');
    dentro(v, [cx0, cy0, cx1, cy1]);
    return v;
  }
  /* 0.12.0: o desvio em x do texto com o alinhamento do DA, como o render o desenha (render.derivado.
     alinhar_na_entrada): a ancora do texto fica onde o KV a pos e a linha mais larga nao anda; as outras vao a borda
     esquerda, ao meio ou a borda direita dela. A pagina so tem a caixa de tinta do KV (t.largura, a partir de t.x):
     com as linhas de agora postas como o KV as poe (cada linha pela justificacao dela no KV, alinhamento_kv_linhas no
     texto de paragrafos com alinhamentos diferentes, senao alinhamento_kv), a tinta delas cai nessa caixa pela ancora
     do KV, como medirTexto faz sem o alinhamento; dai sai a ancora, e a linha mais larga comeca nela onde o KV a
     comeca. O avanco da linha nao conta o espacamento depois do ultimo caractere, como no Vapt
     (fontes.medicao.bloco_das_linhas). null sem linha medida */
  const FRACAO_DO_ALINHAMENTO = { esquerda: 0, centro: 0.5, direita: 1 };
  const MESMA_LARGURA_PX = 0.01; // linhas com avancos mais perto que isto sao da mesma largura: vale a primeira
  function desvioDoAlinhado(t, porLinha) {
    const doKv = t.peca.alinhamento_kv_linhas || [];
    function fracao(n) {
      const f = FRACAO_DO_ALINHAMENTO[doKv[n] || t.peca.alinhamento_kv];
      return f === undefined ? 0 : f;
    }
    let esq = null, dir = null, larga = null;
    porLinha.forEach(function (ln, n) {
      if (ln.ini === null) return;
      const avanco = Math.max(0, ln.fim - ln.ini - ln.ls);
      const inicioNoKv = -fracao(n) * avanco; // o inicio da linha no KV, a partir da ancora
      if (ln.esq !== null) {
        esq = esq === null ? inicioNoKv + ln.esq - ln.ini : Math.min(esq, inicioNoKv + ln.esq - ln.ini);
        dir = dir === null ? inicioNoKv + ln.dir - ln.ini : Math.max(dir, inicioNoKv + ln.dir - ln.ini);
      }
      if (!larga || avanco > larga.avanco + MESMA_LARGURA_PX) larga = { avanco: avanco, ini: ln.ini, noKv: inicioNoKv };
    });
    if (esq === null || !larga) return null;
    let ancora = -esq; // a ancora do texto, a partir da borda esquerda da caixa de tinta do KV
    if (t.peca.alinhamento_kv === 'centro') ancora = t.largura / 2 - (esq + dir) / 2;
    else if (t.peca.alinhamento_kv === 'direita') ancora = t.largura - dir;
    return ancora + larga.noKv - larga.ini;
  }
  /* A tinta do texto medida no proprio Chromium: o marco de largura zero da a linha de base de cada linha, e o
     canvas, com a mesma face carregada, da a caixa de tinta de cada trecho (actualBoundingBox). A distancia entre as
     linhas de base e a entrelinha do PSD, como no render (render/texto.py: y += entrelinha da linha): a caixa de linha
     do CSS soma a meia entrelinha do strut, na fonte da pagina, a do trecho e fica mais alta que a entrelinha, entao
     cada linha e levada a linha de base certa. O bloco e deslocado para a tinta cair na caixa de tinta da camada,
     levada ao formato pela transformacao do elemento. */
  function medirTexto(t) {
    const base = t.no.getBoundingClientRect();
    let tinta = null;
    const linhas = Array.from(t.no.querySelectorAll('.linha'));
    const bases = linhas.map(function (linha) {
      return linha.querySelector('.marco').getBoundingClientRect().bottom - base.top;
    });
    let yBase = bases.length ? bases[0] : 0;
    const porLinha = []; // 0.12.0: o inicio, o fim e a tinta em x de cada linha, para o alinhamento do DA
    linhas.forEach(function (linha, n) {
      if (n > 0) {
        const e = parseFloat(linha.dataset.entrelinha);
        yBase += e > 0 ? e : bases[n] - bases[n - 1];
      }
      linha.style.top = (yBase - bases[n]) + 'px';
      const ln = { ini: null, fim: null, ls: 0, esq: null, dir: null };
      porLinha.push(ln);
      linha.querySelectorAll('.trecho').forEach(function (s) {
        const r = s.getBoundingClientRect();
        const cs = getComputedStyle(s);
        regua.font = cs.fontStyle + ' ' + cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily;
        regua.letterSpacing = cs.letterSpacing === 'normal' ? '0px' : cs.letterSpacing;
        const mm = regua.measureText(s.textContent);
        const x = r.left - base.left;
        if (s.textContent) {
          if (ln.ini === null) ln.ini = x;
          ln.fim = r.right - base.left;
          ln.ls = cs.letterSpacing === 'normal' ? 0 : (parseFloat(cs.letterSpacing) || 0);
        }
        const c = [x - mm.actualBoundingBoxLeft, yBase - mm.actualBoundingBoxAscent, x + mm.actualBoundingBoxRight,
          yBase + mm.actualBoundingBoxDescent];
        if (c[2] - c[0] <= 0 || c[3] - c[1] <= 0) return;
        ln.esq = ln.esq === null ? c[0] : Math.min(ln.esq, c[0]);
        ln.dir = ln.dir === null ? c[2] : Math.max(ln.dir, c[2]);
        tinta = tinta ? [Math.min(tinta[0], c[0]), Math.min(tinta[1], c[1]), Math.max(tinta[2], c[2]),
          Math.max(tinta[3], c[3])] : c;
      });
    });
    if (!tinta) { t.no.dataset.tinta = ''; return; }
    const w = tinta[2] - tinta[0];
    let dx = -tinta[0];
    /* 0.12.0: com o alinhamento do DA, a linha mais larga fica onde o KV a pos, como no render; so as outras linhas
       seguem o alinhamento escolhido */
    const alinhado = t.peca.alinhamento_kv ? desvioDoAlinhado(t, porLinha) : null;
    const ancoraX = t.peca.alinhamento_kv || t.peca.alinhamento;
    if (alinhado !== null) dx = alinhado;
    else if (ancoraX === 'centro') dx = (t.largura - w) / 2 - tinta[0];
    else if (ancoraX === 'direita') dx = t.largura - tinta[2];
    let dy = -tinta[1];
    const ancora = t.peca.texto_editado && t.peca.ancora_kv;
    /* decisao 214: o primeiro trecho com texto visivel (o espaco sem tinta do comeco pode ter outra face e corpo) */
    const primeiro = Array.from(t.no.querySelectorAll('.trecho')).find(function (s) { return s.textContent.trim(); })
      || t.no.querySelector('.trecho');
    if (ancora && primeiro && bases.length) {
      /* revisao 0.9.4: o texto editado ancora pela primeira linha de base, como o render. A linha de base do KV e o
         topo da tinta dele (t.y) mais a ascendente da primeira linha do KV com tinta, menos as entrelinhas acima
         dela; a primeira linha do DA (vazia ou nao, marco na linha de base bases[0]) cai nela */
      const cs = getComputedStyle(primeiro);
      let sobe;
      if (ancora.trechos && ancora.trechos.length) {
        /* decisao 214: no KV de varios estilos, a subida da linha do KV sai dos trechos dela, cada um na sua face e
           no seu corpo (a mais alta), e nao do primeiro trecho do texto editado */
        sobe = 0;
        ancora.trechos.forEach(function (tr) {
          const fam = tr.face && familiaCss.has(tr.face) ? '"' + familiaCss.get(tr.face) + '"' : cs.fontFamily;
          regua.font = cs.fontStyle + ' ' + cs.fontWeight + ' ' + (tr.corpo ? tr.corpo + 'px' : cs.fontSize) + ' ' + fam;
          regua.letterSpacing = '0px';
          sobe = Math.max(sobe, regua.measureText(tr.texto).actualBoundingBoxAscent);
        });
      } else {
        regua.font = cs.fontStyle + ' ' + cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily;
        regua.letterSpacing = cs.letterSpacing === 'normal' ? '0px' : cs.letterSpacing;
        sobe = regua.measureText(ancora.texto).actualBoundingBoxAscent;
      }
      /* na caixa de paragrafo, a primeira linha de base do texto editado desce o que a ascendente da primeira linha
         dele passa da do KV (ancora.caixa, a regra do render) */
      if (isFinite(sobe) && sobe > 0) dy = sobe - ancora.acima - bases[0] + (ancora.caixa || 0);
    }
    t.no.style.left = (t.x + dx) + 'px';
    t.no.style.top = (t.y + dy) + 'px';
    t.no.dataset.tinta = w.toFixed(2) + ',' + (tinta[3] - tinta[1]).toFixed(2);
    t.no.dataset.desvio = dx.toFixed(2) + ',' + dy.toFixed(2);
    const ox = t.peca.recorte[0] + t.x + dx, oy = t.peca.recorte[1] + t.y + dy;
    t.no.dataset.caixaTinta = [ox + tinta[0], oy + tinta[1], ox + tinta[2], oy + tinta[3]].map(function (v) {
      return v.toFixed(2);
    }).join(',');
  }

  /* ---------------------------------------------------------------- edicao por familia (decisoes 167 a 171) */
  function familiaAtual() {
    if (!vista.familia) return null;
    if (!rascunho.familias[vista.familia]) rascunho.familias[vista.familia] = { versao: null, confirmada: false, edicoes: [] };
    return rascunho.familias[vista.familia];
  }
  function edicoesDa() { const f = rascunho.familias[vista.familia]; return (f && f.edicoes) || []; }
  function temGaleria() {
    return !!(vista.grupo && formatosDoGrupo(vista.grupo).some(function (x) { return x.variantes > 0; }));
  }
  function versaoDaFamilia() { return temGaleria() ? (vista.variante || null) : null; }
  function familiaConfirmada() { const f = rascunho.familias[vista.familia]; return !!(f && f.confirmada); }
  function editavel() { return escrita && rascunho.espera !== null && !!vista.familia; }
  function fracao(v) { return ESPELHO.fracao(v, CASAS_FRACAO); }
  function mensagem(texto, erro) {
    const no = document.getElementById('ed-mensagem');
    no.textContent = texto || '';
    no.title = texto || ''; // a frase que passa da altura da linha termina em reticencias: inteira no title
    no.classList.toggle('erro', !!erro);
  }
  function modeloDoPalco() { const g = mundos.get(document.getElementById('palco')); return g ? g.modelo : null; }
  function elementoDoPalco(id) {
    const m = modeloDoPalco();
    return m ? m.elementos.find(function (e) { return e.id === id; }) || null : null;
  }
  function pecasComoImagem(id) {
    const m = modeloDoPalco();
    return m ? m.pecas.filter(function (p) { return p.elemento === id && p.como_imagem; }) : [];
  }
  function pecasDeTexto(id) {
    const m = modeloDoPalco();
    return m ? m.pecas.filter(function (p) { return p.elemento === id && p.tipo === 'texto' && p.linhas && p.linhas.length; }) : [];
  }
  function depoisDoDesenho() {
    atualizarBotaoFamilia();
    if (!editavel()) return null;
    document.getElementById('barra-edicao').hidden = false;
    return pedirPrevia();
  }
  /* a edicao vai ao motor, que a leva a cada arquivo da familia; o pedido mais novo vence. As quebras de linha do
     rascunho da familia (M7b, C3) vao sempre junto, a lista vazia quando o DA tirou a ultima: o motor mede o texto
     com elas e refaz os membros, e nunca volta a quebra do briefing de antes */
  /* F8 (sobra c): o title da Area segura. Sem a previa da familia, a tela ainda nao sabe se a folha tem area segura:
     enquanto ela chega, o title diz isso. 0.38.0 (n 248 (2)): depois que ela falha (ed.previaFalhou), sem nenhuma
     previa, a tela diz que nao sabe; a frase de sempre fica so para a previa que chegou sem area segura */
  const SEGURA_ESPERA_PREVIA = 'Espere a prévia desta família chegar. Depois dela, a tela mostra se há área segura.';
  const SEGURA_SEM_PREVIA = 'A prévia desta família não veio. Sem ela, a tela não sabe se há área segura.';
  function tituloDaSegura(comSegura) {
    const segura = document.getElementById('ed-ref-segura');
    if (comSegura) segura.title = DICA.seguraLigada;
    else if (!ed.previa) segura.title = ed.previaFalhou ? SEGURA_SEM_PREVIA : SEGURA_ESPERA_PREVIA;
    else segura.title = 'Os arquivos desta família não têm área segura na folha.';
  }
  /* a previa da familia saiu (outra familia, outra versao, a copia desfeita): a Area segura desliga e espera a nova.
     So o botao: a referencia escolhida fica, e atualizarBarra a confere quando a previa chega */
  function seguraSemPrevia() {
    ed.previaFalhou = false;
    document.getElementById('ed-ref-segura').disabled = true;
    tituloDaSegura(false);
  }
  function pedirPrevia() {
    clearTimeout(ed.esperaQuebra);
    ed.esperaQuebra = null;
    const n = ++ed.pedido;
    ed.previaDevida = null; // revisao da F8: a previa pedida aqui e a que faltava
    const fam = rascunho.familias[vista.familia];
    // decisao 199: o pedido diz o arquivo do palco, e o servidor recusa o que nao e o arquivo de edicao
    const dados = { familia: vista.familia, versao: versaoDaFamilia(), edicoes: edicoesDa(),
      quebras: (fam && fam.quebras) || [], arquivo: vista.formato };
    raiz.dataset.previa = 'pedindo';
    ed.previaFalhou = false;
    atualizarBotaoFamilia();
    if (!ed.previa) tituloDaSegura(false);
    return enviar('/api/familia/previa', dados).then(function (r) {
      if (n !== ed.pedido) return null;
      ed.previa = r;
      if (r.recusas && r.recusas.length) tirarRecusadas(r.recusas);
      else if (ed.textoPendente) {
        fecharEditorTexto();
        if (ed.noPalco) fecharTextoNoPalco(false);
        mensagem('O texto novo vale só nesta família.');
      }
      ed.textoPendente = null;
      return desenharDaPrevia();
    }).then(function () {
      if (n !== ed.pedido) return;
      raiz.dataset.previa = 'pronta';
      atualizarBotaoFamilia();
    }).catch(function () {
      if (n !== ed.pedido) return;
      raiz.dataset.previa = 'erro';
      ed.previaFalhou = true;
      atualizarBotaoFamilia();
      if (!ed.previa) tituloDaSegura(false);
      // o campo do texto no palco volta a aceitar a escrita (o texto dele ja esta no rascunho)
      if (ed.noPalco) {
        ed.noPalco.aplicando = false;
        const campo = campoNoPalco();
        if (campo) campo.readOnly = false;
      }
      mensagem('A tela não conseguiu refazer a família. A última mudança continua no rascunho; tente de novo.');
    });
  }
  /* a quebra de linha mudada no palco (o controle da quebra chama aqui): a previa espera 300 ms sem clique, e cada
     clique nesse meio tempo recomeca a espera; o pedido leva as quebras que estiverem no rascunho na hora */
  function pedirPreviaDaQuebra() {
    clearTimeout(ed.esperaQuebra);
    ed.esperaQuebra = setTimeout(pedirPrevia, ESPERA_QUEBRA_MS);
    atualizarBotaoFamilia();
  }
  /* a previa da familia ainda nao mostra a ultima mudanca: a espera da quebra ou o pedido no caminho */
  function esperandoPrevia() { return !!ed.esperaQuebra || raiz.dataset.previa === 'pedindo'; }
  document.addEventListener('pointerdown', function () {
    if (ed.esperaQuebra) pedirPreviaDaQuebra();
  }, true);
  function tirarRecusadas(recusas) {
    /* 0.12.0: a recusa do alinhamento do texto leva a acao; a do texto vem sem ela */
    const chave = function (acao, id) { return (acao || 'texto') + ' ' + id; };
    const recusadas = new Set(recusas.map(function (x) { return chave(x.acao, x.elemento); }));
    const f = familiaAtual();
    f.edicoes = f.edicoes.filter(function (e) { return !recusadas.has(chave(e.acao, e.elemento)); });
    const deTexto = recusas.filter(function (x) { return (x.acao || 'texto') === 'texto'; });
    deTexto.forEach(function (x) { tirarQuebra(x.elemento); });
    mudouRascunho();
    if (!deTexto.length) {
      mensagem(recusas[0].texto, true);
      return;
    }
    recusas = deTexto;
    const ids = new Set(recusas.map(function (x) { return x.elemento; }));
    if (ed.noPalco && ids.has(ed.noPalco.id)) {
      // 0.9.4: o texto escrito no palco volta ao campo, com o texto do DA e o motivo (montarCampoNoPalco)
      ed.noPalco.erro = recusas[0].texto;
      ed.noPalco.aplicando = false;
      ed.focar = false;
      mensagem(recusas[0].texto, true);
    } else if (!document.getElementById('editor-texto').hidden) {
      const campo = document.getElementById('ed-campo-texto');
      document.getElementById('ed-erro-texto').textContent = recusas[0].texto;
      campo.setAttribute('aria-invalid', 'true');
      campo.focus();
    } else {
      mensagem(recusas[0].texto);
    }
  }
  function desenharDaPrevia() {
    const r = ed.previa;
    if (!r) return null;
    montarMembros(r);
    montarResumo(r);
    // "Trocar arquivo de edicao" segue o rascunho: com a primeira edicao, ele diz por que nao troca mais. Decisao 215:
    // o cabecalho e refeito sempre (a nota da copia segue a previa), menos com uma lista dele aberta
    if (vista.grupo && !document.querySelector('#cabecalho-familia details[open]')) montarCabecalho(vista.grupo);
    travarGaleria();
    const m = r.membros.find(function (x) { return x.formato === vista.formato; });
    // F8 (sobra c): a previa chegou sem o arquivo do palco; a barra (e o title da Area segura) segue a previa
    if (!m) { atualizarBarra(); return null; }
    const area = document.getElementById('palco');
    const focar = ed.focar;
    ed.focar = false;
    const quem = ed.ultimaEdicao;
    ed.ultimaEdicao = null;
    const alinhou = ed.alinhou;
    ed.alinhou = null;
    const tamanho = ed.fraseTamanho;
    ed.fraseTamanho = null;
    // revisao da 0.9.5: a exibicao do palco fica a de antes da primeira edicao; Ajustar, o zoom, trocar de formato e
    // mudar o tamanho da janela a refazem
    if (!vista.k && area.dataset.pronto === '1' && area.dataset.formato === vista.formato &&
        !(ed.kDaEdicao && ed.kDaEdicao.formato === vista.formato) && area.querySelector('.mundo')) {
      ed.kDaEdicao = { formato: vista.formato, k: atual(), paineis: paineisDoPalco() };
    }
    return desenharPalco(area, m.palco, { usarVista: true, editavel: true }).then(function () {
      if (comEdicoes()) descreverMembro(m);
      atualizarSelo();
      marcarSelecao();
      atualizarBarra();
      if (alinhou) mostrarNoQuadro(area, r, alinhou);
      else if (quem) mostrarAlinhamento(area, r, quem);
      // o tamanho digitado (M7b, D3): a frase vem antes da do alinhamento, quando ele encostou em outro elemento
      if (tamanho) {
        const depois = document.getElementById('ed-mensagem').textContent;
        mensagem(tamanho + (depois && depois !== tamanho ? ' ' + depois : ''));
      }
      if (focar && ed.selecionado) {
        const alvo = area.querySelector('.rotulo[data-elemento="' + ed.selecionado + '"]');
        if (alvo) alvo.focus();
      }
      // Linhas do DA (0.9.4): o texto editado nunca quebra sozinho. A tinta medida no palco diz se ele passa da
      // borda deste formato (conferirBorda); o controle da quebra mostra o texto de agora
      conferirBorda(area, m);
      if (controleAberto()) desenharControle(null);
      // 0.9.4: o campo do texto no palco aberto volta sobre o texto desenhado de novo
      if (ed.noPalco) montarCampoNoPalco();
      return null;
    });
  }
  /* a familia tem edicao do DA: as edicoes do palco ou uma quebra de linha mudada (M7b, C4) */
  function comEdicoes() { return edicoesDa().length > 0 || quebrasDa(vista.familia).length > 0; }
  /* o Vapt alinha de novo depois de cada edicao (decisao 168), tambem a das setas e do + e -, que nao passam pelo
     encaixe do arraste: quando a ultima edicao encostou na linha de outro elemento, a mesma linha discreta do
     arraste fica no palco e a tela diz o que aconteceu */
  function mostrarAlinhamento(area, r, quem) {
    const g = mundos.get(area);
    if (!g) return;
    const melhor = { x: null, y: null };
    (r.alinhados || []).forEach(function (a) {
      if (a.formato === vista.formato && a.elementos.indexOf(quem) >= 0) melhor[a.eixo] = { valor: a.valor };
    });
    if (!melhor.x && !melhor.y) return;
    guias(g, melhor, g.modelo);
    mensagem('Ficou alinhado com outro elemento, pela linha que aparece no palco. Desfazer volta ao lugar de antes.');
  }
  function descreverMembro(m) {
    const no = document.getElementById('variante-palco');
    limpar(no);
    no.hidden = false;
    no.appendChild(el('span', 'Com as suas edições', 'var-numero'));
    no.appendChild(el('span', vista.grupo && formatosDoGrupo(vista.grupo).length > 1 ?
      'Você edita este arquivo, e os outros arquivos da família seguem este layout.' :
      'As suas edições valem para este arquivo.', 'var-palco-descricao'));
    /* 0.9.6 (aprovacao soberana): na familia confirmada, a falha que o DA aceitou fica em tom de aviso aceito, sem o
       vermelho de erro, e a frase diz que ele confirmou assim. O membro sem layout continua em vermelho */
    const aceito = familiaConfirmada() && !membroSemLayout(m);
    marcasDa({ falhas: m.falhas, decisoes_do_da: m.decisoes_do_da, avisos: m.avisos }).forEach(function (x) {
      const forte = x[2] === 'forte';
      no.appendChild(el('span', forte && aceito ? AVISO_ACEITO + ' ' + x[1] : x[1],
        'var-palco-aviso' + (forte && aceito ? ' aceito' : (x[2] ? ' ' + x[2] : ''))));
    });
  }
  /* F7 (4.10): a familia confirmada abre com o selo dela, antes da previa (atualizarSelo, depois dela, chegava tarde e,
     sem a previa, nunca); o selo da proposta diz "ainda sem a sua confirmação", e ali seria falso */
  function seloDaConfirmada() { if (familiaConfirmada()) mostrarSelo(SELO_CONFIRMADA, 'confirmada'); }
  /* o selo da versao da galeria: o numero dela e quantas sao */
  function seloDaVersao(v) {
    const total = document.getElementById('variantes').querySelectorAll('[role=tab]').length;
    return 'Versão ' + v.ordem + ' de ' + total + ', ' + SELO_VARIANTE;
  }
  function atualizarSelo() {
    const copia = copiaValendo();
    if (familiaConfirmada()) mostrarSelo(SELO_CONFIRMADA, 'confirmada');
    else if (copia) mostrarSelo(notaCopiado(nomeDoArquivo(copia.arquivo)), 'proposta'); // decisao 215
    else if (comEdicoes()) mostrarSelo('Com as suas edições, ' + SELO_VARIANTE, 'proposta');
    else seloSemEdicao();
  }
  /* revisao da F7: sem confirmacao, sem copia e sem edicao (o Desfazer da ultima, a confirmacao tirada), o selo volta
     ao de quando a familia abriu: a versao da galeria ou o selo da previa do arquivo. Com a previa de outro arquivo
     (a troca de familia em curso), nada muda: mostrarFormato refaz o selo */
  function seloSemEdicao() {
    const m = vista.modeloDe === vista.formato ? vista.modelo : null;
    if (!m) return;
    const v = variantesDe(m).find(function (x) { return x.id === vista.variante; });
    if (v) mostrarSelo(seloDaVersao(v), 'proposta');
    else if (!variantesDe(m).length) mostrarSelo(SELOS[m.selo] || '', m.selo);
  }
  /* ------------------------------------------------ como fica em cada arquivo (decisao 199, 6; 0.10.0)
     Cada arquivo da familia diz em palavras como ficou: "Igual ao seu", "Ajustado pelo Vapt" com a frase de cada
     ajuste, ou "Pede ajuste" com o valor. O arquivo de edicao vem primeiro, com o selo dele. Nada calado: o aviso que
     o Vapt deu no arquivo (a forma que passa da borda, por exemplo) fica embaixo do selo */
  /* revisao da 0.10.0: a faixa embaixo do palco comia a altura dele abaixo de 1500 px (no 1366 x 768, a peca com 173
     px contra miniaturas de 100). A faixa vira coluna a direita do palco tambem na janela deitada quando o arquivo de
     edicao e em pe ou quadrado: o palco guarda a altura. O arquivo deitado na janela estreita continua com a faixa
     embaixo, que ali tira pouca altura de uma peca baixa */
  function faixaEmColuna() {
    if (window.innerWidth >= MINI_MEMBRO.janela_coluna) return true;
    if (window.innerWidth <= window.innerHeight || !vista.grupo) return false;
    const x = formatoDaFamilia(arquivoDeEdicao());
    if (!x) return false;
    const g = grausDoGiro(x);
    const W = g === 90 || g === 270 ? x.altura : x.largura;
    const H = g === 90 || g === 270 ? x.largura : x.altura;
    return W <= H * MINI_MEMBRO.coluna_ate_proporcao;
  }
  function marcarFaixa() {
    const mesa = document.querySelector('.mesa-palco');
    if (mesa) mesa.classList.toggle('faixa-coluna', faixaEmColuna());
  }
  function alturaDaFaixa() {
    if (window.innerHeight > 800) return MINI_MEMBRO.altura;
    return faixaEmColuna() ? MINI_MEMBRO.baixa_coluna : MINI_MEMBRO.baixa;
  }
  function larguraDaFaixa() {
    if (!faixaEmColuna()) return MINI_MEMBRO.largura;
    return window.innerWidth >= MINI_MEMBRO.janela_coluna ? MINI_MEMBRO.coluna : MINI_MEMBRO.coluna_estreita;
  }
  function situacaoDaCopia(m) {
    if (membroSemLayout(m)) return 'pede';
    if (m.arquivo_de_edicao) return m.falhas.length ? 'pede' : 'seu';
    if (m.situacao === 'pede_ajuste' || m.falhas.length) return 'pede';
    if (m.situacao === 'ajustado' || (m.ajustes && m.ajustes.length)) return 'ajustado';
    return 'igual';
  }
  /* a frase do motor depois dos dois pontos comeca em minuscula, menos a sigla */
  function depoisDoDoisPontos(t) {
    t = String(t || '').trim();
    return t.length > 1 && t.charAt(1) === t.charAt(1).toLowerCase() ? t.charAt(0).toLowerCase() + t.slice(1) : t;
  }
  function seloDaCopia(m) {
    const tipo = situacaoDaCopia(m);
    const aceito = familiaConfirmada() && !membroSemLayout(m);
    if (tipo === 'pede') {
      return { tipo: tipo, rotulo: aceito ? MARCA_ACEITA : SELO_PEDE, aceito: aceito, frase: frasesUnicas(m.falhas) };
    }
    if (tipo === 'ajustado') {
      return { tipo: tipo, rotulo: SELO_AJUSTADO, frase: (m.ajustes || []).map(function (a) { return a.frase; }).join(' ') };
    }
    if (tipo === 'seu') return { tipo: tipo, rotulo: SELO_SEU, frase: comEdicoes() ? 'Com as suas edições.' : '' };
    return { tipo: tipo, rotulo: SELO_IGUAL, frase: '' };
  }
  /* o selo em palavras: o rotulo (a marca de aviso, quando pede ajuste) e a frase depois dos dois pontos */
  function linhaDoSelo(s, classe) {
    const p = el('p', null, 'selo-copia selo-' + s.tipo + (classe ? ' ' + classe : ''));
    if (s.tipo === 'pede') {
      const marca = el('span', s.rotulo, 'marca-aviso ' + (s.aceito ? 'aceito' : 'forte'));
      marca.title = (s.aceito ? AVISO_ACEITO + ' ' : '') + s.frase;
      p.appendChild(marca);
    } else {
      p.appendChild(el('span', s.rotulo, 'selo-rotulo'));
    }
    if (s.frase) p.appendChild(el('span', ': ' + depoisDoDoisPontos(s.frase), 'selo-frase'));
    p.title = s.rotulo + (s.frase ? ': ' + depoisDoDoisPontos(s.frase) : '');
    return p;
  }
  /* o que o Vapt avisou neste arquivo, alem do selo (a forma que passa da borda, a forma conferida pela caixa) */
  function avisosDaCopia(m) { return listaDeAvisos(m).join(' '); }
  /* 0.38.0 (n 248 (4)): os avisos do arquivo, cada frase uma vez, sem os que ja estao nos ajustes. O "Ver grande" poe
     um item por aviso; o cartao da faixa e a janela Conferir juntam as frases */
  function listaDeAvisos(m) {
    const ja = (m.ajustes || []).map(function (a) { return a.frase; });
    const lista = [];
    (m.avisos || []).forEach(function (a) {
      if (ja.indexOf(a.texto) < 0 && lista.indexOf(a.texto) < 0) lista.push(a.texto);
    });
    return lista;
  }
  function ordenarMembros(membros) {
    const ordem = { pede: 0, ajustado: 1, seu: 2, igual: 3 };
    return membros.map(function (m, i) { return [m, i]; }).sort(function (a, b) {
      // o arquivo de edicao abre a faixa; na janela Conferir, a ordem e a do que precisa do olhar do DA
      return (ordem[situacaoDaCopia(a[0])] - ordem[situacaoDaCopia(b[0])]) || (a[1] - b[1]);
    }).map(function (x) { return x[0]; });
  }
  function rotuloDoArquivo(m, s) {
    return nomeDoArquivo(m.formato) + ', ' + s.rotulo + (s.frase ? ': ' + depoisDoDoisPontos(s.frase) : '');
  }
  function textosDoArquivo(no, m) {
    const x = formatoDaFamilia(m.formato);
    const linha = el('span', null, 'membro-linha');
    // revisao da 0.10.0: o nome do arquivo e a medida, como no passo 5; o giro vem na etiqueta ao lado
    linha.appendChild(el('span', x ? medidaDoArquivo(x, m.formato) : dimensao(m.palco.largura, m.palco.altura), 'membro-nome'));
    const giro = etiquetaDoGiro(x);
    if (giro) linha.appendChild(el('span', giro, 'etiqueta-giro'));
    no.appendChild(linha);
  }
  function montarMembros(r) {
    const sec = document.getElementById('membros');
    const lista = document.getElementById('membros-lista');
    limpar(lista);
    ed.bordas = { previa: r, formatos: {} };
    // a familia de um arquivo so nao tem o que mostrar na faixa: o palco ja e o arquivo
    sec.hidden = r.membros.length < 2;
    const ref = r.membros.filter(function (m) { return m.arquivo_de_edicao; });
    const outros = r.membros.filter(function (m) { return !m.arquivo_de_edicao; });
    ref.concat(outros).forEach(function (m, i) {
      const seu = !!m.arquivo_de_edicao;
      const s = seloDaCopia(m);
      const b = seu ? el('div', null, 'membro membro-seu') : botao(null, 'membro');
      b.dataset.formato = m.formato;
      b.dataset.situacao = s.tipo;
      b.style.animationDelay = (i * 35) + 'ms';
      if (seu) b.setAttribute('aria-current', 'true');
      b.setAttribute('aria-label', rotuloDoArquivo(m, s) + (decisoes(m).length ? ', decisão do DA' : '') +
        (seu ? '' : '. Clique para ver grande.'));
      const quadro = el('div', null, 'membro-quadro');
      const mini = el('div', null, 'mini-palco');
      caixaMini(mini, m.palco.largura, m.palco.altura, larguraDaFaixa(), alturaDaFaixa());
      quadro.style.height = alturaDaFaixa() + 'px';
      quadro.appendChild(mini);
      b.appendChild(quadro);
      textosDoArquivo(b, m);
      b.appendChild(linhaDoSelo(s));
      const av = avisosDaCopia(m);
      if (av) { const nota = el('p', av, 'selo-nota'); nota.title = av; b.appendChild(nota); }
      if (decisoes(m).length) {
        const d = el('span', MARCA_DO_DA, 'marca-aviso do-da');
        d.title = frasesUnicas(decisoes(m));
        b.appendChild(d);
      }
      // so para ver: o clique abre o "Ver grande" do arquivo, que nunca edita (decisao 199, 1)
      if (!seu) b.addEventListener('click', function () { abrirVerGrande(m.formato); });
      lista.appendChild(b);
      desenharPalco(mini, m.palco, { miniatura: true }).then(function () {
        // Linhas do DA (0.9.4): a tinta medida do texto editado neste membro passa da borda dele?
        if (ed.previa !== r) return;
        if (!textoPassaDaBorda(mini, m)) return;
        ed.bordas.formatos[m.formato] = true;
        b.classList.add('na-borda');
        const s = el('span', MARCA_BORDA, 'marca-aviso ' + (familiaConfirmada() ? 'aceito' : 'forte'));
        s.title = TEXTO_NA_BORDA;
        b.appendChild(s);
        b.setAttribute('aria-label', b.getAttribute('aria-label') + ', ' + MARCA_BORDA);
        atualizarBotaoFamilia();
        mostrarBorda();
        marcarBordaNoPalco();
      });
    });
  }
  /* ------------------------------------------------ Ver grande (decisao 199, 6): so leitura
     O arquivo da faixa em tamanho grande, pela mesma previa do "Salvar e seguir". "Mostrar o seu por cima" desenha o
     arquivo de edicao transparente por cima, na escala deste arquivo (a do lado que aperta, centrada), e o contorno tracejado
     marca o que o Vapt ajustou ou o que pede ajuste. Daqui saem "Separar em familia propria" e, na familia sem
     edicao, "Trocar o arquivo de edicao para este", cada um com a janela do servidor */
  const VER_GRANDE = { largura: 620, altura: 0.62 };
  function membroDaPrevia(fid) {
    return ed.previa ? ed.previa.membros.find(function (x) { return x.formato === fid; }) || null : null;
  }
  function contornos(area, m, ids, k) {
    const camada = el('div', null, 'contornos');
    (m.palco.elementos || []).forEach(function (e) {
      if (ids.indexOf(e.id) < 0 || !e.caixa) return;
      const c = e.caixa;
      const d = el('div', null, 'contorno-ajuste');
      d.style.left = (c[0] * k) + 'px';
      d.style.top = (c[1] * k) + 'px';
      d.style.width = Math.max(2, (c[2] - c[0]) * k) + 'px';
      d.style.height = Math.max(2, (c[3] - c[1]) * k) + 'px';
      camada.appendChild(d);
    });
    area.appendChild(camada);
  }
  /* revisao da 0.10.0: o arquivo de edicao inteiro centrado por cima mostrava o titulo em dobro e a assinatura sobre o
     azul num arquivo "Igual ao seu", porque a copia nao e uma escala do quadro todo. Agora o "seu por cima" e o
     contorno de cada elemento do seu arquivo levado a este pela mesma conta da copia (seu_levado, do motor): no
     arquivo igual, o contorno cai em cima do elemento; no ajustado, mostra de onde o Vapt o tirou */
  function porCima(area, m, ligado, k) {
    const velho = area.querySelector('.por-cima');
    if (velho) velho.remove();
    if (!ligado || m.arquivo_de_edicao || !(m.seu_levado || []).length) return Promise.resolve(null);
    const camada = el('div', null, 'por-cima');
    m.seu_levado.forEach(function (e) {
      const c = e.caixa;
      const d = el('div', null, 'contorno-seu');
      d.dataset.elemento = e.id;
      d.style.left = (c[0] * k) + 'px';
      d.style.top = (c[1] * k) + 'px';
      d.style.width = Math.max(2, (c[2] - c[0]) * k) + 'px';
      d.style.height = Math.max(2, (c[3] - c[1]) * k) + 'px';
      camada.appendChild(d);
    });
    area.appendChild(camada);
    return Promise.resolve(camada);
  }
  function abrirVerGrande(fid) {
    const m = membroDaPrevia(fid);
    if (!m) return;
    const d = document.getElementById('ver-grande');
    const s = seloDaCopia(m);
    const x = formatoDaFamilia(fid);
    // revisao da 0.10.0: o nome do arquivo para o DA; o girado aparece em pe, com a medida em pe dita
    document.getElementById('ver-grande-titulo').textContent = nomeDoArquivo(fid) + (grausDoGiro(x) ?
      '. Aqui ele aparece em pé, ' + dimensao(m.palco.largura, m.palco.altura) + ', como o público vê.' : '');
    const novoSelo = linhaDoSelo(s);
    novoSelo.id = 'ver-grande-selo';
    document.getElementById('ver-grande-selo').replaceWith(novoSelo);
    const frases = document.getElementById('ver-grande-frases');
    limpar(frases);
    (m.ajustes || []).forEach(function (a) { item(frases, a.frase, 'frase-ajuste'); });
    (m.falhas || []).forEach(function (f) { item(frases, f.texto, 'frase-falha'); });
    listaDeAvisos(m).forEach(function (av) { item(frases, av, 'frase-aviso'); });
    if (!frases.children.length) item(frases, 'O Vapt copiou o seu layout sem mudar nada neste arquivo.', 'frase-igual');
    const atos = document.getElementById('ver-grande-atos');
    limpar(atos);
    const g = vista.grupo;
    if (g && escrita && formatosDoGrupo(g).length > 1) {
      atos.appendChild(botaoAto('Separar em família própria', 'familia_separar', { familia: g.id, arquivo: fid },
        'botao' + (s.tipo === 'pede' ? ' botao-acento' : '')));
      atos.appendChild(el('p', 'O arquivo separado ganha o layout próprio, editado nele mesmo.', 'nota'));
      if (familiaSemEdicao(g.id)) {
        atos.appendChild(botaoAto('Trocar o arquivo de edição para este', 'familia_arquivo',
          { familia: g.id, arquivo: fid }, 'botao'));
      }
    }
    const area = document.getElementById('ver-grande-palco');
    limpar(area);
    const mini = el('div', null, 'mini-palco');
    const alto = Math.max(240, Math.round(window.innerHeight * VER_GRANDE.altura));
    caixaMini(mini, m.palco.largura, m.palco.altura, Math.min(VER_GRANDE.largura, window.innerWidth - 120), alto);
    area.style.width = mini.style.width;
    area.style.height = mini.style.height;
    area.appendChild(mini);
    const b = document.getElementById('ver-grande-por-cima');
    b.setAttribute('aria-pressed', 'false');
    b.hidden = !!m.arquivo_de_edicao;
    const ids = [];
    (m.ajustes || []).concat(m.falhas || []).forEach(function (a) { (a.elementos || []).forEach(function (k) { ids.push(k); }); });
    d.dataset.formato = fid;
    d.dataset.pronto = '';
    const fechar = d.querySelector('[data-resposta=fechar]');
    const antes = document.activeElement;
    function aoPorCima() {
      const ligado = b.getAttribute('aria-pressed') !== 'true';
      b.setAttribute('aria-pressed', ligado ? 'true' : 'false');
      porCima(area, m, ligado, parseFloat(mini.style.width) / m.palco.largura);
    }
    function fim() {
      b.removeEventListener('click', aoPorCima);
      fechar.removeEventListener('click', fim);
      d.removeEventListener('close', aoFechar);
      if (d.open) d.close();
      if (antes && antes.focus && antes.isConnected) antes.focus();
    }
    // o evento close chega depois, numa tarefa propria: o de um fechamento anterior nao fecha a janela que ja reabriu
    function aoFechar() { if (!d.open) fim(); }
    b.addEventListener('click', aoPorCima);
    fechar.addEventListener('click', fim);
    d.addEventListener('close', aoFechar);
    // os botoes de ato fecham a janela antes de abrir a do servidor
    atos.querySelectorAll('button[data-ato]').forEach(function (x) { x.addEventListener('click', fim); });
    d.showModal();
    document.getElementById('ver-grande-titulo').focus();
    desenharPalco(mini, m.palco, { miniatura: true }).then(function () {
      const k = parseFloat(mini.style.width) / m.palco.largura;
      if (ids.length) contornos(area, m, ids, k);
      d.dataset.pronto = '1';
    });
  }

  /* ------------------------------------------------ Conferir os N arquivos (decisao 199, 5)
     O "Confirmar familia" abre a janela do servidor com a lista: primeiro os que pedem ajuste, depois os ajustados e o
     arquivo de edicao, e os iguais recolhidos. O contador e o filtro ajudam na familia grande */
  const FILTROS = [['todos', 'Todos'], ['pede', 'Pedem ajuste'], ['ajustado', 'Ajustados'], ['igual', 'Iguais']];
  function contagemDaFamilia(membros) {
    const n = { pede: 0, ajustado: 0, igual: 0, seu: 0 };
    membros.forEach(function (m) { n[situacaoDaCopia(m)] += 1; });
    const partes = [];
    if (n.pede) partes.push(n.pede === 1 ? '1 pede ajuste' : n.pede + ' pedem ajuste');
    if (n.ajustado) partes.push(n.ajustado === 1 ? '1 ajustado pelo Vapt' : n.ajustado + ' ajustados pelo Vapt');
    if (n.igual) partes.push(n.igual === 1 ? '1 igual ao seu' : n.igual + ' iguais ao seu');
    return { n: n, texto: partes.length ? listaDeNomes(partes) + '.' : '' };
  }
  function linhaDaConferencia(m, lado) {
    const s = seloDaCopia(m);
    const li = el('li', null, 'conferir-item');
    li.dataset.situacao = s.tipo;
    li.dataset.formato = m.formato;
    const q = el('div', null, 'conferir-quadro');
    const mini = el('div', null, 'mini-palco');
    caixaMini(mini, m.palco.largura, m.palco.altura, lado || 72, lado || 72);
    q.appendChild(mini);
    li.appendChild(q);
    const t = el('div', null, 'conferir-textos');
    textosDoArquivo(t, m);
    t.appendChild(linhaDoSelo(s));
    const av = avisosDaCopia(m);
    if (av) t.appendChild(el('p', av, 'selo-nota'));
    li.appendChild(t);
    desenharPalco(mini, m.palco, { miniatura: true });
    return li;
  }
  /* F3 da critica de 10/12 (4.5): a familia de 1 arquivo tambem mostra o arquivo como vai sair, maior, com as
     edicoes (a mesma previa do "Salvar e seguir") */
  const LADO_DA_CONFERENCIA_UNICA = 200;
  /* a previa da janela so quando ela esta pronta: depois de uma previa que falhou, a de antes nao tem a ultima edicao,
     e a janela fica so com o texto do servidor */
  function previaDaJanela() {
    const r = ed.previa;
    return r && r.membros.length && raiz.dataset.previa === 'pronta' ? r : null;
  }
  function extraDaFamilia() {
    const r = previaDaJanela();
    if (!r) return null;
    if (r.membros.length === 1) {
      const um = el('div', null, 'conferir conferir-um');
      const lista = el('ol', null, 'conferir-lista');
      lista.appendChild(linhaDaConferencia(r.membros[0], LADO_DA_CONFERENCIA_UNICA));
      um.appendChild(lista);
      return um;
    }
    const caixa = el('div', null, 'conferir');
    const c = contagemDaFamilia(r.membros);
    const topo = el('div', null, 'conferir-topo');
    topo.appendChild(el('p', c.texto, 'conferir-contagem'));
    const filtro = el('div', null, 'segmentado conferir-filtro');
    filtro.setAttribute('role', 'group');
    filtro.setAttribute('aria-label', 'Mostrar');
    topo.appendChild(filtro);
    caixa.appendChild(topo);
    const lista = el('ol', null, 'conferir-lista');
    const iguais = el('details', null, 'conferir-iguais');
    const listaIguais = el('ol', null, 'conferir-lista');
    iguais.appendChild(el('summary', c.n.igual === 1 ? '1 arquivo igual ao seu' : c.n.igual + ' arquivos iguais ao seu'));
    iguais.appendChild(listaIguais);
    ordenarMembros(r.membros).forEach(function (m) {
      (situacaoDaCopia(m) === 'igual' ? listaIguais : lista).appendChild(linhaDaConferencia(m));
    });
    caixa.appendChild(lista);
    if (c.n.igual) caixa.appendChild(iguais);
    FILTROS.forEach(function (f) {
      if (f[0] !== 'todos' && !c.n[f[0]]) return;
      const b = botao(f[1], 'botao-vista');
      b.dataset.filtro = f[0];
      b.setAttribute('aria-pressed', f[0] === 'todos' ? 'true' : 'false');
      b.addEventListener('click', function () {
        filtro.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        caixa.querySelectorAll('.conferir-item').forEach(function (li) {
          li.hidden = f[0] !== 'todos' && li.dataset.situacao !== f[0];
        });
        if (f[0] === 'igual') iguais.open = true;
        iguais.hidden = f[0] !== 'todos' && f[0] !== 'igual';
      });
      filtro.appendChild(b);
    });
    return caixa;
  }
  function nomes(lista) { return lista.map(function (x) { return x.nome || 'sem nome'; }).join(', '); }
  /* o piso que o DA furou no membro (M7b, D5); a previa sem o campo nao tem decisao */
  function decisoes(m) { return m.decisoes_do_da || []; }
  function montarResumo(r) {
    const partes = [];
    // decisao 215: de onde veio o layout, e o que o Vapt ajustou na hora da copia (resposta 6 do Duda: as frases da
    // escada ficam aqui e na janela, nunca como alerta no palco)
    const copia = copiaDa(vista.familia);
    if (copia && r.copia_sem_efeito) {
      partes.push(copiaSemEfeito(nomeDoArquivo(copia.arquivo), nomeDoArquivo(r.copia_sem_efeito.arquivo)));
    } else if (copia) {
      partes.push('Layout copiado do ' + nomeDoArquivo(copia.arquivo) + '.');
      if ((copia.frases || []).length) partes.push('Na hora da cópia: ' + copia.frases.join(' '));
    }
    if (r.textos_editados.length) partes.push('Texto editado nesta família: ' + nomes(r.textos_editados) + '.');
    /* 0.15.0 (decisao 204): o grafismo que a versao da galeria tirou vem com origem 'vapt' e ganha "Devolver" */
    const doVapt = r.apagados.filter(function (x) { return x.origem === 'vapt'; });
    const doDa = r.apagados.filter(function (x) { return x.origem !== 'vapt'; });
    if (doDa.length) partes.push('Tirado desta família: ' + nomes(doDa) + '.');
    if (doVapt.length) partes.push('O Vapt tirou desta versão: ' + nomes(doVapt) + '.');
    const quebras = quebrasDa(vista.familia).length;
    if (quebras) partes.push(quebras === 1 ? 'Quebra de linha mudada em 1 texto desta família.' :
      'Quebra de linha mudada em ' + quebras + ' textos desta família.');
    /* 0.9.6 (aprovacao soberana): o "Pede ajuste" e aviso. O DA decide olhando; confirmar nunca trava o job */
    if (r.membros.some(function (m) { return m.falhas.length && !membroSemLayout(m); })) {
      partes.push(familiaConfirmada() ? AVISO_ACEITO_NA_FAMILIA : PODE_CONFIRMAR_COM_AVISO);
    }
    /* o membro devolvido fica sem layout mesmo com a familia confirmada: a tela diz qual e o que fazer */
    const semLayout = r.membros.filter(membroSemLayout);
    if (semLayout.length) {
      partes.push((semLayout.length === 1 ? 'O arquivo ' + nomeDoArquivo(semLayout[0].formato) + ' fica' : 'Os arquivos ' +
        listaDeNomes(semLayout.map(function (m) { return nomeDoArquivo(m.formato); })) + ' ficam') +
        ' sem layout, mesmo com a família confirmada. ' + frasesUnicas(semLayout.map(function (m) {
          return m.falhas[0];
        })));
    }
    const resumo = document.getElementById('resumo-edicao');
    resumo.textContent = partes.join(' ');
    doVapt.forEach(function (x) {
      const b = botao('Devolver ' + (x.nome || 'o elemento'), 'botao-vista');
      b.dataset.devolver = x.elemento;
      if (!editavel()) b.disabled = true;
      b.addEventListener('click', function () { devolver(x.elemento); });
      resumo.appendChild(document.createTextNode(' '));
      resumo.appendChild(b);
    });
  }
  /* 0.9.6: o membro que a previa traz devolvido (sem versao da galeria, ou com a quebra sem medida): a confirmacao da
     familia nao monta o layout dele, e a marca nunca vira "Aprovado por você" */
  function membroSemLayout(m) {
    return m.situacao === 'devolvido' || m.falhas.some(function (f) {
      return f.codigo === V.codigos.FORMATO_DEVOLVIDO || f.codigo === V.codigos.QUEBRA_SEM_MEDIDA;
    });
  }
  function atualizarBotaoFamilia() {
    // decisao 219: o bloco das ofertas segue a familia (edicao, Desfazer, confirmacao, cartao do palco)
    montarOfertas();
    atualizarCartoes(); // F1: o cartao e a nota da galeria seguem a confirmacao
    botaoDaFamilia();
  }
  /* o "Confirmar família" da familia aberta. Revisao da 0.38.0: so com o palco dela. Enquanto ele monta ou depois que
     falhou, o botao fica desligado (o palco ainda e o de antes, ou nao veio), e os dados ja sao os da familia aberta:
     o clique nunca confirma a familia que o DA nao esta vendo */
  function botaoDaFamilia() {
    const b = document.getElementById('confirmar-familia');
    if (!editavel()) { b.disabled = true; return; }
    const conf = familiaConfirmada();
    // a versao confirmada e a que o DA escolheu (clique na galeria ou edicao sobre ela), gravada no rascunho; a
    // primeira versao que a tela mostra sozinha nao conta como escolha
    const f = rascunho.familias[vista.familia];
    const versao = temGaleria() ? ((f && f.versao) || null) : null;
    const semEscolha = temGaleria() && !versao;
    // um formato da familia espera a confirmacao de um valor de spec no passo 1: o servidor recusa a confirmacao
    const doGrupo = vista.grupo ? formatosDoGrupo(vista.grupo) : [];
    const semSpecProprio = doGrupo.some(function (x) { return x.motivo === MOTIVO_SEM_SPEC; });
    const semSpecDaMestre = doGrupo.some(function (x) { return x.motivo === MOTIVO_SEM_SPEC_DA_MESTRE; });
    const semSpec = semSpecProprio || semSpecDaMestre;
    // 0.9.6 (aprovacao soberana): o texto editado que passa da borda de um membro e aviso, e o DA pode confirmar
    // assim (o render corta na borda, como o palco mostra). O botao so leva o aviso no title
    const naBorda = formatosNaBorda().length > 0;
    const semBorda = false;
    // a previa da ultima mudanca ainda nao voltou (revisao 2 do C): o DA confirma a familia que viu
    const semPrevia = esperandoPrevia();
    // o rascunho que nao gravou (revisao 1 da fase D): a familia confirmada seria a gravada antes, sem a ultima escolha
    const semGravar = raiz.dataset.rascunho === 'erro';
    const palcoErro = document.getElementById('palco').dataset.pronto === 'erro';
    const semPalco = vista.modeloDe !== vista.formato || palcoErro;
    b.textContent = conf ? SELO_CONFIRMADA : 'Confirmar família';
    b.disabled = conf || semEscolha || semSpec || semBorda || semPrevia || semGravar || semPalco;
    // 0.39.0 (n 249 (7)): sem o palco, a dica dele vem antes das outras (sem o palco, a tela nao sabe o resto); a
    // familia ja confirmada fica sem dica, como antes
    b.title = semPalco ? (conf ? '' : (palcoErro ? FAMILIA_PALCO_ERRO : FAMILIA_PALCO_MONTANDO)) : semSpecProprio ? FAMILIA_SEM_SPEC : (semSpecDaMestre ? FAMILIA_SEM_SPEC_DA_MESTRE :
      (semEscolha ? 'Escolha uma versão na galeria antes de confirmar a família.' :
        (semPrevia ? FAMILIA_ESPERA_PREVIA : (semGravar ? FAMILIA_SEM_GRAVAR : (naBorda && !conf ? TEXTO_NA_BORDA :
          '')))));
    b.dataset.ato = 'familia';
    b.dataset.dados = JSON.stringify({ familia: vista.familia, versao: versao });
  }
  /* a lista do grupo de uma edicao (M7b, D1), em texto, para comparar duas edicoes */
  function grupoDe(e) { return JSON.stringify(e.elementos || [e.elemento]); }
  function novaEdicao(e, juntar) {
    // decisao 199 (1): so o arquivo de edicao aceita edicao; as edicoes sao fracoes dele e nunca mudam de base
    if (!noArquivoDeEdicao()) { mensagem(NAO_EDITA_AQUI, true); return null; }
    const f = familiaAtual();
    const ult = f.edicoes[f.edicoes.length - 1];
    if (juntar && ult && ult.acao === 'mover' && e.acao === 'mover' && grupoDe(ult) === grupoDe(e)) {
      ult.dx = fracao(ult.dx + e.dx);
      ult.dy = fracao(ult.dy + e.dy);
    } else if (juntar && ult && ult.acao === 'alinhar_texto' && e.acao === 'alinhar_texto' &&
               ult.elemento === e.elemento) {
      // 0.12.0: os cliques seguidos no alinhamento do mesmo texto sao uma edicao so (Desfazer volta ao de antes deles)
      ult.alinhamento = e.alinhamento;
    } else {
      f.edicoes.push(e);
      contarNoCronometro('edicoes'); // a seta que junta com a anterior e a mesma edicao
    }
    if (temGaleria()) f.versao = versaoDaFamilia();
    tirarConfirmacao(f);
    ed.ultimaEdicao = e.elemento;
    mudouRascunho();
    atualizarBotaoFamilia();
    return pedirPrevia();
  }
  /* a edicao de um elemento, ou do grupo (M7b, D1): com dois ou mais, a lista vai junto e o primeiro e o elemento.
     No escalar do grupo, fx e fy sao fracoes da caixa que junta o grupo, e cada arquivo da familia escala o grupo em
     volta do mesmo ponto dele */
  function edicaoDe(ids, acao) {
    const lista = [].concat(ids);
    const e = { elemento: lista[0], acao: acao };
    if (lista.length > 1) e.elementos = lista;
    return e;
  }
  function moverPor(ids, dx, dy, juntar) {
    const m = modeloDoPalco();
    const e = edicaoDe(ids, 'mover');
    e.dx = fracao(dx / m.largura);
    e.dy = fracao(dy / m.altura);
    return novaEdicao(e, juntar);
  }
  /* o fator para no limite do tamanho (M7b, D3): Diminuir, Aumentar, + e - e o canto nunca passam dele. Sem espaco
     para mexer, nada e gravado e a tela diz por que */
  /* o ponto fixo de Tamanho, Diminuir, Aumentar e + e - (revisao 1 da fase D): o meio do escolhido, menos no lado em
     que ele chega a borda da peca no arquivo do palco. Ali ele fica preso a borda: o circulo que sangra na base muda
     de tamanho sem sair dela, e o corte que ele tinha no KV nunca aparece. undefined: o meio nos dois eixos.
     Revisao da 0.9.5: quando a ultima edicao dos escolhidos foi uma de tamanho deles (o Tamanho, Diminuir, Aumentar,
     + e - ou o canto), o ponto fixo continua o dela. Cada passo escala em volta do mesmo ponto da peca, e ir a 1000% e
     voltar a 100% devolve a caixa de partida, mesmo quando o elemento passou das bordas no caminho.
     Decisao 222: o esticar nao e escalar, entao o + e o Aumentar depois da barrinha nao herdam o ponto fixo dela (o DA
     puxou uma borda; crescer preso a borda oposta seria uma surpresa) e voltam ao meio, ou a borda da peca */
  function fixoAnterior(ids) {
    const lista = [].concat(ids);
    const chave = lista.join(' ');
    const edicoes = edicoesDa();
    for (let i = edicoes.length - 1; i >= 0; i--) {
      const e = edicoes[i];
      const deles = membrosDa(e);
      if (!deles.some(function (k) { return lista.indexOf(k) >= 0; })) continue;
      // o texto novo e o alinhamento das linhas (0.12.0) nao mudam o lugar
      if (e.acao === 'texto' || e.acao === 'alinhar_texto') continue;
      if (e.acao !== 'escalar' || deles.join(' ') !== chave) return null; // o esticar (222) tambem cai aqui
      return [e.fx === undefined ? 0.5 : e.fx, e.fy === undefined ? 0.5 : e.fy];
    }
    return null;
  }
  function pontoFixo(ids) {
    const m = modeloDoPalco();
    if (!m) return undefined;
    const velho = fixoAnterior(ids);
    if (velho) return velho[0] === 0.5 && velho[1] === 0.5 ? undefined : velho;
    const c = caixaDoGrupo(ids);
    const lado = function (a, b, total) {
      const antes = a <= bordaPx();
      const depois = b >= total - bordaPx();
      return antes && !depois ? 0 : (depois && !antes ? 1 : 0.5);
    };
    const fx = lado(c[0], c[2], m.largura);
    const fy = lado(c[1], c[3], m.altura);
    return fx === 0.5 && fy === 0.5 ? undefined : [fx, fy];
  }
  function escalarNoLugar(ids, fator) {
    const p = pontoFixo(ids);
    return p ? escalarPor(ids, fator, p[0], p[1]) : escalarPor(ids, fator);
  }
  function escalarPor(ids, fator, fx, fy) {
    if (!ids || ![].concat(ids).length) return null;
    const faixa = faixaDoFator([].concat(ids));
    const f = ESPELHO.naFaixa(faixa, fator);
    if (Math.abs(f - 1) <= FATOR_IGUAL) {
      ed.focar = false;
      mensagem(fraseDoLimiteDoTamanho([].concat(ids), fator > 1));
      atualizarBarra();
      return null;
    }
    const e = edicaoDe(ids, 'escalar');
    e.fator = fracao(f);
    if (fx !== undefined) { e.fx = fx; e.fy = fy; }
    return novaEdicao(e, false);
  }
  /* decisao 222: achatar ou esticar um elemento so, cada eixo pelo seu fator (1 nao muda), em volta do ponto fixo
     fx, fy da caixa dele. Cada eixo para no limite do tamanho; sem espaco para mexer, nada e gravado e a tela diz por
     que. O esticar nunca junta com a edicao anterior, como o escalar */
  function esticarPor(id, kx, ky, fx, fy) {
    const fxs = faixaDoEixo(id, 0);
    const fys = faixaDoEixo(id, 1);
    const x = ESPELHO.naFaixa(fxs, kx);
    const y = ESPELHO.naFaixa(fys, ky);
    if (Math.abs(x - 1) <= FATOR_IGUAL && Math.abs(y - 1) <= FATOR_IGUAL) {
      const eixo = Math.abs(kx - 1) > FATOR_IGUAL ? 0 : 1;
      ed.focar = false;
      mensagem(fraseDoLimiteDoEixo(eixo, (eixo ? ky : kx) > 1));
      atualizarBarra();
      return null;
    }
    const e = { elemento: id, acao: 'esticar', fator_x: fracao(x), fator_y: fracao(y) };
    if (fx !== undefined) { e.fx = fx; e.fy = fy; }
    return novaEdicao(e, false);
  }
  /* o ultimo esticar que vale no elemento (o apagar e a caixa copiada voltam ao tamanho de partida) */
  function ultimoEsticar(id) {
    let ult = null;
    edicoesDa().forEach(function (e) {
      if (e.elemento !== id) return;
      if (e.acao === 'apagar' || e.acao === 'caixa') ult = null;
      else if (e.acao === 'esticar') ult = e;
    });
    return ult;
  }
  /* "Voltar a proporcao" (decisao 222): um esticar leva o eixo mexido pelo ultimo esticar ao valor do outro (os dois
     mexidos: a largura vai ao da altura), com o mesmo ponto fixo dele (a borda que o DA deixou parada continua
     parada). O valor do outro eixo ja esta dentro do limite, entao nunca bate nele */
  function voltarAProporcao() {
    const ids = escolhidos();
    if (ids.length !== 1) return null;
    const id = ids[0];
    const ult = ultimoEsticar(id);
    if (!ult) return null;
    const xy = tamanhoXY(id);
    const eixo = Math.abs(ult.fator_x - 1) > FATOR_IGUAL || Math.abs(ult.fator_y - 1) <= FATOR_IGUAL ? 0 : 1;
    const k = xy[1 - eixo] / xy[eixo];
    const e = { elemento: id, acao: 'esticar', fator_x: fracao(eixo ? 1 : k), fator_y: fracao(eixo ? k : 1) };
    if (ult.fx !== undefined) { e.fx = ult.fx; e.fy = ult.fy; }
    ed.focar = true;
    const feito = novaEdicao(e, false);
    if (feito) {
      ed.fraseTamanho = 'A largura e a altura ficaram iguais, em ' + porcento(tamanhoXY(id)[0] * POR_CENTO) +
        '%, em todos os arquivos desta família. 100% é o tamanho antes das suas edições.';
    }
    return feito;
  }
  /* ------------------------------------------------ o tamanho por numero (M7b, D3)
     O tamanho de cada elemento e a conta dos fatores das edicoes de escalar que o levam, sozinho ou no grupo, como o
     Vapt faz (vapt.tela.edicao.escalas): 100% e o tamanho antes das edicoes do DA. O campo Tamanho mostra o
     tamanho do escolhido, ou do grupo quando todos tem o mesmo; o numero digitado vira um escalar so, o que leva do
     tamanho de agora ao digitado. No grupo com tamanhos diferentes, o numero muda o tamanho de agora de cada um.
     Decisao 222: o campo continua mostrando esse tamanho por igual (tamanhoDe, a conta dos escalar); o esticar vai por
     eixo (tamanhoXY, espelho de vapt.tela.edicao.escalas_xy), e o limite vale para cada eixo (faixaDoFator). */
  function limitesEscala() {
    const e = estado.edicao || {};
    return [typeof e.escala_min === 'number' ? e.escala_min : ESCALA_PADRAO[0],
      typeof e.escala_max === 'number' ? e.escala_max : ESCALA_PADRAO[1]];
  }
  // as contas do tamanho estao no ESPELHO, sobre as edicoes da familia aberta
  function membrosDa(e) { return ESPELHO.membros(e); }
  function tamanhoDe(id) { return ESPELHO.tamanhoDe(id, edicoesDa()); }
  function tamanhoXY(id) { return ESPELHO.tamanhoXY(id, edicoesDa()); }
  /* o esticar vale: a largura ou a altura difere do tamanho por igual (mesmo que as duas tenham ficado iguais entre si,
     a linha dos eixos aparece para o numero do campo nunca mentir) */
  function temEsticar(id) {
    const t = tamanhoDe(id);
    const xy = tamanhoXY(id);
    return Math.abs(xy[0] - t) > t * FOLGA_ESCALA || Math.abs(xy[1] - t) > t * FOLGA_ESCALA;
  }
  /* decisao 222: quem pode achatar ou esticar vem do Vapt (estado.edicao.esticar, a mesma regra da previa); sem o
     campo (Vapt antigo), ninguem */
  function esticavel(id) {
    const e = estado.edicao && estado.edicao.esticar;
    return !!(e && e.pode && e.pode.indexOf(id) >= 0);
  }
  /* [menor, maior] fator do eixo (0 largura, 1 altura) que deixa ele dentro dos limites do tamanho */
  function faixaDoEixo(id, eixo) { return ESPELHO.faixaDoEixo(id, eixo, edicoesDa(), limitesEscala()); }
  const NOME_DO_EIXO = ['largura', 'altura'];
  function maiuscula(t) { return t.charAt(0).toUpperCase() + t.slice(1); }
  /* o eixo que limita o tamanho por igual do elemento esticado: o maior para crescer, o menor para diminuir */
  function eixoQueLimita(id, maior) {
    const xy = tamanhoXY(id);
    return maior ? (xy[1] > xy[0] ? 1 : 0) : (xy[1] < xy[0] ? 1 : 0);
  }
  /* a barrinha (ou o Voltar a proporcao) no limite do eixo */
  function fraseDoLimiteDoEixo(eixo, maior) {
    const lim = limitesEscala();
    return 'A ' + NOME_DO_EIXO[eixo] + ' chegou a ' + porcento((maior ? lim[1] : lim[0]) * POR_CENTO) + '%, o ' +
      (maior ? 'máximo.' : 'mínimo.');
  }
  /* Diminuir, Aumentar, + e - e o canto no limite: no elemento esticado, a frase diz o eixo que limita e ate onde o
     Tamanho vai; nos outros, a de antes */
  function fraseDoLimiteDoTamanho(ids, maior) {
    if (ids.length !== 1 || !temEsticar(ids[0])) return fraseDoLimite(maior);
    const id = ids[0];
    const lim = limitesEscala();
    const eixo = eixoQueLimita(id, maior);
    const f = faixaDoFator(ids)[maior ? 1 : 0];
    const borda = porcento((maior ? lim[1] : lim[0]) * POR_CENTO) + '%';
    if (Math.abs(f - 1) <= FATOR_IGUAL) {
      return 'A ' + NOME_DO_EIXO[eixo] + ' já está em ' + borda + ', o ' + (maior ? 'máximo' : 'mínimo') +
        ' de cada lado. O Tamanho não ' + (maior ? 'sobe' : 'desce') + ' mais.';
    }
    return 'A ' + NOME_DO_EIXO[eixo] + ' está em ' + porcento(tamanhoXY(id)[eixo] * POR_CENTO) + '%, e cada lado vai até ' +
      borda + '. Aqui o Tamanho vai até ' + porcento(tamanhoDe(id) * f * POR_CENTO) + '%.';
  }
  /* o tamanho comum dos escolhidos, ou null quando eles tem tamanhos diferentes */
  function tamanhoDaSelecao(ids) {
    if (!ids.length) return null;
    const s = tamanhoDe(ids[0]);
    return ids.every(function (i) { return Math.abs(tamanhoDe(i) - s) <= s * FOLGA_ESCALA; }) ? s : null;
  }
  /* no grupo com tamanhos diferentes (revisao 1 da fase D), o campo mostra o tamanho do grupo desde que ele foi
     escolhido: 100 no comeco. O numero digitado e esse tamanho, como no elemento so: digitar o mesmo numero de novo
     nao grava nada, e o campo mostra o numero que vale agora */
  function baseDoGrupo(ids) {
    const chave = ids.join(' ');
    if (!ed.baseGrupo || ed.baseGrupo.chave !== chave) {
      const t = {};
      ids.forEach(function (i) { t[i] = tamanhoDe(i); });
      ed.baseGrupo = { chave: chave, tamanhos: t };
    }
    return ed.baseGrupo.tamanhos;
  }
  function tamanhoDoGrupo(ids) {
    const base = baseDoGrupo(ids);
    const r = tamanhoDe(ids[0]) / base[ids[0]];
    if (ids.every(function (i) { return Math.abs(tamanhoDe(i) / base[i] - r) <= r * FOLGA_ESCALA; })) return r;
    ed.baseGrupo = null; // um do grupo mudou sozinho: o tamanho de agora volta a ser 100
    baseDoGrupo(ids);
    return 1;
  }
  /* [menor, maior] fator que deixa cada escolhido dentro dos limites do tamanho, em cada eixo (decisao 222; sem
     esticar, os dois eixos sao o tamanho de antes e a faixa e a mesma) */
  function faixaDoFator(ids) { return ESPELHO.faixaDoFator(ids, edicoesDa(), limitesEscala()); }
  function porcento(v) { return String(Math.round(v * CASAS_TAMANHO) / CASAS_TAMANHO).replace('.', ','); }
  function fraseDaFaixa() {
    const lim = limitesEscala();
    return 'O tamanho vai de ' + porcento(lim[0] * POR_CENTO) + '% a ' + porcento(lim[1] * POR_CENTO) + '%.';
  }
  function fraseDoLimite(maior) {
    return (maior ? 'Chegou ao maior tamanho. ' : 'Chegou ao menor tamanho. ') + fraseDaFaixa();
  }
  /* o numero digitado: aceita virgula ou ponto e o % no fim; null sem numero */
  function lerPorcentagem(texto) {
    const t = String(texto || '').replace(/%/g, '').replace(/\s+/g, '').replace(',', '.');
    if (!/^\d+(\.\d+)?$/.test(t) && !/^\.\d+$/.test(t)) return null;
    return parseFloat(t);
  }
  function campoTamanho() { return document.getElementById('ed-tamanho'); }
  function errarTamanho(texto) {
    const campo = campoTamanho();
    campo.setAttribute('aria-invalid', 'true');
    mensagem(texto, true);
    campo.focus();
    campo.select();
  }
  function aplicarTamanho() {
    const ids = escolhidos();
    const campo = campoTamanho();
    if (!ids.length || campo.disabled) return null;
    const v = lerPorcentagem(campo.value);
    const lim = limitesEscala();
    if (v === null) { errarTamanho('Digite o tamanho em número, por exemplo 155. ' + fraseDaFaixa()); return null; }
    const alvo = v / POR_CENTO;
    const atual = tamanhoDaSelecao(ids);
    // decisao 222: no elemento esticado, o limite vale para cada eixo (a conta do Vapt), e o numero que o campo mostra
    // e sempre aceito de volta (o arredondamento de uma casa nao vira um fator fora da faixa)
    const esticado = ids.length === 1 && temEsticar(ids[0]);
    if (esticado) {
      if (porcento(v) === porcento(atual * POR_CENTO)) {
        campo.removeAttribute('aria-invalid');
        delete campo.dataset.sujo;
        mostrarTamanho(ids);
        mensagem('O tamanho já é este.');
        return null;
      }
      const faixa = faixaDoFator(ids);
      const f = alvo / atual;
      if (f < faixa[0] * (1 - FOLGA_ESCALA) || f > faixa[1] * (1 + FOLGA_ESCALA)) {
        const maior = f > faixa[1];
        errarTamanho('Com esse número, a ' + NOME_DO_EIXO[eixoQueLimita(ids[0], maior)] +
          (maior ? ' passaria de ' + porcento(lim[1] * POR_CENTO) : ' ficaria abaixo de ' + porcento(lim[0] * POR_CENTO)) +
          '%. Aqui o Tamanho vai de ' + porcento(atual * faixa[0] * POR_CENTO) + '% a ' +
          porcento(atual * faixa[1] * POR_CENTO) + '%.');
        return null;
      }
    }
    // decisao 222: no grupo com um membro esticado, o limite vale para cada eixo de cada um (escala_fora por eixo),
    // mesmo com o tamanho por igual comum: a conta e a da faixa, mais abaixo
    const grupoEsticado = !esticado && atual !== null && ids.some(temEsticar);
    // o limite vale para o tamanho de cada elemento: no grupo de tamanhos diferentes, o numero e relativo ao grupo e
    // a conta e a de cada um, mais abaixo (revisao 2 da fase D)
    if (!esticado && !grupoEsticado && atual !== null &&
        (alvo < lim[0] * (1 - FOLGA_ESCALA) || alvo > lim[1] * (1 + FOLGA_ESCALA))) {
      errarTamanho(fraseDaFaixa() + ' Digite um número nesse intervalo.');
      return null;
    }
    const fator = alvo / (atual === null ? tamanhoDoGrupo(ids) : atual);
    if (atual === null || grupoEsticado) {
      // tamanhos diferentes: o numero e o tamanho do grupo desde que ele foi escolhido, e nenhum pode passar do limite
      const faixa = faixaDoFator(ids);
      if (fator < faixa[0] * (1 - FOLGA_ESCALA) || fator > faixa[1] * (1 + FOLGA_ESCALA)) {
        // com o tamanho comum, a faixa do Tamanho aqui (a generica diria 25% a 1000% para um numero dentro dela)
        errarTamanho('Com esse número, um dos elementos escolhidos passaria do limite. ' + (atual === null ?
          fraseDaFaixa() : 'Aqui o Tamanho vai de ' + porcento(atual * faixa[0] * POR_CENTO) + '% a ' +
            porcento(atual * faixa[1] * POR_CENTO) + '%.'));
        return null;
      }
    }
    campo.removeAttribute('aria-invalid');
    delete campo.dataset.sujo;
    if (Math.abs(fator - 1) <= FOLGA_ESCALA) {
      mostrarTamanho(ids);
      mensagem('O tamanho já é este.');
      return null;
    }
    ed.fraseTamanho = atual === null ?
      'Os elementos escolhidos têm tamanhos diferentes. Cada um ficou com ' + porcento(v) +
        '% do tamanho que tinha quando você escolheu o grupo.' :
      'O tamanho ficou em ' + porcento(v) + '% em todos os arquivos desta família. 100% é o tamanho antes das suas edições.';
    campo.value = porcento(v);
    const e = edicaoDe(ids, 'escalar');
    e.fator = fracao(fator);
    const p = pontoFixo(ids);
    if (p) { e.fx = p[0]; e.fy = p[1]; }
    return novaEdicao(e, false);
  }
  /* o campo mostra o tamanho dos escolhidos; o numero que o DA esta digitando fica ate ele aplicar ou trocar a escolha */
  function mostrarTamanho(ids) {
    const campo = campoTamanho();
    const aplicar = document.getElementById('ed-tamanho-aplicar');
    const chave = ids.join(' ');
    if (campo.dataset.escolha !== chave) { delete campo.dataset.sujo; campo.removeAttribute('aria-invalid'); }
    campo.dataset.escolha = chave;
    campo.disabled = !ids.length;
    aplicar.disabled = !ids.length;
    if (!ids.length) { campo.value = ''; campo.placeholder = ''; return; }
    const s = tamanhoDaSelecao(ids);
    campo.placeholder = '';
    campo.title = s === null ? FRASE_GRUPO_MISTO :
      'Digite o tamanho em porcentagem e aperte Enter ou Aplicar. 100% é o tamanho antes das suas edições.';
    if (!campo.dataset.sujo) campo.value = porcento((s === null ? tamanhoDoGrupo(ids) : s) * POR_CENTO);
  }
  /* M7b, D2: o elemento escolhido, ou o grupo, encosta na linha do quadro de cada arquivo da familia (a margem dele ou
     a area segura dele); o Vapt faz a conta em cada arquivo, e a previa volta com o resultado */
  function alinharNoQuadro(ids, alvo) {
    if (!ids || ![].concat(ids).length) return null;
    const e = edicaoDe(ids, 'alinhar');
    e.alvo = alvo;
    e.referencia = ed.referencia;
    ed.alinhou = { elemento: e.elemento, alvo: alvo, referencia: e.referencia };
    return novaEdicao(e, false);
  }
  /* 0.12.0: o alinhamento das linhas do texto. O do KV vem da previa (textos_da_quebra, a mesma conta do Vapt:
     null no texto de paragrafos com alinhamentos diferentes, sem botao marcado), senao do palco (alinhamento_kv na
     peca alinhada, senao o alinhamento dela); o de agora e o da ultima edicao de alinhamento do texto, que vale antes
     da previa voltar */
  function alinhamentoKv(id) {
    const t = textoDaQuebra(id);
    if (t && Object.prototype.hasOwnProperty.call(t, 'alinhamento_kv')) return t.alinhamento_kv || null;
    const p = pecasDeTexto(id)[0];
    return p ? (p.alinhamento_kv || p.alinhamento || 'esquerda') : null;
  }
  function alinhamentoEditado(lista, id) {
    let v = null;
    lista.forEach(function (e) {
      if (e.elemento !== id) return;
      if (e.acao === 'apagar') v = null;
      else if (e.acao === 'alinhar_texto') v = e.alinhamento;
    });
    return v;
  }
  function alinhamentoAtual(id) { return alinhamentoEditado(edicoesDa(), id) || alinhamentoKv(id); }
  /* por que o alinhamento do texto fica desligado para o escolhido, ou '' quando ele vale (a regra do Vapt:
     um texto de ponto so, que nao vai como imagem, com a fonte no job) */
  function motivoSemAlinhar(ids, e) {
    if (ids.length > 1) return ALINHAR_SO_UM;
    if (!e) return ALINHAR_SEM_TEXTO;
    if (pecasComoImagem(e.id).length) return ALINHAR_COMO_IMAGEM;
    const ps = pecasDeTexto(e.id);
    if (!ps.length) return ALINHAR_SEM_TEXTO;
    if (ps.length > 1) return ALINHAR_VARIOS_TEXTOS;
    if (ps[0].modo === 'imagem' || (ps[0].faltando && ps[0].faltando.length)) return ALINHAR_SEM_FONTE;
    // o controle da quebra so lista o texto de ponto: sem ele, o texto esta numa caixa de texto do Photoshop
    if (ed.previa && !textoDaQuebra(e.id)) return ALINHAR_EM_CAIXA;
    return '';
  }
  /* o alinhamento das linhas de um texto em todos os arquivos da familia. O clique no alinhamento de agora nao grava
     nada. Os cliques seguidos no mesmo texto ficam numa edicao so; voltar ao alinhamento de antes dela tira a edicao
     (o do KV volta ao KV) */
  function alinharTexto(id, valor) {
    /* o clique que nao pede previa desliga o foco pedido (ed.focar), como escalarNoLugar: senao a proxima previa,
       de outro controle, tiraria o foco do campo em que o DA esta */
    if (!id || !ROTULO_ALINHAMENTO[valor]) { ed.focar = false; return null; }
    if (!noArquivoDeEdicao()) { ed.focar = false; mensagem(NAO_EDITA_AQUI, true); return null; }
    if (ed.noPalco) aplicarTextoNoPalco();
    const kv = alinhamentoKv(id);
    if (valor === alinhamentoAtual(id)) {
      ed.focar = false;
      mensagem('O texto já está alinhado ' + ROTULO_ALINHAMENTO[valor] + '.');
      return null;
    }
    const frase = valor === kv ? 'O texto voltou ao alinhamento do KV.' :
      'O texto ficou alinhado ' + ROTULO_ALINHAMENTO[valor] + ' em todos os arquivos desta família.';
    const f = familiaAtual();
    const ult = f.edicoes[f.edicoes.length - 1];
    let feito;
    if (ult && ult.acao === 'alinhar_texto' && ult.elemento === id) {
      const antes = alinhamentoEditado(f.edicoes.slice(0, -1), id) || kv;
      if (valor === antes) {
        feito = desfazer();
        if (!feito) ed.focar = false;
        mensagem(frase);
        return feito;
      }
      feito = novaEdicao({ elemento: id, acao: 'alinhar_texto', alinhamento: valor }, true);
    } else {
      feito = novaEdicao({ elemento: id, acao: 'alinhar_texto', alinhamento: valor }, false);
    }
    if (feito) mensagem(frase);
    else ed.focar = false;
    return feito;
  }
  /* depois da previa: a linha do quadro onde o bloco encostou fica no palco, e a tela diz o que aconteceu */
  function mostrarNoQuadro(area, r, pedido) {
    const g = mundos.get(area);
    if (!g) return;
    const feito = (r.no_quadro || []).find(function (a) {
      return a.formato === vista.formato && a.alvo === pedido.alvo && a.elementos.indexOf(pedido.elemento) >= 0;
    });
    if (!feito) return;
    const melhor = { x: null, y: null };
    melhor[feito.eixo] = { valor: feito.valor };
    guias(g, melhor, g.modelo);
    mensagem(FRASE_ALINHAR[pedido.alvo] + FRASE_REFERENCIA[pedido.referencia]);
  }
  function escolherReferencia(ref) {
    ed.referencia = ref;
    atualizarBarra();
  }
  function apagar(id) {
    ed.selecionado = null;
    ed.selecao = [];
    fecharControle();
    tirarQuebra(id); // o texto apagado nao tem mais linha para quebrar
    marcarBordaNoPalco();
    mostrarBorda();
    mensagem('O elemento saiu de todos os arquivos desta família. Desfazer traz de volta.');
    return novaEdicao({ elemento: id, acao: 'apagar' }, false);
  }
  /* 0.15.0 (decisao 204): traz de volta o grafismo que a versao da galeria tirou, preso a arte do fundo */
  function devolver(id) {
    mensagem('O elemento voltou a todos os arquivos desta família. Desfazer tira de novo.');
    return novaEdicao({ elemento: id, acao: 'devolver' }, false);
  }
  function desfazer() {
    // decisao 215 (revisao): o Desfazer da copia que ainda nao gravou vai primeiro. O clique seguinte espera a gravacao
    // dele e so entao roda; com a janela de um ato aberta, ele fica desligado ate ela fechar. Assim o segundo clique
    // nunca troca a copia desfeita antes de o servidor ver a primeira
    if (rascunho.desfazendo === DESFEITA_NA_JANELA) return null;
    if (rascunho.desfazendo) {
      const gid = vista.familia;
      return rascunho.desfazendo.then(function (ok) {
        return ok && vista.familia === gid && editavel() ? desfazer() : null;
      });
    }
    const f = familiaAtual();
    if (!f || !f.edicoes.length) return null;
    // decisao 215 (resposta 2 do Duda): as edicoes do DA de depois da copia saem uma por clique; quando so restam as da
    // copia (a ultima e uma caixa), o clique tira a copia inteira
    if (f.copiado_de && f.edicoes[f.edicoes.length - 1].acao === 'caixa') {
      // revisao 2 da 215: a gravacao do Desfazer da copia anterior falhou, e o servidor ainda tem a copia que ele
      // tirou. Este clique tiraria a copia de antes dela, e o servidor recusaria os dois: ele espera a gravacao.
      // Revisao 3: copia_desfeita so fica na familia enquanto o Desfazer anterior nao grava (gravarRascunho a tira
      // depois da gravacao boa), em qualquer situacao do rascunho: tambem com outra mudanca esperando (pendente). E
      // quando nada mais vai gravar sozinho (as tentativas pararam), o clique grava agora, e a frase de espera vale
      if (f.copia_desfeita) {
        if (rascunho.espera_id === null && !rascunho.atoAberto && raiz.dataset.rascunho !== 'salvando') {
          gravarODesfazerDaCopia();
        }
        mensagem(MSG_DESFAZER_NAO_SALVO);
        return null;
      }
      return desfazerCopia(f);
    }
    const desfeita = f.edicoes.pop();
    // o texto volta ao de antes: a quebra que contava no texto desfeito sai com ele
    if (desfeita.acao === 'texto') tirarQuebra(desfeita.elemento);
    tirarConfirmacao(f);
    mensagem('A última edição foi desfeita.');
    mudouRascunho();
    atualizarBotaoFamilia();
    return pedirPrevia();
  }
  /* decisao 215 (resposta 2 do Duda): o Desfazer da copia devolve a familia como estava antes dela: a versao, as
     edicoes e as quebras que o servidor guardou em copiado_de.antes, com a copia de antes quando havia (copia de
     copia). A pagina manda copia_desfeita com a hora da copia: so assim o servidor aceita tirar as caixas. O palco, a
     galeria e o cabecalho sao refeitos. A copia de antes e os avisos de antes dela (layout mudado e arquivo trocado)
     sao do servidor (vapt.tela.rascunho): eles voltam na resposta da gravacao (aplicarCamposDoServidor), e a frase do
     arquivo trocado vem no estado seguinte (avisosDoServidor) */
  function desfazerCopia(f) {
    const c = f.copiado_de;
    const antes = JSON.parse(JSON.stringify(c.antes || {}));
    f.versao = antes.versao === undefined ? null : antes.versao;
    f.edicoes = antes.edicoes || [];
    f.quebras = antes.quebras || [];
    f.copia_desfeita = c.em;
    tirarConfirmacao(f);
    vista.variante = f.versao;
    ed.previa = null;
    seguraSemPrevia();
    ed.selecionado = null;
    ed.selecao = [];
    fecharEditorTexto();
    fecharControle();
    mudouRascunho();
    mensagem(msgDesfezCopia(nomeDoArquivo(c.arquivo)));
    if (vista.grupo) { montarCabecalho(vista.grupo); mostrarAvisoDaFamilia(vista.grupo); }
    // decisao 215 (revisao): a previa so vai depois da gravacao. Na copia de copia, a familia de antes tem as caixas da
    // primeira copia, e o servidor recusa a previa com caixas diferentes das gravadas. Com a janela de um ato aberta,
    // mudouRascunho so marcou a mudanca: ela grava quando a janela fecha sem o ato (soltarAtoDaEstrutura)
    if (rascunho.espera_id !== null && !rascunho.atoAberto) return gravarODesfazerDaCopia();
    if (rascunho.atoAberto) rascunho.desfazendo = DESFEITA_NA_JANELA;
    return mostrarFormato(vista.formato);
  }
  /* decisao 215 (revisao): o Desfazer da copia grava na hora, e o palco e a previa vem depois da gravacao. Enquanto ela
     nao volta, rascunho.desfazendo guarda o pedido, e o Desfazer seguinte espera por ele. Gravacao recusada: o palco
     fica, e o rodape ja diz por que (a copia que mudou no Vapt le o rascunho de novo) */
  const DESFEITA_NA_JANELA = 'janela';
  function gravarODesfazerDaCopia() {
    clearTimeout(rascunho.espera_id);
    rascunho.espera_id = null;
    const p = gravarRascunho().then(function (ok) {
      if (!ok) { ed.previaDevida = vista.familia; return false; }
      return Promise.resolve(mostrarFormato(vista.formato)).then(function () { return true; });
    }).then(function (ok) {
      if (rascunho.desfazendo === p) rascunho.desfazendo = null;
      return ok;
    });
    rascunho.desfazendo = p;
    return p;
  }
  /* ------------------------------------------------ escolha, arraste e teclado no palco */
  /* F8 (sobra b): a frase embaixo da barra fala da escolha de antes. Quando a escolha inteira muda (nao so o id: o
     grupo poe o ultimo em ed.selecionado), ela sai; a acao que muda a escolha e escreve depois (o Apagar, o retangulo,
     o texto no palco, o arraste) escreve a dela por cima */
  function tirarMensagemDaEscolha(antes) {
    if (ed.selecao.join(' ') !== antes) mensagem('');
  }
  function selecionarElemento(id) {
    const antes = ed.selecao.join(' ');
    ed.selecionado = id;
    ed.selecao = id ? [id] : [];
    tirarMensagemDaEscolha(antes);
    fecharEditorTexto();
    if (ed.noPalco && ed.noPalco.id !== id) fecharTextoNoPalco(false);
    // o controle da quebra aberto segue o texto escolhido, e fecha no elemento sem texto para quebrar
    if (controleAberto()) { if (id && textoDaQuebra(id)) desenharControle(null); else fecharControle(); }
    marcarSelecao();
    atualizarBarra();
  }
  /* M7b, D1: os escolhidos que estao no palco agora (o elemento apagado sai) e o grupo, com dois ou mais */
  function escolhidos() { return ed.selecao.filter(function (id) { return !!elementoDoPalco(id); }); }
  function emGrupo() { return escolhidos().length > 1; }
  function caixaDoGrupo(ids) {
    const cs = ids.map(function (id) { return elementoDoPalco(id).caixa; });
    return [Math.min.apply(null, cs.map(function (c) { return c[0]; })), Math.min.apply(null, cs.map(function (c) { return c[1]; })),
      Math.max.apply(null, cs.map(function (c) { return c[2]; })), Math.max.apply(null, cs.map(function (c) { return c[3]; }))];
  }
  /* o grupo muda de uma vez: Shift+clique, o modo "Escolher vários" ou o retangulo. Texto e quebra sao de um
     elemento so, entao o editor e o controle fecham com o grupo */
  function escolherVarios(ids) {
    const antes = ed.selecao.join(' ');
    ed.selecao = ids.slice();
    ed.selecionado = ids.length ? ids[ids.length - 1] : null;
    tirarMensagemDaEscolha(antes);
    if (ids.length > 1) {
      fecharEditorTexto();
      if (ed.noPalco) fecharTextoNoPalco(false);
      fecharControle();
      ed.baseGrupo = null; // o grupo novo comeca em 100 no campo Tamanho
      mensagem('Os ' + ids.length + ' elementos escolhidos andam e mudam de tamanho juntos, em volta do mesmo ponto.' +
        (tamanhoDaSelecao(ids) === null ? ' ' + FRASE_GRUPO_MISTO : '') + ' ' + DICA.grupoSoUm);
    }
    marcarSelecao();
    atualizarBarra();
  }
  function alternarNaSelecao(id) {
    const ids = escolhidos();
    const i = ids.indexOf(id);
    if (i >= 0) ids.splice(i, 1); else ids.push(id);
    escolherVarios(ids);
  }
  /* os quatro cantos (o quadrado, que mantem a proporcao) e as barrinhas do meio das bordas da lista (decisao 222, a
     que deforma), com o tamanho em px do mundo para ficarem com o mesmo tamanho na tela (k: a escala do palco) */
  const POS_LATERAL = { n: [0.5, 0], s: [0.5, 1], e: [1, 0.5], w: [0, 0.5] };
  function alcas(no, k, laterais) {
    const lado = ALCA / k;
    [['nw', 0, 0], ['ne', 1, 0], ['sw', 0, 1], ['se', 1, 1]].forEach(function (c) {
      const a = el('span', null, 'alca');
      a.dataset.canto = c[0];
      a.setAttribute('aria-hidden', 'true');
      a.style.width = lado + 'px';
      a.style.height = lado + 'px';
      a.style.left = (c[1] * 100) + '%';
      a.style.top = (c[2] * 100) + '%';
      a.style.margin = (-lado / 2) + 'px 0 0 ' + (-lado / 2) + 'px';
      no.appendChild(a);
    });
    (laterais || []).forEach(function (canto) {
      const a = el('span', null, 'alca alca-lateral');
      const p = POS_LATERAL[canto];
      const w = (LATERAIS[canto] ? ALCA_LATERAL[0] : ALCA_LATERAL[1]) / k;
      const h = (LATERAIS[canto] ? ALCA_LATERAL[1] : ALCA_LATERAL[0]) / k;
      a.dataset.canto = canto;
      a.setAttribute('aria-hidden', 'true');
      a.style.width = w + 'px';
      a.style.height = h + 'px';
      a.style.left = (p[0] * 100) + '%';
      a.style.top = (p[1] * 100) + '%';
      a.style.margin = (-h / 2) + 'px 0 0 ' + (-w / 2) + 'px';
      no.appendChild(a);
    });
  }
  /* as barrinhas que cabem no elemento esticavel com o palco de agora: n e s so com a caixa larga o bastante para
     elas caberem entre os cantos e alta o bastante para as duas nao cobrirem o miolo; e e w, o mesmo no outro eixo.
     Num fio fino nenhuma aparece, e o clique no meio dele continua movendo */
  function lateraisDe(id) {
    const g = mundos.get(document.getElementById('palco'));
    const e = elementoDoPalco(id);
    if (!g || !e || !esticavel(id)) return [];
    const k = g.k();
    const w = (e.caixa[2] - e.caixa[0]) * k;
    const h = (e.caixa[3] - e.caixa[1]) * k;
    const lista = [];
    if (w >= LATERAL_AO_LONGO && h >= LATERAL_ATRAVES) lista.push('n', 's');
    if (h >= LATERAL_AO_LONGO && w >= LATERAL_ATRAVES) lista.push('e', 'w');
    return lista;
  }
  /* decisao 222: a linha dos eixos, na linha do escolhido. Com o esticar valendo, a largura e a altura (e "Voltar a
     proporcao" quando elas diferem); no elemento esticavel em que falta barrinha, o pedido de aproximar o palco; nos
     outros casos vazia (visibility, sem mudar nada de lugar). vivo: o arraste da barrinha, com os numeros que vao
     ficar ou "Na proporcao" no encaixe */
  function mostrarEixos(ids, vivo) {
    const no = document.getElementById('ed-tamanho-eixos');
    if (!no) return;
    const texto = no.querySelector('.eixos-texto');
    const botao = document.getElementById('ed-proporcao');
    let t = '';
    let comBotao = false;
    if (ids.length === 1) {
      const id = ids[0];
      const xy = vivo ? vivo.xy : tamanhoXY(id);
      const valor = 'Largura ' + porcento(xy[0] * POR_CENTO) + '% · Altura ' + porcento(xy[1] * POR_CENTO) + '%';
      if (vivo) t = vivo.naProporcao ? NA_PROPORCAO : valor;
      else if (temEsticar(id)) {
        t = valor;
        comBotao = Math.abs(xy[0] - xy[1]) > Math.max(xy[0], xy[1]) * FOLGA_ESCALA;
      } else if (esticavel(id) && lateraisDe(id).length < Object.keys(LATERAIS).length) t = APROXIME_PARA_ESTICAR;
    }
    texto.textContent = t;
    botao.hidden = !comBotao;
    botao.disabled = !comBotao || !editavel();
    no.classList.toggle('vazia', !t);
  }
  function marcarSelecao() {
    const area = document.getElementById('palco');
    const g = mundos.get(area);
    area.querySelectorAll('.alca, .caixa-grupo').forEach(function (a) { a.remove(); });
    const ids = escolhidos();
    area.querySelectorAll('.rotulo.editavel').forEach(function (r) {
      const sim = ids.indexOf(r.dataset.elemento) >= 0;
      r.classList.toggle('selecionado', sim);
      r.classList.toggle('no-grupo', sim && ids.length > 1);
      r.setAttribute('aria-pressed', sim ? 'true' : 'false');
      // decisao 222: as barrinhas so no elemento so, esticavel e grande o bastante na tela
      if (sim && g && ids.length === 1) alcas(r, g.k(), lateraisDe(r.dataset.elemento));
    });
    mostrarEixos(ids);
    // o grupo: uma caixa so em volta dos escolhidos, com os cantos para mudar o tamanho de todos juntos
    if (g && ids.length > 1) {
      const caixa = el('div', null, 'caixa-grupo');
      caixa.setAttribute('aria-hidden', 'true');
      caixa.style.setProperty('--k', String(1 / (g.k() || 1))); // a linha fica com a mesma espessura na tela
      g.pos(caixa, caixaDoGrupo(ids));
      alcas(caixa, g.k()); // o grupo so tem os cantos (decisao 222: achatar e esticar, um elemento por vez)
      g.mundo.appendChild(caixa);
    }
  }
  /* revisao 2 da fase D: a linha do nome cabe numa linha em qualquer janela; todos os gestos ficam na lista de
     "Como editar" (tela.html, #ed-ajuda-painel), que abre por cima do palco */
  const AJUDA_PALCO = 'Clique num elemento do palco para mexer nele. Os outros jeitos de editar estão em Como editar.';
  /* F7 (4.9): a dica de cada botao da barra, no title: o que ele faz e o atalho, quando ha. Desligado, o title diz o
     motivo (as frases de motivo de antes ficam iguais) */
  const DICA = {
    desfazer: 'Desfaz a última edição. Ctrl+Z faz o mesmo.',
    desfazerNada: 'Não há edição para desfazer nesta família.',
    diminuir: 'Diminui um pouco o tamanho. No palco, a tecla - faz o mesmo.',
    aumentar: 'Aumenta um pouco o tamanho. No palco, a tecla + faz o mesmo.',
    texto: 'Abre um campo para você escrever o texto, só nesta família. No palco, clique duas vezes no texto ou ' +
      'aperte F2.',
    quebra: 'Abre as quebras deste texto, para você escolher onde cada linha termina, só nesta família.',
    // desligado, na ordem do servidor (vapt.tela.edicao, _textos_da_quebra): um texto so, de ponto, e a previa pronta
    quebraVariosTextos: 'Este elemento tem mais de um texto. A quebra muda aqui só no elemento com um texto.',
    quebraSemPrevia: 'A quebra depende da prévia, que ainda não está pronta.',
    quebraEmCaixa: 'Este texto está numa caixa de texto do Photoshop. Por enquanto, a quebra muda aqui só no texto ' +
      'de ponto.',
    apagar: 'Tira o elemento de todos os arquivos desta família. No palco, a tecla Delete faz o mesmo.',
    // a referencia de Posicao: o par diz por onde os seis botoes de alinhar encostam
    seguraLigada: 'Os botões de Posição usam a área segura de cada arquivo da família, pela folha.',
    // o grupo: o que nao vale para ele, dito na linha da mensagem (o Apagar e o bloco Texto saem da vista)
    grupoSoUm: 'Para apagar ou mexer no texto, escolha um elemento só.'
  };
  // o alvo de cada botao de alinhar na peca, com um escolhido ou com varios
  const DICA_ALINHAR = { 'ed-al-esquerda': ['Encosta ', ' à esquerda'], 'ed-al-centro': ['Põe ', ' no centro da largura'],
    'ed-al-direita': ['Encosta ', ' à direita'], 'ed-al-topo': ['Encosta ', ' no topo'],
    'ed-al-meio': ['Põe ', ' no meio da altura'], 'ed-al-base': ['Encosta ', ' na base'] };
  function abrirAjuda(abrir) {
    const painel = document.getElementById('ed-ajuda-painel');
    const botao = document.getElementById('ed-ajuda');
    painel.hidden = !abrir;
    botao.setAttribute('aria-expanded', abrir ? 'true' : 'false');
    if (abrir) { medirAjuda(); document.getElementById('ed-ajuda-fechar').focus(); }
  }
  /* F7 (4.9): o painel abre acima da barra e nunca passa do alto do palco (a barra do zoom fica a vista). O que nao
     cabe rola dentro de Mais dicas; numa janela muito baixa, o painel inteiro rola */
  function medirAjuda() {
    const painel = document.getElementById('ed-ajuda-painel');
    if (painel.hidden) return;
    const lista = painel.querySelector('.ajuda-mais > .ajuda-lista');
    lista.style.maxHeight = '';
    painel.style.maxHeight = '';
    const palco = document.getElementById('palco').getBoundingClientRect();
    const cabe = Math.floor(painel.getBoundingClientRect().bottom - Math.max(0, palco.top) - 4);
    const sobra = painel.offsetHeight - cabe;
    if (sobra > 0 && lista.offsetHeight) lista.style.maxHeight = Math.max(72, lista.offsetHeight - sobra) + 'px';
    if (painel.offsetHeight > cabe) painel.style.maxHeight = Math.max(120, cabe) + 'px';
  }
  function atualizarBarra() {
    const ids = escolhidos();
    if (ed.selecionado && ids.indexOf(ed.selecionado) < 0) ed.selecionado = ids.length ? ids[ids.length - 1] : null;
    ed.selecao = ids;
    // 0.9.2 (M3): sem escolha, os botoes do elemento saem da vista (guardando o lugar); a frase do palco fica em tinta
    document.getElementById('barra-edicao').classList.toggle('sem-escolha', !ids.length);
    const e = ids.length === 1 ? elementoDoPalco(ids[0]) : null;
    const no = document.getElementById('elemento-escolhido');
    if (ids.length > 1) {
      // o grupo pelos nomes curtos, para caber inteiro numa linha (revisao 1 da fase D); o rotulo completo fica no
      // title e na etiqueta de cada um no palco
      no.textContent = 'Escolhidos juntos: ' + ids.length + ' elementos (' +
        ids.map(function (i) { return nomeCurto(elementoDoPalco(i)); }).join(', ') + ')';
      no.title = ids.map(function (i) { return rotuloElemento(elementoDoPalco(i)); }).join('; ');
    } else {
      no.textContent = e ? 'Escolhido: ' + rotuloDoEscolhido(e) : AJUDA_PALCO;
      no.title = no.textContent;
    }
    /* F7 (4.8): a barra mostra so o que vale para o escolhido. O bloco Texto fica so com um elemento de texto (tambem o
       texto como imagem, que diz por que nao se mexe); no grupo valem mover, escalar e alinhar, e o Apagar sai da
       vista (ele e de um elemento so). Sem escolha, os blocos guardam o lugar como antes (sem-escolha) */
    const barra = document.getElementById('barra-edicao');
    barra.classList.toggle('com-texto', !!(e && (pecasDeTexto(e.id).length || pecasComoImagem(e.id).length)));
    barra.classList.toggle('em-grupo', ids.length > 1);
    // Diminuir e Aumentar desligam no limite do tamanho; o campo Tamanho mostra o tamanho dos escolhidos (M7b, D3)
    const faixa = faixaDoFator(ids);
    const diminuir = document.getElementById('ed-diminuir');
    const aumentar = document.getElementById('ed-aumentar');
    diminuir.disabled = !ids.length || faixa[0] >= 1 - FATOR_IGUAL;
    aumentar.disabled = !ids.length || faixa[1] <= 1 + FATOR_IGUAL;
    // decisao 222: no elemento esticado, o botao desligado diz o lado que chegou ao limite; F7: nos outros, a frase do
    // limite de antes, e ligado, a dica com o atalho
    [[diminuir, false, DICA.diminuir], [aumentar, true, DICA.aumentar]].forEach(function (par) {
      par[0].title = par[0].disabled && ids.length ? fraseDoLimiteDoTamanho(ids, par[1]) : par[2];
    });
    mostrarTamanho(ids);
    mostrarEixos(ids);
    // apagar, texto e quebra sao de um elemento so
    const botaoApagar = document.getElementById('ed-apagar');
    botaoApagar.disabled = !e;
    botaoApagar.title = ids.length > 1 ? APAGAR_SO_UM : DICA.apagar;
    const botaoTexto = document.getElementById('ed-texto');
    const botaoQuebra = document.getElementById('ed-quebra');
    botaoTexto.disabled = !e || pecasDeTexto(e.id).length !== 1;
    botaoQuebra.disabled = !e || !textoDaQuebra(e.id);
    // 0.9.1: o texto como imagem diz por que o texto e a quebra ficam desligados; F7: ligados, a dica de cada um
    const comoImagem = !!(e && pecasComoImagem(e.id).length);
    if (comoImagem) {
      botaoTexto.title = TEXTO_COMO_IMAGEM;
      botaoQuebra.title = TEXTO_COMO_IMAGEM;
    } else {
      // o motivo so no elemento de texto; sem texto (imagem, logo, varios) o bloco Texto sai da vista e fica a dica
      const nTextos = e ? pecasDeTexto(e.id).length : 0;
      botaoTexto.title = botaoTexto.disabled && nTextos > 1 ? TEXTO_VARIOS : DICA.texto;
      botaoQuebra.title = !botaoQuebra.disabled || !nTextos ? DICA.quebra : nTextos > 1 ? DICA.quebraVariosTextos :
        !ed.previa ? DICA.quebraSemPrevia : DICA.quebraEmCaixa;
    }
    // 0.12.0: o alinhamento das linhas vale para um texto de ponto so; o botao do alinhamento de agora fica marcado
    const semAlinhar = motivoSemAlinhar(ids, e);
    const alinhamento = semAlinhar ? null : alinhamentoAtual(e.id);
    Object.keys(ALINHAR_TEXTO).forEach(function (i) {
      const b = document.getElementById(i);
      b.disabled = !!semAlinhar;
      b.title = semAlinhar && ids.length ? semAlinhar : ALINHAR_TEXTO_TITULO[ALINHAR_TEXTO[i]];
      b.setAttribute('aria-pressed', alinhamento === ALINHAR_TEXTO[i] ? 'true' : 'false');
    });
    const botaoDesfazer = document.getElementById('ed-desfazer');
    botaoDesfazer.disabled = !edicoesDa().length;
    botaoDesfazer.title = botaoDesfazer.disabled ? DICA.desfazerNada : DICA.desfazer;
    const varios = document.getElementById('ed-varios');
    varios.setAttribute('aria-pressed', ed.varios ? 'true' : 'false');
    // alinhar no quadro (M7b, D2) vale para o elemento ou para o grupo; a area segura so com area segura na folha
    Object.keys(ALINHAR).forEach(function (i) {
      const b = document.getElementById(i);
      b.disabled = !ids.length;
      b.title = DICA_ALINHAR[i][0] + (ids.length > 1 ? 'os escolhidos juntos' : 'o escolhido') + DICA_ALINHAR[i][1] +
        ', em cada arquivo da família.';
    });
    const comSegura = !!(ed.previa && ed.previa.membros.some(function (x) { return x.quadro && x.quadro.area_segura; }));
    if (!comSegura && ed.referencia === 'area_segura') ed.referencia = 'margem';
    const segura = document.getElementById('ed-ref-segura');
    segura.disabled = !comSegura;
    tituloDaSegura(comSegura);
    segura.setAttribute('aria-pressed', ed.referencia === 'area_segura' ? 'true' : 'false');
    document.getElementById('ed-ref-margem').setAttribute('aria-pressed', ed.referencia === 'margem' ? 'true' : 'false');
  }
  function nosDoElemento(area, id) {
    return Array.from(area.querySelectorAll('.recorte[data-elemento="' + id + '"], .rotulo[data-elemento="' + id + '"]'));
  }
  /* o encaixe leve do arraste: a borda ou o centro que encosta no de outro elemento de conteudo, a menos da
     tolerancia do motor; a linha discreta mostra onde. O motor alinha de novo depois de cada edicao (decisao 168),
     entao a previa do arraste mostra sempre o encaixe */
  function linhasDe(b) { return { x: [b[0], (b[0] + b[2]) / 2, b[2]], y: [b[1], (b[1] + b[3]) / 2, b[3]] }; }
  /* ids: o elemento ou o grupo que anda (c, a caixa que junta o grupo); os do grupo nao encaixam entre si */
  function encaixar(m, ids, c) {
    const tol = (estado.edicao ? estado.edicao.tolerancia_alinhamento : 0) * Math.max(m.largura, m.altura);
    const meu = linhasDe(c);
    const melhor = { x: null, y: null };
    m.elementos.forEach(function (o) {
      if (ids.indexOf(o.id) >= 0 || CONTEUDO.indexOf(o.funcao) < 0) return;
      const dele = linhasDe(o.caixa);
      ['x', 'y'].forEach(function (eixo) {
        for (let i = 0; i < 3; i++) {
          const d = dele[eixo][i] - meu[eixo][i];
          if (Math.abs(d) <= tol && (melhor[eixo] === null || Math.abs(d) < Math.abs(melhor[eixo].d))) {
            melhor[eixo] = { d: d, valor: dele[eixo][i] };
          }
        }
      });
    });
    return melhor;
  }
  /* as entradas do encaixe do motor da ultima previa (vapt/layout/edicao.py entradas_do_encaixe), so quando
     ela e a das edicoes que o rascunho tem, da familia e do arquivo do palco. Fora disso (a previa a caminho ou com
     falha, a quebra de linha esperando a previa, a previa devida), null: a guia fica a do encaixe leve */
  function encaixeDaPrevia() {
    const p = ed.previa;
    if (!p || !p.encaixe || raiz.dataset.previa !== 'pronta' || ed.previaFalhou || ed.esperaQuebra ||
        ed.previaDevida) return null;
    return p.familia === vista.familia && p.arquivo_de_edicao === vista.formato ? p.encaixe : null;
  }
  /* a linha guia do arraste e a do motor: o encaixe que o Vapt faz quando o DA soltar (decisao 168), com o KV
     primeiro, o grupo inteiro e o sentido do arraste. dx, dy: o arraste em px do palco, ja com o encaixe leve, nas
     fracoes que moverPor grava. O no arrastado continua no encaixe leve; so a linha muda. Sem as entradas, com o
     arrastado fora do conteudo do motor ou no eixo em que o motor nao encaixa, a guia do encaixe leve (melhor) */
  function guiaDoMotor(ids, dx, dy, m, melhor) {
    const ent = encaixeDaPrevia();
    if (!ent) return melhor;
    return ESPELHO.guiaComLeve(ESPELHO.guiaDoArraste(ent, ids, fracao(dx / m.largura), fracao(dy / m.altura)), melhor);
  }
  function guias(g, melhor, m) {
    g.mundo.querySelectorAll('.guia').forEach(function (x) { x.remove(); });
    const meio = 0.5 / g.k();
    if (melhor.x) {
      const v = el('div', null, 'guia');
      g.pos(v, [melhor.x.valor - meio, 0, melhor.x.valor + meio, m.altura]);
      g.mundo.appendChild(v);
    }
    if (melhor.y) {
      const h = el('div', null, 'guia');
      g.pos(h, [0, melhor.y.valor - meio, m.largura, melhor.y.valor + meio]);
      g.mundo.appendChild(h);
    }
  }
  // o ponto fixo de cada alca, em fracao da caixa: o canto oposto, ou o meio da borda oposta na barrinha (222)
  const FIXO = { nw: [1, 1], ne: [0, 1], sw: [1, 0], se: [0, 0], n: [0.5, 1], s: [0.5, 0], w: [1, 0.5], e: [0, 0.5] };
  /* o ponto da tela no mundo do palco (px da peca) */
  function noMundo(g, ev) {
    const r = g.mundo.getBoundingClientRect();
    const k = g.k();
    return [(ev.clientX - r.left) / k + g.x0, (ev.clientY - r.top) / k + g.y0];
  }
  /* o fundo da peca cobre o quadro inteiro: arrastar a partir dele, sem ele escolhido, desenha o retangulo de selecao
     (M7b, D1); o clique sem arrastar escolhe o fundo, e o fundo escolhido anda como os outros */
  function eDeFundo(id) { const e = elementoDoPalco(id); return !!e && e.funcao === 'fundo'; }
  function aoApertar(ev) {
    if (!editavel() || ev.button !== 0) return;
    // 0.9.4: dentro do campo do texto no palco, o clique e da escrita (cursor e selecao)
    if (ev.target.closest && ev.target.closest('.texto-no-palco')) return;
    const area = document.getElementById('palco');
    const g = mundos.get(area);
    if (!g) return;
    const alcaDoGrupo = ev.target.closest ? ev.target.closest('.caixa-grupo .alca') : null;
    const r = ev.target.closest ? ev.target.closest('.rotulo.editavel') : null;
    const somar = ev.shiftKey || ed.varios;
    // a etiqueta fica fora da caixa do elemento (revisao 1 da fase D): em cima dela, o elemento ainda nao escolhido
    // nao anda. O arraste desenha o retangulo, e o clique sem arrastar escolhe o elemento
    const naEtiqueta = !!(r && ev.target.closest('.etiqueta') && escolhidos().indexOf(r.dataset.elemento) < 0);
    if (!alcaDoGrupo && (!r || naEtiqueta || (eDeFundo(r.dataset.elemento) && escolhidos().indexOf(r.dataset.elemento) < 0))) {
      // o retangulo de selecao: no palco fora dos elementos, na etiqueta de um elemento ainda nao escolhido, ou a
      // partir do fundo ainda nao escolhido
      if (!area.querySelector('.rotulo.editavel')) return;
      ev.preventDefault();
      const p = noMundo(g, ev);
      const no = el('div', null, 'retangulo-selecao');
      no.setAttribute('aria-hidden', 'true');
      no.style.setProperty('--k', String(1 / (g.k() || 1)));
      g.pos(no, [p[0], p[1], p[0], p[1]]);
      g.mundo.appendChild(no);
      ed.arraste = { retangulo: true, inicio: p, no: no, g: g, x: ev.clientX, y: ev.clientY, somar: somar,
        fundo: r ? r.dataset.elemento : null, etiqueta: naEtiqueta };
      if (area.setPointerCapture) area.setPointerCapture(ev.pointerId);
      return;
    }
    ev.preventDefault();
    let canto = null;
    let ids;
    let tirar = null;
    if (alcaDoGrupo) {
      ids = escolhidos();
      canto = alcaDoGrupo.dataset.canto;
    } else {
      const id = r.dataset.elemento;
      if (somar && escolhidos().indexOf(id) < 0) {
        // Shift+clique ou "Escolher vários": o elemento entra no grupo, sem arrastar
        alternarNaSelecao(id);
        r.focus();
        return;
      }
      // o escolhido, com Shift ou "Escolher vários": arrastar leva o grupo, e o clique sem arrastar o tira do grupo
      // (revisao 1 da fase D: o modo ligado nunca impede de arrastar o grupo)
      tirar = somar ? id : null;
      if (escolhidos().indexOf(id) < 0) selecionarElemento(id);
      r.focus();
      const alca = ev.target.closest('.alca');
      canto = alca ? alca.dataset.canto : null;
      ids = escolhidos().length > 1 ? escolhidos() : [id];
      // a barrinha so existe no elemento so e esticavel (decisao 222); por defesa, fora disso ela nao faz nada
      if (LATERAIS[canto] !== undefined && (ids.length > 1 || !esticavel(id))) return;
    }
    // a caixa que junta o grupo (a do elemento, quando ele esta so) da o ponto fixo do canto
    const c = caixaDoGrupo(ids);
    const fx = canto ? FIXO[canto] : null;
    let nos = [];
    ids.forEach(function (i) { nos = nos.concat(nosDoElemento(area, i)); });
    nos = nos.concat(Array.from(area.querySelectorAll('.caixa-grupo')));
    ed.arraste = { id: ids[0], ids: ids, canto: canto, x: ev.clientX, y: ev.clientY, k: g.k(), g: g, m: g.modelo,
      fixo: fx ? [c[0] + fx[0] * (c[2] - c[0]), c[1] + fx[1] * (c[3] - c[1])] : null,
      movel: fx ? [c[0] + (1 - fx[0]) * (c[2] - c[0]), c[1] + (1 - fx[1]) * (c[3] - c[1])] : null,
      caixa: c, nos: nos, dx: 0, dy: 0, f: 1, faixa: faixaDoFator(ids),
      clicado: alcaDoGrupo || canto ? null : r.dataset.elemento, tirar: canto ? null : tirar, passou: false };
    if (canto && LATERAIS[canto] !== undefined) {
      // decisao 222: a barrinha mexe um eixo so, preso ao limite dele; proporcao e o fator que deixa este eixo igual ao
      // outro (o encaixe na proporcao)
      const a = ed.arraste;
      const xy = tamanhoXY(ids[0]);
      a.eixo = LATERAIS[canto];
      a.faixa = faixaDoEixo(ids[0], a.eixo);
      a.xy = xy;
      a.proporcao = xy[1 - a.eixo] / xy[a.eixo];
    }
    const alvo = alcaDoGrupo || r;
    if (alvo.setPointerCapture) alvo.setPointerCapture(ev.pointerId);
    nos.forEach(function (n) { if (n.classList.contains('rotulo')) n.classList.add('arrastando'); });
  }
  function moverRetangulo(a, ev) {
    const p = noMundo(a.g, ev);
    const c = [Math.min(a.inicio[0], p[0]), Math.min(a.inicio[1], p[1]), Math.max(a.inicio[0], p[0]), Math.max(a.inicio[1], p[1])];
    a.g.pos(a.no, c);
    a.caixa = c;
  }
  /* o retangulo escolhe os elementos que ficam inteiros dentro dele (o fundo, maior que o quadro, fica de fora);
     com Shift ou "Escolher vários", eles entram no grupo que ja estava escolhido */
  function soltarRetangulo(a, ev) {
    a.no.remove();
    const pequeno = Math.abs(ev.clientX - a.x) + Math.abs(ev.clientY - a.y) < RETANGULO_MIN_PX;
    if (pequeno || !a.caixa) {
      // o clique na etiqueta, ou no fundo, escolhe o elemento dela
      if (a.fundo) { if (a.somar) alternarNaSelecao(a.fundo); else selecionarElemento(a.fundo); }
      else if (!a.somar) selecionarElemento(null);
      const dele = a.etiqueta ? document.querySelector('#palco .rotulo[data-elemento="' + a.fundo + '"]') : null;
      if (dele) dele.focus();
      return;
    }
    const c = a.caixa;
    const dentro = a.g.modelo.elementos.filter(function (e) {
      const b = e.caixa;
      return b[0] >= c[0] && b[1] >= c[1] && b[2] <= c[2] && b[3] <= c[3];
    }).map(function (e) { return e.id; });
    const ids = a.somar ? escolhidos() : [];
    dentro.forEach(function (i) { if (ids.indexOf(i) < 0) ids.push(i); });
    if (ids.length === 1) selecionarElemento(ids[0]); else escolherVarios(ids);
    if (!ids.length) mensagem('O retângulo não pegou nenhum elemento inteiro. Desenhe em volta dos elementos que quer escolher.');
    const primeiro = ids.length ? document.querySelector('#palco .rotulo[data-elemento="' + ids[ids.length - 1] + '"]') : null;
    if (primeiro) primeiro.focus();
  }
  function aoMover(ev) {
    const a = ed.arraste;
    if (!a) return;
    if (a.retangulo) { moverRetangulo(a, ev); return; }
    // 0.9.4: o tremor da mao no clique nao vira arraste (ARRASTE_MIN_PX); passada a folga, o arraste segue o ponteiro
    // a partir do ponto em que comecou
    if (!a.passou) {
      if (Math.hypot(ev.clientX - a.x, ev.clientY - a.y) < ARRASTE_MIN_PX) return;
      a.passou = true;
    }
    let dx = (ev.clientX - a.x) / a.k;
    let dy = (ev.clientY - a.y) / a.k;
    if (!a.canto) {
      const c = a.caixa;
      const melhor = encaixar(a.m, a.ids, [c[0] + dx, c[1] + dy, c[2] + dx, c[3] + dy]);
      if (melhor.x) dx += melhor.x.d;
      if (melhor.y) dy += melhor.y.d;
      guias(a.g, guiaDoMotor(a.ids, dx, dy, a.m, melhor), a.m);
      a.dx = dx;
      a.dy = dy;
      a.nos.forEach(function (n) { n.style.transform = 'translate(' + dx + 'px,' + dy + 'px)'; });
      return;
    }
    if (a.eixo !== undefined) { esticarAoVivo(a, dx, dy); return; }
    const v = [a.movel[0] - a.fixo[0], a.movel[1] - a.fixo[1]];
    const p = [v[0] + dx, v[1] + dy];
    // o canto para no limite do tamanho de cada escolhido (M7b, D3)
    a.f = ESPELHO.naFaixa(a.faixa, (p[0] * v[0] + p[1] * v[1]) / ((v[0] * v[0] + v[1] * v[1]) || 1), ESCALA_MIN);
    a.nos.forEach(function (n) {
      n.style.transformOrigin = (a.fixo[0] - a.g.x0 - parseFloat(n.style.left)) + 'px ' +
        (a.fixo[1] - a.g.y0 - parseFloat(n.style.top)) + 'px';
      n.style.transform = 'scale(' + a.f + ')';
    });
  }
  /* decisao 222: o arraste da barrinha. A borda que anda segue o ponteiro no eixo dela e para no limite do eixo; a
     menos de ENCAIXE_PROPORCAO_PX da tela do ponto em que largura e altura ficam iguais, ela encaixa nele. A peca
     estica ao vivo (scale de dois valores no recorte); o rotulo muda de caixa sem transform, para a etiqueta e as alcas
     nao deformarem. A linha dos eixos mostra os numeros que vao ficar */
  function esticarAoVivo(a, dx, dy) {
    const i = a.eixo;
    const v = a.movel[i] - a.fixo[i];
    const bruto = (v + (i ? dy : dx)) / (v || 1);
    const piso = Math.max(ESCALA_MIN, a.faixa[0]);
    let f = ESPELHO.naFaixa(a.faixa, bruto, ESCALA_MIN);
    a.naProporcao = Math.abs((f - a.proporcao) * v) * a.k <= ENCAIXE_PROPORCAO_PX;
    a.limite = a.naProporcao ? 0 : (bruto > a.faixa[1] ? 1 : (bruto < piso ? -1 : 0));
    if (a.naProporcao) f = a.proporcao;
    a.f = f;
    const kx = i ? 1 : f;
    const ky = i ? f : 1;
    const c = a.caixa;
    const caixa = [a.fixo[0] + (c[0] - a.fixo[0]) * kx, a.fixo[1] + (c[1] - a.fixo[1]) * ky,
      a.fixo[0] + (c[2] - a.fixo[0]) * kx, a.fixo[1] + (c[3] - a.fixo[1]) * ky];
    a.nos.forEach(function (n) {
      if (n.classList.contains('rotulo')) { a.g.pos(n, [Math.min(caixa[0], caixa[2]), Math.min(caixa[1], caixa[3]),
        Math.max(caixa[0], caixa[2]), Math.max(caixa[1], caixa[3])]); return; }
      n.style.transformOrigin = (a.fixo[0] - a.g.x0 - parseFloat(n.style.left)) + 'px ' +
        (a.fixo[1] - a.g.y0 - parseFloat(n.style.top)) + 'px';
      n.style.transform = 'scale(' + kx + ',' + ky + ')';
    });
    mostrarEixos([a.id], { xy: [a.xy[0] * kx, a.xy[1] * ky], naProporcao: a.naProporcao });
  }
  function aoSoltar(ev) {
    const a = ed.arraste;
    if (!a) return;
    ed.arraste = null;
    if (a.retangulo) { soltarRetangulo(a, ev); return; }
    a.g.mundo.querySelectorAll('.guia').forEach(function (x) { x.remove(); });
    // depois da previa, o foco volta ao escolhido: as setas seguem mexendo no mesmo elemento ou grupo
    ed.focar = true;
    if (a.passou && !a.canto && Math.abs(a.dx) + Math.abs(a.dy) >= MEIO_PX) { moverPor(a.ids, a.dx, a.dy, false); return; }
    if (a.passou && a.eixo !== undefined) {
      // decisao 222: a barrinha grava um esticar do eixo dela, preso ao meio da borda oposta; a tela diz a largura e
      // a altura que ficaram (ou o limite, quando a borda parou nele)
      const i = a.eixo;
      const feito = Math.abs(a.f - 1) > FATOR_IGUAL ?
        esticarPor(a.id, i ? 1 : a.f, i ? a.f : 1, FIXO[a.canto][0], FIXO[a.canto][1]) : null;
      if (feito) {
        const xy = tamanhoXY(a.id);
        ed.fraseTamanho = a.limite ? fraseDoLimiteDoEixo(i, a.limite > 0) :
          'A largura ficou em ' + porcento(xy[0] * POR_CENTO) + '% e a altura em ' + porcento(xy[1] * POR_CENTO) +
          '% em todos os arquivos desta família. 100% é o tamanho antes das suas edições.';
        return;
      }
      if (a.limite) mensagem(fraseDoLimiteDoEixo(i, a.limite > 0));
      ed.focar = false;
      a.nos.forEach(function (n) {
        if (n.classList.contains('rotulo')) a.g.pos(n, a.caixa);
        n.style.transform = '';
        n.classList.remove('arrastando');
      });
      mostrarEixos(escolhidos());
      return;
    }
    if (a.passou && a.canto && Math.abs(a.f - 1) > FATOR_IGUAL) {
      const feito = escalarPor(a.ids, a.f, FIXO[a.canto][0], FIXO[a.canto][1]);
      // revisao da 0.9.5: o canto diz o tamanho final, como o Tamanho digitado (a previa ainda esta a caminho)
      const s = tamanhoDaSelecao(a.ids);
      if (feito && s !== null) {
        ed.fraseTamanho = 'O tamanho ficou em ' + porcento(s * POR_CENTO) +
          '% em todos os arquivos desta família. 100% é o tamanho antes das suas edições.';
      }
      return;
    }
    ed.focar = false;
    a.nos.forEach(function (n) { n.style.transform = ''; n.classList.remove('arrastando'); });
    // com Shift ou "Escolher vários", o clique sem arrastar tira o elemento do grupo
    if (a.tirar) { alternarNaSelecao(a.tirar); return; }
    // o clique sem arrastar num elemento do grupo escolhe so ele (arrastar leva o grupo)
    if (a.clicado && a.ids.length > 1) selecionarElemento(a.clicado);
  }
  /* o que a seta e o + e - mexem: o grupo escolhido quando o elemento com o foco esta nele, senao o elemento */
  function doTeclado(id) {
    const ids = escolhidos();
    if (ids.length > 1 && ids.indexOf(id) >= 0) return ids;
    if (ed.selecionado !== id || ids.length !== 1) selecionarElemento(id);
    return [id];
  }
  function aoTeclar(ev) {
    const r = ev.target.closest ? ev.target.closest('.rotulo.editavel') : null;
    if (!r || !editavel()) return;
    const id = r.dataset.elemento;
    const passo = ev.shiftKey ? PASSO_SETA_LONGO : PASSO_SETA;
    const setas = { ArrowLeft: [-passo, 0], ArrowRight: [passo, 0], ArrowUp: [0, -passo], ArrowDown: [0, passo] };
    // 0.9.4: F2 escreve no texto do elemento; Enter tambem, no texto que ja e o unico escolhido (Enter no elemento
    // ainda nao escolhido so escolhe, como antes)
    if (ev.key === 'F2') {
      ev.preventDefault();
      if (!ev.shiftKey && !ed.varios) abrirTextoNoPalco(id);
      return;
    }
    if (ev.key === 'Enter' && !ev.shiftKey && !ed.varios && escolhidos().length === 1 && escolhidos()[0] === id &&
        podeEscreverNoPalco(id).peca) {
      ev.preventDefault();
      abrirTextoNoPalco(id);
      return;
    }
    if (ev.key === 'Enter' || ev.key === ' ') {
      ev.preventDefault();
      if (ev.shiftKey || ed.varios) alternarNaSelecao(id); else selecionarElemento(id);
      r.focus();
      return;
    }
    if (ev.key === 'Escape') { selecionarElemento(null); return; }
    if (setas[ev.key]) {
      ev.preventDefault();
      const ids = doTeclado(id);
      const agora = Date.now();
      const juntar = agora - ed.tecla < JUNTAR_TECLAS_MS;
      ed.tecla = agora;
      ed.focar = true;
      moverPor(ids, setas[ev.key][0], setas[ev.key][1], juntar);
      return;
    }
    if (ev.key === '+' || ev.key === '=' || ev.key === '-') {
      ev.preventDefault();
      const ids = doTeclado(id);
      ed.focar = true;
      escalarNoLugar(ids, ev.key === '-' ? 1 / FATOR_TECLA : FATOR_TECLA);
      return;
    }
    if (ev.key !== 'Delete' && ev.key !== 'Backspace') return;
    ev.preventDefault();
    // apagar e de um elemento so: com o grupo escolhido, a tecla nao apaga ninguem do grupo, e a tela diz por que
    if (emGrupo() && escolhidos().indexOf(id) >= 0) { mensagem(APAGAR_SO_UM); return; }
    apagar(id);
  }
  /* ------------------------------------------------ texto (decisoes 169 e 171) */
  function abrirEditorTexto() {
    const ps = ed.selecionado ? pecasDeTexto(ed.selecionado) : [];
    if (ps.length !== 1) return;
    fecharControle();
    if (ed.noPalco) fecharTextoNoPalco(false);
    const campo = document.getElementById('ed-campo-texto');
    campo.value = textoDasLinhas(ps[0]);
    campo.removeAttribute('aria-invalid');
    document.getElementById('ed-erro-texto').textContent = '';
    document.getElementById('editor-texto').hidden = false;
    document.querySelector('.mesa-palco').classList.add('escrevendo');
    campo.focus();
  }
  function fecharEditorTexto() {
    const no = document.getElementById('editor-texto');
    if (no) no.hidden = true;
    const mesa = document.querySelector('.mesa-palco');
    if (mesa) mesa.classList.remove('escrevendo');
  }
  function aplicarTexto() {
    const id = ed.selecionado;
    const campo = document.getElementById('ed-campo-texto');
    const erro = document.getElementById('ed-erro-texto');
    if (!id) return null;
    const r = gravarTexto(id, campo.value);
    if (r.erro) {
      erro.textContent = r.erro;
      campo.setAttribute('aria-invalid', 'true');
      return null;
    }
    erro.textContent = '';
    campo.removeAttribute('aria-invalid');
    if (r.igual) {
      // o texto igual ao de agora nao vira edicao: o editor fecha e nada muda no rascunho
      fecharEditorTexto();
      const rot = document.querySelector('#palco .rotulo[data-elemento="' + id + '"]');
      if (rot) rot.focus();
    }
    return null;
  }
  const TEXTO_VAZIO = 'O texto ficou vazio. Para tirar o elemento, use Apagar.';
  const TEXTO_PALCO_DICA = 'Escreva no palco. Enter quebra a linha. Ctrl+Enter ou um clique fora aplica. Esc desiste.';
  const TEXTO_VARIOS = 'Este elemento tem mais de um texto. A tela só escreve no elemento com um texto.';
  const TEXTO_COMO_IMAGEM = 'Texto como imagem: o texto e a quebra não se mexem aqui.';
  /* o texto da peca nas linhas de agora, separadas por \n, como o Photoshop o gravou: o trecho em caixa alta desenha
     o texto em maiusculas (texto) e leva o gravado em texto_gravado quando a caixa alta o mudou */
  function textoDasLinhas(p) {
    return p.linhas.map(function (ln) {
      return ln.trechos.map(function (t) { return t.texto_gravado !== undefined ? t.texto_gravado : t.texto; }).join('');
    }).join('\n');
  }
  /* o caminho comum do editor de baixo e do texto no palco: {erro}, {igual: true} (nada a gravar) ou {} (a edicao
     foi ao rascunho e a previa foi pedida) */
  function gravarTexto(id, valor) {
    const t = String(valor).replace(/\r\n?/g, '\n');
    if (!t.trim()) return { erro: TEXTO_VAZIO };
    const ps = pecasDeTexto(id);
    if (ps.length === 1 && t === textoDasLinhas(ps[0])) return { igual: true };
    const f = familiaAtual();
    f.edicoes = f.edicoes.filter(function (e) { return !(e.acao === 'texto' && e.elemento === id); });
    // as posicoes da quebra contam no texto de antes: a quebra deste texto sai, e a tela olha o texto novo de novo
    tirarQuebra(id);
    ed.textoPendente = id;
    novaEdicao({ elemento: id, acao: 'texto', texto: t }, false);
    return {};
  }

  /* ------------------------------------------------ texto no palco (0.9.4)
     O duplo clique num texto, F2 ou Enter no texto ja escolhido abrem um campo sobre o texto, com a face, o corpo, a
     cor, o espacamento e a entrelinha dele, na escala do palco. O campo fica fora do .mundo (filho de .escala, sem a
     escala): o cursor e o contorno ficam em px da tela, legiveis em qualquer zoom. Linhas do DA: o campo nunca quebra
     sozinho (wrap off) e cresce ate a linha mais longa; Enter quebra a linha. Ctrl+Enter, Tab ou um clique fora
     aplicam pelo mesmo caminho do editor de baixo (gravarTexto), e Esc desiste. O estado fica em ed.noPalco e o campo
     e montado de novo a cada desenho do palco: a recusa do servidor (caractere fora da fonte) volta ao campo com o
     texto do DA. O texto do cliente entra so por value. */
  function campoNoPalco() { return document.querySelector('#palco .texto-no-palco'); }
  function textoNoPalco(id) { return document.querySelector('#palco .recorte[data-elemento="' + id + '"] .texto'); }
  /* {peca} quando o elemento se escreve no palco, {motivo} quando a tela diz por que nao, {} quando nada acontece
     (logo, imagem, palco fora da edicao) */
  function podeEscreverNoPalco(id) {
    if (!editavel() || !id) return {};
    if (pecasComoImagem(id).length) return { motivo: TEXTO_COMO_IMAGEM };
    const ps = pecasDeTexto(id);
    if (!ps.length) return {};
    if (ps.length > 1) return { motivo: TEXTO_VARIOS };
    return textoNoPalco(id) ? { peca: ps[0] } : {};
  }
  function abrirTextoNoPalco(id) {
    const x = podeEscreverNoPalco(id);
    if (x.motivo) { mensagem(x.motivo); return; }
    if (!x.peca) return;
    if (ed.noPalco && ed.noPalco.id === id) { const c = campoNoPalco(); if (c) c.focus(); return; }
    if (escolhidos().length !== 1 || ed.selecionado !== id) selecionarElemento(id);
    if (ed.noPalco) fecharTextoNoPalco(false);
    fecharControle();
    fecharEditorTexto();
    aproximarParaEscrever(id);
    const valor = textoDasLinhas(x.peca);
    ed.noPalco = { id: id, familia: vista.familia, valor: valor, erro: '', aplicando: false };
    montarCampoNoPalco();
    const campo = campoNoPalco();
    if (campo) campo.select();
    mensagem(TEXTO_PALCO_DICA);
  }
  /* revisao 0.9.4: no formato exibido pequeno (o 970x250 ajustado a 20%), o campo ficaria com letras ilegiveis. O
     palco aproxima ate o corpo do texto chegar a CAMPO_CORPO_MIN_PX na tela e traz o texto para a vista */
  function aproximarParaEscrever(id) {
    const g = mundos.get(document.getElementById('palco'));
    const no = textoNoPalco(id);
    const tr0 = no ? no.querySelector('.trecho') : null;
    if (!g || !tr0) return;
    const corpo = parseFloat(getComputedStyle(tr0).fontSize) || 0;
    const k = g.k() || 1;
    if (!(corpo > 0) || corpo * k >= CAMPO_CORPO_MIN_PX) return;
    zoom(CAMPO_CORPO_MIN_PX / corpo);
    if (no.scrollIntoView) no.scrollIntoView({ block: 'center', inline: 'center' });
  }
  function montarCampoNoPalco() {
    const s = ed.noPalco;
    if (!s) return;
    const area = document.getElementById('palco');
    const g = mundos.get(area);
    const e = elementoDoPalco(s.id);
    if (!g || !e || !textoNoPalco(s.id) || s.familia !== vista.familia || !editavel()) {
      fecharTextoNoPalco(false);
      return;
    }
    let campo = campoNoPalco();
    if (!campo) {
      campo = document.createElement('textarea');
      campo.className = 'texto-no-palco';
      campo.setAttribute('wrap', 'off');
      campo.setAttribute('autocomplete', 'off');
      campo.spellcheck = false;
      campo.dataset.elemento = s.id;
      campo.setAttribute('aria-label', 'Texto de ' + rotuloElemento(e) + ', só nesta família');
      campo.setAttribute('aria-describedby', 'ed-mensagem');
      campo.addEventListener('input', function () {
        if (ed.noPalco) { ed.noPalco.valor = campo.value; ed.noPalco.erro = ''; }
        campo.removeAttribute('aria-invalid');
        posicionarCampoNoPalco();
      });
      campo.addEventListener('keydown', teclaNoCampo);
      g.mundo.parentNode.appendChild(campo);
    }
    campo.value = s.valor;
    campo.readOnly = !!s.aplicando;
    if (s.erro) { campo.setAttribute('aria-invalid', 'true'); mensagem(s.erro, true); }
    else campo.removeAttribute('aria-invalid');
    area.querySelectorAll('.em-escrita').forEach(function (n) { n.classList.remove('em-escrita'); });
    nosDoElemento(area, s.id).forEach(function (n) { n.classList.add('em-escrita'); });
    posicionarCampoNoPalco();
    campo.focus({ preventScroll: true });
  }
  /* o campo sobre o texto do palco: o mesmo estilo do primeiro trecho, em px da tela (o do mundo vezes a escala). A
     primeira linha de base do campo cai na do texto (o espelho mede onde ela fica no campo), as outras descem uma
     entrelinha, como no render. Na horizontal, o campo se prende pela ponta do alinhamento do texto: a esquerda, o
     meio ou a direita das linhas desenhadas */
  function posicionarCampoNoPalco() {
    const s = ed.noPalco;
    const area = document.getElementById('palco');
    const campo = campoNoPalco();
    const g = mundos.get(area);
    const no = s ? textoNoPalco(s.id) : null;
    if (!s || !campo || !g || !no) return;
    const linhas = Array.from(no.querySelectorAll('.linha'));
    const tr0 = no.querySelector('.trecho');
    if (!linhas.length || !tr0) return;
    const k = g.k() || 1;
    const cs = getComputedStyle(tr0);
    const corpo = parseFloat(cs.fontSize) || 0;
    const espaco = cs.letterSpacing === 'normal' ? 0 : (parseFloat(cs.letterSpacing) || 0);
    const marcos = linhas.map(function (ln) { return ln.querySelector('.marco').getBoundingClientRect().bottom; });
    let entrelinha = parseFloat(linhas.length > 1 ? linhas[1].dataset.entrelinha : '') ||
      parseFloat(linhas[0].dataset.entrelinha) || 0;
    if (!(entrelinha > 0) && linhas.length > 1) entrelinha = (marcos[1] - marcos[0]) / k;
    if (!(entrelinha > 0)) entrelinha = 1.2 * corpo; // a entrelinha automatica do Photoshop
    const estilo = { fontFamily: cs.fontFamily, fontWeight: cs.fontWeight, fontStyle: cs.fontStyle,
      fontSize: (corpo * k) + 'px', lineHeight: (entrelinha * k) + 'px', letterSpacing: (espaco * k) + 'px' };
    Object.keys(estilo).forEach(function (c) { campo.style[c] = estilo[c]; });
    campo.style.color = cs.color;
    const alinhamento = no.style.textAlign || 'left';
    campo.style.textAlign = alinhamento;
    const n = campo.value.split('\n').length;
    campo.rows = n;
    campo.style.height = (n * entrelinha * k) + 'px';
    campo.style.width = '0px';
    const w = campo.scrollWidth + CURSOR_PX;
    campo.style.width = w + 'px';
    campo.scrollLeft = 0;
    campo.scrollTop = 0;
    // as pontas das linhas desenhadas (pelo avanco das letras, como no campo)
    let esq = Infinity, dir = -Infinity, meio = null;
    linhas.forEach(function (ln) {
      const ts = ln.querySelectorAll('.trecho');
      if (!ts.length) return;
      const a = ts[0].getBoundingClientRect(), b = ts[ts.length - 1].getBoundingClientRect();
      if (b.right - a.left <= 0) return;
      esq = Math.min(esq, a.left);
      dir = Math.max(dir, b.right);
      if (meio === null) meio = (a.left + b.right) / 2;
    });
    if (meio === null) { const r = no.getBoundingClientRect(); esq = r.left; dir = r.right; meio = (esq + dir) / 2; }
    const ref = g.mundo.parentNode.getBoundingClientRect();
    const ancora = alinhamento === 'right' ? dir - w : (alinhamento === 'center' ? meio - w / 2 : esq);
    // o espelho: onde fica a primeira linha de base dentro do campo, com o mesmo estilo
    const espelho = el('div', null, 'texto-espelho');
    Object.keys(estilo).forEach(function (c) { espelho.style[c] = estilo[c]; });
    const marco = el('span', null, 'marco');
    espelho.appendChild(marco);
    espelho.appendChild(document.createTextNode('H'));
    g.mundo.parentNode.appendChild(espelho);
    const baseNoCampo = marco.getBoundingClientRect().bottom - espelho.getBoundingClientRect().top;
    espelho.remove();
    campo.style.left = (ancora - ref.left) + 'px';
    campo.style.top = (marcos[0] - ref.top - baseNoCampo) + 'px';
  }
  function teclaNoCampo(ev) {
    // as teclas do campo sao da escrita: Delete, as setas, + e - nunca chegam ao palco
    ev.stopPropagation();
    if (ev.isComposing) return;
    if (ev.key === 'Escape') { ev.preventDefault(); fecharTextoNoPalco(true); return; }
    if ((ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) || ev.key === 'Tab') {
      ev.preventDefault();
      aplicarTextoNoPalco();
    }
  }
  function aplicarTextoNoPalco() {
    const s = ed.noPalco;
    if (!s || s.aplicando) return;
    const campo = campoNoPalco();
    if (campo) s.valor = campo.value;
    const r = gravarTexto(s.id, s.valor);
    if (r.erro) {
      s.erro = r.erro;
      if (campo) { campo.setAttribute('aria-invalid', 'true'); campo.focus(); }
      mensagem(r.erro, true);
      return;
    }
    if (r.igual) { fecharTextoNoPalco(true); return; }
    s.aplicando = true;
    s.erro = '';
    if (campo) campo.readOnly = true;
    // depois da previa, o foco volta ao elemento: as setas e Esc seguem valendo
    ed.focar = true;
  }
  function fecharTextoNoPalco(focar) {
    const s = ed.noPalco;
    ed.noPalco = null;
    const area = document.getElementById('palco');
    if (!area) return;
    area.querySelectorAll('.texto-no-palco, .texto-espelho').forEach(function (n) { n.remove(); });
    area.querySelectorAll('.em-escrita').forEach(function (n) { n.classList.remove('em-escrita'); });
    if (!s) return;
    mensagem('');
    const r = focar ? area.querySelector('.rotulo[data-elemento="' + s.id + '"]') : null;
    if (r) r.focus();
  }
  function aoDuploClique(ev) {
    // com a escrita aberta (ou aplicando), o duplo clique fora dela so a fechou (aoApertarFora)
    if (!editavel() || !ev.target.closest || ed.noPalco) return;
    if (ev.target.closest('.texto-no-palco, .alca, .caixa-grupo')) return;
    if (ev.shiftKey || ed.varios) return;
    let r = ev.target.closest('.rotulo.editavel');
    const doAlvo = r ? podeEscreverNoPalco(r.dataset.elemento) : {};
    if (!r || ev.target.closest('.etiqueta') || !(doAlvo.peca || doAlvo.motivo)) {
      /* revisao 0.9.4: a etiqueta de um elemento (a do logo) pode cobrir o texto de outro. O duplo clique passa por ela
         ate o texto que esta embaixo, quando ha um. O clique na etiqueta escolhe o elemento dela (o retangulo), e o
         alvo do duplo clique vira o rotulo dele: o ponto diz o que esta embaixo */
      const embaixo = document.elementsFromPoint(ev.clientX, ev.clientY).map(function (n) {
        return n.closest && !n.closest('.etiqueta') ? n.closest('#palco .rotulo.editavel') : null;
      }).find(function (x) { return x && podeEscreverNoPalco(x.dataset.elemento).peca; });
      if (embaixo) r = embaixo;
    }
    if (!r) return;
    ev.preventDefault();
    abrirTextoNoPalco(r.dataset.elemento);
  }
  /* o clique fora do campo aplica o texto. No palco, esse clique so fecha a escrita: nao escolhe outro elemento, nao
     comeca arraste nem retangulo, e nao corre com a previa que vai desenhar o palco de novo. Fora do palco (a barra,
     as miniaturas), o clique segue: Desfazer logo depois desfaz o texto recem aplicado */
  function aoApertarFora(ev) {
    const s = ed.noPalco;
    if (!s || !ev.target || !ev.target.closest || ev.target.closest('.texto-no-palco')) return;
    if (!s.aplicando) aplicarTextoNoPalco();
    if (ev.target.closest('#palco')) {
      ev.stopPropagation();
      ev.preventDefault();
    }
  }

  /* ------------------------------------------------ quebra de linha (M7b, C4; decisoes 167 e 171)
     Com um texto escolhido, "Quebrar linha" abre o controle embaixo do palco: o texto de agora (o do KV ou o editado
     nesta familia), nas linhas de agora e com a fonte do job. O clique entre duas palavras poe a quebra ali, e o
     clique na marca da quebra junta as linhas. A quebra vale para a familia inteira, como o texto editado, e fica no
     rascunho (quebras, uma por texto), aprovada pelo proprio clique do DA. A previa dos membros espera 300 ms sem
     clique (pedirPreviaDaQuebra). As posicoes vem do motor (textos_da_quebra da previa); o texto do cliente entra so
     por textContent.
     Linhas do DA (0.9.4): o texto editado nunca quebra sozinho na largura da caixa. As linhas sao as que o DA escreveu
     (Enter no texto, ou este controle), com o mesmo corpo, e a caixa cresce ate a linha mais longa. O Vapt nao
     propoe quebra nem pede aprovacao. Quando a tinta do texto editado passa da borda de um membro, o membro fica
     marcado e a faixa de aviso leva ao formato. Desde a 0.9.6 (aprovacao soberana), "Confirmar familia" fica ligado:
     o texto sai cortado nessa borda, com registro, e o DA confirma assim ou muda as linhas. */
  const FAMILIA_ESPERA_PREVIA = 'Espere a família aparecer com a sua última mudança.';
  /* 0.38.0 (n 248 (1)): esperar nao resolve a gravacao que falhou; o selo do rodape diz o que fazer em cada caso */
  const FAMILIA_SEM_GRAVAR = 'A sua última mudança não foi salva. A frase embaixo, à esquerda, diz o que fazer.';
  /* 0.39.0 (n 249 (7)): o botao desligado sem o palco da familia diz por que, como as outras dicas dele (title) */
  const FAMILIA_PALCO_MONTANDO = 'Espere o palco desta família abrir.';
  const FAMILIA_PALCO_ERRO = 'A prévia desta família não veio. Clique em Tentar de novo no palco.';
  /* 0.9.6 (aprovacao soberana): o texto na borda e aviso. O DA confirma assim ou muda as linhas */
  const TEXTO_NA_BORDA = 'O texto que você editou passa da borda de um arquivo desta família. Ele sai cortado nessa borda. Você pode confirmar assim ou mudar as linhas.';
  const MARCA_ACEITA = 'Aprovado por você';
  const AVISO_ACEITO = 'Você confirmou a família com este aviso:';
  const PODE_CONFIRMAR_COM_AVISO = 'Você pode confirmar assim. O Vapt guarda o aviso.';
  const AVISO_ACEITO_NA_FAMILIA = 'Você confirmou esta família com aviso. O Vapt guardou o aviso.';
  const MARCA_BORDA = 'passa da borda';
  const SITUACAO_QUEBRA = {
    kv: 'As quebras são as do KV.',
    editado: 'As linhas são as que você escreveu. O Vapt não quebra o texto sozinho.',
    da: 'Esta quebra é sua e vale para todos os arquivos desta família.'
  };
  function textosDaQuebra() { return (ed.previa && ed.previa.textos_da_quebra) || []; }
  function textoDaQuebra(id) {
    return textosDaQuebra().find(function (t) { return t.elemento === id; }) || null;
  }
  function quebrasDa(gid) { const f = rascunho.familias[gid]; return (f && f.quebras) || []; }
  function quebraDo(id) { return quebrasDa(vista.familia).find(function (q) { return q.elemento === id; }) || null; }
  function emOrdem(s) { return Array.from(s).sort(function (a, b) { return a - b; }); }
  function todasGravadas(t) { return t.gravadas.map(function (_p, k) { return k; }); }
  /* tira a quebra do texto sem gravar: quem chama grava (a edicao de texto, apagar, desfazer) */
  function tirarQuebra(id) {
    const f = rascunho.familias[vista.familia];
    if (!f || !f.quebras) return;
    f.quebras = f.quebras.filter(function (q) { return q.elemento !== id; });
    if (!f.quebras.length) delete f.quebras;
  }
  /* a quebra nova do texto (ou nenhuma) e edicao da familia: tira a confirmacao e vai ao rascunho */
  function guardarQuebra(id, q) {
    const f = familiaAtual();
    tirarQuebra(id);
    if (q) f.quebras = (f.quebras || []).concat([q]);
    if (temGaleria()) f.versao = versaoDaFamilia();
    tirarConfirmacao(f);
    mudouRascunho();
    atualizarBotaoFamilia();
    atualizarFaltam();
  }
  /* as quebras que valem agora no texto: as gravadas que ficam e as inseridas */
  function quebrasAtivas(t, q) {
    const s = new Set();
    t.gravadas.forEach(function (p, k) { if (!q || q.manter.indexOf(k) >= 0) s.add(p); });
    if (q) q.inseridas.forEach(function (p) { s.add(p); });
    return s;
  }
  function trocarQuebra(id, pos) {
    const t = textoDaQuebra(id);
    if (!t) return;
    const q = quebraDo(id);
    const manter = new Set(q ? q.manter : todasGravadas(t));
    const inseridas = new Set(q ? q.inseridas : []);
    const k = t.gravadas.indexOf(pos);
    const lista = k >= 0 ? manter : inseridas;
    const valor = k >= 0 ? k : pos;
    if (k < 0 && t.espacos.indexOf(pos) < 0) return;
    if (lista.has(valor)) lista.delete(valor); else lista.add(valor);
    const novo = { elemento: id, layer_id: t.layer_id, manter: emOrdem(manter), inseridas: emOrdem(inseridas),
      origem: 'da', aprovada: true };
    // de volta as linhas de agora (as quebras do KV, ou as linhas do texto editado), a quebra sai do rascunho
    const comoAgora = !novo.inseridas.length && novo.manter.length === t.gravadas.length;
    guardarQuebra(id, comoAgora ? null : novo);
    contarNoCronometro('quebras');
    desenharControle(pos);
    pedirPreviaDaQuebra();
  }
  function controleAberto() { return !document.getElementById('editor-quebra').hidden; }
  /* com o controle aberto, o palco fica com o espaco (revisao do C): .quebrando tira as miniaturas da frente, como
     no editor de texto, e o resumo da familia fica; a frase da ultima acao sai, e o controle diz a situacao */
  function abrirControle() {
    if (!ed.selecionado || !textoDaQuebra(ed.selecionado)) return;
    fecharEditorTexto();
    mensagem('');
    document.getElementById('editor-quebra').hidden = false;
    document.querySelector('.mesa-palco').classList.add('quebrando');
    document.getElementById('ed-quebra').setAttribute('aria-pressed', 'true');
    desenharControle(null);
    const primeiro = document.querySelector('#quebra-linhas button');
    if (primeiro) primeiro.focus();
  }
  function fecharControle() {
    const no = document.getElementById('editor-quebra');
    if (no) no.hidden = true;
    const mesa = document.querySelector('.mesa-palco');
    if (mesa) mesa.classList.remove('quebrando');
    const b = document.getElementById('ed-quebra');
    if (b) b.setAttribute('aria-pressed', 'false');
  }
  function botaoDaQuebra(pos, classe, rotulo) {
    const b = botao(null, classe);
    b.dataset.pos = String(pos);
    b.setAttribute('aria-label', rotulo);
    b.title = rotulo;
    b.addEventListener('click', function () { trocarQuebra(ed.selecionado, pos); });
    return b;
  }
  function marcaDaQuebra(pos, tipo) {
    const b = botaoDaQuebra(pos, 'quebra-marca' + (tipo ? ' ' + tipo : ''), 'Juntar com a linha de baixo');
    const svg = noSvg('svg', { viewBox: '0 0 16 16', width: '14', height: '14', 'aria-hidden': 'true', focusable: 'false' });
    svg.appendChild(noSvg('path', { d: 'M12.5 3.5v5a2 2 0 0 1-2 2h-7M6 8l-2.5 2.5L6 13', fill: 'none',
      stroke: 'currentColor', 'stroke-width': '1.5', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }));
    b.appendChild(svg);
    return b;
  }
  /* o texto em linhas, com o vao entre as palavras e a marca no fim de cada linha quebrada: a do KV discreta e a do
     DA no acento. foco: a posicao do botao que fica com o foco depois */
  function desenharControle(foco) {
    const caixa = document.getElementById('quebra-linhas');
    const t = ed.selecionado ? textoDaQuebra(ed.selecionado) : null;
    if (!t) { fecharControle(); return; }
    const tinhaFoco = caixa.contains(document.activeElement);
    const q = quebraDo(t.elemento);
    const ativas = quebrasAtivas(t, q);
    const separa = new Set(t.gravadas.concat(t.espacos));
    limpar(caixa);
    const p = pecasDeTexto(t.elemento)[0];
    const tr0 = p && p.linhas[0] && p.linhas[0].trechos[0];
    caixa.style.fontFamily = tr0 && tr0.face && familiaCss.has(tr0.face) ? '"' + familiaCss.get(tr0.face) + '"' : '';
    let linha = el('div', null, 'quebra-linha');
    let palavra = '';
    let n = 0;
    function fecharPalavra() { linha.appendChild(el('span', palavra, 'trecho quebra-palavra')); palavra = ''; n += 1; }
    for (let i = 0; i < t.texto.length; i++) {
      if (!separa.has(i)) { palavra += t.texto[i]; continue; }
      fecharPalavra();
      if (ativas.has(i)) {
        const tipo = t.gravadas.indexOf(i) >= 0 && !t.editado ? 'do-kv' : '';
        linha.appendChild(marcaDaQuebra(i, tipo));
        caixa.appendChild(linha);
        linha = el('div', null, 'quebra-linha');
      } else {
        linha.appendChild(botaoDaQuebra(i, 'quebra-vao', 'Quebrar a linha depois da palavra ' + n));
      }
    }
    fecharPalavra();
    caixa.appendChild(linha);
    // a proposta aprovada de antes da 0.9.4 (numa familia confirmada) e decisao do DA: ela fala como a quebra dele
    const situacao = q ? 'da' : (t.editado ? 'editado' : 'kv');
    document.getElementById('quebra-situacao').textContent = SITUACAO_QUEBRA[situacao];
    const volta = document.getElementById('ed-quebra-kv');
    volta.hidden = !q;
    volta.textContent = t.editado ? 'Voltar às linhas do texto' : 'Voltar às quebras do KV';
    if (tinhaFoco && foco !== null && foco !== undefined) {
      const alvo = caixa.querySelector('button[data-pos="' + foco + '"]');
      if (alvo) alvo.focus();
    }
  }
  /* Linhas do DA (0.9.4): a tinta medida do texto editado (medirTexto, dataset.caixaTinta, em px da peca) passa da
     borda do quadro do membro m? area: o palco ou a miniatura em que ele foi desenhado */
  function textoPassaDaBorda(area, m) {
    const W = m.palco.largura, H = m.palco.altura;
    return Array.from(area.querySelectorAll('.texto.editado')).some(function (no) {
      const c = (no.dataset.caixaTinta || '').split(',').map(parseFloat);
      if (c.length !== 4 || c.some(function (v) { return !isFinite(v); })) return false;
      const tol = bordaPx();
      return c[0] < -tol || c[1] < -tol || c[2] > W + tol || c[3] > H + tol;
    });
  }
  /* os membros da previa de agora em que o texto editado passa da borda */
  function formatosNaBorda() {
    if (!ed.previa || ed.bordas.previa !== ed.previa) return [];
    return Object.keys(ed.bordas.formatos);
  }
  /* o palco do membro escolhido confere de novo (ele e desenhado no tamanho de verdade) */
  function conferirBorda(area, m) {
    if (ed.bordas.previa === ed.previa && textoPassaDaBorda(area, m) && !ed.bordas.formatos[m.formato]) {
      ed.bordas.formatos[m.formato] = true;
      atualizarBotaoFamilia();
    }
    mostrarBorda();
    marcarBordaNoPalco();
  }
  /* a faixa de aviso acima da barra: o texto editado passa da borda de um membro, com o botao que leva a ele */
  function mostrarBorda() {
    const no = document.getElementById('texto-borda');
    const fs = editavel() ? formatosNaBorda() : [];
    no.hidden = !fs.length;
    if (!fs.length) return;
    const nomesFs = fs.map(function (f) {
      const m = ed.previa.membros.find(function (x) { return x.formato === f; });
      return m ? dimensao(m.palco.largura, m.palco.altura) : f;
    });
    document.getElementById('texto-borda-texto').textContent = (fs.length === 1 ?
      'O texto que você editou passa da borda do arquivo ' + nomesFs[0] + '.' :
      'O texto que você editou passa da borda dos arquivos ' + listaDeNomes(nomesFs) + '.') +
      (familiaConfirmada() ? ' Ele sai cortado nessa borda, como você aprovou.' :
        ' Ele sai cortado nessa borda. Você pode confirmar assim ou mudar as linhas.');
    const ver = document.getElementById('ver-borda');
    ver.hidden = fs.length === 1 && fs[0] === vista.formato;
    ver.dataset.formato = fs.find(function (f) { return f !== vista.formato; }) || fs[0];
  }
  /* a marca no rotulo do texto editado, no palco do membro que passa da borda */
  function marcarBordaNoPalco() {
    const area = document.getElementById('palco');
    const naBorda = editavel() && formatosNaBorda().indexOf(vista.formato) >= 0;
    area.querySelectorAll('.rotulo.editavel').forEach(function (r) {
      const e = elementoDoPalco(r.dataset.elemento);
      const editado = !!area.querySelector('.recorte[data-elemento="' + r.dataset.elemento + '"] .texto.editado');
      const sim = naBorda && editado;
      const et = r.querySelector('.etiqueta');
      if (r.classList.contains('passa-da-borda') === sim || !e) return;
      r.classList.toggle('passa-da-borda', sim);
      const rotulo = rotuloElemento(e) + (sim ? ' · ' + MARCA_BORDA : '');
      r.setAttribute('aria-label', 'Mexer em ' + rotulo);
      if (et) { et.textContent = etiquetaElemento(e) + (sim ? ' · ' + MARCA_BORDA : ''); et.title = rotulo; }
    });
    reajustar(area);
  }
  function ligarEdicao() {
    const area = document.getElementById('palco');
    area.addEventListener('pointerdown', aoApertar);
    area.addEventListener('pointermove', aoMover);
    area.addEventListener('pointerup', aoSoltar);
    area.addEventListener('pointercancel', aoSoltar);
    area.addEventListener('keydown', aoTeclar);
    // 0.9.4: o duplo clique escreve no texto, e o clique fora do campo aplica
    area.addEventListener('dblclick', aoDuploClique);
    document.addEventListener('pointerdown', aoApertarFora, true);
    // Ctrl+Z (Cmd+Z no Mac) desfaz a ultima edicao da familia, fora dos campos de texto
    document.addEventListener('keydown', function (ev) {
      if (!(ev.ctrlKey || ev.metaKey) || ev.shiftKey || ev.altKey || String(ev.key).toLowerCase() !== 'z') return;
      const t = ev.target;
      if (t && (t.tagName === 'TEXTAREA' || t.tagName === 'INPUT' || t.isContentEditable)) return;
      if (!editavel() || !edicoesDa().length) return;
      ev.preventDefault();
      desfazer();
    });
    document.getElementById('ed-campo-texto').addEventListener('keydown', function (ev) {
      if (ev.key !== 'Escape') return;
      ev.preventDefault();
      ev.stopPropagation();
      fecharEditorTexto();
      const r = ed.selecionado ? document.querySelector('#palco .rotulo[data-elemento="' + ed.selecionado + '"]') : null;
      if (r && r.focus) r.focus();
    });
    // a barra, o editor de texto e as miniaturas mudam a altura do palco: ele volta a Ajustar no espaco novo
    if (window.ResizeObserver) {
      let quadro = null;
      new ResizeObserver(function () {
        cancelAnimationFrame(quadro);
        quadro = requestAnimationFrame(function () { reajustar(area); });
      }).observe(area);
    }
    // Diminuir e Aumentar mudam o tamanho do elemento escolhido, ou do grupo inteiro em volta do meio dele (M7b, D1)
    // depois da previa, o foco volta ao escolhido: as setas e Esc seguem valendo (revisao 1 da fase D)
    document.getElementById('ed-diminuir').addEventListener('click', function () {
      ed.focar = true;
      escalarNoLugar(escolhidos(), 1 / FATOR_TECLA);
    });
    document.getElementById('ed-aumentar').addEventListener('click', function () {
      ed.focar = true;
      escalarNoLugar(escolhidos(), FATOR_TECLA);
    });
    // o tamanho por numero (M7b, D3): Enter ou Aplicar gravam; Esc volta ao tamanho de agora
    const campoT = campoTamanho();
    campoT.addEventListener('input', function () {
      campoT.dataset.sujo = '1';
      campoT.removeAttribute('aria-invalid');
    });
    campoT.addEventListener('keydown', function (ev) {
      if (ev.key === 'Enter') { ev.preventDefault(); aplicarTamanho(); return; }
      // Ctrl+Z com o campo mostrando o tamanho de agora (nada digitado) desfaz a ultima edicao, como no palco; com um
      // numero sendo digitado, desfaz a digitacao (revisao 2 da fase D)
      if ((ev.ctrlKey || ev.metaKey) && !ev.shiftKey && !ev.altKey && String(ev.key).toLowerCase() === 'z' &&
          !campoT.dataset.sujo) {
        ev.preventDefault();
        if (editavel() && edicoesDa().length) desfazer();
        return;
      }
      if (ev.key !== 'Escape') return;
      ev.preventDefault();
      ev.stopPropagation();
      delete campoT.dataset.sujo;
      campoT.removeAttribute('aria-invalid');
      mostrarTamanho(escolhidos());
    });
    document.getElementById('ed-tamanho-aplicar').addEventListener('click', aplicarTamanho);
    // decisao 222: "Voltar a proporcao", na linha dos eixos, desfaz so o achatado do escolhido
    document.getElementById('ed-proporcao').addEventListener('click', voltarAProporcao);
    // "Escolher vários": com o botao ligado, cada clique num elemento poe ou tira ele do grupo, como Shift+clique
    document.getElementById('ed-varios').addEventListener('click', function () {
      ed.varios = !ed.varios;
      mensagem(ed.varios ? 'Clique nos elementos que vão andar juntos. Clique de novo para tirar um deles.' : '');
      atualizarBarra();
    });
    // alinhar no quadro (M7b, D2): um clique, para o elemento escolhido ou o grupo; a referencia vale ate mudar
    Object.keys(ALINHAR).forEach(function (i) {
      document.getElementById(i).addEventListener('click', function () {
        ed.focar = true;
        alinharNoQuadro(escolhidos(), ALINHAR[i]);
      });
    });
    document.getElementById('ed-ref-margem').addEventListener('click', function () { escolherReferencia('margem'); });
    document.getElementById('ed-ref-segura').addEventListener('click', function () { escolherReferencia('area_segura'); });
    document.getElementById('ed-apagar').addEventListener('click', function () { apagar(ed.selecionado); });
    // depois de Desfazer, o foco volta ao escolhido: as setas e Esc seguem valendo (revisao 2 da fase D)
    document.getElementById('ed-desfazer').addEventListener('click', function () {
      ed.focar = true;
      desfazer();
    });
    // "Como editar" (revisao 2 da fase D): a lista dos gestos abre e fecha pelo botao, por Fechar e por Esc
    document.getElementById('ed-ajuda').addEventListener('click', function () {
      abrirAjuda(document.getElementById('ed-ajuda-painel').hidden);
    });
    document.getElementById('ed-ajuda-fechar').addEventListener('click', function () {
      abrirAjuda(false);
      document.getElementById('ed-ajuda').focus();
    });
    // F7 (4.9): Mais dicas aberto ou fechado, e a janela que muda, refazem a altura do painel
    document.querySelector('#ed-ajuda-painel .ajuda-mais').addEventListener('toggle', medirAjuda);
    window.addEventListener('resize', medirAjuda);
    document.addEventListener('keydown', function (ev) {
      if (ev.key !== 'Escape' || document.getElementById('ed-ajuda-painel').hidden) return;
      ev.preventDefault();
      ev.stopPropagation();
      abrirAjuda(false);
      document.getElementById('ed-ajuda').focus();
    }, true);
    // 0.12.0: o alinhamento das linhas do texto escolhido, um clique
    Object.keys(ALINHAR_TEXTO).forEach(function (i) {
      document.getElementById(i).addEventListener('click', function () {
        ed.focar = true;
        alinharTexto(ed.selecionado, ALINHAR_TEXTO[i]);
      });
    });
    document.getElementById('ed-texto').addEventListener('click', abrirEditorTexto);
    document.getElementById('ed-texto-cancelar').addEventListener('click', function () {
      fecharEditorTexto();
      document.getElementById('ed-texto').focus();
    });
    document.getElementById('ed-texto-aplicar').addEventListener('click', aplicarTexto);
    // a quebra de linha (M7b, C4): o botao da barra abre e fecha o controle; Esc fecha e volta ao elemento
    document.getElementById('ed-quebra').addEventListener('click', function () {
      if (controleAberto()) fecharControle(); else abrirControle();
    });
    document.getElementById('ed-quebra-fechar').addEventListener('click', function () {
      fecharControle();
      document.getElementById('ed-quebra').focus();
    });
    document.getElementById('ed-quebra-kv').addEventListener('click', function () {
      const id = ed.selecionado;
      if (!id || !quebraDo(id)) return;
      guardarQuebra(id, null);
      contarNoCronometro('quebras');
      desenharControle(null);
      pedirPreviaDaQuebra();
    });
    document.getElementById('editor-quebra').addEventListener('keydown', function (ev) {
      if (ev.key !== 'Escape') return;
      ev.preventDefault();
      ev.stopPropagation();
      fecharControle();
      document.getElementById('ed-quebra').focus();
    });
    // Linhas do DA (0.9.4): a faixa do texto que passa da borda leva ao membro dela
    document.getElementById('ver-borda').addEventListener('click', function (ev) {
      const fid = ev.currentTarget.dataset.formato;
      // decisao 199: o palco e so do arquivo de edicao; o outro arquivo abre no "Ver grande", so para ver
      if (fid && fid !== arquivoDeEdicao()) abrirVerGrande(fid);
    });
    /* decisao 199 (0.10.0): depois de trocar o arquivo de edicao, separar ou juntar, o rascunho e as familias vem de
       novo do servidor, e a tela volta a familia do ato */
    function depoisDaEstrutura(_dados, resposta) {
      const alvo = resposta && resposta.familia;
      // revisao 2 da 215: a mudanca que esperou a janela so era de antes do ato na familia dele. A das outras familias
      // (a origem da copia, por exemplo) fica: a pagina a guarda antes de ler o rascunho de novo
      const guardadas = rascunho.pendente ? JSON.parse(JSON.stringify(rascunho.familias)) : null;
      return lerRascunho().then(function () {
        // decisao 215 (M5): a janela fechou com o ato feito; a mudanca que esperou era de antes dele e sai
        rascunho.atoAberto = false;
        rascunho.pendente = false;
        if (rascunho.desfazendo === DESFEITA_NA_JANELA) rascunho.desfazendo = null;
        return refazerPasso3();
      }).then(function () {
        if (guardadas && devolverPendentes(guardadas, alvo)) mudouRascunho();
        if (alvo) irParaFamilia(alvo);
      });
    }
    /* revisao 2 da 215: devolve ao rascunho da pagina as escolhas do DA (a versao, as edicoes, as quebras e o
       Desfazer da copia) das familias que mudaram enquanto a janela do ato estava aberta, menos a do ato. A
       confirmacao so volta quando a pagina a tinha tirado, e a familia que volta fica sem ela; a confirmacao que a
       leitura do rascunho tirou depois do ato fica tirada. So volta a familia que ainda existe depois do ato (o
       separar e o juntar trocam as familias); os campos que so o servidor grava ficam como ele os leu agora, e a
       gravacao seguinte traz os que o Desfazer da copia muda (aplicarCamposDoServidor). A familia nunca gravada (sem
       entrada no rascunho do servidor) volta inteira. Devolve true quando alguma voltou */
    const ESCOLHAS_DA_PAGINA = ['versao', 'edicoes', 'quebras', 'copia_desfeita'];
    function devolverPendentes(guardadas, alvo) {
      const escolhas = function (f) {
        return JSON.stringify(ESCOLHAS_DA_PAGINA.map(function (k) { return f && f[k] !== undefined ? f[k] : null; }));
      };
      const existem = {};
      (estado.orientacoes || []).forEach(function (o) { o.grupos.forEach(function (g) { existem[g.id] = true; }); });
      let voltou = false;
      Object.keys(guardadas).forEach(function (gid) {
        const agora = rascunho.familias[gid];
        const tirada = guardadas[gid].confirmada === false && !(agora && agora.confirmada === false);
        if (gid === alvo || !existem[gid] || (!tirada && escolhas(guardadas[gid]) === escolhas(agora))) return;
        const f = Object.assign({}, agora || {});
        ESCOLHAS_DA_PAGINA.forEach(function (k) {
          if (guardadas[gid][k] === undefined) delete f[k]; else f[k] = guardadas[gid][k];
        });
        // a familia que volta leva as escolhas da pagina. A confirmacao gravada no servidor nao vale para elas: a
        // familia volta sem confirmacao
        tirarConfirmacao(f);
        rascunho.familias[gid] = f;
        voltou = true;
      });
      return voltou;
    }
    depoisDoAto.familia_arquivo = depoisDaEstrutura;
    depoisDoAto.familia_separar = depoisDaEstrutura;
    depoisDoAto.familia_juntar = depoisDaEstrutura;
    // decisao 215: depois da copia, a familia volta com o layout copiado (o palco, a galeria e o cabecalho de novo)
    depoisDoAto.familia_copiar = function (dados, resposta) {
      return depoisDaEstrutura(dados, resposta).then(function () {
        if (resposta && resposta.mensagem) mensagem(resposta.mensagem);
      });
    };
    depoisDoAto.familia = function (dados) {
      // decisao 219: a familia confirmada por este ato da oferta nas outras, sem o estado novo do servidor
      if (dados && dados.familia) confirmadasNaPagina.add(dados.familia);
      return lerRascunho().then(function () {
        atualizarSelo(); atualizarBotaoFamilia(); atualizarSalvar(); mostrarBorda(); marcarBordaNoPalco();
        /* 0.9.6: a marca dos membros vira "Aprovado por você", sem cor de erro */
        if (ed.previa) {
          montarMembros(ed.previa); montarResumo(ed.previa);
          // e a linha do palco do formato aberto deixa o vermelho de erro
          const m = ed.previa.membros.find(function (x) { return x.formato === vista.formato; });
          if (m && comEdicoes()) descreverMembro(m);
        }
        /* n 216 (4): a confirmacao grava a versao de onde a previa partiu de fato (o cartao que a quebra do rascunho
           tira da previa vira a partida). O cartao marcado passa a ser o dela, como ao abrir a familia de novo: sem
           isto, um clique no cartao ainda marcado gravava a versao clicada e tirava a confirmacao sem nada mudar */
        const f = vista.familia ? rascunho.familias[vista.familia] : null;
        if (f && f.versao && f.versao !== vista.variante && vista.modelo) {
          const v = variantesDe(vista.modelo).find(function (x) { return x.id === f.versao; });
          if (v) return escolherVariante(vista.formato, v);
        }
        return null;
      });
    };
    /* 0.9.6: depois do lote, os cartoes confirmados somem; o selo diz quantos valores entraram, e o foco vai ao
       titulo do bloco, sem perder a rolagem */
    depoisDoAto.spec_valores = function (_dados, resposta) {
      const selo = document.getElementById('selo');
      if (resposta && resposta.spec === false) {
        avisarNoRodape('As folhas mudaram depois do clique. Nada foi gravado. Confira os valores de novo.');
      } else if (resposta && resposta.confirmados) {
        selo.textContent = plural(resposta.confirmados, 'valor de spec confirmado', 'valores de spec confirmados') + '.';
      }
      // F6 (1.4): depois do "Confirmar" de uma linha, o foco segue para o "Confirmar" da proxima linha (ou de uma
      // anterior), depois para a etiqueta da mesma linha; o titulo fica so para o "Confirmar os N" de cima
      const origem = specDaLinha;
      specDaLinha = null;
      if (origem !== null) {
        const linhas = Array.from(document.querySelectorAll('#lido-formatos tbody > tr'));
        const indiceDe = function (g) { return linhas.findIndex(function (tr) { return tr.dataset.grupo === g; }); };
        const botaoDe = function (tr) { return tr.querySelector('button.spec-confirmar-linha:not(:disabled)'); };
        // a mesma linha, se ainda existe; senao a primeira das que vinham depois dela (as de baixo sobem)
        const mesma = indiceDe(origem.grupo);
        let comeco = mesma >= 0 ? mesma + 1 : linhas.length;
        if (mesma < 0) {
          const g = origem.seguintes.find(function (x) { return indiceDe(x) >= 0; });
          if (g !== undefined) comeco = indiceDe(g);
        }
        const depois = linhas.slice(comeco).map(botaoDe).find(Boolean);
        const antes = linhas.slice(0, mesma >= 0 ? mesma : comeco).map(botaoDe).find(Boolean);
        const prox = depois || antes;
        if (prox) { prox.focus(); return; }
        const chip = mesma >= 0 && linhas[mesma].querySelector('.cel-estado .chip');
        if (chip) { chip.tabIndex = -1; chip.focus(); return; }
      }
      const alvo = document.getElementById('t-formatos-job') || document.getElementById('t-specs');
      if (alvo) { alvo.tabIndex = -1; alvo.focus({ preventScroll: true }); }
    };
    depoisDoAto.salvar = function () {
      /* 0.9.6: o salvar que nao montou os layouts, ou que deixou formato sem layout, e dito ao DA (nunca "salvo"
         calado). O texto sai do estado do servidor (briefing.refazer_layout e briefing.sem_layout, em
         atualizarSalvarAgora): o aviso fica ate o layout ser montado, e o botao volta ligado quando falta layout */
      atualizarSalvar();
      document.getElementById('salvo').focus();
    };
  }

  /* ---------------------------------------------------------------- render e aprovacao (M7b, B5)
     Uma linha por formato com a situacao que o motor mede (vapt/tela/estado.py, painel_dos_formatos), o motivo
     numa frase e a marca de quem pede render. O formato escolhido mostra a imagem (o master em dia pela rota /render,
     ou a previa do layout) com a caixa de antes tracejada e a de depois cheia, e a lista "o que mudou" da ultima versao
     do briefing que mexeu nele. "Renderizar todos" pede o render de todos os que pedem render, com uma
     confirmacao so (Q3 e Q4); "Marcar todos" marca os que podem ser aprovados (0.17.3, um clique do DA, nada vem
     marcado); "Aprovar" pede a aprovacao dos formatos marcados, com o arquivo final de cada um na
     janela (Q11), e pergunta antes o lado do giro do formato que vai girado sem lado gravado (Q13). Os dois atos rodam
     como tarefa no servidor: a pagina acompanha a etapa e o formato por /api/tarefa, e Cancelar corta o formato em
     andamento (Q14). Nada vem marcado, e o render nunca parte sozinho. O historico de versoes e so para leitura (Q12).
     Todo texto do job entra por textContent; as caixas vao pelo CSSOM, em % do tamanho do master. */
  const pn = { escolhido: null, marcados: new Set(), ocupado: false, acompanhando: null, vistaDoRender: null };
  const ESPERA_TAREFA_MS = 400;
  // o nome da tarefa de preparo e as situacoes da tarefa que ainda corre vem da tabela (vapt/tela/tarefas.py)
  const NOME_PREPARO = V.codigos.TAREFA_PREPARO;
  const SITUACOES_VIVAS = V.tarefas_vivas;
  const PAINEL_VAZIO = 'Os formatos aparecem aqui depois que você salva o briefing.';
  const PAINEL_SO_VER = 'Nesta janela a tela só mostra. O render e a aprovação ficam para a janela que o Vapt abre para você.';
  const PEDE_RENDER = 'Pede render';
  const PODE_APROVAR = 'Pode aprovar';
  // 0.15.0: a folha nao diz JPEG ou PNG (escolha no passo 1). F8 (5.6): a falta vai ao motivo da linha, nunca num
  // segundo chip
  const FALTA_TIPO_NO_MOTIVO = 'Falta o tipo de arquivo. Escolha JPEG ou PNG em O que eu li, nos valores de spec.';
  const ESCOLHA_UM_FORMATO = 'Escolha um formato na lista para ver o que mudou nele.';
  const IMAGEM_RENDER = 'Último render';
  const IMAGEM_PREVIA = 'Prévia do layout, ainda sem render';
  const IMAGEM_SEM = 'Este formato ainda não tem imagem.';
  const LEGENDA_ANTES = 'Tracejado: onde estava';
  const LEGENDA_DEPOIS = 'Contínuo: onde ficou';
  const TITULO_MUDOU = 'O que mudou';
  const SEM_MUDANCA = 'Nenhuma mudança à espera neste formato.';
  const SEM_VERSOES = 'Nenhum salvamento ainda.';
  const ERRO_PEDIDO = 'A tela não conseguiu pedir o trabalho. Tente de novo.';
  const ERRO_TAREFA = 'A tela perdeu o andamento do trabalho. Confira os formatos de novo.';
  // o rascunho que nao gravou antes do render ou da aprovacao: o pedido nao sai, e o rodape diz o motivo. 0.38.0 (n 248
  // (1), revisa a frase da n 219): o DA nao tem botao de salvar o rascunho; a frase leva ao selo do rodape
  const PAINEL_SEM_GRAVAR = 'O trabalho não foi pedido porque a sua última escolha não foi salva. A frase embaixo, à ' +
    'esquerda, diz o que fazer.';
  // 0.38.0 (n 248 (1)): o Vapt salvou sozinho depois: a caixa vira nota neutra e nomeia o botao do ato pedido
  // 0.39.0 (n 249 (5)): o pedido que saiu do "Aprovar este formato" do detalhe nomeia esse botao (o "Aprovar" do
  // painel fica desligado sem formato marcado)
  const PAINEL_SALVOU = { render: 'A sua última escolha foi salva. Clique em Renderizar todos de novo.',
    aprovar: 'A sua última escolha foi salva. Clique em Aprovar de novo.',
    detalhe: 'A sua última escolha foi salva. Clique em Aprovar este formato de novo.' };
  const TEXTO_SENTIDO_UM = 'Este formato vai girado para o veículo. Escolha para que lado ele gira. O lado fica gravado junto com a aprovação.';
  const TEXTO_SENTIDO_VARIOS = 'Estes formatos vão girados para o veículo. Escolha para que lado cada um gira. O lado fica gravado junto com a aprovação.';
  const TOPO_DA_PECA = 'A barra mostra onde fica o topo da peça.';
  const SVG = 'http://www.w3.org/2000/svg';

  function noSvg(tag, attrs) {
    const n = document.createElementNS(SVG, tag);
    Object.keys(attrs).forEach(function (k) { n.setAttribute(k, attrs[k]); });
    return n;
  }
  /* F3 da critica de 10/12 (S4): o formato sem layout de familia sem confirmacao no briefing segue a confirmacao do
     rascunho da pagina. Confirmada, espera o "Salvar e seguir"; desfeita por uma edicao, espera a confirmacao. O
     servidor manda uma das duas frases, e a pagina mostra a de agora, sem esperar um estado novo (a edicao grava o
     rascunho sem montar o estado de novo) */
  function doRascunho(f) {
    if (f.situacao !== V.codigos.SITUACAO_SEM_DERIVACAO ||
        (f.motivo !== V.textos.painel_sem_layout && f.motivo !== V.textos.painel_confirmada_sem_salvar)) return f;
    const conf = familiaConfirmadaDoFormato(f.id);
    return Object.assign({}, f, {
      rotulo: conf ? V.textos.painel_rotulo_confirmada : V.textos.painel_rotulo_sem_layout,
      motivo: conf ? V.textos.painel_confirmada_sem_salvar : V.textos.painel_sem_layout });
  }
  function formatosDoPainel() {
    return ((estado && estado.painel && estado.painel.formatos) || []).map(doRascunho);
  }
  function formatoDoPainel(fid) { return formatosDoPainel().find(function (f) { return f.id === fid; }) || null; }
  function nomeDoFormato(fid) { const f = formatoDoPainel(fid); return f ? f.nome : fid; }
  function listaDeNomes(ns) { return ns.length <= 1 ? ns.join('') : ns.slice(0, -1).join(', ') + ' e ' + ns[ns.length - 1]; }
  function tarefaViva(t) { return !!(t && SITUACOES_VIVAS.indexOf(t.situacao) >= 0); }
  function mensagemDoPainel(texto, tipo) {
    const no = document.getElementById('painel-mensagem');
    no.textContent = texto || '';
    no.dataset.tipo = tipo || '';
    no.hidden = !texto;
    delete no.dataset.semGravar;
    delete no.dataset.salvou;
  }
  /* 0.38.0 (n 248 (1)): a caixa da gravacao que falhou guarda o ato pedido; quando o rascunho grava depois (o Vapt
     tenta sozinho, ou a mudanca seguinte), ela vira nota neutra com o botao a clicar de novo. 0.39.0 (n 249 (5)): o
     caminho do pedido (o "Aprovar este formato" do detalhe guarda "detalhe") escolhe o botao da nota */
  function painelSemGravar(nome) {
    mensagemDoPainel(PAINEL_SEM_GRAVAR, 'parou');
    document.getElementById('painel-mensagem').dataset.semGravar = nome;
  }
  /* revisao da 0.39.0 (n 249, por que): a nota so nomeia um botao ligado. Se o DA desmarcou o formato (ou fechou o
     detalhe) enquanto a escolha nao gravava, o botao do pedido esta desligado ou fora, e a caixa fica vazia */
  const BOTAO_DO_PEDIDO = { render: '#renderizar-afetados', aprovar: '#aprovar-marcados',
    detalhe: '#formato-detalhe .detalhe-aprovar' };
  function painelDepoisDeSalvar() {
    const no = document.getElementById('painel-mensagem');
    const nome = no && no.dataset.semGravar;
    if (!nome || no.textContent !== PAINEL_SEM_GRAVAR) return;
    const b = BOTAO_DO_PEDIDO[nome] ? document.querySelector(BOTAO_DO_PEDIDO[nome]) : null;
    const ligado = !!(b && !b.disabled);
    mensagemDoPainel(ligado ? (PAINEL_SALVOU[nome] || '') : '', '');
    if (ligado && PAINEL_SALVOU[nome]) no.dataset.salvou = '1';
  }
  /* 0.39.0 (n 249 (6)): a nota "A sua última escolha foi salva." fica ate o proximo gesto no painel (um botao dele ou a
     marca de um formato). Ela nao sai com o tempo nem com o estado novo do servidor */
  function painelGesto() {
    const no = document.getElementById('painel-mensagem');
    if (no && no.dataset.salvou) mensagemDoPainel('');
  }
  /* o estado novo do servidor no painel: as marcas so ficam nos formatos que ainda podem ser aprovados */
  function trocarPainel(e) {
    estado.painel = e.painel;
    estado.tarefa = e.tarefa;
    estado.edicao_bloqueada = e.edicao_bloqueada;
    const podem = new Set(formatosDoPainel().filter(function (f) { return f.pode_aprovar; }).map(function (f) { return f.id; }));
    Array.from(pn.marcados).forEach(function (fid) { if (!podem.has(fid)) pn.marcados.delete(fid); });
    if (!document.getElementById('passo-formatos').hidden) montarPainel();
  }
  /* F8 (5.6): cada parte numa peca so (o numero nunca fica longe do que conta), e o render e a aprovacao com o ponto
     da cor do chip: o resumo e a legenda das cores, sem texto novo */
  function contagens(fs) {
    const n = function (teste) { return fs.filter(teste).length; };
    const partes = [[plural(fs.length, 'formato', 'formatos'), null]];
    const pede = n(function (f) { return f.pede_render; });
    const podem = n(function (f) { return f.pode_aprovar; });
    const aprovados = n(function (f) { return f.situacao === V.codigos.SITUACAO_APROVADO; });
    if (pede) partes.push([pede === 1 ? '1 pede render' : pede + ' pedem render', 'resumo-pede']);
    if (podem) partes.push([podem === 1 ? '1 pode ser aprovado' : podem + ' podem ser aprovados', 'resumo-pode']);
    if (aprovados) partes.push([aprovados === 1 ? '1 aprovado' : aprovados + ' aprovados', null]);
    return partes;
  }
  function mostrarResumo(no, fs) {
    limpar(no);
    if (!escrita) { no.textContent = PAINEL_SO_VER; return; }
    const partes = fs.length ? contagens(fs) : [];
    partes.forEach(function (p, i) {
      if (i) no.appendChild(document.createTextNode(', '));
      no.appendChild(el('span', p[0] + (i === partes.length - 1 ? '.' : ''), 'resumo-parte' + (p[1] ? ' ' + p[1] : '')));
    });
  }
  function montarPainel() {
    const fs = formatosDoPainel();
    const lista = document.getElementById('lista-formatos');
    limpar(lista);
    mostrarResumo(document.getElementById('painel-resumo'), fs);
    // 0.9.2 (M8): sem formato, o passo e um estado normal: sem os botoes do render, com o caminho para as familias
    document.querySelector('.painel-acoes').hidden = !fs.length;
    document.querySelector('.lista-formatos-topo').hidden = !fs.length;
    if (!fs.length) {
      const vazio = el('div', null, 'painel-vazio');
      vazio.appendChild(el('p', PAINEL_VAZIO, 'vazio-titulo'));
      if (escrita) {
        const ir = botao('Ir para Famílias', 'botao');
        ir.addEventListener('click', function () { mostrarPasso('pecas'); });
        vazio.appendChild(ir);
      }
      lista.appendChild(vazio);
    }
    fs.forEach(function (f, i) { lista.appendChild(linhaDoFormato(f, i)); });
    montarHistorico((estado.painel && estado.painel.historico) || []);
    if (!pn.escolhido || !formatoDoPainel(pn.escolhido)) {
      // o primeiro que pede atencao do DA; sem nenhum, o primeiro da lista
      const primeiro = fs.find(function (f) { return f.mudou || f.pede_render || f.pode_aprovar; }) || fs[0];
      pn.escolhido = primeiro ? primeiro.id : null;
    }
    mostrarDetalhe(pn.escolhido);
    atualizarBotoesDoPainel();
    if (tarefaViva(estado.tarefa) && !pn.acompanhando) retomarTarefa(estado.tarefa);
  }
  function linhaDoFormato(f, i) {
    const linha = el('div', null, 'linha-formato');
    linha.setAttribute('role', 'listitem');
    linha.dataset.formato = f.id;
    linha.dataset.situacao = f.situacao;
    linha.style.animationDelay = (i * 35) + 'ms';
    const marca = el('input', null, 'linha-marca');
    marca.type = 'checkbox';
    marca.checked = pn.marcados.has(f.id);
    marca.disabled = !escrita || !f.pode_aprovar;
    marca.setAttribute('aria-label', 'Marcar o formato ' + f.nome + ' para aprovar');
    marca.addEventListener('change', function () {
      if (marca.checked) pn.marcados.add(f.id); else pn.marcados.delete(f.id);
      atualizarBotoesDoPainel();
    });
    linha.appendChild(marca);
    const abrir = botao(null, 'linha-abrir');
    abrir.setAttribute('aria-pressed', pn.escolhido === f.id ? 'true' : 'false');
    const mini = el('span', null, 'linha-mini');
    mini.setAttribute('aria-hidden', 'true');
    const forma = el('span', null, 'linha-forma');
    caixaMini(forma, f.composicao[0] || 1, f.composicao[1] || 1, 30, 22);
    mini.appendChild(forma);
    abrir.appendChild(mini);
    const textos = el('span', null, 'linha-textos');
    const nome = el('span', null, 'linha-nome');
    nome.appendChild(el('span', f.nome, 'linha-medida'));
    if (f.giro) nome.appendChild(el('span', 'girado ' + f.giro + ' graus', 'linha-giro'));
    // 0.37.0 (n 247, R8): o selo some quando a unica mudanca e a entrada do formato no job; o detalhe segue com o item
    if (f.mudou && f.mudou.itens.length && !f.mudou.itens.every(function (x) { return x.tipo === 'formato_novo'; })) {
      nome.appendChild(el('span', plural(f.mudou.itens.length, 'mudança', 'mudanças'), 'conta-mudancas'));
    }
    textos.appendChild(nome);
    textos.appendChild(el('span', motivoDoFormato(f), 'linha-motivo'));
    /* 0.9.6 (aprovacao soberana): o aviso que o DA aceitou ao confirmar a familia, discreto, nunca "Sem layout" */
    if (f.avisos_aceitos && f.avisos_aceitos.length) {
      textos.appendChild(el('span', AVISO_ACEITO_PAINEL + ' ' + f.avisos_aceitos.join(' '), 'linha-aviso-aceito'));
    }
    abrir.appendChild(textos);
    abrir.addEventListener('click', function () {
      pn.escolhido = f.id;
      document.querySelectorAll('#lista-formatos .linha-abrir').forEach(function (b) {
        b.setAttribute('aria-pressed', b.closest('.linha-formato').dataset.formato === f.id ? 'true' : 'false');
      });
      mostrarDetalhe(f.id);
    });
    linha.appendChild(abrir);
    const marcas = el('span', null, 'linha-marcas');
    marcas.appendChild(chipDoFormato(f));
    const acao = acaoParaLeitor(f);
    if (acao) marcas.appendChild(acao);
    linha.appendChild(marcas);
    return linha;
  }
  /* F8 (5.6): um estado so por linha. O chip leva o rotulo do servidor, e a cor diz a acao: ambar no que pede render,
     azul no que pode ser aprovado. So o layout pronto ganha o nome da pagina, "Pronto para render" (a situacao e
     comparada, nunca o texto do servidor). A falta do tipo de arquivo vai para o motivo da linha */
  const PRONTO_PARA_RENDER = 'Pronto para render';
  /* o formato que so a falta do tipo de arquivo segura: o render esta em dia e ele poderia ser aprovado (renderizado
     ou aprovacao que caiu). O servidor ja troca o motivo dele pela falta do tipo (estado.FALTA_TIPO_DE_ARQUIVO) */
  function soFaltaOTipo(f) {
    return !!(f.falta_tipo && f.render_em_dia && (f.situacao === 'renderizado' || f.situacao === 'aprovacao_caida'));
  }
  function chipDoFormato(f) {
    // so o formato que a falta do tipo segura fica neutro (nenhuma acao do passo 5 vale); nas outras situacoes, sem
    // render a pedir nem aprovacao, a cor da situacao fica
    const acao = f.pede_render ? ' chip-pede' : (f.pode_aprovar ? ' chip-pode' : (soFaltaOTipo(f) ? ' chip-sem-acao' : ''));
    const c = el('span', f.situacao === 'derivado' ? PRONTO_PARA_RENDER : f.rotulo, 'chip chip-' + f.situacao + acao);
    if (f.pede_render) c.title = PEDE_RENDER;
    else if (f.pode_aprovar) c.title = PODE_APROVAR;
    return c;
  }
  /* a acao do chip para quem nao ve a cor nem passa o mouse (o leitor de tela): fora do chip, escondida da vista */
  function acaoParaLeitor(f) {
    if (!f.pede_render && !f.pode_aprovar) return null;
    return el('span', f.pede_render ? PEDE_RENDER : PODE_APROVAR, 'visualmente-oculto');
  }
  /* nos outros casos a pagina junta a falta do tipo ao motivo */
  function motivoDoFormato(f) {
    return f.falta_tipo && !soFaltaOTipo(f) ? f.motivo + ' ' + FALTA_TIPO_NO_MOTIVO : f.motivo;
  }
  const PAINEL_OCUPADO = 'Espere o trabalho em andamento terminar.';
  const AVISO_ACEITO_PAINEL = 'Aviso aceito por você:';
  const PAINEL_SEM_AFETADOS = 'Nenhum formato pede render agora. O formato que espera uma decisão em Famílias ' +
    'aparece aqui depois dela.';
  const PAINEL_MARQUE = 'Marque na lista os formatos que você quer aprovar.';
  const APROVAR_ESTE_FORMATO = 'Aprovar este formato';
  const PAINEL_NADA_A_APROVAR = 'Nenhum formato está pronto para aprovar. Renderize os formatos primeiro.';
  const PAINEL_FORMATO_SEM_APROVAR = 'Este formato ainda não pode ser aprovado. Veja o motivo ao lado.';
  // 03/12 (n 225): a frase do motor para o formato de familia sem confirmacao, que vem da tabela
  // (vapt.tela.estado.FALTA_CONFIRMAR_A_FAMILIA). Com o render desligado, "Renderize os formatos primeiro" mandaria o
  // DA a um botao travado
  const PAINEL_FALTA_FAMILIA = V.textos.painel_falta_familia;
  /* F3 da critica de 10/12 (5.3): com os botoes desligados, uma nota a vista diz por que (o title continua) */
  const PAINEL_SALVE_PARA_O_LAYOUT = 'Salve o briefing para montar o layout.';
  const PAINEL_NADA_A_FAZER = 'Nada a renderizar nem a aprovar agora.';
  /* 0.37.0 (n 247, R7): com todos os formatos aprovados, a faixa verde fecha o trabalho na tela, e o rodape diz o
     mesmo no lugar da frase do briefing salvo. A faixa "O render terminou." sai, para nao ficarem duas faixas verdes */
  const PAINEL_TUDO_APROVADO = 'Todos os formatos estão aprovados. O trabalho na tela terminou. Pode fechar esta janela.';
  const AVISO_TUDO_APROVADO = 'Todos os formatos estão aprovados.';
  function todosAprovadosNoPainel() {
    const fs = formatosDoPainel();
    return fs.length > 0 && fs.every(function (f) { return f.situacao === V.codigos.SITUACAO_APROVADO; });
  }
  function mostrarFim(sim) {
    const fim = document.getElementById('painel-fim');
    const antes = !fim.hidden;
    fim.textContent = sim ? PAINEL_TUDO_APROVADO : '';
    fim.hidden = !sim;
    const msg = document.getElementById('painel-mensagem');
    if (sim && msg.dataset.tipo === V.codigos.TAREFA_FEITA) msg.hidden = true;
    if (sim !== antes && salvoNaTela) document.getElementById('salvo').textContent = textoDoSalvo();
  }
  /* 0.37.0 (n 247, R1 e R2): o visor do tamanho real, por cima da janela de aprovar ou do painel. A imagem abre em
     pixels reais (1 px da peca, 1 px da tela), com rolagem; "Caber na janela" mostra a peca inteira e diz a escala.
     Voltar e Esc fecham so o visor e devolvem o foco para onde estava; a janela de aprovar segue aberta. Revisao da
     0.37.0: o botao troca o nome, sem aria-pressed (o leitor de tela diria "Tamanho real, pressionado" no modo caber),
     e a nota da escala e lida quando muda (role=status, em tela.html) */
  const VISOR_DICA_RENDER = 'Clique na imagem para ver em tamanho real.';
  const VISOR_DICA_FINAL = 'Clique num arquivo para ver em tamanho real.';
  function legendaDoRender(k) { return IMAGEM_RENDER + ', mostrado a ' + k + '% do tamanho real. ' + VISOR_DICA_RENDER; }
  const VISOR_REAL = 'Tamanho real';
  const VISOR_CABER = 'Caber na janela';
  /* 0.38.0 (n 248 (7)): a imagem que nao abre. O visor diz qual imagem e oferece tentar de novo; na janela de aprovar,
     a caixa do arquivo final diz o que fazer, e o Confirmar fica desligado enquanto algum arquivo final nao abriu */
  const VISOR_TENTAR = 'Tentar de novo';
  const VISOR_FINAL_NAO_ABRIU = 'O arquivo final não abriu. Tente de novo.';
  const VISOR_RENDER_NAO_ABRIU = 'A imagem do render não abriu. Tente de novo.';
  const FINAL_NAO_ABRIU = 'O arquivo final não abriu. Cancele e peça a aprovação de novo.';
  const UM_FINAL_NAO_ABRIU = 'Um arquivo final não abriu. Cancele e peça a aprovação de novo.';
  const IMAGEM_RENDER_NAO_ABRIU = 'A imagem do render não abriu.';
  function tornarVisivel(no, abrir, rotulo) {
    no.classList.add('visivel-grande');
    no.tabIndex = 0;
    no.setAttribute('role', 'button');
    no.setAttribute('aria-label', rotulo);
    no.title = rotulo;
    no.addEventListener('click', abrir);
    no.addEventListener('keydown', function (ev) {
      if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); abrir(); }
    });
  }
  function abrirVisor(nome, rota, oQue) {
    const d = document.getElementById('visor');
    const area = document.getElementById('visor-area');
    const nota = document.getElementById('visor-nota');
    const escala = document.getElementById('visor-escala');
    const voltar = document.getElementById('visor-voltar');
    // revisao da 0.37.0: o visor ja aberto (aberto no preparo e coberto depois pela janela de aprovar) fecha antes, sem
    // devolver o foco, e abre de novo no topo, com um so ouvinte em cada botao
    const antes = document.activeElement;
    if (d.fecharVisor) d.fecharVisor(false);
    document.getElementById('visor-titulo').textContent = nome + ', ' + oQue.charAt(0).toLowerCase() + oQue.slice(1);
    limpar(area);
    let img = null;
    let real = true;
    let falhou = false;
    const naoAbriu = rota.indexOf('/final/') === 0 ? VISOR_FINAL_NAO_ABRIU : VISOR_RENDER_NAO_ABRIU;
    function dizer() {
      if (!img) return;
      const w = img.naturalWidth, h = img.naturalHeight;
      if (!w) { nota.textContent = ''; return; }
      if (real) {
        nota.textContent = 'Tamanho real, ' + w + ' x ' + h + ' pixels. Role para ver a peça inteira.';
      } else {
        const k = Math.round(100 * img.getBoundingClientRect().width / w);
        nota.textContent = 'A peça inteira, a ' + k + '% do tamanho real.';
      }
      escala.textContent = real ? VISOR_CABER : VISOR_REAL;
    }
    function aplicar() {
      area.classList.toggle('visor-caber', !real);
      if (!img) return;
      const w = img.naturalWidth, h = img.naturalHeight;
      if (!w) return;
      escala.disabled = false;
      // caber: a conta na caixa do visor, sem passar do tamanho real
      const pad = 32;
      const k = real ? 1 : Math.min(1, (area.clientWidth - pad) / w, (area.clientHeight - pad) / h);
      img.style.width = Math.floor(w * k) + 'px';
      img.style.height = Math.floor(h * k) + 'px';
      requestAnimationFrame(dizer);
    }
    function aoMudarJanela() { if (d.open) aplicar(); }
    window.addEventListener('resize', aoMudarJanela);
    /* a imagem numa <img> nova a cada tentativa. Nada da peca de antes: a nota vazia e o botao no comeco, desligado
       ate a imagem chegar */
    function carregar() {
      falhou = false;
      nota.textContent = '';
      escala.textContent = VISOR_CABER;
      escala.disabled = true;
      limpar(area);
      const esta = document.createElement('img');
      esta.className = 'visor-imagem';
      esta.alt = oQue + ' do formato ' + nome;
      area.appendChild(esta);
      img = esta;
      // a peca que cabe inteira ja abre no tamanho real sem rolagem; a maior abre no tamanho real, com rolagem
      esta.addEventListener('load', function () { if (img === esta) aplicar(); }, { once: true });
      // 0.38.0 (n 248 (7)): a imagem que nao vem sai, a nota diz qual imagem nao abriu, e o botao da escala vira
      // "Tentar de novo". O visor fica aberto
      esta.addEventListener('error', function () {
        if (img !== esta) return;
        esta.dataset.falhou = '1';
        esta.remove();
        img = null;
        falhou = true;
        nota.textContent = naoAbriu;
        escala.textContent = VISOR_TENTAR;
        escala.disabled = false;
      }, { once: true });
      carregarImagem(esta, rota);
    }
    carregar();
    function trocar() {
      if (falhou) {
        // o botao desliga ate a imagem chegar: o foco vai ao titulo, como na abertura
        document.getElementById('visor-titulo').focus();
        carregar();
        return;
      }
      real = !real;
      aplicar();
    }
    function fechar(devolver) {
      escala.removeEventListener('click', trocar);
      voltar.removeEventListener('click', fechar);
      d.removeEventListener('cancel', aoCancelar);
      window.removeEventListener('resize', aoMudarJanela);
      d.fecharVisor = null;
      img = null;
      if (d.open) d.close();
      limpar(area);
      if (devolver === false) return;
      // o elemento de antes pode ter saido da pagina (o detalhe refeito no fim de um lote): o foco vai ao quadro do
      // detalhe de agora
      const alvo = antes && antes.isConnected ? antes : document.querySelector('#formato-detalhe .ad-quadro.visivel-grande');
      if (alvo && alvo.focus) alvo.focus();
    }
    function aoCancelar(ev) { ev.preventDefault(); fechar(); }
    d.fecharVisor = fechar;
    escala.addEventListener('click', trocar);
    voltar.addEventListener('click', fechar);
    d.addEventListener('cancel', aoCancelar);
    d.showModal();
    document.getElementById('visor-titulo').focus();
  }
  const PAINEL_TERMINE_E_SALVE = 'Termine o que falta e salve o briefing para montar o layout.';
  function familiaConfirmadaDoFormato(fid) {
    for (const o of ((estado && estado.orientacoes) || [])) {
      for (const g of o.grupos) {
        if (g.composicoes.some(function (c) { return c.formatos.some(function (x) { return x.id === fid; }); })) {
          const f = rascunho.familias[g.id];
          return !!(f && f.confirmada);
        }
      }
    }
    return false;
  }
  function motivoDoPainelParado(fs, afetados) {
    if (afetados.length || fs.some(function (f) { return f.pode_aprovar; })) return '';
    const semConfirmar = function (f) { return f.situacao === V.codigos.FAMILIA_SEM_CONFIRMACAO; };
    // a familia sem confirmacao no briefing e no rascunho: confirmar primeiro
    if (fs.some(function (f) {
      return f.motivo === V.textos.painel_sem_layout || (semConfirmar(f) && !familiaConfirmadaDoFormato(f.id));
    })) return PAINEL_FALTA_FAMILIA;
    // confirmada so no rascunho: o layout sai ao salvar. Com o "Salvar e seguir" desligado, falta outra coisa antes
    if (fs.some(function (f) { return f.motivo === V.textos.painel_confirmada_sem_salvar || semConfirmar(f); })) {
      return document.getElementById('salvar-seguir').disabled ? PAINEL_TERMINE_E_SALVE : PAINEL_SALVE_PARA_O_LAYOUT;
    }
    return PAINEL_NADA_A_FAZER;
  }
  function atualizarBotoesDoPainel() {
    const fs = formatosDoPainel();
    const ocupado = pn.ocupado || tarefaViva(estado && estado.tarefa);
    const afetados = (estado && estado.painel && estado.painel.afetados) || [];
    const r = document.getElementById('renderizar-afetados');
    const a = document.getElementById('aprovar-marcados');
    function rotular(b, texto, n, um, varios) {
      limpar(b);
      b.appendChild(document.createTextNode(texto));
      if (n) b.appendChild(el('span', n, 'contagem-botao'));
      b.setAttribute('aria-label', n ? texto + ', ' + plural(n, um, varios) : texto);
    }
    // 0.17.3: "Renderizar todos" (antes "Renderizar os afetados"): todos os que pedem render. O renderizado e o
    // aprovado ficam de fora, como antes, porque o render de novo derrubaria a aprovacao (Q3 e Q4)
    rotular(r, 'Renderizar todos', afetados.length, 'formato', 'formatos');
    if (afetados.length) r.setAttribute('aria-label', 'Renderizar todos, ' + plural(afetados.length, 'formato', 'formatos') + ' que pedem render');
    rotular(a, 'Aprovar', pn.marcados.size, 'formato marcado', 'formatos marcados');
    r.disabled = !escrita || ocupado || !afetados.length;
    a.disabled = !escrita || ocupado || !pn.marcados.size;
    // 0.17.3: "Marcar todos" marca de uma vez os formatos que podem ser aprovados (so marca: o Aprovar continua
    // abrindo a janela com o arquivo final de cada um, Q11); com todos marcados, vira "Desmarcar todos"
    const t = document.getElementById('aprovar-todos');
    const podem = fs.filter(function (f) { return f.pode_aprovar; });
    const tudo = podem.length > 0 && podem.every(function (f) { return pn.marcados.has(f.id); });
    t.textContent = tudo ? 'Desmarcar todos' : 'Marcar todos';
    // o nome falado comeca pelo texto visivel (o comando de voz acha o botao pelo que o DA le)
    t.setAttribute('aria-label', t.textContent + (podem.length ? ', ' + plural(podem.length, 'formato', 'formatos') +
      (podem.length === 1 ? ' que pode ser aprovado' : ' que podem ser aprovados') : ''));
    t.disabled = !escrita || ocupado || !podem.length;
    // revisao do 0.9.2: o botao desligado diz por que, no title (o mesmo texto vale para o leitor de tela)
    const algumAprova = podem.length > 0;
    // nada pede render e algum formato espera a confirmacao da familia: o title manda confirmar, nao renderizar;
    // F3 (5.3): todos sem layout com a familia confirmada mandam salvar, e a mesma frase fica a vista
    const parado = motivoDoPainelParado(fs, afetados);
    const nadaAprova = parado || PAINEL_NADA_A_APROVAR;
    const nota = document.getElementById('painel-motivo');
    // 0.37.0 (n 247, R4 e R7): com formato para aprovar e nada marcado, a nota diz o que falta; com todos aprovados,
    // a nota sai e a faixa do fim entra
    const todosAprovados = todosAprovadosNoPainel();
    const marque = algumAprova && !pn.marcados.size ? PAINEL_MARQUE : '';
    nota.textContent = escrita && !ocupado && !todosAprovados ? (parado || marque) : '';
    nota.hidden = !nota.textContent;
    // revisao da 0.37.0: a faixa do fim espera o briefing salvo; com uma mudanca da tela sem "Salvar e seguir", o
    // trabalho ainda nao terminou
    mostrarFim(todosAprovados && escrita && !ocupado && salvoNaTela);
    document.querySelectorAll('#formato-detalhe .detalhe-aprovar').forEach(function (b) {
      b.disabled = !escrita || ocupado;
      b.title = b.disabled ? PAINEL_OCUPADO : '';
    });
    // ligado, o title diz o que "todos" quer dizer: os que pedem render; o renderizado e o aprovado ficam como estao
    r.title = !r.disabled ? 'Renderiza ' + (afetados.length === 1 ? 'o formato que pede' : 'os ' + afetados.length +
      ' formatos que pedem') + ' render. Os já renderizados e os aprovados ficam como estão.' :
      (!escrita ? PAINEL_SO_VER : (ocupado ? PAINEL_OCUPADO :
        (parado || PAINEL_SEM_AFETADOS)));
    a.title = !a.disabled ? '' : (!escrita ? PAINEL_SO_VER : (ocupado ? PAINEL_OCUPADO :
      (algumAprova ? PAINEL_MARQUE : nadaAprova)));
    t.title = !t.disabled ? '' : (!escrita ? PAINEL_SO_VER : (ocupado ? PAINEL_OCUPADO : nadaAprova));
    document.querySelectorAll('#lista-formatos .linha-marca').forEach(function (c) {
      const f = formatoDoPainel(c.closest('.linha-formato').dataset.formato);
      c.disabled = !escrita || ocupado || !(f && f.pode_aprovar);
      c.title = !c.disabled ? '' : (!escrita ? PAINEL_SO_VER : (ocupado ? PAINEL_OCUPADO : PAINEL_FORMATO_SEM_APROVAR));
    });
    raiz.dataset.painel = fs.length ? 'pronto' : 'vazio';
  }
  function montarHistorico(h) {
    const ol = document.getElementById('historico-versoes');
    limpar(ol);
    if (!h.length) { ol.appendChild(el('li', SEM_VERSOES, 'vazio')); return; }
    h.forEach(function (v) {
      const li = el('li', null, 'versao');
      const topo = el('div', null, 'versao-topo');
      // F8 (5.4, S13): o historico conta salvamentos; "Versao" fica so para as versoes do Vapt na galeria
      topo.appendChild(el('span', 'Salvamento ' + v.versao, 'versao-numero'));
      if (v.quando_texto) topo.appendChild(el('span', v.quando_texto, 'versao-data'));
      li.appendChild(topo);
      li.appendChild(el('span', v.origem_texto, 'versao-origem'));
      // F8 (S13): sem os formatos registrados (formatos nulo), a linha nao diz nada ao DA e fica de fora
      if (v.formatos !== null && v.formatos !== undefined) li.appendChild(el('span', v.formatos_texto, 'versao-formatos'));
      ol.appendChild(li);
    });
  }
  function emPorcento(no, c, W, H) {
    no.style.left = (c[0] / W * 100) + '%';
    no.style.top = (c[1] / H * 100) + '%';
    no.style.width = (Math.max(0, c[2] - c[0]) / W * 100) + '%';
    no.style.height = (Math.max(0, c[3] - c[1]) / H * 100) + '%';
  }
  /* a imagem do formato com as caixas de antes (tracejada) e de depois (cheia) de cada item que moveu ou mudou de
     tamanho; o item da lista realca as caixas do elemento dele */
  function antesEDepois(f, aside) {
    const fig = el('figure', null, 'antes-depois');
    const quadro = el('div', null, 'ad-quadro carregando');
    const W = f.composicao[0] || 1, H = f.composicao[1] || 1;
    // F8 (5.5): o tamanho de partida; o certo sai em medirPrevia, com o detalhe inteiro montado e antes da imagem
    quadro.dataset.largura = W;
    quadro.dataset.altura = H;
    // o quadro vazio (sem layout) usa a mesma caixa: o painel nao pula de tamanho de uma linha para a outra
    caixaMini(quadro, W, H, Math.max(160, aside.clientWidth - 48), PREVIA_MIN_PX);
    fig.appendChild(quadro);
    const itens = ((f.mudou && f.mudou.itens) || []).filter(function (x) { return x.antes && x.depois; });
    /* F8 (5.5): a legenda ja tem a altura dela na medida (medirPrevia): a origem guarda o lugar, escondida, com a frase
       mais longa, ate a imagem chegar; o tracejado e o continuo entram logo */
    const legenda = el('figcaption', null, 'ad-legenda');
    // 0.37.0 (n 247, R2): com o render em dia, o lugar guardado e o da legenda do render, com a escala
    const origem = el('span', f.render_em_dia ? legendaDoRender(100) : IMAGEM_PREVIA, 'ad-origem');
    origem.style.visibility = 'hidden';
    legenda.appendChild(origem);
    if (itens.length) {
      legenda.appendChild(el('span', LEGENDA_ANTES, 'ad-antes'));
      legenda.appendChild(el('span', LEGENDA_DEPOIS, 'ad-depois'));
    }
    fig.appendChild(legenda);
    const caixas = el('div', null, 'ad-caixas');
    itens.forEach(function (x) {
      [['antes', 'caixa-antes'], ['depois', 'caixa-depois']].forEach(function (par) {
        const c = el('div', null, par[1]);
        if (x.elemento) c.dataset.elemento = x.elemento;
        emPorcento(c, x[par[0]], W, H);
        caixas.appendChild(c);
      });
    });
    function pronto(texto) {
      if (texto === IMAGEM_RENDER) {
        // a escala da imagem na caixa de agora; a caixa muda com a janela (reajustarPrevia) e a legenda junto
        quadro.legendar = function () {
          origem.textContent = legendaDoRender(Math.round(100 * quadro.getBoundingClientRect().width / W));
        };
        tornarVisivel(quadro, function () {
          abrirVisor(f.nome, '/render/' + encodeURIComponent(f.id), IMAGEM_RENDER);
        }, 'Ver o último render do formato ' + f.nome + ' em tamanho real');
      }
      quadro.classList.remove('carregando');
      quadro.appendChild(caixas);
      origem.textContent = texto;
      if (quadro.legendar) quadro.legendar();
      origem.style.visibility = '';
      quadro.dataset.pronto = '1';
    }
    function comPrevia() {
      if (f.situacao === V.codigos.SITUACAO_SEM_DERIVACAO) { pronto(IMAGEM_SEM); return; }
      const mini = el('div', null, 'mini-palco ad-previa');
      /* revisao da F8: a previa e so desenho (a legenda e o motivo dizem o que ela e). O painel tem aria-live, e o
         leitor de tela nao le o texto das pecas */
      mini.setAttribute('aria-hidden', 'true');
      quadro.appendChild(mini);
      /* a previa se desenha uma vez, na caixa do quadro. Revisao da F8: a janela ou o painel que muda de tamanho so
         muda a escala dela no lugar (reajustarPrevia), sem montar as pecas de novo */
      quadro.reescalar = function () {
        mini.style.width = quadro.style.width;
        mini.style.height = quadro.style.height;
        reajustar(mini);
      };
      quadro.reescalar();
      previaSalva(f).then(function (m) {
        // o layout salvo do formato (m.salvo); sem ele, a previa da abertura
        return desenharPalco(mini, m.salvo || vistaInicial(m), { miniatura: true });
      }).then(function () { pronto(IMAGEM_PREVIA); }).catch(function () {
        mini.remove();
        quadro.reescalar = null;
        pronto(IMAGEM_SEM);
      });
    }
    // a imagem do render e a previa usam a mesma caixa: as duas so comecam depois da medida (medirPrevia)
    fig.iniciar = function () {
      if (f.render_em_dia) {
        const img = document.createElement('img');
        img.className = 'ad-imagem';
        img.alt = 'Último render do formato ' + f.nome;
        img.addEventListener('load', function () { pronto(IMAGEM_RENDER); });
        // 0.38.0 (n 248 (7)): o render em dia que nao abre diz isso, sem fingir que e a previa do layout
        img.addEventListener('error', function () { img.remove(); pronto(IMAGEM_RENDER_NAO_ABRIU); });
        quadro.appendChild(img);
        carregarImagem(img, '/render/' + encodeURIComponent(f.id));
      } else {
        comPrevia();
      }
    };
    return fig;
  }
  /* F8 (5.5): a previa ocupa a altura util do painel do lado: a altura dele menos o resto do detalhe (o nome, o giro,
     a legenda, o motivo e o que mudou), com no minimo os 300 px de antes, e a largura do painel menos o respiro dos
     lados. Sem rolagem de lado; com muito o que mudou, o painel rola para baixo como antes */
  const PREVIA_MIN_PX = 300;
  function tamanhoDaPrevia(aside) {
    const quadro = aside.querySelector('.ad-quadro');
    if (!quadro) return null;
    const alto = quadro.style.height;
    quadro.style.height = '0px';
    const caixa = aside.getBoundingClientRect();
    const ultimo = aside.lastElementChild.getBoundingClientRect();
    const usado = ultimo.bottom - caixa.top + aside.scrollTop + parseFloat(getComputedStyle(aside).paddingBottom);
    quadro.style.height = alto;
    const W = Number(quadro.dataset.largura) || 1, H = Number(quadro.dataset.altura) || 1;
    const largura = Math.max(160, aside.clientWidth - 48);
    const altura = Math.max(PREVIA_MIN_PX, Math.floor(aside.clientHeight - usado));
    const k = Math.min(largura / W, altura / H);
    return { quadro: quadro, W: W, H: H, largura: largura, altura: Math.max(8, H * k) };
  }
  function medirPrevia(aside) {
    const t = tamanhoDaPrevia(aside);
    if (t) caixaMini(t.quadro, t.W, t.H, t.largura, t.altura);
  }
  /* a janela ou o painel mudou de tamanho: so a caixa da previa muda, no lugar. A imagem do render segue a caixa
     sozinha (100 %); a previa muda de escala na medida nova (quadro.reescalar). O resto do detalhe, o foco e a
     rolagem ficam */
  function reajustarPrevia() {
    const aside = document.getElementById('formato-detalhe');
    if (!aside || document.getElementById('passo-formatos').hidden || !pn.escolhido) return;
    const rolagem = aside.scrollTop;
    const t = tamanhoDaPrevia(aside);
    if (!t) return;
    const largura = Math.min(t.largura, t.W * t.altura / t.H);
    if (Math.abs(t.altura - parseFloat(t.quadro.style.height)) >= 1 ||
        Math.abs(largura - parseFloat(t.quadro.style.width)) >= 1) {
      caixaMini(t.quadro, t.W, t.H, t.largura, t.altura);
      if (t.quadro.reescalar) t.quadro.reescalar();
      if (t.quadro.legendar) t.quadro.legendar();
    }
    aside.scrollTop = rolagem;
  }
  function mostrarDetalhe(fid) {
    const aside = document.getElementById('formato-detalhe');
    limpar(aside);
    const f = fid ? formatoDoPainel(fid) : null;
    aside.dataset.formato = f ? f.id : '';
    if (!f) {
      // 0.9.2 (M8): sem formato, o detalhe e so o quadro tracejado; a frase ja esta na lista ao lado
      aside.appendChild(el('p', formatosDoPainel().length ? ESCOLHA_UM_FORMATO : 'O formato escolhido aparece aqui.', 'detalhe-vazio'));
      return;
    }
    const topo = el('header', null, 'detalhe-formato-topo');
    topo.appendChild(el('h2', f.nome, 'detalhe-formato-nome'));
    topo.appendChild(chipDoFormato(f));
    const acaoDoDetalhe = acaoParaLeitor(f);
    if (acaoDoDetalhe) topo.appendChild(acaoDoDetalhe);
    aside.appendChild(topo);
    if (f.giro) {
      aside.appendChild(el('p', 'Vai para o veículo girado ' + f.giro + ' graus. A imagem mostra a peça antes do giro.',
        'detalhe-giro'));
    }
    const figura = antesEDepois(f, aside);
    aside.appendChild(figura);
    aside.appendChild(el('p', motivoDoFormato(f), 'detalhe-motivo'));
    // 0.37.0 (n 247, R4): o formato aberto que pode ser aprovado tem o seu botao. Ele abre a mesma janela de aprovar,
    // so com ele, pelo mesmo pedido do Aprovar
    if (f.pode_aprovar && escrita) {
      const ap = botao(APROVAR_ESTE_FORMATO, 'botao botao-primario detalhe-aprovar');
      ap.disabled = pn.ocupado || tarefaViva(estado && estado.tarefa);
      if (ap.disabled) ap.title = PAINEL_OCUPADO;
      ap.addEventListener('click', function () { pedirAtoLongo('aprovar', { formatos: [f.id] }, 'detalhe'); });
      aside.appendChild(ap);
    }
    if (f.avisos_aceitos && f.avisos_aceitos.length) {
      aside.appendChild(el('p', AVISO_ACEITO_PAINEL + ' ' + f.avisos_aceitos.join(' '), 'detalhe-aviso-aceito'));
    }
    const sec = el('section', null, 'mudou');
    sec.setAttribute('aria-label', TITULO_MUDOU);
    const cab = el('div', null, 'mudou-topo');
    cab.appendChild(el('h3', TITULO_MUDOU));
    if (f.mudou) cab.appendChild(el('span', 'Salvamento ' + f.mudou.versao + (f.mudou.quando_texto ? ', ' + f.mudou.quando_texto : ''), 'mudou-versao'));
    sec.appendChild(cab);
    if (!f.mudou) {
      sec.appendChild(el('p', SEM_MUDANCA, 'nota'));
    } else {
      const ol = el('ol', null, 'mudou-itens');
      f.mudou.itens.forEach(function (x, i) {
        const li = el('li', x.frase, 'mudou-item');
        li.style.animationDelay = (i * 30) + 'ms';
        if (x.elemento && x.antes) {
          li.dataset.elemento = x.elemento;
          li.tabIndex = 0;
          const realce = function (sim) {
            aside.querySelectorAll('.ad-caixas [data-elemento]').forEach(function (c) {
              c.classList.toggle('realce', sim && c.dataset.elemento === x.elemento);
            });
          };
          ['mouseenter', 'focus'].forEach(function (ev) { li.addEventListener(ev, function () { realce(true); }); });
          ['mouseleave', 'blur'].forEach(function (ev) { li.addEventListener(ev, function () { realce(false); }); });
        }
        ol.appendChild(li);
      });
      sec.appendChild(ol);
    }
    aside.appendChild(sec);
    medirPrevia(aside);
    figura.iniciar();
    // revisao da 0.37.0: o detalhe aberto no meio do render ja nasce com a linha do render, sem esperar a proxima
    // leitura da tarefa
    if (pn.vistaDoRender) linhasDoRender(pn.vistaDoRender);
  }

  /* ---- tarefas: o preparo do pedido, o render e a aprovacao rodam no servidor; a pagina acompanha */
  function mostrarTarefa(v) {
    const caixa = document.getElementById('tarefa-painel');
    caixa.hidden = false;
    caixa.dataset.situacao = v.situacao;
    caixa.dataset.nome = v.nome;
    document.getElementById('tarefa-texto').textContent = v.texto;
    const partes = [];
    if (v.etapa_texto) partes.push(v.etapa_texto + (v.formato ? ', ' + nomeDoFormato(v.formato) : ''));
    if (v.nome !== NOME_PREPARO && v.formatos.length) partes.push(v.feitos.length + ' de ' + v.formatos.length + ' prontos');
    document.getElementById('tarefa-detalhe').textContent = partes.join('. ') + (partes.length ? '.' : '');
    const barra = document.getElementById('tarefa-barra');
    const parte = v.nome !== NOME_PREPARO && v.formatos.length ? v.feitos.length / v.formatos.length : null;
    barra.parentNode.classList.toggle('indeterminada', parte === null);
    barra.style.transform = 'scaleX(' + (parte === null ? 1 : Math.max(0.02, parte)) + ')';
    document.getElementById('tarefa-cancelar').hidden = !tarefaViva(v) || !escrita;
    raiz.dataset.tarefa = v.situacao;
    pn.vistaDoRender = v.nome === 'render' && tarefaViva(v) ? v : null;
    if (pn.vistaDoRender) linhasDoRender(v);
  }
  /* 0.37.0 (n 247, R5): durante o render, cada linha do lote (e o detalhe aberto) diz se o formato saiu, esta saindo
     ou espera a vez, pela propria tarefa (o formato em curso e os prontos), ate o estado novo chegar no fim. A imagem
     do detalhe so troca no fim do lote */
  const LINHA_RENDERIZADO = 'Renderizado';
  const LINHA_RENDERIZANDO = 'Renderizando';
  const LINHA_NA_FILA = 'Na fila';
  const MOTIVO_RENDERIZADO = 'O render deste formato saiu. Confira quando o lote terminar.';
  const MOTIVO_RENDERIZANDO = 'O Vapt está renderizando este formato.';
  const MOTIVO_NA_FILA = 'Espera a vez dele no render.';
  /* revisao da 0.37.0: o formato que o render ja passou sem renderizar (mudou, parou ou ficou sem arte) nao esta na
     fila. A linha e o detalhe voltam ao que o servidor mandou: o chip, a acao para o leitor de tela e o motivo */
  function linhaDoServidor(fid) {
    const f = formatoDoPainel(fid);
    if (!f) return;
    const aside = document.getElementById('formato-detalhe');
    const lugares = [[document.querySelector('#lista-formatos .linha-formato[data-formato="' + fid + '"]'),
      '.linha-marcas', '.linha-motivo'], [aside.dataset.formato === fid ? aside : null, '.detalhe-formato-topo',
      '.detalhe-motivo']];
    lugares.forEach(function (x) {
      const caixa = x[0] && x[0].querySelector(x[1]);
      if (!caixa) return;
      const c = caixa.querySelector('.chip');
      if (c) c.replaceWith(chipDoFormato(f));
      const acao = caixa.querySelector('.visualmente-oculto') ? null : acaoParaLeitor(f);
      if (acao) caixa.appendChild(acao);
      const m = x[0].querySelector(x[2]);
      if (m) m.textContent = motivoDoFormato(f);
    });
  }
  function linhasDoRender(v) {
    const vez = v.formato ? (v.formatos || []).indexOf(v.formato) : -1;
    (v.formatos || []).forEach(function (fid, i) {
      const pronto = v.feitos.indexOf(fid) >= 0;
      const agora = !pronto && v.formato === fid;
      if (!pronto && !agora && i < vez) { linhaDoServidor(fid); return; }
      const rotulo = pronto ? LINHA_RENDERIZADO : (agora ? LINHA_RENDERIZANDO : LINHA_NA_FILA);
      const classe = 'chip ' + (pronto ? 'chip-renderizado' : (agora ? 'chip-rodando' : 'chip-fila'));
      const motivo = pronto ? MOTIVO_RENDERIZADO : (agora ? MOTIVO_RENDERIZANDO : MOTIVO_NA_FILA);
      const linha = document.querySelector('#lista-formatos .linha-formato[data-formato="' + fid + '"]');
      if (linha) {
        const c = linha.querySelector('.linha-marcas .chip');
        if (c) { c.textContent = rotulo; c.className = classe; c.removeAttribute('title'); }
        // a acao do chip para o leitor de tela ("Pede render") sai junto com o title: o render ja esta nela
        linha.querySelectorAll('.linha-marcas .visualmente-oculto').forEach(function (n) { n.remove(); });
        const m = linha.querySelector('.linha-motivo');
        if (m) m.textContent = motivo;
      }
      const aside = document.getElementById('formato-detalhe');
      if (aside.dataset.formato === fid) {
        const c = aside.querySelector('.detalhe-formato-topo .chip');
        if (c) { c.textContent = rotulo; c.className = classe; c.removeAttribute('title'); }
        aside.querySelectorAll('.detalhe-formato-topo .visualmente-oculto').forEach(function (n) { n.remove(); });
        const m = aside.querySelector('.detalhe-motivo');
        if (m) m.textContent = motivo;
      }
    });
  }
  function esconderTarefa() {
    pn.vistaDoRender = null;
    document.getElementById('tarefa-painel').hidden = true;
    raiz.dataset.tarefa = '';
  }
  function acompanhar(id) {
    pn.acompanhando = id;
    return new Promise(function (resolver, recusar) {
      function ver() {
        pedir('/api/tarefa/' + encodeURIComponent(id)).then(function (v) {
          mostrarTarefa(v);
          if (tarefaViva(v)) { setTimeout(ver, ESPERA_TAREFA_MS); return; }
          pn.acompanhando = null;
          resolver(v);
        }).catch(function (e) { pn.acompanhando = null; recusar(e); });
      }
      ver();
    });
  }
  /* a tarefa que ja rodava quando a pagina abriu (ou voltou): so acompanhar, e o estado novo no fim */
  function retomarTarefa(t) {
    pn.ocupado = true;
    atualizarBotoesDoPainel();
    acompanhar(t.id).then(function (fim) {
      mensagemDoPainel(fim.texto, fim.situacao);
      esconderTarefa();
    }).catch(function () { mensagemDoPainel(ERRO_TAREFA, 'parou'); esconderTarefa(); }).then(function () {
      pn.ocupado = false;
      return recarregarEstado();
    }).catch(function () { return null; });
  }
  function nomesDaResposta(r) {
    /* 0.15.0: o texto do aprovar que parou no portao ja diz os formatos e o motivo de cada um (com_falha fica fora) */
    const lista = (r && (r.bloqueados || r.recusados || r.mudaram)) || [];
    return lista.map(function (x) { return typeof x === 'string' ? nomeDoFormato(x) : x.nome; });
  }
  function textoDoFim(v) {
    // 0.37.0 (n 247, R6): a frase do formato que mudou depois da confirmacao ja traz os nomes (tarefas.texto_do_motivo).
    // 0.38.0 (n 248 (6)): todo fim do render vem pronto do servidor, com quem parou e quem tambem mudou; a pagina
    // mostra o texto como vem, sem juntar "Formato:" (o preparo e o aprovar seguem com os nomes no fim)
    if (v.motivo === 'contrato_mudou' || v.nome === 'render') return v.texto;
    const ns = nomesDaResposta(v.resposta);
    if (!ns.length) return v.texto;
    return v.texto + ' ' + (ns.length === 1 ? 'Formato: ' : 'Formatos: ') + listaDeNomes(ns) + '.';
  }
  /* 0.38.0 (n 248 (7)): o arquivo final que nao abre na janela de aprovar. A imagem quebrada e o "carregando" saem, a
     caixa diz o que fazer e deixa de abrir o visor, e o Confirmar da janela fica desligado, com a frase embaixo dos
     botoes. A janela de agora so: a falha que chega depois de a janela fechar nao toca a seguinte */
  function finalNaoAbriu(caixa, img) {
    caixa.dataset.falhou = '1';
    caixa.classList.remove('carregando', 'visivel-grande');
    ['role', 'tabindex', 'aria-label', 'title'].forEach(function (a) { caixa.removeAttribute(a); });
    img.remove();
    caixa.appendChild(el('p', FINAL_NAO_ABRIU, 'nota final-falhou'));
    // revisao da 0.38.0: "Clique num arquivo para ver em tamanho real." so enquanto algum arquivo abre o visor
    const lista = caixa.closest('.finais-com-dica');
    const dica = lista && lista.querySelector('.finais-dica');
    if (dica && !lista.querySelector('.final-caixa.visivel-grande')) dica.hidden = true;
    const d = document.getElementById('confirmacao');
    if (!d.open || !d.contains(caixa)) return;
    d.querySelector('[data-resposta=sim]').disabled = true;
    const aviso = document.getElementById('confirmacao-aviso');
    aviso.textContent = UM_FINAL_NAO_ABRIU;
    aviso.hidden = false;
  }
  function extraDoAto(nome, p) {
    const fs = p.formatos || [];
    if (!fs.length) return null;
    if (nome === 'aprovar') {
      // 0.37.0 (n 247, R1): o arquivo final grande; um formato ocupa a janela, varios ficam lado a lado, e o clique
      // abre o visor do tamanho real
      const grade = el('div', null, 'finais ' + (fs.length === 1 ? 'finais-um' : 'finais-varios'));
      fs.forEach(function (f) {
        const fig = el('figure', null, 'final');
        const caixa = el('div', null, 'final-caixa carregando');
        tornarVisivel(caixa, function () {
          if (caixa.dataset.falhou) return;
          abrirVisor(f.nome, '/final/' + encodeURIComponent(f.id),
            'Arquivo final' + (f.extensao ? ', ' + String(f.extensao).toUpperCase() : ''));
        }, 'Ver o arquivo final do formato ' + f.nome + ' em tamanho real');
        const img = document.createElement('img');
        img.alt = 'Arquivo final do formato ' + f.nome;
        img.addEventListener('load', function () { caixa.classList.remove('carregando'); });
        img.addEventListener('error', function () { finalNaoAbriu(caixa, img); }, { once: true });
        caixa.appendChild(img);
        carregarImagem(img, '/final/' + encodeURIComponent(f.id));
        fig.appendChild(caixa);
        const leg = el('figcaption', null, 'final-legenda');
        leg.appendChild(el('span', f.nome, 'final-nome'));
        if (f.extensao) leg.appendChild(el('span', String(f.extensao).toUpperCase(), 'final-tipo'));
        fig.appendChild(leg);
        grade.appendChild(fig);
      });
      const caixaFinais = el('div', null, 'finais-com-dica');
      caixaFinais.appendChild(grade);
      caixaFinais.appendChild(el('p', VISOR_DICA_FINAL, 'nota finais-dica'));
      return caixaFinais;
    }
    const lista = el('ul', null, 'formatos-do-ato');
    fs.forEach(function (f) { lista.appendChild(el('li', f.nome, 'chip chip-neutro')); });
    return lista;
  }
  /* a figura do giro: a peca como o layout dela (composicao, antes do giro), a seta do lado escolhido e a peca como
     sai para o veiculo, com o lado maior trocado; a barra marca o topo da peca */
  function figuraDoGiro(graus, sentido, composicao) {
    const s = noSvg('svg', { viewBox: '0 0 148 64', width: '148', height: '64', 'aria-hidden': 'true', focusable: 'false', 'class': 'figura-giro' });
    const deitada = !composicao || composicao[0] >= composicao[1];
    // antes: deitada 46x28 ou de pe 28x46, centrada na metade esquerda; depois: o contrario, na metade direita
    const antes = deitada ? { x: 6, y: 19, l: 46, a: 28 } : { x: 15, y: 9, l: 28, a: 46 };
    const depois = deitada ? { x: 106, y: 6, l: 28, a: 46 } : { x: 96, y: 18, l: 46, a: 28 };
    s.appendChild(noSvg('rect', { x: String(antes.x), y: String(antes.y), width: String(antes.l), height: String(antes.a), rx: '3', 'class': 'giro-peca' }));
    s.appendChild(noSvg('rect', { x: String(antes.x), y: String(antes.y), width: String(antes.l), height: '5', rx: '2', 'class': 'giro-topo' }));
    const horario = sentido === 'horario';
    s.appendChild(noSvg('path', { d: horario ? 'M62 36 A11 11 0 0 1 84 36' : 'M84 36 A11 11 0 0 0 62 36', 'class': 'giro-seta' }));
    s.appendChild(noSvg('path', { d: horario ? 'M80 32 L84 37 L88 32' : 'M58 32 L62 37 L66 32', 'class': 'giro-seta' }));
    // o quarto de volta no sentido do relogio leva o topo para a direita; ao contrario, para a esquerda
    const direita = horario === (graus === 90);
    s.appendChild(noSvg('rect', { x: String(depois.x), y: String(depois.y), width: String(depois.l), height: String(depois.a), rx: '3', 'class': 'giro-peca' }));
    s.appendChild(noSvg('rect', { x: String(direita ? depois.x + depois.l - 5 : depois.x), y: String(depois.y), width: '5', height: String(depois.a), rx: '2', 'class': 'giro-topo' }));
    return s;
  }
  /* a janela do lado do giro (Q13): nada vem marcado; Seguir so com o lado de cada formato escolhido */
  function escolherSentido(lista) {
    const d = document.getElementById('sentido');
    const corpo = document.getElementById('sentido-formatos');
    const sim = d.querySelector('[data-resposta=sim]');
    const nao = d.querySelector('[data-resposta=nao]');
    document.getElementById('sentido-texto').textContent = (lista.length === 1 ? TEXTO_SENTIDO_UM : TEXTO_SENTIDO_VARIOS) + ' ' + TOPO_DA_PECA;
    limpar(corpo);
    const escolhas = {};
    sim.disabled = true;
    lista.forEach(function (f) {
      const bloco = el('div', null, 'sentido-formato');
      bloco.appendChild(el('p', f.nome + ', girado ' + f.graus + ' graus', 'sentido-nome'));
      const grupo = el('div', null, 'sentido-opcoes');
      grupo.setAttribute('role', 'group');
      grupo.setAttribute('aria-label', 'Lado do giro do formato ' + f.nome);
      f.opcoes.forEach(function (o) {
        const b = botao(null, 'sentido-opcao');
        b.setAttribute('aria-pressed', 'false');
        b.dataset.formato = f.id;
        b.dataset.sentido = o.valor;
        b.appendChild(figuraDoGiro(f.graus, o.valor, f.composicao));
        b.appendChild(el('span', o.texto, 'sentido-opcao-texto'));
        b.addEventListener('click', function () {
          escolhas[f.id] = o.valor;
          grupo.querySelectorAll('.sentido-opcao').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
          sim.disabled = lista.some(function (x) { return !escolhas[x.id]; });
        });
        grupo.appendChild(b);
      });
      bloco.appendChild(grupo);
      corpo.appendChild(bloco);
    });
    const antes = document.activeElement;
    return new Promise(function (resolver) {
      let respondido = false;
      function fim(resposta) {
        if (respondido) return;
        respondido = true;
        d.removeEventListener('cancel', aoCancelar);
        sim.removeEventListener('click', aoSim);
        nao.removeEventListener('click', aoNao);
        if (d.open) d.close();
        if (antes && antes.focus) antes.focus();
        resolver(resposta ? escolhas : null);
      }
      function aoCancelar(ev) { ev.preventDefault(); fim(false); }
      function aoSim() { if (!sim.disabled) fim(true); }
      function aoNao() { fim(false); }
      d.addEventListener('cancel', aoCancelar);
      sim.addEventListener('click', aoSim);
      nao.addEventListener('click', aoNao);
      d.showModal();
      document.getElementById('sentido-titulo').focus();
    });
  }
  /* o pedido de um ato longo (render ou aprovar): o preparo roda no servidor e, no fim, a confirmacao na janela; o
     Confirmar inicia a tarefa, que a pagina acompanha ate o fim, e o estado novo redesenha o painel. origem: o botao
     do pedido quando nao e o do painel ('detalhe', o "Aprovar este formato"; 0.39.0, n 249 (5)) */
  function pedirAtoLongo(nome, dados, origem) {
    if (pn.ocupado) return Promise.resolve(null);
    pn.ocupado = true;
    atualizarBotoesDoPainel();
    mensagemDoPainel('');
    raiz.dataset.estadoAto = '';
    let seguir = null;
    let emTarefa = false;
    let semGravar = false;
    let recarregar = false;
    // como no pedirAto: o rascunho em voo, o da fila e o que nao gravou vao antes, e sem gravar o ato longo nao vai
    return gravarAntesDoAto().then(function (gravou) {
      if (gravou === false) { semGravar = true; throw new Error('rascunho'); }
      return enviar('/api/ato/pedir', { ato: nome, dados: dados });
    }).then(function (r) {
      emTarefa = true;
      return acompanhar(r.tarefa);
    }).then(function (v) {
      esconderTarefa();
      if (v.situacao !== V.codigos.TAREFA_FEITA) {
        if (v.motivo === V.codigos.FALTA_SENTIDO && v.resposta && v.resposta.sem_sentido) {
          return escolherSentido(v.resposta.sem_sentido).then(function (escolhas) {
            if (!escolhas) { raiz.dataset.estadoAto = 'cancelado'; return null; }
            seguir = { formatos: dados.formatos, sentidos: Object.assign({}, dados.sentidos || {}, escolhas) };
            return null;
          });
        }
        mensagemDoPainel(textoDoFim(v), 'parou');
        raiz.dataset.estadoAto = 'parou';
        return null;
      }
      const p = v.resposta;
      return confirmarNaJanela(Object.assign({}, p, { extra: extraDoAto(nome, p), larga: nome === 'aprovar' })).then(function (sim) {
        if (!sim) {
          return enviar('/api/ato/cancelar', { pedido: p.pedido }).then(function () { raiz.dataset.estadoAto = 'cancelado'; });
        }
        return enviar('/api/ato/confirmar', { pedido: p.pedido, resposta: 'confirmar' }).then(function (r) {
          return acompanhar(r.tarefa);
        }).then(function (fim) {
          esconderTarefa();
          mensagemDoPainel(textoDoFim(fim), fim.situacao);
          // revisao da 0.37.0: so as marcas dos formatos aprovados saem. O "Aprovar este formato" leva um formato, e
          // as marcas dos outros ficam
          if (fim.situacao === V.codigos.TAREFA_FEITA && nome === 'aprovar') {
            (dados.formatos || []).forEach(function (fid) { pn.marcados.delete(fid); });
          }
          // o painel redesenhado com o estado novo antes de dizer que o ato acabou
          return recarregarEstado().then(function () {
            raiz.dataset.estadoAto = fim.situacao === V.codigos.TAREFA_FEITA ? 'feito' : fim.situacao;
          });
        });
      });
    }).catch(function () {
      esconderTarefa();
      raiz.dataset.estadoAto = 'erro';
      if (semGravar) painelSemGravar(origem || nome); else mensagemDoPainel(emTarefa ? ERRO_TAREFA : ERRO_PEDIDO, 'parou');
      pn.acompanhando = null;
      // revisao da 0.37.0: a tarefa perdida no meio deixa as linhas do render presas; o estado do servidor as refaz
      recarregar = emTarefa;
    }).then(function () {
      pn.ocupado = false;
      atualizarBotoesDoPainel();
      // o lado do giro escolhido: o mesmo pedido de novo, agora com o lado (a confirmacao do DA grava os dois)
      if (seguir) return pedirAtoLongo(nome, seguir, origem);
      if (recarregar) return recarregarEstado().catch(function () { return null; });
      return null;
    });
  }
  function ligarPainel() {
    // 0.39.0 (n 249 (6)): o gesto no painel do passo 5 (um botao dele ou a marca de um formato) tira a nota de salvo.
    // Na captura, antes do botao: o que ele pede escreve a caixa depois
    const passo5 = document.getElementById('passo-formatos');
    passo5.addEventListener('click', function (ev) {
      if (ev.target.closest && ev.target.closest('button')) painelGesto();
    }, true);
    passo5.addEventListener('change', function (ev) {
      if (ev.target.classList && ev.target.classList.contains('linha-marca')) painelGesto();
    }, true);
    document.getElementById('renderizar-afetados').addEventListener('click', function () {
      const afetados = (estado && estado.painel && estado.painel.afetados) || [];
      if (afetados.length) pedirAtoLongo('render', { formatos: afetados.slice() });
    });
    document.getElementById('aprovar-todos').addEventListener('click', function () {
      const podem = formatosDoPainel().filter(function (f) { return f.pode_aprovar; });
      const tudo = podem.length > 0 && podem.every(function (f) { return pn.marcados.has(f.id); });
      podem.forEach(function (f) { if (tudo) pn.marcados.delete(f.id); else pn.marcados.add(f.id); });
      document.querySelectorAll('#lista-formatos .linha-marca').forEach(function (c) {
        c.checked = pn.marcados.has(c.closest('.linha-formato').dataset.formato);
      });
      atualizarBotoesDoPainel();
    });
    document.getElementById('aprovar-marcados').addEventListener('click', function () {
      const ids = formatosDoPainel().map(function (f) { return f.id; }).filter(function (fid) { return pn.marcados.has(fid); });
      if (ids.length) pedirAtoLongo('aprovar', { formatos: ids });
    });
    document.getElementById('tarefa-cancelar').addEventListener('click', function () {
      const b = document.getElementById('tarefa-cancelar');
      if (!pn.acompanhando) return;
      b.disabled = true;
      enviar('/api/tarefa/cancelar', { tarefa: pn.acompanhando }).catch(function () { return null; }).then(function () { b.disabled = false; });
    });
  }

  /* ---------------------------------------------------------------- controles do palco */
  function zoom(novo) {
    vista.k = novo;
    ed.kDaEdicao = null;
    reajustar(document.getElementById('palco'));
  }
  function atual() {
    const m = document.querySelector('#palco .mundo');
    const t = m ? /scale\(([0-9.e-]+)\)/.exec(m.style.transform) : null;
    return t ? parseFloat(t[1]) : 1;
  }
  function ligarControles() {
    document.getElementById('ajustar').addEventListener('click', function () { zoom(null); });
    document.getElementById('um-por-um').addEventListener('click', function () { zoom(1); });
    document.getElementById('aproximar').addEventListener('click', function () { zoom(atual() * PASSO_ZOOM); });
    document.getElementById('afastar').addEventListener('click', function () { zoom(atual() / PASSO_ZOOM); });
    // Nomes (pedido de 11/11): sem as etiquetas o DA clica no elemento quando o palco esta cheio; as caixas ficam
    const nomes = document.getElementById('ver-nomes');
    nomes.setAttribute('aria-pressed', vista.nomes ? 'true' : 'false');
    nomes.addEventListener('click', function () {
      vista.nomes = !vista.nomes;
      nomes.setAttribute('aria-pressed', vista.nomes ? 'true' : 'false');
      document.getElementById('palco').classList.toggle('sem-nomes', !vista.nomes);
      // F1 (4.7, 10/12): os nomes abrem desligados; escondidos, eles nao tem medida. Ao ligar, o palco refaz a
      // exibicao, para cada etiqueta achar o lado e o lugar dela sem cobrir outra nem sair do palco
      reajustar(document.getElementById('palco'));
    });
    // F1 (4.1): "Ver o que passa da borda" enquadra o mundo inteiro; desligado, o Ajustar volta a enquadrar a peca
    const sangria = document.getElementById('ver-sangria');
    sangria.addEventListener('click', function () {
      vista.sangria = !vista.sangria;
      sangria.setAttribute('aria-pressed', vista.sangria ? 'true' : 'false');
      ed.kDaEdicao = null;
      reajustar(document.getElementById('palco'));
    });
    const limpo = document.getElementById('ver-limpo');
    limpo.addEventListener('click', function () {
      vista.limpo = !vista.limpo;
      limpo.setAttribute('aria-pressed', vista.limpo ? 'true' : 'false');
      document.getElementById('palco').classList.toggle('limpo', vista.limpo);
    });
    document.querySelectorAll('#passos [role=tab]').forEach(function (b) {
      b.addEventListener('click', function () { mostrarPasso(b.dataset.passo); });
    });
    ['passos', 'orientacoes', 'composicoes'].forEach(function (id) { navegarComSetas(document.getElementById(id)); });
    navegarComSetas(document.getElementById('variantes'), true); // revisao da F7: a galeria e uma grade
    // revisao da F6: a altura da previa da prancheta vem da largura da janela na hora de montar; quando a janela passa
    // de um lado para o outro dos 1360 px, os cartoes sao montados de novo, com o foco no mesmo cartao
    if (window.matchMedia) {
      const baixa = window.matchMedia(PREVIA_BAIXA);
      const remontar = function () {
        if (!estado || !estado.lido) return;
        const ativo = document.activeElement;
        const quadro = ativo && ativo.dataset ? ativo.dataset.quadro : null;
        montarQuadros(estado.lido.quadros || []);
        const novo = quadro ? document.querySelector('#lido-quadros [data-quadro="' + quadro + '"]') : null;
        if (novo) novo.focus({ preventScroll: true });
      };
      if (baixa.addEventListener) baixa.addEventListener('change', remontar);
      else if (baixa.addListener) baixa.addListener(remontar);
    }
    let espera = null;
    window.addEventListener('resize', function () {
      clearTimeout(espera);
      espera = setTimeout(function () {
        ed.kDaEdicao = null; // a janela mudou: o palco se ajusta de novo (revisao da 0.9.5)
        const coluna = faixaEmColuna();
        const mesa = document.querySelector('.mesa-palco');
        if (mesa && mesa.classList.contains('faixa-coluna') !== coluna) {
          marcarFaixa();
          if (ed.previa) montarMembros(ed.previa);
        }
        reajustar(document.getElementById('palco'));
        reajustar(document.getElementById('palco-kv'));
        reajustar(document.getElementById('palco-ds'));
        reajustarPrevia(); // F8 (5.5): a previa do passo 5 acompanha a altura do painel
        redesenharMiniaturas(); // F7 (4.11): a janela que passa dos 740 px de altura muda a miniatura da galeria
      }, 100);
    });
    /* revisao da F8 (5.5): o painel do passo 5 tambem muda de altura com a janela parada (a faixa de avisos do topo
       que entra ou sai depois de um render, o aviso do rodape). A previa acompanha, com a mesma espera */
    const detalhe = document.getElementById('formato-detalhe');
    if (detalhe && window.ResizeObserver) {
      let esperaDoPainel = null;
      new ResizeObserver(function () {
        clearTimeout(esperaDoPainel);
        esperaDoPainel = setTimeout(reajustarPrevia, 100);
      }).observe(detalhe);
    }
  }

  /* ---------------------------------------------------------------- tema da moldura
     Claro ou escuro, so na moldura: as cores da peca nunca mudam. O servidor escreve data-theme no <html> quando o DA
     ja escolheu; sem ele, a tela segue o tema do Windows. O clique troca na hora e manda a escolha ao Vapt, que
     lembra na proxima abertura (POST /preferencias). Na janela so para ver, ou se o Vapt nao gravar, a troca vale
     so nesta janela. O tema nunca mexe no rascunho */
  const TEMA_DO_SISTEMA = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
  function temaAtual() {
    const t = raiz.getAttribute('data-theme');
    if (t === 'light' || t === 'dark') return t;
    return TEMA_DO_SISTEMA && TEMA_DO_SISTEMA.matches ? 'dark' : 'light';
  }
  function marcarTema() {
    const t = temaAtual();
    document.querySelectorAll('#tema [data-tema]').forEach(function (b) {
      b.setAttribute('aria-pressed', b.dataset.tema === t ? 'true' : 'false');
    });
  }
  function ligarTema() {
    document.querySelectorAll('#tema [data-tema]').forEach(function (b) {
      b.addEventListener('click', function () {
        const t = b.dataset.tema;
        if (raiz.getAttribute('data-theme') === t) return;
        raiz.setAttribute('data-theme', t);
        marcarTema();
        if (escrita) enviar('/preferencias', { tema: t }).catch(function () { /* a troca fica nesta janela */ });
      });
    });
    // sem escolha do DA, o botao acompanha o Windows quando ele troca de tema com a tela aberta
    if (TEMA_DO_SISTEMA && TEMA_DO_SISTEMA.addEventListener) TEMA_DO_SISTEMA.addEventListener('change', marcarTema);
    marcarTema();
  }

  /* ---------------------------------------------------------------- partida */
  ligarTema();
  ligarControles();
  ligarAtos();
  ligarEnterDoSalvar();
  ligarDigitados();
  ligarAbrirDigitados();
  ligarFiltroDaArvore();
  ligarEscolherVarias();
  ligarEdicao();
  ligarFaltam();
  ligarMaisFaltam();
  ligarPainel();
  lerRascunho().then(function () { return pedir('/api/estado'); }).then(function (e) {
    estado = e;
    salvoNaTela = !!(e.briefing && e.briefing.salvo);
    (e.fontes || []).forEach(function (f) { familiaCss.set(f.id, f.familia_css); });
    iniciarPasso2(e.funcoes);
    ligarSugestoes();
    mostrarAvisos(e);
    atualizarFaltam();
    mostrarPasso('lido');
    atualizarBotoesDoPainel();
    if (tarefaViva(e.tarefa)) retomarTarefa(e.tarefa);
    return montarLido(e.lido).then(function () { return document.fonts.ready; });
  }).then(function () {
    raiz.dataset.pronto = '1';
  }).catch(function () {
    document.getElementById('selo').textContent = 'A tela não conseguiu ler o estado do job.';
    raiz.dataset.pronto = 'erro';
  });
})();
