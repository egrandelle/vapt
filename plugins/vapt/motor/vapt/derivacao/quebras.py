# -*- coding: utf-8 -*-
"""Quebras aprovadas por familia (decisoes-v1.md, 77, estendida as familias na rodada 3 do M5).

O briefing diz, para um texto de ponto e uma familia de formatos (lista de formatos, ou faixa de proporcao largura /
altura; o formato vence a faixa), quais quebras gravadas do texto ficam; as outras viram espaco. Nada de texto no
briefing nem no envelope: so os indices das quebras (0 e a primeira quebra gravada, sem contar a do fim do texto).

A largura das linhas juntadas vem de medida (revisao 3 do M5): a pagina da conferencia de fontes (fontes.medicao), com
as linhas juntadas, no Chromium, com a fonte servida pelo motor (derivacao.medida_quebras). O processo principal nao
le a fonte. A caixa nova e a da tinta da mestre, com a largura na proporcao medida (linha juntada mais larga contra a
linha mais larga da mestre) e a altura menos uma entrelinha por quebra tirada; a posicao segue a justificacao (o
ponto de ancora do texto nao muda). Com a tinta de cada linha medida no Chromium (M7a, fatia 4), as bordas seguem a
tinta, como o render a desenha. A caixa nunca e cortada no canvas da mestre.

A quebra da familia da tela (M7b, C1; decisoes-v1.md, 167 e 171) usa o mesmo campo, com familia: vale para os formatos
da familia, juntando quebras gravadas (os indices que ficam) e inserindo quebra num espaco (inseridas, as posicoes,
como a mestre propria). As posicoes contam no texto de agora: o do KV, ou o editado pelo DA na familia
(texto_editado). Na derivacao (M7b, C2), a quebra da familia vence a da faixa nos formatos da familia, e a caixa do
texto do KV e medida como a da faixa, com as linhas juntadas e as inseridas (com_juntadas, caixa_medida: uma entrelinha
a mais por quebra inserida). No texto editado, a quebra vale sobre o texto novo (render.derivado.
quebras_do_texto_editado).

Linhas do DA (0.9.4): o texto editado nunca quebra sozinho na largura da caixa. As linhas sao as do DA (Enter no texto
e a quebra da familia), com o mesmo corpo, e a caixa cresce em volta da ancora do texto ate a linha mais longa. A
tinta do texto editado e medida no Chromium pela mesma pagina de medida (pedidos_editados, camada_do_editado,
caixa_do_editado; derivacao.medida_quebras.medir_editados), e a caixa medida vai a derivacao (caixa_texto_editado) e
ao render (a caixa validada do texto).

O controle da quebra no palco (M7b, C4) le o texto de agora com as posicoes que pode quebrar (texto_para_quebrar), e a
previa desenha o texto editado nas linhas da quebra da familia (linhas_do_editado).

Funcao pura do laudo, do briefing e da medida.
"""
from vapt import rastro
from vapt.briefing import modelo as mb
from vapt.fontes import casamento


def _conteudo(camada):
    """O texto inteiro (o do laudo, ou o dos trechos na ordem, como o contrato do render leva)."""
    t = camada.get('texto') or {}
    if t.get('conteudo'):
        return t['conteudo']
    runs = sorted(t.get('runs') or [], key=lambda r: r.get('inicio', 0))
    s = ''
    for r in runs:
        s = s.ljust(int(r.get('inicio', len(s)))) + (r.get('texto') or '')
    return s


def posicoes_de_quebra(camada):
    """Posicoes das quebras gravadas do texto, sem as do fim: a quebra seguida so de outras quebras ate o fim nao abre
    linha (a mesma regra do render, render.texto.linhas_da_camada)."""
    s = _conteudo(camada)
    pos = [k for k, ch in enumerate(s) if ch in casamento.CONTROLES_DE_QUEBRA]
    while pos and all(ch in casamento.CONTROLES_DE_QUEBRA for ch in s[pos[-1] + 1:]):
        pos.pop()
    return pos


def juntadas(camada, manter):
    """Posicoes das quebras que viram espaco (as que nao estao em manter)."""
    manter = set(manter)
    return [p for k, p in enumerate(posicoes_de_quebra(camada)) if k not in manter]


def chave(layer_id, manter, inseridas=()):
    """A chave da medida de um texto com as quebras que ficam e as inseridas. Sem inseridas, a chave de antes do C2 (a
    medida da faixa do M5 e a da familia que so junta sao a mesma)."""
    base = '%d:%s' % (int(layer_id), ','.join(str(int(x)) for x in sorted(manter)))
    if not inseridas:
        return base
    return '%s+%s' % (base, ','.join(str(int(x)) for x in sorted(inseridas)))


def entradas_validas(briefing):
    """As quebras aprovadas por faixa ou por lista de formatos (M5). A quebra da familia da tela (com familia, M7b, C1)
    fica de fora: ela vale por cima destas nos formatos da familia (da_familia)."""
    return [i for i in briefing.get('quebras_por_familia') or []
            if mb._decisao_valida(i['quebras']) and i.get('familia') is None]


