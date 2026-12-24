# -*- coding: utf-8 -*-
"""A geometria da edicao do DA: as edicoes da familia levadas as caixas de cada formato.

As funcoes daqui so leem as edicoes, as caixas, os limites e a classe da funcao de cada elemento. Nao leem job,
tela nem rascunho, e nao falam com o DA.
A previa da tela (vapt.tela.edicao) e o "Salvar e seguir" (vapt.derivacao.proposta) chamam a mesma conta, para a
previa ser o Salvar.

Cada caixa e [x0, y0, x1, y1] em px do formato W x H. As edicoes guardam o deslocamento e o ponto fixo em fracao do
lado da peca, e cada membro da familia as recebe em proporcao ao formato dele."""
import math

from vapt import limites
from vapt.layout import transformacao as transf
from vapt.vocabulario import funcoes_de_camada as vf

ACOES_DO_GRUPO = ('mover', 'escalar', 'alinhar')  # M7b, D1 e D2: as acoes que levam a lista do grupo
# M7b, D2: o alinhamento no quadro do membro. alvo: (eixo, linha da caixa que encosta na mesma linha do quadro)
ALVOS = {'margem_esquerda': ('x', 'esquerda'), 'centro_horizontal': ('x', 'centro'), 'margem_direita': ('x', 'direita'),
         'topo': ('y', 'topo'), 'centro_vertical': ('y', 'meio'), 'base': ('y', 'base')}
# as linhas de alinhamento de uma caixa [x0, y0, x1, y1]: (nome para o DA, indice, indice do outro lado para o centro)
LINHAS = {'x': (('esquerda', 0, None), ('centro', 0, 2), ('direita', 2, None)),  # numero-neutro: indices da caixa
          'y': (('topo', 1, None), ('meio', 1, 3), ('base', 3, None))}  # numero-neutro: indices da caixa
METADE = 0.5  # numero-neutro: o meio da caixa
IGUAL = 1e-6  # numero-neutro: folga numerica de duas linhas que ja estao no mesmo valor
# a folga relativa do tamanho nos limites: a pagina grava o fator em 6 casas (fracao), e a conta de varios fatores
# arredondados pode passar do limite por menos que isto
FOLGA_ESCALA = 1e-4  # numero-neutro: arredondamento das 6 casas da fracao do fator
# decisao 215: a copia do layout de outra familia
TOL_COPIA = 1e-3  # numero-neutro: px, a conferencia da copia (as 10 casas da fracao, ampliadas pela ida a mestre)
# decisao 222: quem pode achatar ou esticar (motivo_do_esticar). A marca da decisao 1 do Duda; o icone de CTA tambem
# nao estica (emenda do Duda). A marca sao as funcoes da classe marca do dono (vapt.vocabulario), menos o icone, na
# ordem dos botoes
FUNCOES_DO_ICONE = ('icone_de_cta',)
FUNCOES_DA_MARCA = tuple(f for f in vf.IDS if vf.CLASSE[f] == 'marca' and f not in FUNCOES_DO_ICONE)
CLASSES_QUE_ESTICAM = ('base',)
CLASSES_SEM_DESENHO = ('global', 'fora')  # ajuste_global e estrutura entram como membro de bloco e nao contam
# os motivos de motivo_do_esticar. A tela da a frase de cada um
ESTICAR_MARCA = 'marca'
ESTICAR_ICONE = 'icone'
ESTICAR_TEXTO = 'texto'
ESTICAR_SEM_FUNCAO = 'sem_funcao'
ESTICAR_OUTRO = 'outro'


def tolerancia(W, H):
    """A tolerancia da intencao de alinhamento, em px da peca W x H (proporcional ao lado maior)."""
    return float(limites.valor('derivacao.alinhamento_intencao_tolerancia')) * max(float(W), float(H))


def _linha(c, eixo, nome):
    for n, i, j in LINHAS[eixo]:
        if n == nome:
            return c[i] if j is None else (c[i] + c[j]) * METADE
    raise KeyError(nome)


def _deslocar(c, eixo, d):
    if eixo == 'x':
        return [c[0] + d, c[1], c[2] + d, c[3]]
    return [c[0], c[1] + d, c[2], c[3] + d]


# ------------------------------------------------------------------ as edicoes em proporcao
def membros(ed):
    """Os elementos que a edicao mexe: a lista do grupo (elementos, M7b, D1) ou o elemento so."""
    if ed['acao'] in ACOES_DO_GRUPO and ed.get('elementos'):
        return list(ed['elementos'])
    return [ed['elemento']]


def grupos(edicoes):
    """Os grupos que ficam depois das edicoes (M7b, D1): os elementos que andaram juntos na ultima edicao de mover ou
    escalar de cada um, na ordem da lista dela. O elemento mexido sozinho depois sai do grupo, o apagado tambem, e o
    grupo de um elemento so deixa de ser grupo. Vale igual em todo formato (so le as edicoes)."""
    ultima, apagados = {}, set()
    for n, ed in enumerate(edicoes):
        if ed['acao'] == 'apagar':
            apagados.add(ed['elemento'])
            ultima.pop(ed['elemento'], None)
        elif ed['acao'] in ACOES_DO_GRUPO:
            for eid in membros(ed):
                if eid not in apagados:
                    ultima[eid] = (n, membros(ed).index(eid))
    por_edicao = {}
    for eid, (n, i) in ultima.items():
        por_edicao.setdefault(n, []).append((i, eid))
    return [[eid for _i, eid in sorted(v)] for _n, v in sorted(por_edicao.items()) if len(v) > 1]


def limites_da_escala():
    """(menor, maior) tamanho que o DA da a um elemento (M7b, D3), em fator sobre o tamanho antes das edicoes."""
    return float(limites.valor('tela.escala_min')), float(limites.valor('tela.escala_max'))


def escalas(edicoes):
    """O tamanho de cada elemento escalado pelo DA (M7b, D3): {id: produto dos fatores das edicoes de escalar que o
    levam, sozinho ou no grupo}, sobre o tamanho antes das edicoes. O elemento sem escalar fica de fora (1, 100%), e o
    apagado sai. A caixa copiada de outra familia (215) volta o elemento a 1: o 100% passa a ser o tamanho copiado.
    Vale igual em todo formato (so le as edicoes)."""
    tamanho = {}
    for ed in edicoes:
        if ed['acao'] in ('apagar', 'caixa'):
            tamanho.pop(ed['elemento'], None)
        elif ed['acao'] == 'escalar':
            for eid in membros(ed):
                tamanho[eid] = tamanho.get(eid, 1.0) * float(ed['fator'])
    return tamanho


