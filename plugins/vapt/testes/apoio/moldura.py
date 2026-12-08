# -*- coding: utf-8 -*-
"""A moldura da tela lida na pagina: o rodape com o selo do rascunho, a sangria do mockup e as cores das classes."""


# a cor resolvida de um token da moldura, pelo mesmo caminho do CSS (light-dark no tema da pagina)
JS_COR = '''t => { const s = document.createElement("span"); s.style.color = "var(" + t + ")";
  document.body.appendChild(s); const c = getComputedStyle(s).color; s.remove(); return c; }'''
JS_CAIXA = '''s => { const n = typeof s === "string" ? document.querySelector(s) : s; if (!n) return null;
  const r = n.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }'''


JS_RODAPE = '''() => {
  const caixa = n => { const r = n.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  const vis = n => n && !n.hidden && n.getClientRects().length > 0 && getComputedStyle(n).display !== "none" &&
    getComputedStyle(n).visibility !== "hidden" && n.getBoundingClientRect().width > 0;
  const ids = ["passos-trilho", "passo-atual", "selo", "salvo", "dica-acoes", "dica-ir", "confirmar-familia",
               "tecla-salvar", "salvar-seguir"];
  const nos = ids.map(i => [i, document.getElementById(i)]).filter(p => vis(p[1]));
  const cobre = [];
  for (let i = 0; i < nos.length; i++) for (let j = i + 1; j < nos.length; j++) {
    const a = caixa(nos[i][1]), b = caixa(nos[j][1]);
    const w = Math.min(a[2], b[2]) - Math.max(a[0], b[0]), h = Math.min(a[3], b[3]) - Math.max(a[1], b[1]);
    if (w > 1 && h > 1) cobre.push([nos[i][0], nos[j][0]]);
  }
  const s = document.getElementById("selo"), f = document.querySelector("footer.acoes");
  const cs = getComputedStyle(s);
  return {cobre: cobre, selo: caixa(s), rodape: caixa(f), altura: f.getBoundingClientRect().height,
    janela: [innerWidth, innerHeight], visivel: vis(s), letra: parseFloat(cs.fontSize), estado: s.dataset.estado || "",
    texto: s.textContent, cortado_lado: s.scrollWidth > s.clientWidth + 1,
    cortado_alto: s.scrollHeight > s.clientHeight + 1,
    rola_pagina: document.documentElement.scrollWidth > document.documentElement.clientWidth,
    rola_rodape: f.scrollWidth > f.clientWidth, no_topo: !!s.closest("header.topo"),
    no_rodape: !!s.closest("footer.acoes .acoes-esquerda"),
    depois_do_passo: s.previousElementSibling && s.previousElementSibling.classList.contains("acoes-divisor") &&
      s.previousElementSibling.previousElementSibling === document.getElementById("passo-atual"),
    regiao: [s.getAttribute("role"), s.getAttribute("aria-live")]};
}'''
JANELAS = [(1024, 768), (1280, 800), (1600, 900), (2048, 720)]  # numero-neutro: as janelas do Duda e dos testes


def conferir_rodape(r, largura, altura):
    assert r['no_rodape'] and not r['no_topo'] and r['depois_do_passo'], r
    assert r['regiao'] == ['status', 'polite'], r
    assert r['visivel'], r
    assert r['cobre'] == [], (largura, r)
    assert not r['rola_pagina'] and not r['rola_rodape'], (largura, r)
    s, f = r['selo'], r['rodape']
    assert s[0] >= f[0] - 1 and s[2] <= f[2] + 1 and s[1] >= f[1] - 1 and s[3] <= f[3] + 1, (largura, r)
    assert s[2] <= largura and s[3] <= altura, (largura, r)
    # P4 fica como esta: 46 px nas janelas de ate 800 de altura, 68 nas outras
    assert round(r['altura']) == (46 if altura <= 800 else 68), (largura, altura, r['altura'])  # numero-neutro: o mockup


JS_SANGRIA = '''() => {
  const fora = Array.from(document.querySelectorAll("#palco .fora"));
  const esc = document.querySelector("#palco .escala"), cs = getComputedStyle(esc, "::before");
  const no_ponto = fora.map(f => { const r = f.getBoundingClientRect();
    const n = document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2);
    return n ? n.className : ""; });
  // revisao da 0.13.0: o tracejado e a borda do ::before da escala, so nos lados em que a peca passa do formato
  const e = esc.getBoundingClientRect(), m = document.querySelector("#palco .moldura").getBoundingClientRect();
  const passa = {Top: e.top < m.top - 0.5, Bottom: e.bottom > m.bottom + 0.5, Left: e.left < m.left - 0.5,
    Right: e.right > m.right + 0.5};
  const lados = Object.keys(passa).map(l => [l, passa[l], cs["border" + l + "Style"], cs["border" + l + "Width"],
    cs["border" + l + "Color"]]);
  return {n: fora.length, fundos: fora.map(f => getComputedStyle(f).backgroundImage),
    eventos: fora.map(f => getComputedStyle(f).pointerEvents), no_ponto: no_ponto, lados: lados,
    traco: [cs.display, cs.pointerEvents], mundo: getComputedStyle(document.querySelector(
      "#palco .mundo")).color, limpo: fora.map(f => getComputedStyle(f).display)};
}'''


def conferir_traco(s, traco):
    """O tracejado so nos lados em que a peca passa do formato, em --bleed-stroke; nos outros, nenhum traco."""
    assert s['traco'] == ['block', 'none'], s
    assert any(lado[1] for lado in s['lados']), s
    for _l, passa, estilo, espessura, cor in s['lados']:
        if passa:
            # 1,5 px no CSS; o Chromium desenha a borda em pixel inteiro na tela de densidade 1
            assert estilo == 'dashed' and cor == traco and float(espessura.replace('px', '')) >= 1, s
        else:
            assert float(espessura.replace('px', '')) == 0, s


COR_DA_CLASSE = {'base': '--c-img', 'texto': '--c-txt', 'marca': '--c-brand', 'global': '--c-all', 'fora': '--c-all',
                 'indeterminado': '--c-all'}