# ------------------------------------------------------------------ a quebra da familia da tela (M7b, C1)
def da_familia(briefing, layer_id, formato_id):
    """A quebra da familia da tela que vale para o texto no formato (a entrada com familia que lista o formato), ou
    None. Com duas, a conferencia do briefing recusa (quebras_conflitantes); aqui vale a primeira."""
    for item in briefing.get('quebras_por_familia') or []:
        if item.get('familia') is not None and item['layer_id'] == layer_id and \
                formato_id in (item.get('formatos') or ()) and mb._decisao_valida(item['quebras']):
            return item
    return None


def normalizar_editado(texto):
    """O texto editado como o render o desenha (vapt.render.derivado.texto_editado_na_entrada): CR LF e CR viram
    LF. As posicoes da quebra da familia contam neste texto."""
    return texto.replace('\r\n', '\n').replace('\r', '\n')


def texto_editado(edicoes, elemento):
    """O texto editado pelo DA no elemento, nas edicoes da familia (vapt.layout.edicao.aplicar: vale a ultima edicao
    de texto, e o elemento apagado nao tem texto), normalizado (normalizar_editado); None sem edicao de texto."""
    if elemento is None:
        return None
    texto = None
    for ed in edicoes or ():
        if ed.get('elemento') != elemento:
            continue
        if ed.get('acao') == 'apagar':
            return None
        if ed.get('acao') == 'texto' and isinstance(ed.get('texto'), str):
            texto = ed['texto']
    return None if texto is None else normalizar_editado(texto)


# ------------------------------------------------------------------ o alinhamento do texto escolhido pelo DA (0.12.0)
ALINHAMENTO_PARA_JUSTIFICACAO = {'esquerda': 'LEFT', 'centro': 'CENTER', 'direita': 'RIGHT'}
JUSTIFICACAO_PARA_ALINHAMENTO = {j: a for a, j in ALINHAMENTO_PARA_JUSTIFICACAO.items()}
# a fracao do avanco da linha que fica a esquerda da ancora: o inicio, o meio e o fim da linha (render.texto.ANCORA;
# a justificacao JUSTIFY_* o render desenha pelo inicio)
FRACAO_DA_JUSTIFICACAO = {'LEFT': 0.0, 'CENTER': 0.5, 'RIGHT': 1.0}  # numero-neutro: inicio, meio e fim da linha


def alinhamento_da_justificacao(justificacao):
    """O alinhamento como a tela o diz (esquerda, centro ou direita) da justificacao do paragrafo, pelo mesmo mapa do
    palco (vapt.tela.estado.ALINHAMENTOS): a justificacao JUSTIFY_* e a que falta ficam a esquerda, como o render
    as desenha."""
    return JUSTIFICACAO_PARA_ALINHAMENTO.get(str(justificacao or 'LEFT').upper(), 'esquerda')


def alinhamento_editado(edicoes, elemento):
    """O alinhamento das linhas escolhido pelo DA no elemento (0.12.0): o da ultima edicao alinhar_texto; o elemento
    apagado nao tem alinhamento. None sem edicao de alinhamento."""
    if elemento is None:
        return None
    valor = None
    for ed in edicoes or ():
        if ed.get('elemento') != elemento:
            continue
        if ed.get('acao') == 'apagar':
            return None
        if ed.get('acao') == 'alinhar_texto' and ed.get('alinhamento') in ALINHAMENTO_PARA_JUSTIFICACAO:
            valor = ed['alinhamento']
    return valor


def alinhamento_do_kv(camada, editado=False):
    """O alinhamento do texto no KV: o das linhas com texto, como o render as desenha (render.texto.linhas_da_camada),
    ou None quando os paragrafos do KV tem alinhamentos diferentes (o texto misto: nenhum alinhamento e o do KV, e
    qualquer escolha do DA leva todas as linhas a ela). Sem linha com texto, o do primeiro paragrafo. No texto editado
    pelo DA, o do paragrafo do primeiro trecho com tinta, que o render leva ao texto novo inteiro
    (render.derivado.texto_editado_na_entrada)."""
    from vapt.render import texto as rt
    t = (camada or {}).get('texto') or {}
    if editado:
        _r0, par = _trecho_e_paragrafo(camada)
        return alinhamento_da_justificacao((par or {}).get('justificacao'))
    vistos = set()
    try:
        linhas = rt.linhas_da_camada(t)
    except (KeyError, TypeError, ValueError) as e:
        rastro.registrar('linhas_do_kv_ilegiveis', e)
        linhas = []
    for ln in linhas:
        if ''.join(parte for parte, _r in ln['pedacos']).strip():
            vistos.add(alinhamento_da_justificacao(ln.get('just')))
    if len(vistos) > 1:
        return None
    if vistos:
        return vistos.pop()
    pars = t.get('paragrafos') or []
    return alinhamento_da_justificacao(pars[0].get('justificacao') if pars else t.get('justificacao'))