def _passos(edicoes):
    """{id: [tamanho depois de cada edicao de escalar que o leva]} (escalas, passo a passo); o apagado e o da caixa
    copiada (215) recomecam."""
    passos, tamanho = {}, {}
    for ed in edicoes:
        if ed['acao'] in ('apagar', 'caixa'):
            tamanho.pop(ed['elemento'], None)
        elif ed['acao'] == 'escalar':
            for eid in membros(ed):
                tamanho[eid] = tamanho.get(eid, 1.0) * float(ed['fator'])
                passos.setdefault(eid, []).append(tamanho[eid])
    return passos


def escalas_xy(edicoes):
    """{id: (sx, sy)}: o tamanho de cada eixo (largura, altura) do elemento sobre o tamanho antes das edicoes (decisao
    222). escalar multiplica os dois eixos pelo fator, esticar cada um pelo seu; apagar e caixa (215) voltam a (1, 1)
    e tiram o elemento. So os elementos com escalar ou esticar. Sem esticar, sx e sy sao o mesmo produto de escalas,
    na mesma ordem."""
    tamanho = {}
    for ed in edicoes:
        if ed['acao'] in ('apagar', 'caixa'):
            tamanho.pop(ed['elemento'], None)
        elif ed['acao'] == 'escalar':
            f = float(ed['fator'])
            for eid in membros(ed):
                sx, sy = tamanho.get(eid, (1.0, 1.0))
                tamanho[eid] = (sx * f, sy * f)
        elif ed['acao'] == 'esticar':
            sx, sy = tamanho.get(ed['elemento'], (1.0, 1.0))
            tamanho[ed['elemento']] = (sx * float(ed['fator_x']), sy * float(ed['fator_y']))
    return tamanho


def _passos_xy(edicoes):
    """{id: [(sx, sy) depois de cada escalar ou esticar que o leva]} (escalas_xy, passo a passo); o apagado e o da
    caixa copiada (215) recomecam."""
    passos, tamanho = {}, {}
    for ed in edicoes:
        if ed['acao'] in ('apagar', 'caixa'):
            tamanho.pop(ed['elemento'], None)
        elif ed['acao'] in ('escalar', 'esticar'):
            for eid in membros(ed):
                sx, sy = tamanho.get(eid, (1.0, 1.0))
                if ed['acao'] == 'escalar':
                    f = float(ed['fator'])
                    tamanho[eid] = (sx * f, sy * f)
                else:
                    tamanho[eid] = (sx * float(ed['fator_x']), sy * float(ed['fator_y']))
                passos.setdefault(eid, []).append(tamanho[eid])
    return passos


def esticados(edicoes):
    """Os ids, em ordem, cujo tamanho vai por eixo (decisao 222): os elementos em que a ultima edicao de esticar,
    caixa ou apagar e um esticar ou uma caixa com esticado. escalar nao muda nada; apagar e caixa sem esticado tiram."""
    vale = {}
    for ed in edicoes:
        acao = ed['acao']
        if acao == 'esticar':
            vale[ed['elemento']] = True
        elif acao == 'caixa':
            vale[ed['elemento']] = bool(ed.get('esticado'))
        elif acao == 'apagar':
            vale[ed['elemento']] = False
    return sorted(k for k, v in vale.items() if v)


def escala_fora(edicoes, antes=None):
    """Os elementos, ordenados pelo id, cujo tamanho depois das edicoes passa dos limites da escala (M7b, D3), com a
    folga do arredondamento (FOLGA_ESCALA). antes: as edicoes gravadas da mesma familia (revisao 1 da fase D). O
    tamanho que elas ja tinham fora dos limites (o rascunho da tela de antes do D3, sem o limite acumulado) passa,
    enquanto o novo nao for para mais longe do mesmo limite: o job nunca trava, e o DA conserta pela tela. Conta o
    tamanho final, para o conserto que sai de fora dos limites passar. Revisao 2 da fase D: em nenhum passo o tamanho
    sai do teto, os limites esticados pela razao entre eles (de escala_min ao quadrado sobre escala_max a escala_max ao
    quadrado sobre escala_min), nem com o rascunho gravado: o par forjado que se cancela no fim (1e308 e 1e-308) levaria
    a caixa a infinito ou a um ponto, e a previa e a derivacao quebrariam. Decisao 222: cada eixo (largura e altura,
    escalas_xy) e conferido pela mesma regra; o elemento entra uma vez so quando qualquer eixo falha. Sem esticar, os
    dois eixos sao o tamanho de antes, e o resultado e o mesmo."""
    menor, maior = limites_da_escala()
    baixo, alto = menor * (1 - FOLGA_ESCALA), maior * (1 + FOLGA_ESCALA)
    piso, teto = baixo * menor / maior, alto * maior / menor
    velho = escalas_xy(antes or [])
    passos = _passos_xy(edicoes)

    def eixo_fora(eid, i, s):
        if not all(math.isfinite(p[i]) and piso <= p[i] <= teto for p in passos.get(eid, ())):
            return True
        if baixo <= s <= alto:
            return False
        v = velho.get(eid)
        v = None if v is None else v[i]
        if v is not None and ((s < baixo and v < baixo and s >= v * (1 - FOLGA_ESCALA)) or
                              (s > alto and v > alto and s <= v * (1 + FOLGA_ESCALA))):
            return False  # ja estava gravado fora do limite, e nao foi para mais longe
        return True

    fora = []
    for eid, par in escalas_xy(edicoes).items():
        if any(eixo_fora(eid, i, s) for i, s in enumerate(par)):
            fora.append(eid)
    return sorted(fora)


def ids_conferem(edicoes, ids):
    """As edicoes citam so elementos que existem (ids, os do KV que a tela mostra), e o grupo (M7b, D1) comeca pelo
    elemento da edicao. A previa e o rascunho conferem igual (revisao 1 da fase D): o rascunho nunca guarda a edicao
    que a previa recusa. ids None: so a ordem do grupo."""
    for e in edicoes:
        lista = e.get('elementos')
        if lista is not None and lista[0] != e['elemento']:
            return False
        if ids is not None and not ({e['elemento']} | set(lista or ())) <= set(ids):
            return False
    return True