def alinhamento_efetivo(edicoes, elemento, camada):
    """O alinhamento que o DA escolheu e que muda o texto (esquerda, centro ou direita), ou None: sem edicao, ou com o
    alinhamento do KV (escolher o do KV de novo volta ao KV, sem nada no formato). No texto misto do KV (paragrafos
    com alinhamentos diferentes) toda escolha muda o texto: ela leva todas as linhas ao mesmo alinhamento."""
    valor = alinhamento_editado(edicoes, elemento)
    if valor is None:
        return None
    return None if valor == alinhamento_do_kv(camada, texto_editado(edicoes, elemento) is not None) else valor


def justificacoes_das_linhas(camada, item):
    """{id da linha na pagina de medida: justificacao} de cada linha medida da camada (fontes.medicao.montar: a linha
    j da camada k tem o id l{k}_{j}, contada como o render conta, render.texto.linhas_da_camada)."""
    from vapt.render import texto as rt
    linhas = rt.linhas_da_camada((camada or {}).get('texto') or {})
    saida = {}
    for ln in item['linhas']:
        j = int(ln['id'].rsplit('_', 1)[1])
        saida[ln['id']] = linhas[j]['just'] if j < len(linhas) else 'LEFT'
    return saida


def desvio(bloco, justificacao):
    """O quanto a ancora do texto anda (espaco de texto) para a linha mais larga ficar no lugar com a justificacao
    nova: bloco {'esq', 'dir'} e o avanco da linha mais larga a partir da ancora de antes, com a justificacao dela no
    KV (fontes.medicao.bloco_das_linhas). Na esquerda a ancora vai ao inicio dessa linha, no centro ao meio, na direita
    ao fim. Com a justificacao nova igual em todas as linhas, a mais larga e o bloco inteiro: as outras vao a borda
    esquerda, ao meio ou a borda direita dela, tambem no texto misto do KV."""
    g = FRACAO_DA_JUSTIFICACAO.get(str(justificacao or 'LEFT').upper(), 0.0)
    return float(bloco['esq']) + g * (float(bloco['dir']) - float(bloco['esq']))


def camada_alinhada(camada, justificacao, desvio_texto):
    """Copia da camada de texto com todos os paragrafos na justificacao nova e a origem da matriz andando desvio_texto
    no eixo x do texto (a mesma conta do render, render.derivado.alinhar_na_entrada). So no texto de ponto: nele a
    ancora de toda linha e a origem da matriz."""
    import copy
    c = copy.deepcopy(camada)
    t = c.setdefault('texto', {})
    pars = t.get('paragrafos') or []
    if pars:
        t['paragrafos'] = [dict(p, justificacao=justificacao) for p in pars]
    else:
        t['paragrafos'] = [{'inicio': 0, 'fim': len(_conteudo(c)) + 1, 'justificacao': justificacao}]
    t['justificacao'] = justificacao
    m = t.get('matriz')
    if isinstance(m, (list, tuple)) and len(m) >= 6:  # numero-neutro: os seis termos da matriz
        m = [float(v) for v in m]
        m[4] += m[0] * float(desvio_texto)  # numero-neutro: tx anda xx vezes o desvio
        m[5] += m[1] * float(desvio_texto)  # numero-neutro: ty anda xy vezes o desvio
        t['matriz'] = m
    return c


def chave_alinhado(layer_id, manter, inseridas, justificacao):
    """A chave da medida do texto do KV com o alinhamento do DA (0.12.0), separada das chaves de chave()."""
    return 'al:%d:%s:%s:%s' % (int(layer_id), ','.join(str(int(x)) for x in sorted(manter)),
                               ','.join(str(int(x)) for x in sorted(inseridas or ())), str(justificacao))


def da_familia_no_formato(briefing, layer_ids, formato_id):
    """[(layer_id, entrada)] das quebras da familia da tela que valem nos textos layer_ids no formato."""
    saida = []
    for lid in layer_ids:
        item = da_familia(briefing, lid, formato_id)
        if item is not None:
            saida.append((lid, item))
    return saida


def item_da_familia(layer_id, entrada):
    """O item de quebras.familia do elemento na derivacao/1 (M7b, C2): os indices que ficam e as posicoes inseridas.
    A caixa medida (caixa_doc) entra so no texto do KV; o texto editado nao tem medida."""
    return {'layer_id': layer_id, 'aprovadas': sorted(entrada['quebras']['valor']),
            'inseridas': sorted(entrada.get('inseridas') or ())}


def origem_das(entradas):
    """quebras_origem do elemento: 'da' quando alguma das quebras da familia dele e do DA, senao 'proposta'."""
    return 'da' if any(x.get('origem') == 'da' for x in entradas) else 'proposta'