def intencoes(edicoes):
    """Os alinhamentos no quadro que ficam valendo depois das edicoes (M7b, D2), na ordem delas: [{'elementos',
    'eixo', 'alvo', 'referencia'}]. A ultima edicao vence: o elemento movido naquele eixo, escalado ou apagado depois
    sai da intencao (a caixa copiada de outra familia, 215, tambem), e o alinhamento novo no mesmo eixo vale sobre o
    de antes. Vale igual em todo formato (so le as
    edicoes); a derivacao a segura contra a intencao de alinhamento (168) e a firma de novo no layout (firmar).
    Revisao 0.9.5 (o que o DA nao mexeu fica parado): quando um membro sai do alinhamento de um grupo, o grupo inteiro
    sai daquele eixo. Senao o firmar recalcularia a linha so com quem sobrou e levaria um elemento que o DA nao tocou."""
    vale = {}

    def tirar(eid, eixo):
        n = vale.pop((eid, eixo), None)
        if n is None:
            return
        for chave in [c for c, m in vale.items() if m == n and c[1] == eixo]:
            vale.pop(chave)

    for n, ed in enumerate(edicoes):
        acao = ed['acao']
        if acao == 'alinhar':
            eixo = ALVOS[ed['alvo']][0]
            for eid in membros(ed):
                tirar(eid, eixo)
                vale[(eid, eixo)] = n
        elif acao == 'mover':
            for eid in membros(ed):
                for eixo, d in (('x', ed['dx']), ('y', ed['dy'])):
                    if float(d):
                        tirar(eid, eixo)
        elif acao in ('escalar', 'apagar', 'caixa'):
            for eid in membros(ed):
                for eixo in ('x', 'y'):
                    tirar(eid, eixo)
        elif acao == 'esticar':
            # decisao 222: so o eixo que mudou sai; no outro a caixa nao andou, e o alinhamento no quadro fica
            for eixo, f in (('x', ed['fator_x']), ('y', ed['fator_y'])):
                if abs(float(f) - 1) > IGUAL:
                    tirar(ed['elemento'], eixo)
    por_edicao = {}
    for (eid, _eixo), n in vale.items():
        por_edicao.setdefault(n, set()).add(eid)
    saida = []
    for n in sorted(por_edicao):
        ed = edicoes[n]
        saida.append({'elementos': [k for k in membros(ed) if k in por_edicao[n]], 'eixo': ALVOS[ed['alvo']][0],
                      'alvo': ed['alvo'], 'referencia': ed['referencia']})
    return saida


def vistas(caixas, visivel=None, editados=()):
    """As caixas como o DA as ve (0.9.6; decisao 196): o elemento com texto editado (editados) fica com a caixa das
    linhas dele, a tinta medida em volta da ancora (visivel(id, caixa) -> caixa visivel, ou None sem a medida). A
    caixa de geometria (a que da a escala) continua nas caixas; alinhar, o ponto fixo do Tamanho, o encaixe e a
    conferencia usam esta. Sem visivel, as proprias caixas."""
    if visivel is None or not editados:
        return caixas
    saida = dict(caixas)
    for k in editados:
        if k in caixas:
            v = visivel(k, caixas[k])
            if v is not None:
                saida[k] = [float(x) for x in v]
    return saida


def firmar(caixas, intencoes_, quadros, W, H, borda=(), visivel=None, editados=()):
    """Os alinhamentos no quadro (intencoes) de novo, no layout de cada membro depois das edicoes (M7b, D2): cada
    intencao leva os elementos dela que o formato tem, juntos, ate a linha do quadro do membro; nada tira o bloco do
    lugar que o DA pediu. A linha do grupo e a de caixa_da_linha (borda: {(id, lado)} do asset cortado na borda do
    KV), sobre a caixa que o DA ve (vistas, 0.9.6). Devolve (caixas, no_quadro [{'elementos', 'eixo', 'alvo',
    'referencia', 'valor'}])."""
    caixas = {k: list(v) for k, v in caixas.items()}
    feitos = []
    for i in intencoes_:
        ids = [k for k in i['elementos'] if k in caixas]
        if not ids:
            continue
        q = quadro_da_referencia(quadros, i['referencia'], W, H)
        eixo, d, valor = no_quadro(caixa_da_linha(vistas(caixas, visivel, editados), ids, i['alvo'], W, H, borda),
                                   i['alvo'], q)
        if abs(d) > IGUAL:
            for k in ids:
                caixas[k] = _deslocar(caixas[k], eixo, d)
        feitos.append({'elementos': ids, 'eixo': eixo, 'alvo': i['alvo'], 'referencia': i['referencia'],
                       'valor': round(valor, 4)})  # numero-neutro: casas do px
    return caixas, feitos


def _uniao(cs):
    return [min(c[0] for c in cs), min(c[1] for c in cs), max(c[2] for c in cs), max(c[3] for c in cs)]


LADO_DO_ALVO = {'esquerda': 'esq', 'topo': 'topo', 'direita': 'dir', 'base': 'base'}


def caixa_da_linha(caixas, ids, alvo, W, H, borda=()):
    """A caixa que da a linha do grupo no alinhamento no quadro (revisao 1 da fase D do M7b). No alvo de borda (as
    margens, o topo e a base), o elemento preso a borda da peca daquele lado fica fora da conta e anda junto: o que
    passa da borda agora (o que sangra) e o que tem o asset cortado naquela borda do KV (borda: {(id, lado)}). Assim o
    packshot vai para a base pela linha dos produtos, e o circulo de tras continua passando da borda. Com todos presos
    a borda, e no centro, conta o grupo inteiro. Revisao 2 da fase D: o elemento que so encosta na borda (o que o
    alinhamento acabou de levar ate ela, quando a linha do quadro e a propria borda da peca) continua na conta; senao
    o segundo clique, ou o alinhamento firmado no layout do membro, levaria o grupo para fora da peca."""
    _eixo, nome = ALVOS[alvo]
    lado = LADO_DO_ALVO.get(nome)
    cs = [caixas[k] for k in ids]
    if lado is None:
        return _uniao(cs)
    passa = {'esq': lambda c: c[0] < -IGUAL, 'topo': lambda c: c[1] < -IGUAL, 'dir': lambda c: c[2] > float(W) + IGUAL,
             'base': lambda c: c[3] > float(H) + IGUAL}[lado]
    dentro = [caixas[k] for k in ids if not passa(caixas[k]) and (k, lado) not in borda]
    return _uniao(dentro or cs)