def do_da(entradas):
    """A quebra e decisao do DA (a dele, ou a proposta que ele aprovou): a caixa que ela da tem origem 'da'."""
    return bool(entradas) and all(x.get('origem') == 'da' or x.get('aprovada') for x in entradas)


def editado_no_formato(briefing, elemento, formato_id):
    """O texto editado pelo DA no elemento, na familia do formato (as edicoes da composicao dele, 171), ou None."""
    comp = next((c for c in briefing.get('composicoes') or [] if formato_id in c['formatos']), None)
    return texto_editado((comp or {}).get('edicoes'), elemento)


def texto_de_agora(camada, editado=None):
    """A camada de texto como a quebra da familia a le: a do laudo, ou so o conteudo editado pelo DA na familia."""
    return {'texto': {'conteudo': editado}} if editado is not None else camada


def espacos(camada):
    """Posicoes dos espacos (U+0020) do texto, onde a quebra pode entrar."""
    return [k for k, ch in enumerate(_conteudo(camada)) if ch == ' ']


def texto_para_quebrar(camada, editado=None):
    """O texto de agora como o controle da quebra no palco o le (M7b, C4): {'texto', 'gravadas', 'espacos'}, o texto
    (o do KV, ou o editado pelo DA na familia, normalizado), as posicoes das quebras gravadas que abrem linha e as dos
    espacos. As quebras do fim do texto saem do texto: elas nao abrem linha, e as posicoes de antes nao mudam."""
    alvo = texto_de_agora(camada, None if editado is None else normalizar_editado(editado))
    texto = _conteudo(alvo)
    while texto and texto[-1] in casamento.CONTROLES_DE_QUEBRA:
        texto = texto[:-1]
    return {'texto': texto, 'gravadas': posicoes_de_quebra(alvo), 'espacos': espacos(alvo)}


def linhas_do_editado(texto, manter, inseridas):
    """As linhas do texto editado pelo DA com a quebra da familia (M7b, C4), como o render as desenha
    (render.derivado.quebras_do_texto_editado): a quebra gravada fora de manter vira espaco, e o espaco inserido vira
    quebra. As linhas sao so estas: o texto editado nunca quebra sozinho (Linhas do DA, 0.9.4)."""
    t = normalizar_editado(texto)
    juntar = set(juntadas({'texto': {'conteudo': t}}, manter))
    novas = set(inseridas or ())

    def trocar(k, ch):
        if k in juntar:
            return ' '
        return '\n' if k in novas and ch == ' ' else ch
    return ''.join(trocar(k, ch) for k, ch in enumerate(t)).split('\n')


def conferir_da_familia(camada, manter, inseridas, editado=None):
    """O codigo do erro da quebra da familia no texto de agora (a camada, ou o texto editado na familia), ou None.
    quebra_aprovada_invalida: indice de quebra gravada que o texto nao tem, ou repetido; quebra_fora_de_espaco: posicao
    inserida que nao e espaco do texto, ou repetida."""
    alvo = texto_de_agora(camada, editado)
    n = len(posicoes_de_quebra(alvo))
    manter, inseridas = list(manter or ()), list(inseridas or ())
    if any(x >= n for x in manter) or len(set(manter)) != len(manter):
        return 'quebra_aprovada_invalida'
    livres = set(espacos(alvo))
    if any(p not in livres for p in inseridas) or len(set(inseridas)) != len(inseridas):
        return 'quebra_fora_de_espaco'
    return None


def aprovadas_para(briefing, layer_id, formato, largura, altura):
    """Indices das quebras que ficam neste formato, ou None sem quebra aprovada para a familia dele. A entrada por
    formato vence a faixa de proporcao."""
    razao = float(largura) / float(altura)
    itens = [i for i in entradas_validas(briefing) if i['layer_id'] == layer_id]
    for item in itens:
        if item.get('formatos') and formato['id'] in item['formatos']:
            return list(item['quebras']['valor'])
    for item in itens:
        if item.get('formatos'):
            continue
        rmin, rmax = item.get('razao_min'), item.get('razao_max')
        if (rmin is None or razao >= rmin) and (rmax is None or razao <= rmax):
            return list(item['quebras']['valor'])
    return None


def pedidos(briefing):
    """[(layer_id, manter, inseridas)] de todas as quebras aprovadas do briefing, as da faixa (sem inseridas) e as da
    familia da tela (o que a medida tem de medir)."""
    vistos = []
    for item in briefing.get('quebras_por_familia') or []:
        if not mb._decisao_valida(item['quebras']):
            continue
        p = (item['layer_id'], tuple(sorted(item['quebras']['valor'])), tuple(sorted(item.get('inseridas') or ())))
        if p not in vistos:
            vistos.append(p)
    return vistos


def com_juntadas(camada, manter, inseridas=()):
    """Copia da camada de texto com as quebras juntadas trocadas por espaco e os espacos inseridos trocados por quebra
    (para a pagina de medida)."""
    import copy
    c = copy.deepcopy(camada)
    pos = set(juntadas(camada, manter))
    novas = set(inseridas or ())
    q = '\r'  # a quebra de paragrafo, como o Photoshop a grava

    def trocar(k, ch):
        if k in pos:
            return ' '
        return q if k in novas and ch == ' ' else ch
    t = c.get('texto') or {}
    if t.get('conteudo'):
        t['conteudo'] = ''.join(trocar(k, ch) for k, ch in enumerate(t['conteudo']))
    for r in t.get('runs') or []:
        s = r.get('texto') or ''
        r['texto'] = ''.join(trocar(r['inicio'] + k, ch) for k, ch in enumerate(s))
    return c


def entrelinha_px(camada):
    rs = (camada.get('texto') or {}).get('runs') or []
    v = [float(r.get('entrelinha_efetiva_px') or 0) for r in rs]
    return max(v) if v else 0.0


def escala_x(camada):
    """Escala do espaco de texto para o documento no eixo x (a matriz do texto), ou None sem matriz."""
    import math
    m = (camada.get('texto') or {}).get('matriz')
    if not isinstance(m, (list, tuple)) or len(m) < 2:  # numero-neutro: a e b da matriz
        return None
    sx = math.hypot(float(m[0]), float(m[1]))
    return sx if sx > 0 else None


def escala_y(camada):
    """Escala do espaco de texto para o documento no eixo y (c e d da matriz do texto), ou None sem matriz. Difere da
    escala x na camada transformada com escala diferente em x e y (revisao do M7a)."""
    import math
    m = (camada.get('texto') or {}).get('matriz')
    if not isinstance(m, (list, tuple)) or len(m) < 4:  # numero-neutro: c e d da matriz
        return None
    sy = math.hypot(float(m[2]), float(m[3]))
    return sy if sy > 0 else None


def caixa_medida(camada, caixa, manter, medida, inseridas=()):
    """Caixa da tinta do texto (espaco do documento) com so as quebras de indice em manter e as inseridas nos espacos
    (a quebra da familia da tela, M7b, C2), pela medida {'largura_texto', 'largura_texto_mestre'} (no espaco de texto
    da pagina de medida). Cada quebra inserida soma uma entrelinha, como cada quebra tirada subtrai uma.

    Com a tinta medida no Chromium (medida['tinta_mestre'] e medida['tinta']: {'esq', 'dir', 'sobe', 'desce'} do
    bloco, no espaco de texto) e a matriz do texto, a caixa segue a tinta como o render a desenha: as bordas da tinta
    da mestre andam o quanto a tinta medida anda, na escala da matriz (topo pela subida da primeira linha, base pela
    descida da ultima, menos uma entrelinha por quebra tirada). Sem ela, a conta de antes: a largura na proporcao
    medida e a altura menos as entrelinhas, o que deixava a caixa menor que a tinta do render quando a linha juntada
    ganha acento, descendente ou o espaco lateral dos glifos (uns 21 px num titulo do corpus, revisao do M7a0)."""
    x0, y0, x1, y1 = (float(v) for v in caixa)
    tiradas = len(juntadas(camada, manter)) - len(set(inseridas or ()))
    h = max((y1 - y0) - tiradas * entrelinha_px(camada), 1.0)  # numero-neutro: altura minima de um px
    just = ((camada.get('texto') or {}).get('justificacao') or 'LEFT').upper()
    tm, tj, sx, sy = medida.get('tinta_mestre'), medida.get('tinta'), escala_x(camada), escala_y(camada)
    if isinstance(tm, dict) and isinstance(tj, dict) and sx is not None and sy is not None:
        nx0 = x0 + (float(tj['esq']) - float(tm['esq'])) * sx
        nx1 = x1 + (float(tj['dir']) - float(tm['dir'])) * sx
        ny0 = y0 + (float(tm['sobe']) - float(tj['sobe'])) * sy
        ny1 = y0 + h + (float(tj['desce']) - float(tm['desce'])) * sy
        return [nx0, ny0, nx1, max(ny1, ny0 + 1.0)]  # numero-neutro: altura minima de um px
    fator = (x1 - x0) / float(medida['largura_texto_mestre'])
    w = float(medida['largura_texto']) * fator
    if just.startswith('CENTER'):
        cx = (x0 + x1) / 2.0  # numero-neutro: centro
        nx0, nx1 = cx - w / 2.0, cx + w / 2.0  # numero-neutro: metade para cada lado
    elif just.startswith('RIGHT'):
        nx0, nx1 = x1 - w, x1
    else:
        nx0, nx1 = x0, x0 + w
    return [nx0, y0, nx1, y0 + h]


def linhas_do_texto(camada):
    return len(posicoes_de_quebra(camada)) + 1