def quadro_da_referencia(quadros, referencia, W, H):
    """O quadro do membro para o alinhamento (M7b, D2): a margem ou a area segura dele; sem quadros, a peca inteira."""
    q = (quadros or {}).get(referencia)
    return [float(v) for v in q] if q else [0.0, 0.0, float(W), float(H)]


def no_quadro(u, alvo, quadro):
    """(eixo, deslocamento, valor) que leva a linha do alvo da caixa u a mesma linha do quadro (M7b, D2)."""
    eixo, nome = ALVOS[alvo]
    valor = _linha(quadro, eixo, nome)
    return eixo, valor - _linha(u, eixo, nome), valor


def caixa_copiada(ed, W, H, mestre_caixa=None):
    """A caixa de geometria [x0, y0, x1, y1] em px do formato W x H de uma edicao 'caixa' (decisao 215). A edicao
    guarda a caixa em fracao (caixa) e a caixa do elemento na mestre de onde ela saiu (doc): as duas dao a
    transformacao do elemento (a escala s pela regra de galeria._escalas e o ponto do documento no canto). Com a
    mestre de agora (mestre_caixa) diferente da doc (a quebra de linha mudou a caixa do texto), a caixa vai a ela pela
    mesma transformacao: o mesmo s e o mesmo ponto do documento, entao o texto fica do mesmo corpo e no mesmo lugar, e
    a caixa cresce ou encolhe com as linhas. Sem mestre_caixa, ou com a mesma, a propria caixa. Decisao 222: com
    esticado (o elemento estava esticado na familia de origem), a ida a mestre de agora vai por eixo, sx na largura e
    sy na altura (_eixos_da_caixa)."""
    W, H = float(W), float(H)
    f = [float(v) for v in ed['caixa']]
    c = [f[0] * W, f[1] * H, f[2] * W, f[3] * H]
    if mestre_caixa is None:
        return c
    d, m = [float(v) for v in ed['doc']], [float(v) for v in mestre_caixa]
    if all(abs(a - b) <= IGUAL for a, b in zip(m, d)):
        return c
    if ed.get('esticado'):
        sx, sy = _eixos_da_caixa(c, d)
        return transf.levar_caixa(sx, sy, d, c, m)
    s = transf.escala_da_caixa(c, d)
    return transf.levar_caixa(s, s, d, c, m)


def _eixos_da_caixa(c, m):
    """(sx, sy) da caixa c sobre a caixa m (decisao 222): a largura sobre a largura e a altura sobre a altura. O lado
    zero usa o outro eixo, e sem os dois vale (1, 1)."""
    return transf.eixos_da_caixa(c, m)


def caixas_de(edicoes):
    """As edicoes 'caixa' (decisao 215), na ordem."""
    return [e for e in edicoes or () if e.get('acao') == 'caixa']


def copiados(edicoes):
    """{id: a ultima edicao 'caixa' do elemento} (decisao 215), sem o elemento apagado depois dela."""
    saida = {}
    for e in edicoes or ():
        if e['acao'] == 'caixa':
            saida[e['elemento']] = e
        elif e['acao'] == 'apagar':
            saida.pop(e['elemento'], None)
    return saida


def copiados_do_da(edicoes):
    """Os ids, em ordem, dos elementos copiados (copiados) que eram decisao do DA na familia de origem (do_da)."""
    return sorted(k for k, e in copiados(edicoes).items() if e.get('do_da'))


def fundo_copiado(edicoes):
    """A figura de fundo (n 202) do layout copiado de outra familia (decisao 215): None sem edicao 'caixa' (vale a
    regra da versao); senao a tupla dos ids copiados marcados fundo, que pode ser vazia."""
    if not caixas_de(edicoes):
        return None
    return tuple(sorted(k for k, e in copiados(edicoes).items() if e.get('fundo')))


def aplicar(caixas, edicoes, W, H, quadros=None, borda=(), visivel=None, editados=(), mestre_caixas=None):
    """As edicoes do DA no formato W x H. caixas: {id: [x0, y0, x1, y1]}. Mover anda dx x W e dy x H; escalar multiplica
    a caixa pelo fator em volta do ponto fixo (fx, fy, fracoes da caixa; o meio sem eles). No grupo (elementos, M7b,
    D1), todos andam igual, e o ponto fixo e a fracao da caixa que junta o grupo no formato (sem o elemento apagado nem
    o que o formato nao tem). Alinhar (M7b, D2) desloca o elemento, ou o grupo inteiro, no eixo do alvo, ate a linha da
    caixa que junta o grupo encostar na mesma linha do quadro do membro (quadros: {'margem', 'area_segura'}: caixas do
    formato; sem ele, a peca inteira); o tamanho nao muda. No alvo de borda, o elemento preso a borda da peca daquele
    lado fica fora da linha e anda junto (caixa_da_linha; borda: {(id, lado)} do asset cortado na borda do KV, revisao
    1 da fase D). Devolve (caixas, apagados, textos {id: texto}, mexidos na
    ordem, o ultimo por ultimo). visivel, editados (0.9.6): a linha do alinhar e o ponto fixo do escalar saem da caixa
    que o DA ve (vistas: o texto editado nas linhas dele); o deslocamento e o fator vao a caixa de geometria.
    A caixa copiada de outra familia (decisao 215) poe o elemento na caixa dela (caixa_copiada, com a caixa dele na
    mestre de agora: mestre_caixas {id: caixa}); nao e mexido, entao nada encaixa depois dela."""
    caixas = {k: [float(x) for x in v] for k, v in caixas.items()}
    apagados, textos, mexidos = [], {}, []
    editados = set(editados)
    for ed in edicoes:
        eid, acao = ed['elemento'], ed['acao']
        if acao == 'caixa':
            if eid in caixas and eid not in apagados:
                caixas[eid] = caixa_copiada(ed, W, H, (mestre_caixas or {}).get(eid))
            continue
        if acao in ('apagar', 'texto', 'alinhar_texto'):
            # 0.12.0: o alinhamento das linhas do texto nao mexe em caixa nenhuma (derivacao.quebras.alinhamento_
            # editado o le das edicoes)
            if eid not in caixas or eid in apagados:
                continue
            if acao == 'apagar':
                apagados.append(eid)
            elif acao == 'texto':
                textos[eid] = ed['texto']
                editados.add(eid)
            continue
        ids = [k for k in membros(ed) if k in caixas and k not in apagados]
        if not ids:
            continue
        if acao == 'mover':
            dx, dy = float(ed['dx']) * W, float(ed['dy']) * H
            for k in ids:
                c = caixas[k]
                caixas[k] = [c[0] + dx, c[1] + dy, c[2] + dx, c[3] + dy]
        elif acao == 'alinhar':
            q = quadro_da_referencia(quadros, ed['referencia'], W, H)
            vis = vistas(caixas, visivel, editados)
            eixo, d, _v = no_quadro(caixa_da_linha(vis, ids, ed['alvo'], W, H, borda), ed['alvo'], q)
            for k in ids:
                caixas[k] = _deslocar(caixas[k], eixo, d)
        elif acao == 'esticar':
            # decisao 222: um elemento so, cada eixo pelo seu fator, em volta do ponto fixo (fx=0 deixa a borda
            # esquerda parada; sem fx, fy, o meio), na caixa que o DA ve
            kx, ky = float(ed['fator_x']), float(ed['fator_y'])
            vis = vistas(caixas, visivel, editados)
            u = vis[ids[0]]
            px = u[0] + float(ed.get('fx', METADE)) * (u[2] - u[0])
            py = u[1] + float(ed.get('fy', METADE)) * (u[3] - u[1])
            c = caixas[ids[0]]
            caixas[ids[0]] = [px + (c[0] - px) * kx, py + (c[1] - py) * ky, px + (c[2] - px) * kx,
                              py + (c[3] - py) * ky]
        elif acao == 'escalar':
            f = float(ed['fator'])
            vis = vistas(caixas, visivel, editados)
            u = _uniao([vis[k] for k in ids])
            px = u[0] + float(ed.get('fx', METADE)) * (u[2] - u[0])
            py = u[1] + float(ed.get('fy', METADE)) * (u[3] - u[1])
            for k in ids:
                c = caixas[k]
                caixas[k] = [px + (c[0] - px) * f, py + (c[1] - py) * f, px + (c[2] - px) * f, py + (c[3] - py) * f]
        else:
            raise ValueError(acao)
        for k in ids:
            if k in mexidos:
                mexidos.remove(k)
            mexidos.append(k)
    for eid in apagados:
        caixas.pop(eid, None)
        textos.pop(eid, None)
        if eid in mexidos:
            mexidos.remove(eid)
    return caixas, apagados, textos, mexidos


def sangria_do_da(caixas, mexidos, W, H, tol, sem_sangria=()):
    """Os lados em que o DA deixou o elemento passar da borda da peca W x H (M7b, D4): {id: [lados, na ordem esq,
    topo, dir, base]} de cada elemento mexido (mover, escalar ou alinhar, sozinho ou no grupo) cuja caixa passa da
    borda por mais que tol. O quadro corta o que fica fora, e o lado vira sangria por decisao do DA. O texto e a marca
    (sem_sangria: os ids deles) nunca sangram: continuam dentro do quadro, como no KV. Revisao 2 da fase D: o elemento
    que fica inteiro fora da peca nao sangra (fora_da_peca): sangrar e passar uma parte pela borda, e o que some da
    peca pede ajuste. A derivacao passa tol pequeno (a folga numerica): o elemento que passa da borda por menos que a
    tolerancia do enquadramento tambem fica onde o DA o pos, com o lado marcado como sangria."""
    saida = {}
    fora = set(fora_da_peca(caixas, mexidos, W, H, tol))
    for k in mexidos:
        if k not in caixas or k in sem_sangria or k in fora:
            continue
        c = caixas[k]
        lados = [lado for lado, fora in (('esq', c[0] < -tol), ('topo', c[1] < -tol), ('dir', c[2] > W + tol),
                                         ('base', c[3] > H + tol)) if fora]
        if lados:
            saida[k] = lados
    return saida


def fora_da_peca(caixas, mexidos, W, H, tol):
    """Os elementos mexidos pelo DA, na ordem, que ficam inteiros fora da peca W x H (revisao 2 da fase D): nada da
    caixa aparece no quadro, a menos de tol. Nao e sangria: a conferencia pede ajuste e diz que, para tirar o elemento,
    o caminho e Apagar."""
    return [k for k in mexidos if k in caixas and (
        caixas[k][2] <= tol or caixas[k][3] <= tol or caixas[k][0] >= W - tol or caixas[k][1] >= H - tol)]