# ------------------------------------------------------------------ Linhas do DA no texto editado (0.9.4)
def linhas_editadas(texto, item=None):
    """As linhas do texto editado pelo DA como o render as desenha: as do texto (Enter) ou, com a quebra da familia
    (item: {'aprovadas', 'inseridas'}, o item de quebras.familia do elemento), as de linhas_do_editado. Nunca ha
    quebra na largura da caixa."""
    if item is not None:
        return linhas_do_editado(texto, item.get('aprovadas') or (), item.get('inseridas') or ())
    return normalizar_editado(texto).split('\n')


def chave_editado(layer_id, linhas, justificacao=None):
    """A chave da medida do texto editado (as linhas do DA na camada), separada das chaves de chave(). Com o
    alinhamento do DA (0.12.0), a justificacao nova entra na chave: as mesmas linhas em outro alinhamento sao outra
    medida."""
    import hashlib
    sha = hashlib.sha256('\n'.join(linhas).encode('utf-8')).hexdigest()
    base = 'ed:%d:%s' % (int(layer_id), sha)
    return base if justificacao is None else '%s:%s' % (base, justificacao)


def _trecho_e_paragrafo(camada):
    from vapt.render import texto as rt
    t = camada.get('texto') or {}
    r0 = next((r for r in t.get('runs') or [] if r.get('tem_tinta')), None)
    if r0 is None:
        return None, None
    return r0, rt._paragrafo_de(t.get('paragrafos') or [], r0['inicio'])


# os campos do run que nao sao estilo: a posicao, o texto e o que sai do texto; o kerning manual era de um par do
# texto antigo e sai do texto editado
_FORA_DO_ESTILO = ('inicio', 'fim', 'texto', 'tem_tinta', 'tem_caractere_visivel', 'kerning')


def _estilo(run):
    return {k: v for k, v in run.items() if k not in _FORA_DO_ESTILO}


def _base_do_kv(runs_kv):
    """[(caractere, indice do run)] do texto do KV pelos runs (o caractere k do run r fica na posicao r['inicio'] + k),
    com as quebras gravadas (U+000D, U+000A, U+0003) como LF e sem as do fim (elas nao abrem linha)."""
    por_pos = {}
    for i, r in enumerate(runs_kv):
        for k, ch in enumerate(r.get('texto') or ''):
            por_pos[int(r.get('inicio', 0)) + k] = ('\n' if ch in casamento.CONTROLES_DE_QUEBRA else ch, i)
    base = [por_pos[p] for p in sorted(por_pos)]
    while base and base[-1][0] == '\n':
        base.pop()
    return base


def _no_mesmo_papel(ch_kv, i, ch_novo, com_tinta):
    """O run i do caractere do KV para o caractere do texto novo na mesma posicao, ou None (herda o vizinho) quando o
    run nao tem tinta e o caractere mudou de papel (a quebra que virou espaco, o espaco que virou quebra): o run sem
    tinta guarda o estilo de um espaco ou de uma quebra, que so vale no mesmo papel."""
    return i if com_tinta is None or i in com_tinta or ch_kv == ch_novo else None


def _donos_por_palavra(base, novo, r0, com_tinta=None):
    """O indice do run de origem de cada caractere das palavras do texto novo (None nos separadores, menos o vao entre
    duas palavras pareadas seguidas igual ao do KV, que fica com os runs do KV), pela regra R3 (com_tinta: os indices
    dos runs com tinta; sem ele, todos contam como com tinta):
    as palavras (\\S+) do KV e as do texto novo alinhadas por difflib. A palavra igual fica caractere a caractere com o
    run de origem; a trocada (bloco replace) herda a de mesma ordem no bloco antigo (a ultima, quando sobram novas),
    pelo primeiro caractere com tinta dela; a inserida herda a palavra a esquerda na mesma linha, no comeco da linha a
    da direita, e a linha nova inteira o ultimo caractere antes dela (sem nenhum, r0). A apagada some. A insercao olha
    a linha: as linhas tem de ser as finais, com a quebra da familia, em toda camada (palco, medida e render)."""
    import difflib
    import re
    texto_base = ''.join(ch for ch, _i in base)
    pb = [(m.start(), m.end()) for m in re.finditer(r'\S+', texto_base)]
    pn = [(m.start(), m.end()) for m in re.finditer(r'\S+', novo)]
    donos = [None] * len(novo)
    inseridas = []
    par = {}  # {palavra nova: palavra do KV} no bloco equal e no replace de mesmo tamanho
    sm = difflib.SequenceMatcher(None, [texto_base[a:b] for a, b in pb], [novo[a:b] for a, b in pn], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
            par.update((j1 + m, i1 + m) for m in range(j2 - j1))
        if tag == 'equal':
            for m in range(i2 - i1):
                a, _b = pb[i1 + m]
                c, d = pn[j1 + m]
                for k in range(d - c):
                    donos[c + k] = base[a + k][1]
        elif tag == 'replace':
            for m in range(j2 - j1):
                a, b = pb[min(i1 + m, i2 - 1)]
                velha = base[a:b]
                dono = next((i for ch, i in velha if casamento.tem_tinta(ch)), velha[0][1])
                c, d = pn[j1 + m]
                donos[c:d] = [dono] * (d - c)
        elif tag == 'insert':
            inseridas.extend(range(j1, j2))
    # o vao entre duas palavras pareadas seguidas, igual ao do KV (' ' e quebra contando como o mesmo), fica caractere
    # a caractere com o run do KV: a quebra de uma linha que o DA nao tocou guarda o run dela (e a entrelinha). O vao so
    # de quebras nos dois textos, com mais ou menos linhas vazias, alinha a primeira com a primeira, a ultima com a
    # ultima e as do meio com a do meio do KV: o respiro entre paragrafos fica quando o DA poe ou tira uma linha vazia.
    # O vao antes da primeira palavra (as linhas vazias do comeco) conta como pareado quando a primeira palavra nova
    # pareia com a primeira do KV
    vaos = [(0, pb[0][0], 0, pn[0][0])] if pb and pn and par.get(0) == 0 else []
    vaos += [(pb[par[j] - 1][1], pb[par[j]][0], pn[j - 1][1], pn[j][0]) for j in range(1, len(pn))
             if par.get(j) is not None and par.get(j - 1) == par[j] - 1]
    for a, b, c, d in vaos:
        vb, vn = texto_base[a:b], novo[c:d]
        if vb.replace('\n', ' ') == vn.replace('\n', ' '):
            donos[c:d] = [_no_mesmo_papel(base[a + k][0], base[a + k][1], vn[k], com_tinta) for k in range(d - c)]
        elif set(vb) == {'\n'} and set(vn) == {'\n'}:
            kq = [base[a + k][1] for k in range(b - a)]
            meio = (kq[1:-1] or kq[-1:])[len(kq[1:-1] or kq[-1:]) // 2]
            donos[c:d] = [kq[0] if k == 0 else kq[-1] if k == d - c - 1 else meio for k in range(d - c)]
    linha = [novo.count('\n', 0, c) for c, _d in pn]
    for j in inseridas:
        c, d = pn[j]
        dono = None
        if j > 0 and linha[j - 1] == linha[j]:
            dono = donos[pn[j - 1][1] - 1]
        if dono is None:
            dono = next((donos[pn[k][0]] for k in range(j + 1, len(pn))
                         if linha[k] == linha[j] and donos[pn[k][0]] is not None), None)
        if dono is None:
            dono = next((donos[k] for k in range(c - 1, -1, -1) if donos[k] is not None), r0)
        donos[c:d] = [dono] * (d - c)
    return donos


def runs_do_editado(runs_kv, linhas, separador='\r'):
    """Os trechos do texto editado pelo DA (linhas: as linhas finais, ja com a quebra da familia; linhas_editadas)
    sobre os trechos do KV (runs_kv: os runs do laudo, ou os do contrato do render, com inicio e texto), pela regra R3:
    cada caractere do texto novo herda o estilo de um run do KV, e o estilo depende so do KV e das linhas (a chave
    chave_editado continua completa). O separador ' ' e a quebra contam como o mesmo nos dois textos:
      - so a quebra mudou (o texto igual ao do KV trocando ' ' e quebra): cada caractere fica com o run do caractere
        de mesma posicao, espacos inclusive;
      - senao, por palavra (_donos_por_palavra), e o separador herda o caractere a esquerda (no comeco da linha ou do
        texto, o da direita); o vao entre duas palavras pareadas seguidas (iguais, ou trocadas uma a uma) que e igual
        ao do KV fica com os runs do KV, para a quebra de uma linha nao tocada guardar a entrelinha dela; o vao so de
        quebras, com mais ou menos linhas vazias, alinha as quebras (a primeira, a ultima e a do meio do KV).
    A palavra inserida e o separador olham a linha: o palco, a medida, o render e a conferencia da fonte passam sempre
    as linhas finais (linhas_editadas com o item da quebra da familia), para baterem. O espaco ou a quebra de um run
    sem tinta guarda o run so no mesmo papel (_no_mesmo_papel): a quebra que continua quebra fica com o estilo dela (o
    respiro entre paragrafos, o CR de corpo maior: a entrelinha do KV), e a quebra que vira espaco (ou o contrario)
    herda o vizinho, para nao levar o estilo do run sem tinta (o CR que guardou a fonte de um texto apagado) para a
    linha. A regra nao olha a cor, que o laudo e o contrato do render guardam de jeitos diferentes. O texto igual ao do
    KV sai com os runs do KV.
    Devolve os runs no texto novo ('separador'.join(linhas): CR como o Photoshop grava, na pagina de medida; o render
    usa LF): cada um com os campos do run de origem, inicio, fim e texto no texto novo, kerning None (o kerning manual
    era de um par do texto antigo) e tem_tinta recalculado; os vizinhos de estilo identico (todo campo fora
    _FORA_DO_ESTILO) viram um. O KV de um run so da um run so, com os campos dele, como antes da R3.
    A cor de cada run sai do estilo, por isso ela tem de ser campo do run: no laudo ela e (cor_hex, cor_valores); no
    contrato do render, onde fica fora do run (cores_por_trecho[str(inicio)]), o chamador poe a cor num campo do run
    antes (por exemplo 'cor') e tira depois, com cores_por_trecho[str(novo inicio)] = a cor do run novo. Sem o campo,
    dois runs que so mudam de cor seriam juntados. None sem run com tinta no KV."""
    r0 = next((i for i, r in enumerate(runs_kv or ()) if r.get('tem_tinta')), None)
    if r0 is None:
        return None
    base = _base_do_kv(runs_kv)
    novo = '\n'.join(linhas)
    com_tinta = {i for i, r in enumerate(runs_kv) if r.get('tem_tinta')}
    if ''.join(ch for ch, _i in base).replace('\n', ' ') == novo.replace('\n', ' '):
        donos = [_no_mesmo_papel(ch, i, novo[k], com_tinta) for k, (ch, i) in enumerate(base)]
    else:
        donos = _donos_por_palavra(base, novo, r0, com_tinta)
    for k in range(1, len(novo)):
        if donos[k] is None and novo[k - 1] != '\n':
            donos[k] = donos[k - 1]
    for k in range(len(novo) - 2, -1, -1):
        if donos[k] is None:
            donos[k] = donos[k + 1]
    donos = [r0 if d is None else d for d in donos]
    s = novo.replace('\n', separador)
    saida = []
    for k, dono in enumerate(donos):
        if saida and _estilo(runs_kv[dono]) == _estilo(saida[-1]):
            saida[-1]['fim'] = k + 1
            continue
        saida.append(dict(runs_kv[dono], inicio=k, fim=k + 1))
    if not saida:
        saida.append(dict(runs_kv[r0], inicio=0, fim=0))
    for r in saida:
        r.update(texto=s[r['inicio']:r['fim']], kerning=None)
        r['tem_tinta'] = any(casamento.tem_tinta(ch) for ch in r['texto'])
    return saida


def camada_do_editado(camada, linhas):
    """Copia da camada de texto do laudo com o texto editado nas linhas do DA, nos trechos da regra R3
    (runs_do_editado: cada caractere com o estilo de um trecho do KV, sem kerning manual), no paragrafo do primeiro
    trecho com tinta (como vapt.render.derivado.texto_editado_na_entrada). Para a pagina de medida e para a conta da
    caixa (caixa_do_editado). None sem trecho com tinta."""
    import copy
    r0, par = _trecho_e_paragrafo(camada)
    if r0 is None:
        return None
    c = copy.deepcopy(camada)
    s = '\r'.join(linhas)
    t = c.setdefault('texto', {})
    t['conteudo'] = s
    t['runs'] = runs_do_editado(t.get('runs') or [], linhas)
    t['paragrafos'] = [dict(par, inicio=0, fim=len(s) + 1)] if par else []
    return c


def caixa_do_editado(camada_editada, tinta, faces_por_ps):
    """A caixa da tinta do texto editado no espaco do documento (a da camada no KV), com as linhas do DA e o mesmo
    corpo, ou None. tinta: {'esq', 'dir', 'sobe', 'desce'} do bloco medido no Chromium (fontes.medicao.tinta_do_bloco:
    x a partir da ancora da linha, subida da primeira linha e descida da ultima). A ancora e a do render
    (render.texto.origem_das_linhas): a origem da matriz no texto de ponto, a borda ou o meio da caixa de paragrafo,
    com a primeira linha de base no topo dela mais a ascendente. As linhas de base descem uma entrelinha por linha
    (render.texto._entrelinha). Os quatro cantos passam pela matriz do texto."""
    from vapt.render import texto as rt
    t = camada_editada.get('texto') or {}
    if not isinstance(tinta, dict) or not t.get('runs') or not t.get('matriz'):
        return None
    linhas = rt.linhas_da_camada(t)
    cheias = [n for n, ln in enumerate(linhas) if ln['pedacos']]
    if not cheias:
        return None
    ancoras, y0 = rt.origem_das_linhas(t, linhas, faces_por_ps or {})
    just = linhas[cheias[0]]['just']
    x = ancoras[rt.ANCORA.get(just, 'start')]
    bases = [y0]
    for ln in linhas[1:]:
        bases.append(bases[-1] + ln['entrelinha'])
    u0, u1 = x + float(tinta['esq']), x + float(tinta['dir'])
    v0, v1 = bases[cheias[0]] - float(tinta['sobe']), bases[cheias[-1]] + float(tinta['desce'])
    xx, xy, yx, yy, tx, ty = (float(v) for v in t['matriz'][:6])  # numero-neutro: os seis termos da matriz
    pts = [(xx * u + yx * v + tx, xy * u + yy * v + ty) for u in (u0, u1) for v in (v0, v1)]
    return [min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)]