def normalizar(caixas, mexidos, W, H, kv_caixas=None, kv_tamanho=None, grupos=(), acompanham=None, presos=(),
               antes=None):
    """A intencao de alinhamento (decisoes-v1.md, 168, revista pela 185) depois de uma edicao: so o elemento que o DA
    acabou de mexer anda (mexidos: os elementos daquela edicao, o elemento so ou o grupo dele). Em cada eixo, o par
    que ja divide uma linha fica; senao, o mexido encaixa na linha mais perto de um vizinho abaixo da tolerancia, so
    com deslocamento (o tamanho nao muda), um encaixe por elemento e eixo. Nenhum outro elemento sai do lugar: nem o
    que o DA nao mexeu, nem o que ele mexeu antes. Duas passadas: primeiro os vizinhos com quem o mexido ja estava
    alinhado no KV (o mexido volta para a linha do outro), depois os outros, ja com as posicoes da primeira; assim um
    encaixe do KV nunca e desfeito por outro e nao fica linha quase igual (revisao do M7a). O grupo (M7b, D1; grupos,
    as listas de ids) nunca se separa: os elementos do mesmo grupo nao se alinham entre si, e o elemento do grupo que
    encosta na linha de outro leva o grupo inteiro com ele, tambem os membros fora da conta do alinhamento
    (acompanham: {id: caixa}, os que nao sao de conteudo), num encaixe so por eixo. O mexido alinhado no quadro pelo
    DA (M7b, D2; presos: {(id, eixo)}, de intencoes) nunca sai da linha do quadro: naquele eixo nada anda. O mexido
    que divide agora, naquele eixo, uma linha que ja dividia no KV com um terceiro fica nela (revisao 2 da fase D),
    e os pares vao da linha mais perto para a mais longe, com o empate pelos ids, para o resultado nao depender da
    ordem dos cliques no grupo. antes ({id: caixa antes da edicao}, de editar): a linha do mexido so encaixa na do
    vizinho que fica a frente de onde a edicao o tirou, no sentido em que ela o levou; a linha que ele deixou para
    tras nao o puxa de volta (o toque da seta sai da linha) e o eixo em que ele nao andou nao encaixa (o arraste so na
    vertical nao muda o x, o alinhar na largura nao muda a altura). Sem antes, qualquer sentido. Devolve (caixas, com
    as de acompanham; alinhados [{'elementos': [o que andou, o que ficou], 'eixo', 'linha', 'valor'}])."""
    tol = tolerancia(W, H)
    presos = set(presos)
    tol_kv = tolerancia(*kv_tamanho) if kv_tamanho else None
    caixas = {k: list(v) for k, v in caixas.items()}
    junto = {k: list(v) for k, v in (acompanham or {}).items() if k not in caixas}
    grupo_de = {eid: tuple(g) for g in grupos for eid in g}
    # o que anda nesta edicao: o mexido e o grupo dele; o resto fica (decisao 185)
    andam = {x for m in mexidos for x in (grupo_de.get(m) or (m,))} | set(mexidos)
    feitos, alinhados = set(), []

    def a_frente(m, o, eixo, n):
        # a linha do vizinho fica a frente de onde a edicao tirou o mexido (antes): a linha que ele deixou para tras
        # nao o puxa de volta, e o eixo em que ele nao andou nao encaixa (decisao 185)
        if antes is None or m not in antes:
            return True
        v0 = _linha(antes[m], eixo, n)
        andou, falta = _linha(caixas[m], eixo, n) - v0, _linha(caixas[o], eixo, n) - v0
        return abs(andou) > IGUAL and abs(falta) > IGUAL and (andou > 0) == (falta > 0)

    def perto_de(m, o, eixo):
        nomes = [n for n, _i, _j in LINHAS[eixo]]
        difs = [(abs(_linha(caixas[m], eixo, n) - _linha(caixas[o], eixo, n)), n) for n in nomes]
        if any(d <= IGUAL for d, _n in difs):
            return []
        return [(d, n) for d, n in difs if d <= tol and a_frente(m, o, eixo, n)]

    def preso(k, eixo):
        return any((x, eixo) in presos for x in grupo_de.get(k) or (k,))

    def encaixar(anda, fica, eixo, nome):
        # o mexido alinhado no quadro fica na linha do quadro (M7b, D2): naquele eixo nada anda (decisao 185)
        if preso(anda, eixo) or (anda, eixo) in feitos:
            return
        valor = _linha(caixas[fica], eixo, nome)
        d = valor - _linha(caixas[anda], eixo, nome)
        # o grupo do elemento anda inteiro com ele (M7b, D1)
        for k in grupo_de.get(anda) or (anda,):
            for onde in (caixas, junto):
                if k in onde:
                    onde[k] = _deslocar(onde[k], eixo, d)
            feitos.add((k, eixo))
        alinhados.append({'elementos': [anda, fica], 'eixo': eixo, 'linha': nome, 'valor': round(valor, 4)})  # numero-neutro: casas do px

    def do_kv(m, o, eixo, perto):
        if not (kv_caixas and tol_kv is not None and m in kv_caixas and o in kv_caixas):
            return []
        return [(d, n) for d, n in perto
                if abs(_linha(kv_caixas[m], eixo, n) - _linha(kv_caixas[o], eixo, n)) <= tol_kv]

    def linha_do_kv(k, eixo, fica):
        # o mexido (ou o grupo dele) divide agora, naquele eixo, uma linha que ja dividia no KV com outro elemento
        # (revisao 2 da fase D): encaixar no vizinho o tiraria do alinhamento do KV, que vale (168)
        if not (kv_caixas and tol_kv is not None):
            return False
        meus = grupo_de.get(k) or (k,)
        for g in meus:
            if g not in caixas or g not in kv_caixas:
                continue
            for x in caixas:
                if x == fica or x in meus or x not in kv_caixas:
                    continue
                for n, _i, _j in LINHAS[eixo]:
                    if abs(_linha(caixas[g], eixo, n) - _linha(caixas[x], eixo, n)) <= IGUAL and \
                            abs(_linha(kv_caixas[g], eixo, n) - _linha(kv_caixas[x], eixo, n)) <= tol_kv:
                        return True
        return False

    def mais_perto_primeiro(lista):
        # a linha mais perto primeiro, e o empate pelos ids: o resultado nunca depende da ordem dos cliques no grupo
        # (revisao 2 da fase D)
        cands = []
        for m, o, eixo in pares:
            perto = lista(m, o, eixo)
            if perto:
                d, nome = min(perto)
                cands.append((d, eixo, nome, sorted((m, o)), m, o))
        return [(m, o, eixo) for _d, eixo, _n, _ids, m, o in sorted(cands)]

    # o mexido com cada vizinho que nao anda com ele; os do mesmo grupo ficam como o DA os deixou (M7b, D1)
    pares = [(m, o, eixo) for m in sorted(set(mexidos)) if m in caixas for o in sorted(caixas)
             if o not in andam for eixo in ('x', 'y')]
    # 1a passada: o alinhamento do KV vence, o mexido volta para a linha do outro
    for m, o, eixo in mais_perto_primeiro(lambda m, o, eixo: do_kv(m, o, eixo, perto_de(m, o, eixo))):
        no_kv = do_kv(m, o, eixo, perto_de(m, o, eixo))
        if no_kv:
            encaixar(m, o, eixo, min(no_kv)[1])
    # 2a passada: o resto, com as posicoes da primeira; o mexido encaixa na linha do vizinho. O mexido que dividia uma
    # linha do KV com um terceiro e continua nela nao anda
    for m, o, eixo in mais_perto_primeiro(
            lambda m, o, eixo: [] if do_kv(m, o, eixo, perto_de(m, o, eixo)) else perto_de(m, o, eixo)):
        perto = perto_de(m, o, eixo)
        if not perto or do_kv(m, o, eixo, perto) or linha_do_kv(m, eixo, o):
            continue
        encaixar(m, o, eixo, min(perto)[1])
    caixas.update(junto)
    return caixas, alinhados


# as entradas do encaixe que a pagina recebe na previa (vapt.tela.edicao.Editor.previa, chave 'encaixe'). Um lugar so:
# editar monta os argumentos de normalizar a partir delas (argumentos_do_encaixe), e o espelho da tela (tela.js,
# ESPELHO.argumentosDoEncaixe) le so estas chaves. Uma chave a mais ou a menos aqui quebra o teste de paridade
# (test_tela_espelho) antes de chegar ao DA
CHAVES_DO_ENCAIXE = ('largura', 'altura', 'tolerancia', 'conteudo', 'caixas', 'kv_caixas', 'kv_tamanho')


def entradas_do_encaixe(caixas, W, H, conteudo=None, kv_caixas=None, kv_tamanho=None, visivel=None, editados=()):
    """O que o encaixe da proxima edicao le, depois das edicoes que levaram as caixas ate aqui (CHAVES_DO_ENCAIXE):
    'largura' e 'altura' (W e H do formato, os do motor), 'tolerancia' (a fracao do lado maior, a de tolerancia),
    'conteudo' (os ids que entram na conta, na ordem das caixas; None: todos), 'caixas' ({id: caixa como o DA a ve},
    vistas: o texto editado nas linhas dele), 'kv_caixas' e 'kv_tamanho'. editar le estas mesmas entradas a cada
    edicao; a previa as manda a pagina, e a linha guia do arraste roda o mesmo encaixe sobre elas. caixas: as do
    formato W x H, em px, sem os apagados."""
    vis = vistas(caixas, visivel, editados)
    return {'largura': W, 'altura': H,
            'tolerancia': float(limites.valor('derivacao.alinhamento_intencao_tolerancia')),
            'conteudo': [k for k in caixas if conteudo is None or k in conteudo],
            'caixas': {k: list(v) for k, v in vis.items()},
            'kv_caixas': kv_caixas,
            'kv_tamanho': None if kv_tamanho is None else tuple(kv_tamanho)}


def argumentos_do_encaixe(ent, mexidos, grupos_=(), presos=(), antes=None):
    """Os argumentos de normalizar (pelo nome) a partir das entradas do encaixe (entradas_do_encaixe): so as caixas de
    conteudo entram na conta, e o membro do grupo fora dela anda junto (acompanham). A tolerancia sai de limites
    dentro de normalizar, a mesma fracao de ent['tolerancia']."""
    caixas = ent['caixas']
    dentro = set(ent['conteudo'])
    so = {k: v for k, v in caixas.items() if k in dentro}
    junto = {k: caixas[k] for g in grupos_ for k in g if k in caixas and k not in so}
    return {'caixas': so, 'mexidos': mexidos, 'W': ent['largura'], 'H': ent['altura'], 'kv_caixas': ent['kv_caixas'],
            'kv_tamanho': ent['kv_tamanho'], 'grupos': grupos_, 'acompanham': junto, 'presos': presos,
            'antes': antes}


def editar(caixas, edicoes, W, H, quadros=None, borda=(), conteudo=None, kv_caixas=None, kv_tamanho=None,
           visivel=None, mestre_caixas=None):
    """As edicoes do DA no formato W x H, uma a uma, cada uma com a intencao de alinhamento na hora dela (decisao
    185): aplicar a edicao e normalizar so o que ela mexeu (o elemento ou o grupo dele), com os grupos e os
    alinhamentos no quadro que valem ate ela. Cada edicao parte das caixas que a tela mostra depois da edicao de
    antes, ja com o encaixe dela, como tela.js mede o arraste, o Tamanho e o alinhar: o elemento solta onde o DA o
    soltou, o grupo anda inteiro como o DA o via e o canto fixo do Tamanho fica no lugar. A edicao depois nunca tira
    do lugar o que o DA mexeu antes nem o que ele nao mexeu, e o rascunho refeito inteiro (a previa e o "Salvar e
    seguir") da o mesmo layout que a tela mostrou edicao a edicao. O mexido so encaixa na linha que fica a frente de
    onde a edicao o tirou (normalizar, antes): o toque de 1 px da seta anda 1 px nos dois sentidos, e o eixo em que
    ele nao andou nao muda. A edicao de texto e a de apagar nao alinham nada. conteudo: os ids que entram na conta do
    alinhamento (os de conteudo; None: todos); o elemento do grupo fora dela anda junto com o grupo. Devolve (caixas,
    apagados, textos {id: texto}, mexidos na ordem, o ultimo por ultimo, alinhados da ultima edicao: vazio quando
    ela nao mexeu em caixa). visivel (0.9.6; decisao 196): visivel(id, caixa) da a caixa das linhas do DA do texto
    editado (vistas). Depois da edicao de texto, o alinhar, o Tamanho e o encaixe medem essa caixa, como a tela, e o
    deslocamento vai a caixa de geometria; antes dela, vale a caixa do KV. mestre_caixas (decisao 215): {id: caixa na
    mestre de agora}, para a caixa copiada de outra familia (aplicar)."""
    atual = {k: [float(x) for x in v] for k, v in caixas.items()}
    apagados, textos, mexidos, alinhados = [], {}, [], []
    for n, uma in enumerate(edicoes):
        antes = atual
        atual, ap, tx, mx = aplicar(atual, [uma], W, H, quadros, borda, visivel=visivel, editados=set(textos),
                                    mestre_caixas=mestre_caixas)
        textos.update(tx)
        for k in ap:
            apagados.append(k)
            textos.pop(k, None)
            if k in mexidos:
                mexidos.remove(k)
        for k in mx:
            if k in mexidos:
                mexidos.remove(k)
            mexidos.append(k)
        alinhados = []
        if not mx or uma['acao'] == 'esticar':
            # decisao 222: o esticar nao encaixa. O encaixe so desloca a caixa inteira, e moveria a borda que o DA
            # deixou parada; a borda que anda solta onde o DA a soltou
            continue
        ate_aqui = edicoes[:n + 1]
        gs = grupos(ate_aqui)
        presos = {(k, i['eixo']) for i in intencoes(ate_aqui) for k in i['elementos']}
        # as mesmas entradas que a previa manda a pagina (entradas_do_encaixe): a linha guia do arraste e este encaixe
        # leem o mesmo, e a paridade fica na construcao
        com_vistas = visivel is not None and bool(textos)
        ent = entradas_do_encaixe(atual, W, H, conteudo, kv_caixas, kv_tamanho, visivel if com_vistas else None,
                                  textos)
        de_antes = {k: antes[k] for k in mx if k in antes}
        args = argumentos_do_encaixe(ent, mx, gs, presos,
                                     vistas(de_antes, visivel, textos) if com_vistas else de_antes)
        norm, alinhados = normalizar(**args)
        if not com_vistas:
            atual.update(norm)
            continue
        # 0.9.6: o encaixe mede a caixa que o DA ve (o texto editado nas linhas dele); o deslocamento de cada um vai a
        # caixa de geometria dele (normalizar so desloca)
        for k, c in norm.items():
            ref = args['caixas'].get(k) or args['acompanham'].get(k)
            if ref is None or k not in atual:
                continue
            dx, dy = c[0] - ref[0], c[1] - ref[1]
            g = atual[k]
            atual[k] = [g[0] + dx, g[1] + dy, g[2] + dx, g[3] + dy]
    return atual, apagados, textos, mexidos, alinhados


# ------------------------------------------------------------------ a conferencia da copia
def _transformacao(cf, caixas, k, esticado=False):
    """(sx, sy, origem no documento, destino, caixa no documento) do elemento k no layout (a conta de
    galeria._elementos, sem arredondar). Sem esticado, sx = sy = s, o mesmo float da regra de antes; no esticado
    (decisao 222), a largura sobre a largura e a altura sobre a altura (_eixos_da_caixa)."""
    e = next(x for x in cf['kv']['elementos'] if x['id'] == k)
    c, m = [float(v) for v in caixas[k]], [float(v) for v in e['caixa']]
    esm = float(e.get('escala_na_mestre') or 1.0)
    if esticado:
        ex, ey = _eixos_da_caixa(c, m)
        sx, sy = ex * esm, ey * esm
    else:
        s = transf.escala_da_caixa(c, m) * esm
        sx = sy = s
    return sx, sy, [float(v) for v in e['caixa_doc'][:2]], c[:2], [float(v) for v in e['caixa_doc']]


def _levar(t, b):
    """A caixa b do documento levada pela transformacao t de _transformacao: sx, sy, a origem e o destino."""
    return transf.levar_caixa(t[0], t[1], t[2], t[3], b)


def conferir_copia(lay_t, lay_d, tol=TOL_COPIA):
    """A conferencia final da copia do layout de outra familia (decisao 215, M4): o arquivo de edicao do destino
    derivado com as edicoes e as quebras da copia (lay_d, de layout_da_familia) contra a copia (lay_t, de
    proposta.copia_entre_familias). Cada elemento com a mesma transformacao (a mesma escala e o mesmo ponto do
    documento: as caixas das duas mestres levadas pelas duas transformacoes ficam a menos de tol px), a mesma caixa
    visivel, os mesmos apagados, a mesma sangra, a mesma figura de fundo, os mesmos textos e alinhamentos, e todas as
    caixas copiadas valendo. Devolve a lista do que nao bate (vazia quando bate). Decisao 222: o elemento esticado em
    algum dos dois layouts (lay['esticados']) vai por eixo, e a altura dele tambem e conferida."""
    detalhe = []
    cf_t, cf_d = lay_t['cf'], lay_d['cf']
    kv_d = {e['id']: e for e in cf_d['kv']['elementos']}
    if sorted(lay_t['caixas']) != sorted(lay_d['caixas']):
        detalhe.append('elementos: %s != %s' % (sorted(lay_t['caixas']), sorted(lay_d['caixas'])))
        return detalhe
    est = set(lay_t.get('esticados') or ()) | set(lay_d.get('esticados') or ())
    for k in sorted(lay_t['caixas']):
        tt = _transformacao(cf_t, lay_t['caixas'], k, esticado=k in est)
        td = _transformacao(cf_d, lay_d['caixas'], k, esticado=k in est)
        for b in (tt[4], td[4]):
            a, c = _levar(tt, b), _levar(td, b)
            if any(abs(x - y) > tol for x, y in zip(a, c)):
                detalhe.append('transformacao %s: %s != %s' % (k, a, c))
                break
        vt, vd = lay_t['caixas_visiveis'].get(k), lay_d['caixas_visiveis'].get(k)
        if vt is None or vd is None or any(abs(float(x) - float(y)) > tol for x, y in zip(vt, vd)):
            detalhe.append('caixa visivel %s: %s != %s' % (k, vt, vd))
        st = dict(lay_t['sangra'].get(k) or {})
        sd = dict(lay_d['sangra'].get(k) or kv_d[k]['sangra'])
        if {x: bool(v) for x, v in st.items()} != {x: bool(v) for x, v in sd.items()}:
            detalhe.append('sangra %s: %s != %s' % (k, st, sd))
    for campo in ('textos', 'alinhamentos'):
        if dict(lay_t.get(campo) or {}) != dict(lay_d.get(campo) or {}):
            detalhe.append('%s: %s != %s' % (campo, lay_t.get(campo), lay_d.get(campo)))
    if sorted(lay_t['apagados']) != sorted(lay_d['apagados']):
        detalhe.append('apagados: %s != %s' % (lay_t['apagados'], lay_d['apagados']))
    if lay_t.get('figura_de_fundo') != lay_d.get('figura_de_fundo'):
        detalhe.append('figura_de_fundo: %s != %s' % (lay_t.get('figura_de_fundo'), lay_d.get('figura_de_fundo')))
    if sorted(lay_d.get('copiados') or ()) != sorted(lay_t['caixas']) or lay_d.get('copia_sem_efeito'):
        detalhe.append('copiados: %s' % (lay_d.get('copiados'),))
    return detalhe


def motivo_do_esticar(el):
    """None quando o elemento do KV (vapt.derivacao.elementos) pode ser achatado ou esticado (decisao 222); senao o
    motivo de nao poder (ESTICAR_*). Esticam imagem, grafismo, forma, fundo e sujeito (a classe base). Texto (vivo,
    editado ou como imagem), marca e icone de CTA so mudam de tamanho por igual; no bloco rigido, basta um membro
    deles. O indeterminado espera a funcao."""
    funcoes = set((el.get('membros_funcoes') or {}).values()) or {el.get('funcao')}
    # a camada de ajuste (ajuste_global) entra como membro do bloco da cena que ela cobre e nao desenha por si: nao
    # decide nada aqui. fora_da_peca, por defesa, tambem nao
    funcoes = {f for f in funcoes if vf.CLASSE.get(f) not in CLASSES_SEM_DESENHO}
    classes = {vf.CLASSE.get(f) for f in funcoes}
    if funcoes & set(FUNCOES_DA_MARCA):
        return ESTICAR_MARCA
    if funcoes & set(FUNCOES_DO_ICONE):
        return ESTICAR_ICONE
    if el.get('texto') or el.get('texto_como_imagem') or 'texto' in classes:
        return ESTICAR_TEXTO
    if vf.INDETERMINADO in funcoes:
        return ESTICAR_SEM_FUNCAO
    if not funcoes or not all(vf.CLASSE.get(f) in CLASSES_QUE_ESTICAM for f in funcoes):
        return ESTICAR_OUTRO
    return None


def estica(el):
    """True quando o elemento do KV pode ser achatado ou esticado (decisao 222; motivo_do_esticar)."""
    return motivo_do_esticar(el) is None
