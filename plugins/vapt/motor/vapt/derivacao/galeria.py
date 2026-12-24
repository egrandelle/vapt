# -*- coding: utf-8 -*-
"""Galeria de variantes para o formato sem familia (decisoes-v1.md, 164 e 166; as notas de 05/11 e a calibracao de
19/11 contra as metas do Duda no KV do cartaz).

Nenhum formato volta ao DA sem sugestao, e o Vapt parte de um KV so: na troca de orientacao e na proporcao fora
da faixa de familia, o motor monta de derivacao.galeria_variantes_min a derivacao.galeria_variantes_max versoes de
fato diferentes, so com os blocos do proprio KV (sem modelo pronto e sem nada aprendido de outras pecas); o DA escolhe
uma e ajusta no palco. A familia na faixa copia o KV e nao passa por aqui.

Desde 27/11 (decisoes-v1.md, n 216, item 11 dos pedidos de 25/11): na peca em pe, a margem lateral do fluxo sai do
respiro do conteudo do KV (margem_conteudo_rel), e nao do item mais colado a borda (desde 28/11, n 217, 6, tambem no
formato deitado, com o respiro medido na largura); os blocos que comecam juntos,
acabam juntos ou tem o mesmo centro no KV continuam alinhados em todas as versoes (a tolerancia da n 168); e cada
formato ganha no maximo uma versao a mais, que depende do KV: a 1a versao com a chamada (e o destaque ao lado dela) na
base, no formato deitado ou quadrado, ou com o texto e a chamada centralizados, na peca em pe. Ela entra em 2o lugar
(em 3o, depois da versao de fundo), nunca em 1o, e so quando a 1a nao tem falha e ela nao repete outra versao. A
galeria continua com ate derivacao.galeria_variantes_max cartoes no total: quando a versao a mais entra, sai a ultima
regular.

Sem molde fixo por proporcao (166): cada arquetipo so gera candidatas, e a escolha e pela nota. Os blocos: o conteudo
da mestre cortado em atomos na ordem de leitura (as linhas da mestre vertical; os itens da horizontal, coluna por
coluna); o legal fino perto da borda fica colado a ela; a cena e a arte que sangram ficam de fundo. Cada candidata
combina:
  - a figura (o sujeito recortado que cobre derivacao.galeria_figura_area_min do KV): numa banda de um dos quatro
    lados, presa a borda que ela toca no KV, ou de fundo como no KV. O conteudo vai para o espaco livre e cresce para
    ocupa-lo (19/11: o sujeito fica do lado em que esta no KV, e a nota pune o outro lado). No KV deitado, no formato
    em pe ou quadrado, a figura de fundo fica atras do conteudo (figura_de_fundo; decisoes-v1.md, n 202, revendo a 96
    so neste caso): o conteudo sobre ela nao e falha, e ela fica no formato nos lados que nao sangram ou centrada e
    sangrando nos dois lados do eixo em que e maior que ele;
  - sem figura, a imagem livre: o conteudo reunido numa parte do lado maior (derivacao.galeria_conteudo_fracao) e a
    arte do KV que sangra em parte dos lados (ou so a cena) livre no resto, dos dois lados;
  - a faixa de borda (o bloco fino e largo que abre ou fecha a leitura colado ao topo ou a base): presa a essa borda
    de ponta a ponta, so sobre o conteudo, ou no fluxo;
  - os itens iguais em sequencia (a lista): como no KV ou girados para o outro eixo;
  - a melhor particao dos atomos em trilhas (colunas ou linhas) ou a melhor do outro tipo, na ordem do KV ou
    espelhada ao longo do lado maior do quadro.
Cada bloco do conteudo cresce sobre a regra verdadeira dele (regras_relativas: o legal de regra constante nao cresce
com o titulo) ate derivacao.galeria_teto_sobre_regra, com hierarquia: o titulo cresce mais
(derivacao.galeria_expoente_titulo, ate derivacao.galeria_titulo_sobre_outros_max dos outros textos; 19/11) e as
marcas, o contato e o legal crescem menos (derivacao.galeria_expoente_secundario). Nenhum bloco de conteudo fica abaixo
do piso da 133 no fluxo: quando nao cabe, a figura cede primeiro (encolhe por derivacao.galeria_figura_reducao_passo ate
derivacao.galeria_figura_reducao_min); se ainda nao couber, o conteudo fica no piso e a conferencia diz o que falhou.

Cada candidata passa pelo solver do repositorio como uma mestre sintetica do tamanho do formato: as caixas do fluxo sao
a mestre e a regra de cada bloco do fluxo e a escala que o fluxo deu (o solver so resolve o que o fluxo deixou em
conflito). Depois a candidata e conferida contra a mestre verdadeira (quadro, area segura, sobreposicao nova, piso da
133 contra a regra verdadeira, distancia da 135 e a validacao do motor) e ganha avisos, que nunca bloqueiam. A nota
(derivacao.galeria_nota_pesos) soma a escala do conteudo (saturada em derivacao.galeria_nota_satura), o menor corpo,
a razao entre os blocos (97), a figura, o conteudo sobre a figura, o espaco vazio, a ordem do KV e as falhas (a prevista
antes do solver e, depois dele, a da conferencia e o bloco que o solver esmagou, que tambem e falha da versao). Vao a
galeria as limpas primeiro, da melhor nota para a pior; a versao com falha so entra para chegar ao minimo de versoes, e
mais candidatas vao ao solver enquanto faltar versao limpa para o minimo.

O layout editado pelo DA no palco passa pela mesma conferencia. O piso da 133 ou da 135 que o elemento mexido ou
escalado pelo DA fura e decisao dele (decisoes_do_da; M7b, D5, pergunta 10 do plano): sai das falhas ("Pede ajuste")
com o valor a vista. O elemento que o solver mexeu continua falha, e a validacao do motor continua devolvendo o formato.

So previa, em memoria: nada aqui grava arquivo, e o que o "vapt derivar" grava nao muda. Origem: o prototipo da
galeria de 05/11 (revisado) e o prototipo "fluxo" de 19/11, escolhido pelo juiz, com os enxertos dos prototipos "zonas"
(piso por bloco, saturacao da nota, teto do titulo, limpas primeiro) e "busca" (menor corpo, bloco esmagado, falhas
previstas, legal do lado do conteudo).
"""
import copy
import itertools
import math
import statistics

from vapt import limites
from vapt.derivacao import elementos as mod_elementos
from vapt.derivacao import escala as mod_escala
from vapt.derivacao import familia as mod_familia
from vapt.derivacao import formatos as mod_formatos
from vapt.derivacao import nucleo as mod_nucleo
from vapt.derivacao import silhueta as mod_silhueta
from vapt.derivacao import solver as mod_solver
from vapt.derivacao import validacao as mod_validacao
from vapt.layout import transformacao as transf
from vapt.vocabulario import funcoes_de_camada as vf
from vapt.vocabulario import motivos as vmot

# decisoes-v1.md, n 218 (7): a versao da galeria que a confirmacao da familia leva. Sobe (para a versao do plugin da
# release) quando uma mudanca do motor muda, para algum KV, o que a tela mostra como layout da familia antes de o DA
# editar: os ids, a ordem ou as caixas das versoes (variantes, galeria_da_familia, variante_para_grupo), a versao de
# partida (proposta.versao_de_partida) ou a copia do layout aos outros arquivos (proposta.layout_da_familia). Nao sobe
# com mudanca da tela, do salvar, do render ou da entrega, nem com refatoracao de saida igual. Uma excecao, so para
# as caixas medidas do texto que entram no hash do palco (decisoes 258 e 279: a caixa alta do palco e a medida das
# quebras e do alinhamento pelo Chromium): a mudanca que so move essas caixas nao sobe a versao, e a familia
# confirmada cujo hash do palco muda cai uma vez no Salvar e seguir (layout_diferente_do_confirmado,
# briefing.salvar.pendencias), e as outras seguem confirmadas. Mudar a regra dos ids, da ordem, da versao de partida
# ou da copia do layout aos outros arquivos faz subir tambem nesse caso; a copia que so leva aos outros arquivos as
# caixas medidas que andaram fica na excecao. O teste-guarda (test_confirmacao_da_galeria) guarda o
# sha da galeria dos KVs sinteticos de cada valor
GALERIA_VERSAO = '0.20.3'


def confirmacao_da_galeria_de_agora(conf):
    """A confirmacao da familia (a do rascunho da tela ou a da composicao do briefing) foi dada na galeria de agora (n
    218, 7): sem a chave 'galeria' (o job gravado antes da 0.19.4) ou com outra versao, a familia vale como nao
    confirmada em todo lugar que le a confirmacao, e pede a confirmacao de novo uma vez, mexida ou nao."""
    return isinstance(conf, dict) and conf.get('galeria') == GALERIA_VERSAO


def confirmada_na_galeria_de_agora(familia):
    """A familia esta confirmada, e na galeria de agora (n 218, 7). familia: a do rascunho da tela ou a composicao do
    briefing, com 'confirmada' e 'confirmacao'. A tela, o salvar e a derivacao o chamam; vapt.entrega.portao faz o
    mesmo teste com confirmacao_da_galeria_de_agora. A regra inteira do lado do rascunho (formatos, pecas e cedidos)
    fica em vapt.tela.rascunho.confirmada_para."""
    f = familia or {}
    return bool(f.get('confirmada')) and confirmacao_da_galeria_de_agora(f.get('confirmacao'))


DESEMPATE = 1e-12  # numero-neutro: folga numerica ao comparar a pontuacao de duas particoes
FOLGA_COTA = 1e-9  # numero-neutro: folga numerica da cota de cima da pontuacao (so corta o que certamente perde)
MESMA_ESCALA = 1e-6  # numero-neutro: a escala do fluxo igual a provisoria (a reserva do legal nao muda mais)
FOLGA_PISO = 1e-9  # numero-neutro: folga numerica do piso da 133
FOLGA_RELATIVA = 1e-6  # numero-neutro: folga numerica relativa (a escala colocada um fio acima do piso)
# o arredondamento das caixas a nucleo.CASAS_PX casas (_elementos) muda a largura em ate uma casa (meia casa em cada
# borda); a escala colocada no piso leva o dobro disso de folga, sobre a largura em px
ERRO_DO_ARREDONDAMENTO = 2.0  # numero-neutro: o dobro do erro do arredondamento
FOLGA_PONTO_FIXO = 1e-3  # numero-neutro: folga numerica do ponto fixo (peso da hierarquia, vao da 135)
MINUSCULO = 1e-6  # numero-neutro: piso numerico do log (escala zero)
MESMA_NOTA = 1e-9  # numero-neutro: folga numerica da nota igual (a versao a mais contra a regular que ela tira)
MESMO_PX = 1e-6  # numero-neutro: folga numerica em px (a linha da base ja no fim ou no centro do titulo)
VOLTAS_HIERARQUIA = 4  # numero-neutro: ponto fixo do peso da hierarquia (converge em duas ou tres no tipico)
# o vao da 135 depende da escala do fluxo e a escala do vao; tres voltas cercam o ponto fixo dos dois lados (a primeira,
# na regra, acima ou abaixo dele; a segunda do outro lado; a terceira de novo do lado que cumpre)
VOLTAS_135 = 3  # numero-neutro: voltas do ponto fixo do vao da 135
# os blocos que crescem menos que o conteudo (derivacao.galeria_expoente_secundario)
FUNCOES_SECUNDARIAS = ('logo_principal', 'logo_de_parceiro', 'assinatura_institucional', 'selo', 'url_ou_contato',
                       'texto_legal')
# o nome curto de cada funcao, nas frases da galeria e da transferencia de familia (dono:
# vapt.vocabulario.funcoes_de_camada); a funcao sem nome curto sai como ROTULO_GERAL
ROTULO = dict(vf.CURTO)
ROTULO_GERAL = vf.CURTO_GERAL
# a concordancia de "inteiro" com o artigo do rotulo (a frase da relacao de fundo quebrada, decisao 199, 3)
INTEIRO = {'o': 'inteiro', 'a': 'inteira', 'os': 'inteiros', 'as': 'inteiras'}
# M7b, D5: os pisos que a decisao do DA fura sem pedir ajuste (133 e 135); o resto das falhas continua falha
PISOS_DO_DA = ('abaixo_do_piso_da_regra', 'distancia_menor_que_na_mestre')
# n 202: a validacao do motor da foto de fundo acima de um conteudo na pilha; na conferencia, a falha com o mesmo nome
# e a frase da causa (_conferir)
FUNDO_ACIMA = 'figura_de_fundo_acima_do_conteudo'
# revisao 1 da fase D do M7b: a borda do KV em que o asset acaba, na frase do corte a vista (corte_a_mostra)
BORDAS_DO_KV = {'esq': 'na borda esquerda', 'topo': 'no topo', 'dir': 'na borda direita', 'base': 'na base'}
# o lado da figura e o lado oposto, na frase do DA
LADO_NA_FRASE = {'esq': 'à esquerda', 'dir': 'à direita', 'topo': 'em cima', 'base': 'embaixo'}
OPOSTO = {'esq': 'dir', 'dir': 'esq', 'topo': 'base', 'base': 'topo'}


# ------------------------------------------------------------------ apoio
def _uniao(caixas):
    return [min(c[0] for c in caixas), min(c[1] for c in caixas), max(c[2] for c in caixas), max(c[3] for c in caixas)]


def _sobra(a0, a1, b0, b1):
    """Comprimento da sobreposicao de dois intervalos (negativo: a distancia entre eles)."""
    return min(a1, b1) - max(a0, b0)


def _eixo_longo(largura, altura):
    return 'x' if largura >= altura else 'y'


def _rotulo(e):
    return ROTULO.get(e['funcao'], ROTULO_GERAL)


def _maiuscula(texto):
    return texto[0].upper() + texto[1:]


def _numero(v):
    """Numero da tela: uma casa, com virgula, sem ",0"."""
    t = ('%.1f' % v).replace('.', ',')
    return t[:-2] if t.endswith(',0') else t


def _juntar(rotulos):
    if len(rotulos) == 1:
        return rotulos[0]
    return ', '.join(rotulos[:-1]) + ' e ' + rotulos[-1]


def em_fluxo(e):
    """Elemento que a galeria reposiciona: conteudo ou objeto solto que nao sangra."""
    return (mod_solver.conteudo_da_derivacao(e) or mod_solver.objeto_solto(e)) and not any(e['sangra'].values())


def _piso_com_folga(cf, e, regra=None):
    """A menor escala de e que continua no piso da 133 da regra verdadeira (ou de regra) depois que _elementos
    arredonda a caixa a nucleo.CASAS_PX casas: a folga cobre o erro do arredondamento sobre o lado que da a escala em
    _escalas (a largura; a altura quando a largura no KV e zero)."""
    r = cf['regras'][e['id']] if regra is None else regra
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra')
    m = e['caixa']
    lado = (m[2] - m[0]) if m[2] > m[0] else (m[3] - m[1])
    px = piso * r * lado
    folga = FOLGA_RELATIVA
    if px > 0:
        folga = max(folga, ERRO_DO_ARREDONDAMENTO * 10.0 ** -mod_nucleo.CASAS_PX / px)
    return piso * r * (1.0 + folga)


def _porcento_da_regra(fr, piso):
    """A fracao da regra em porcentagem inteira, para a frase do DA: abaixo do piso, nunca o proprio piso (o
    arredondamento nao diz "50%, abaixo do minimo de 50%")."""
    pct = round(fr * 100)  # numero-neutro: porcentagem
    if fr < piso:
        pct = min(pct, math.ceil(piso * 100) - 1)  # numero-neutro: porcentagem, um ponto abaixo do piso
    return pct


# ------------------------------------------------------------------ os blocos da mestre
def analisar(kv):
    """Atomos de conteudo da mestre na ordem de leitura, os colados a borda, a estrutura da mestre (colunas, k), o vao
    tipico entre atomos, a caixa do conteudo e a margem da mestre em fracao do lado curto: a do item mais colado a
    borda (margem_rel) e o respiro do conteudo (margem_conteudo_rel: a mediana, sobre os atomos, da distancia de cada um
    a borda mais perto; n 216, 1), as duas com o mesmo piso e o mesmo teto."""
    Wm, Hm = float(kv['largura']), float(kv['altura'])
    curto = min(Wm, Hm)
    margem_cola = limites.valor('derivacao.galeria_colado_margem_max')
    espessura_cola = limites.valor('derivacao.galeria_colado_espessura_max')
    colados, itens = [], []
    for e in kv['elementos']:
        if not em_fluxo(e):
            continue
        c = e['caixa']
        lado = None
        if e['funcao'] == 'texto_legal':
            for nome, marg, esp in (('esq', c[0] / Wm, (c[2] - c[0]) / Wm), ('dir', (Wm - c[2]) / Wm, (c[2] - c[0]) / Wm),
                                    ('topo', c[1] / Hm, (c[3] - c[1]) / Hm), ('base', (Hm - c[3]) / Hm, (c[3] - c[1]) / Hm)):
                if marg < margem_cola and esp < espessura_cola:
                    lado = nome
        if lado:
            colados.append((e, lado))
        else:
            itens.append(e)
    vertical = Hm > Wm
    atomos = _atomos(itens, vertical, curto)
    if vertical:
        atomos.sort(key=lambda a: (a['caixa'][1], a['caixa'][0]))
        estrutura = ('colunas', 1)
    else:
        colunas = []
        for a in sorted(atomos, key=lambda a: a['caixa'][0]):
            for col in colunas:
                cc = _uniao([x['caixa'] for x in col])
                if _sobra(cc[0], cc[2], a['caixa'][0], a['caixa'][2]) > 0:
                    col.append(a)
                    break
            else:
                colunas.append([a])
        atomos = [a for col in colunas for a in sorted(col, key=lambda a: a['caixa'][1])]
        for k, col in enumerate(colunas):
            for a in col:
                a['col_mestre'] = k
        estrutura = ('colunas', len(colunas))
    vaos = []
    for a, b in zip(atomos, atomos[1:]):
        ca, cb = a['caixa'], b['caixa']
        g = max(cb[1] - ca[3], cb[0] - ca[2], ca[1] - cb[3], ca[0] - cb[2])
        if g > 0:
            vaos.append(g)
    margem_min = limites.valor('derivacao.galeria_margem_min_lado_curto')
    vao = statistics.median(vaos) if vaos else limites.valor('derivacao.galeria_vao_padrao_lado_curto') * curto
    margem = min([min(e['caixa'][0], e['caixa'][1], Wm - e['caixa'][2], Hm - e['caixa'][3]) for e in itens]
                 or [margem_min * curto])
    # o conteudo pequeno no meio do KV nao e margem: sem o teto, o quadro do formato encolhe ate o tamanho dele
    margem_max = limites.valor('derivacao.galeria_margem_max_lado_curto')
    margem_rel = min(max(margem_min, margem / curto), max(margem_min, margem_max))
    # n 216, 1: o respiro do conteudo, para as laterais da peca em pe (_contexto); sem atomos, a margem de antes
    respiros = [min(a['caixa'][0], a['caixa'][1], Wm - a['caixa'][2], Hm - a['caixa'][3]) for a in atomos]
    margem_conteudo = min(max(margem_min, statistics.median(respiros) / curto), max(margem_min, margem_max)) \
        if respiros else margem_rel
    return {'atomos': atomos, 'colados': colados, 'estrutura': estrutura, 'vao': vao,
            'bbox': _uniao([a['caixa'] for a in atomos]) if atomos else [0.0, 0.0, Wm, Hm],
            'margem_rel': margem_rel, 'margem_conteudo_rel': margem_conteudo, 'Wm': Wm, 'Hm': Hm}


def _atomos(itens, vertical, curto):
    """Itens que se sobrepoem (ou lado a lado na mesma linha) formam um atomo; atomo fino demais junta ao vizinho mais
    perto. Na mestre vertical, lado a lado vale com a faixa das linhas se tocando e o vao ate
    derivacao.galeria_linha_vao_lado_curto. Na deitada ou quadrada (23/11, n 204), so o conjunto da mesma linha: o
    menor com ao menos metade da altura dentro da faixa do outro, a menos de derivacao.galeria_linha_vao_deitado_lado_curto
    (o numero, o simbolo e o texto do destaque; a chamada e a linha dela). Colunas de verdade ficam separadas."""
    vao_linha = limites.valor('derivacao.galeria_linha_vao_lado_curto') * curto
    vao_deitado = limites.valor('derivacao.galeria_linha_vao_deitado_lado_curto') * curto
    minimo = limites.valor('derivacao.galeria_atomo_min_lado_curto') * curto
    pai = list(range(len(itens)))

    def raiz(k):
        while pai[k] != k:
            k = pai[k]
        return k

    for i, j in itertools.combinations(range(len(itens)), 2):
        a, b = itens[i]['caixa'], itens[j]['caixa']
        ox, oy = _sobra(a[0], a[2], b[0], b[2]), _sobra(a[1], a[3], b[1], b[3])
        mesma_linha = oy > 0 and oy >= 0.5 * min(a[3] - a[1], b[3] - b[1]) and -ox < vao_deitado  # numero-neutro: metade
        if (ox > 0 and oy > 0) or (vertical and oy > 0 and -ox < vao_linha) or (not vertical and mesma_linha):
            ri, rj = raiz(i), raiz(j)
            pai[max(ri, rj)] = min(ri, rj)
    grupos = {}
    for k in range(len(itens)):
        grupos.setdefault(raiz(k), []).append(itens[k])
    atomos = [{'els': g, 'caixa': _uniao([e['caixa'] for e in g])} for g in grupos.values()]
    mudou = True
    while mudou and len(atomos) > 1:
        mudou = False
        for a in atomos:
            c = a['caixa']
            if min(c[2] - c[0], c[3] - c[1]) >= minimo:
                continue

            def distancia(b, c=c):
                d = b['caixa']
                return max(0, max(d[0] - c[2], c[0] - d[2])) + max(0, max(d[1] - c[3], c[1] - d[3]))
            b = min((x for x in atomos if x is not a), key=distancia)
            b['els'] += a['els']
            b['caixa'] = _uniao([e['caixa'] for e in b['els']])
            atomos.remove(a)
            mudou = True
            break
    return atomos


# ------------------------------------------------------------------ a figura, a faixa de borda e a lista
def _area(c):
    return max(0.0, c[2] - c[0]) * max(0.0, c[3] - c[1])


def _inter(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def figura(kv):
    """O sujeito recortado que vira banda: funcao sujeito, fora do fluxo (sangra em algum lado, mas nao em todos) e com
    ao menos derivacao.galeria_figura_area_min do canvas. O maior; None sem nenhum."""
    A = float(kv['largura']) * float(kv['altura'])
    minimo = limites.valor('derivacao.galeria_figura_area_min')
    melhor = None
    for e in kv['elementos']:
        sg = e['sangra']
        if e['funcao'] != 'sujeito' or all(sg.values()) or em_fluxo(e):
            continue
        a = _area(e['caixa'])
        if a >= minimo * A and (melhor is None or a > melhor[0]):
            melhor = (a, e)
    return melhor[1] if melhor else None


def faixas_de_borda(an):
    """[(indice do atomo, 'topo' | 'base')] do atomo que abre ou fecha a leitura colado a essa borda do KV, fino e
    largo (derivacao.galeria_faixa_distancia_max, _espessura_max e _largura_min, em fracao do KV)."""
    at, Wm, Hm = an['atomos'], an['Wm'], an['Hm']
    saida = []
    if len(at) < 3:  # numero-neutro: com menos de tres atomos, a faixa e o proprio conteudo
        return saida
    dist_max = limites.valor('derivacao.galeria_faixa_distancia_max')
    esp_max = limites.valor('derivacao.galeria_faixa_espessura_max')
    larg_min = limites.valor('derivacao.galeria_faixa_largura_min')
    for i, lado in ((0, 'topo'), (len(at) - 1, 'base')):
        c = at[i]['caixa']
        dist = c[1] / Hm if lado == 'topo' else (Hm - c[3]) / Hm
        if dist <= dist_max and (c[3] - c[1]) / Hm <= esp_max and (c[2] - c[0]) / Wm >= larg_min:
            saida.append((i, lado))
    return saida


def series(an):
    """Listas de indices de atomos consecutivos iguais: um elemento so cada, mesma funcao, largura e altura a menos de
    derivacao.galeria_serie_tolerancia da maior."""
    at = an['atomos']
    tol = limites.valor('derivacao.galeria_serie_tolerancia')
    saida, atual = [], []

    def igual(a, b):
        if len(a['els']) != 1 or len(b['els']) != 1 or a['els'][0]['funcao'] != b['els'][0]['funcao']:
            return False
        ca, cb = a['caixa'], b['caixa']
        for k0, k1 in ((0, 2), (1, 3)):
            la, lb = ca[k1] - ca[k0], cb[k1] - cb[k0]
            if abs(la - lb) > tol * max(la, lb):
                return False
        return True
    for i in range(len(at)):
        if atual and igual(at[atual[-1]], at[i]):
            atual.append(i)
            continue
        if len(atual) >= 2:  # numero-neutro: uma serie tem ao menos dois itens
            saida.append(atual)
        atual = [i]
    if len(atual) >= 2:  # numero-neutro: idem
        saida.append(atual)
    return saida


def _peso(atomo, g, rel=1.0):
    """O peso do atomo no fluxo quando o conteudo cresce g vezes sobre a regra: rel (a regra verdadeira do atomo sobre
    a regra de referencia, regras_relativas: cada bloco cresce sobre a regra dele, e o legal de regra constante nao
    cresce com o titulo) vezes o peso da hierarquia (g > 1): g^(expoente - 1), com o titulo ate
    derivacao.galeria_titulo_sobre_outros_max dos outros textos, sem nenhum passar do teto sobre a regra."""
    if g <= 1.0:
        return rel
    fs = {e['funcao'] for e in atomo['els']}
    teto = limites.valor('derivacao.galeria_teto_sobre_regra') / g
    if 'titulo' in fs:
        return rel * min(g ** (limites.valor('derivacao.galeria_expoente_titulo') - 1.0),
                         limites.valor('derivacao.galeria_titulo_sobre_outros_max'), teto)
    if fs and fs <= set(FUNCOES_SECUNDARIAS):
        return rel * min(g ** (limites.valor('derivacao.galeria_expoente_secundario') - 1.0), teto)
    return rel * min(1.0, teto)


def regras_relativas(an, regras, regra_ref):
    """A regra verdadeira de cada atomo (a maior dos elementos de conteudo dele; a de referencia sem nenhuma) sobre a
    regra de referencia do formato: o fluxo poe uma escala so, e sem isso o bloco de regra menor que a de referencia
    (o legal de regra constante) crescia muitas vezes a regra dele e prendia o titulo."""
    saida = []
    for a in an['atomos']:
        rs = [regras[el['id']] for el in a['els'] if mod_solver.conteudo_da_derivacao(el) and regras.get(el['id'])]
        saida.append(max(rs) / regra_ref if rs and regra_ref else 1.0)
    return saida


def atomos_efetivos(an, idx, g, serie_girada):
    """Atomos (do conjunto idx, na ordem) com o tamanho efetivo: cada um com o peso da hierarquia (_peso) e, com
    serie_girada, cada serie de itens iguais vira um atomo so, com os itens no outro eixo. Cada atomo leva 'membros': a
    caixa de cada elemento em unidades do KV ja pesadas, relativa ao canto do atomo."""
    at, vao = an['atomos'], an['vao']
    rels = an.get('rel_regra') or [1.0] * len(at)
    sers = [s for s in series(an) if all(i in idx for i in s)] if serie_girada else []
    em_serie = {i: s for s in sers for i in s}
    saida, feitos = [], set()
    for i in idx:
        if i in feitos:
            continue
        grupo = em_serie.get(i, [i])
        feitos.update(grupo)
        membros = {}
        peso = _peso(at[i], g, rels[i])
        if len(grupo) == 1:
            c = at[i]['caixa']
            for el in at[i]['els']:
                m = el['caixa']
                membros[el['id']] = [(m[0] - c[0]) * peso, (m[1] - c[1]) * peso, (m[2] - c[0]) * peso,
                                     (m[3] - c[1]) * peso]
            w, h = (c[2] - c[0]) * peso, (c[3] - c[1]) * peso
            caixa_kv = c
        else:
            caixa_kv = _uniao([at[j]['caixa'] for j in grupo])
            empilhada = (caixa_kv[3] - caixa_kv[1]) >= (caixa_kv[2] - caixa_kv[0])
            pos, maior = 0.0, 0.0
            for j in grupo:
                c = at[j]['caixa']
                cw, ch = (c[2] - c[0]) * peso, (c[3] - c[1]) * peso
                el = at[j]['els'][0]
                if empilhada:  # vira linha
                    membros[el['id']] = [pos, 0.0, pos + cw, ch]
                    maior = max(maior, ch)
                    pos += cw + vao * peso
                else:  # vira coluna
                    membros[el['id']] = [0.0, pos, cw, pos + ch]
                    maior = max(maior, cw)
                    pos += ch + vao * peso
            pos -= vao * peso
            w, h = (pos, maior) if empilhada else (maior, pos)
            for k, b in membros.items():  # os itens centrados atraves do bloco
                if empilhada:
                    d = (h - (b[3] - b[1])) / 2.0  # numero-neutro: centro
                    membros[k] = [b[0], d, b[2], d + b[3] - b[1]]
                else:
                    d = (w - (b[2] - b[0])) / 2.0  # numero-neutro: centro
                    membros[k] = [d, b[1], d + b[2] - b[0], b[3]]
        cx, cy = (caixa_kv[0] + caixa_kv[2]) / 2.0, (caixa_kv[1] + caixa_kv[3]) / 2.0  # numero-neutro: centro
        a = {'els': [el for j in grupo for el in at[j]['els']],
             'caixa': [cx - w / 2.0, cy - h / 2.0, cx + w / 2.0, cy + h / 2.0],  # numero-neutro: centro
             'caixa_kv': caixa_kv, 'membros': membros, 'peso': peso, 'serie': len(grupo) > 1}
        if 'col_mestre' in at[grupo[0]]:
            a['col_mestre'] = at[grupo[0]]['col_mestre']
        saida.append(a)
    return saida


def _an_efetivo(an, atomos):
    bb = _uniao([a['caixa_kv'] for a in atomos]) if atomos else an['bbox']
    return dict(an, atomos=atomos, bbox=bb, rel_regra=None)  # o peso ja esta nos atomos efetivos


# ------------------------------------------------------------------ o piso da 135 dentro do fluxo
def vizinhos_135(cf, fundo=()):
    """[(id a, id b, distancia no KV)]: os pares que a conferencia da 135 mede (o vizinho de conteudo mais perto em
    cada eixo, na mestre do KV, sem o legal colado), como em _conferir. Guardado no contexto do formato. fundo: os ids
    da figura de fundo da versao (n 202), que nao e vizinha de ninguem (guardado a parte)."""
    if fundo:
        cache = cf.setdefault('_viz_sem', {})
        if tuple(fundo) not in cache:
            cache[tuple(fundo)] = _vizinhos(cf, set(fundo))
        return cache[tuple(fundo)]
    if '_viz' not in cf:
        cf['_viz'] = _vizinhos(cf, set())
    return cf['_viz']


def _vizinhos(cf, fundo):
    colados = {e['id'] for e, _l in cf['an']['colados']}
    cont = [e for e in cf['kv']['elementos'] if mod_solver.conteudo_da_derivacao(e) and e['id'] not in colados and
            e['id'] not in fundo]
    saida = []
    for a in cont:
        ca = a['caixa']
        for (k0, k1), (o0, o1) in (((0, 2), (1, 3)), ((1, 3), (0, 2))):
            melhor = None
            for b in cont:
                cb = b['caixa']
                if b is a or _sobra(ca[o0], ca[o1], cb[o0], cb[o1]) <= 0:
                    continue
                gap = cb[k0] - ca[k1]
                if gap > 0 and (melhor is None or gap < melhor[0]):
                    melhor = (gap, b)
            if melhor is not None:
                saida.append((a['id'], melhor[1]['id'], melhor[0]))
    return saida


def _piso_135(cf):
    """O piso da 135 que o fluxo cumpre, com a folga derivacao.galeria_folga_135 sobre o da conferencia."""
    return limites.valor('derivacao.distancia_entre_linhas_min') * (1.0 + limites.valor('derivacao.galeria_folga_135'))


def _precisa(cf, at):
    """Matriz do vao minimo (em unidades efetivas, a multiplicar pela escala do fluxo) entre o fim do atomo i e o
    comeco do atomo j ao longo de uma trilha, para o par vizinho no KV nao ficar abaixo do piso da 135."""
    piso_d = _piso_135(cf)
    onde = {}
    for k, a in enumerate(at):
        for el in a['els']:
            onde[el['id']] = k
    n = len(at)
    m = [[0.0] * n for _ in range(n)]
    for ia, ib, gap in vizinhos_135(cf):
        if ia not in onde or ib not in onde or onde[ia] == onde[ib]:
            continue
        i, j = onde[ia], onde[ib]
        v = piso_d * gap * (at[i]['peso'] + at[j]['peso']) / 2.0  # numero-neutro: media das duas escalas
        m[i][j] = max(m[i][j], v)
        m[j][i] = max(m[j][i], v)
    return m


def _offsets(dims, kc, prec, vao, seq):
    """Inicio de cada atomo de seq ao longo da trilha (unidades efetivas), com o vao vao e o vao minimo da 135 (prec,
    ou nenhum) entre qualquer par da trilha. Devolve (inicios, comprimento)."""
    offs, fim = [], 0.0
    for p, k in enumerate(seq):
        ini = 0.0
        if p:
            ini = offs[-1] + dims[seq[p - 1]][kc] + vao
            if prec is not None:
                for q, m in enumerate(seq[:p]):
                    ini = max(ini, offs[q] + dims[m][kc] + prec[m][k])
        offs.append(ini)
        fim = max(fim, ini + dims[k][kc])
    return offs, fim


def _trilhas(prec, part, esp, vao):
    """(inicio de cada trilha, espessura total) atraves das trilhas, em unidades efetivas: o vao entre trilhas e o
    vao minimo da 135 entre blocos de trilhas diferentes."""
    n = len(part)
    tp = None
    if prec is not None:
        tp = [[max([prec[i][j] for i in part[a] for j in part[b]] or [0.0]) for b in range(n)] for a in range(n)]
    return _offsets([(e, e) for e in esp], 0, tp, vao, list(range(n)))


# ------------------------------------------------------------------ particoes
def particoes(n):
    """Toda divisao de n itens em ordem em trilhas contiguas."""
    for k in range(1, n + 1):
        for cortes in itertools.combinations(range(1, n), k - 1):
            b = (0,) + cortes + (n,)
            yield [list(range(b[i], b[i + 1])) for i in range(k)]


def _dims(an):
    return [(a['caixa'][2] - a['caixa'][0], a['caixa'][3] - a['caixa'][1]) for a in an['atomos']]


def _dist_estrutura(an, tipo, part):
    """Passos de distancia a estrutura da mestre: trilhas a mais ou a menos e a troca de colunas por linhas; as mesmas
    colunas da mestre ficam a zero."""
    tipo_m, k_m = an['estrutura']
    dist = abs(len(part) - k_m) + (0 if tipo == tipo_m else 1)
    if tipo_m == 'colunas' and k_m > 1 and tipo == 'colunas' and len(part) == k_m:
        if all(len({an['atomos'][i].get('col_mestre') for i in t}) == 1 for t in part):
            dist = 0
    return dist


def _comprimentos(dims, kc, prec, g):
    """{(i, j): comprimento da trilha com os atomos de i ate j - 1} (_offsets de cada trecho contiguo), num passe por
    inicio: o trecho de i ate j acrescenta o atomo j - 1 ao de i ate j - 1, com os mesmos inicios."""
    n = len(dims)
    compr = {}
    for i in range(n):
        offs, fim = [], 0.0
        for j in range(i, n):
            ini = 0.0
            if offs:
                ini = offs[-1] + dims[j - 1][kc] + g
                if prec is not None:
                    for q, m in enumerate(range(i, j)):
                        x = offs[q] + dims[m][kc] + prec[m][j]
                        if x > ini:  # max(ini, x), sem a chamada
                            ini = x
            offs.append(ini)
            x = ini + dims[j][kc]
            if x > fim:  # max(fim, x)
                fim = x
            compr[(i, j + 1)] = fim
    return compr


def avaliar_particao(an, quadro, s_cap, tipo, part, prec=None, compr=None, memo=None):
    """(pontuacao, escala, escala que cabe, espessura de cada trilha). A pontuacao e a escala com uma penalidade pela
    distancia a estrutura da mestre (desempata para o que a mestre ja faz). prec: os vaos minimos da 135 (_precisa).
    compr: os comprimentos dos trechos contiguos ja medidos (_comprimentos) no eixo da trilha, quando houver. memo: um
    dict so deste an e deste prec (_efetivos), que guarda o que nao depende da area (as espessuras, a espessura total
    das trilhas, o maior comprimento e a distancia a mestre): as mesmas contas, feitas uma vez por particao."""
    FW, FH = quadro[2] - quadro[0], quadro[3] - quadro[1]
    chave = ('avaliar', tipo, tuple(tuple(t) for t in part), compr is None) if memo is not None else None
    medidas = memo.get(chave) if memo is not None else None
    if medidas is None:
        dims, g = _dims(an), an['vao']
        ke, kc = (0, 1) if tipo == 'colunas' else (1, 0)
        esp = [max(dims[i][ke] for i in t) for t in part]
        comp = [compr[(t[0], t[-1] + 1)] if compr is not None else _offsets(dims, kc, prec, g, t)[1] for t in part]
        medidas = (esp, _trilhas(prec, part, esp, g)[1], max(comp), _dist_estrutura(an, tipo, part))
        if memo is not None:
            memo[chave] = medidas
    esp, tot_t, maior_c, dist = medidas
    tot_e, tot_c = (FW, FH) if tipo == 'colunas' else (FH, FW)
    s_fit = min(tot_e / tot_t, tot_c / maior_c)
    s = min(s_fit, s_cap)
    return s * (1 - limites.valor('derivacao.galeria_penalidade_estrutura') * dist), s, s_fit, esp


def melhor_particao(an, quadro, s_cap, tipos=('colunas', 'linhas'), excluir=(), prec=None, memo=None,
                    guardado=None):
    """(pontuacao, escala, escala que cabe, tipo, particao, espessuras) de maior pontuacao, ou None. Percorre as
    particoes na ordem de particoes() e corta o ramo cuja cota de cima da pontuacao nao passa da melhor ate ali: devolve
    a mesma particao da busca em todas, com o mesmo desempate, sem o custo dobrar a cada atomo. A cota usa o vao
    simples, que nunca passa do vao com a 135 (prec). memo: um dict onde guardar entre chamadas o que so depende das
    medidas dos atomos, do vao e de prec (os comprimentos dos trechos e os vaos da 135 entre trechos), so lido depois.
    guardado: um dict so deste an e deste prec (_efetivos), com o que nao depende da area em cada folha e o resultado
    de cada busca (lados, teto, tipos, excluidas), so lidos depois."""
    FW, FH = quadro[2] - quadro[0], quadro[3] - quadro[1]
    chave_b = ('melhor', FW, FH, s_cap, tuple(tipos), frozenset(excluir))
    if guardado is not None and chave_b in guardado:
        # a mesma busca, nos mesmos atomos e nos mesmos lados
        return guardado[chave_b]
    dims, g = _dims(an), an['vao']
    n = len(dims)
    pen = limites.valor('derivacao.galeria_penalidade_estrutura')
    tipo_m, k_m = an['estrutura']
    melhor = None
    if memo is None:
        memo = {}
    chave_prec = tuple(map(tuple, prec)) if prec is not None else None
    # vao minimo da 135 entre dois trechos (a0, a1, b0, b1): o mesmo max de _trilhas, medido uma vez
    tp = memo.setdefault(('tp', chave_prec), {})

    def vao_135(a0, a1, b0, b1):
        v = tp.get((a0, a1, b0, b1))
        if v is None:
            v = tp[(a0, a1, b0, b1)] = max([prec[x][y] for x in range(a0, a1) for y in range(b0, b1)] or [0.0])
        return v

    def nao_passa(cota):
        return melhor is not None and cota * (1 + FOLGA_COTA) + FOLGA_COTA <= melhor[0] + DESEMPATE

    for tipo in tipos:
        ke, kc = (0, 1) if tipo == 'colunas' else (1, 0)
        tot_e, tot_c = (FW, FH) if tipo == 'colunas' else (FH, FW)
        esp_a, comp_a = [d[ke] for d in dims], [d[kc] for d in dims]
        chave_c = ('compr', tuple(map(tuple, dims)), kc, chave_prec, g)
        if chave_c not in memo:
            # o resto a partir de cada atomo, com as mesmas contas (e os mesmos floats) que a cota fazia a cada no
            memo[chave_c] = (_comprimentos(dims, kc, prec, g),
                             [max(esp_a[i:]) for i in range(n)], [min(esp_a[i:]) for i in range(n)],
                             [max(comp_a[i:]) for i in range(n)], [sum(comp_a[i:]) for i in range(n)])
        compr, max_e, min_e, max_c, soma_c = memo[chave_c]
        for k in range(1, n + 1):
            fator = 1 - pen * (abs(k - k_m) + (0 if tipo == tipo_m else 1))

            def cota(i, j, soma_e, maior_c):
                """A pontuacao maxima de qualquer particao em k trilhas que fecha j trilhas ate o atomo i (soma das
                espessuras e maior comprimento delas): o resto leva ao menos o atomo mais espesso numa trilha e o mais
                fino em cada outra, e o maior comprimento nunca fica abaixo da media do que falta."""
                r = k - j  # de 1 a k: a ultima trilha e sempre o resto
                e = soma_e + max_e[i] + (r - 1) * min_e[i]
                c = max(maior_c, max_c[i], (soma_c[i] + g * (n - i - r)) / r)
                den_e = e + g * (k - 1)
                s_ub = min(tot_e / den_e if den_e > 0 else math.inf, tot_c / c if c > 0 else math.inf, s_cap)
                return s_ub * fator if fator > 0 else 0.0

            def descer(i, j, cortes, esps, soma_e, maior_c):
                """O ramo ja passou da cota (quem chama confere antes de descer, com a mesma melhor de entao)."""
                nonlocal melhor
                if j == k - 1:
                    b = [0] + cortes + [n]
                    part = [list(range(b[x], b[x + 1])) for x in range(k)]
                    if excluir and (tipo, tuple(len(t) for t in part)) in excluir:
                        return
                    # a mesma folha volta em cada quadro que o fluxo tenta: so a escala muda com ele
                    chave_f = ('folha', tipo, tuple(cortes))
                    med = guardado.get(chave_f) if guardado is not None else None
                    if med is None:
                        # avaliar_particao com o que a descida ja mediu: as mesmas operacoes na mesma ordem
                        esp = esps + [max(esp_a[i:])]  # deste an (max_e pode vir do memo, com 5 no lugar de 5.0)
                        offs, fim_t = [], 0.0  # _trilhas: _offsets atraves das trilhas
                        for p in range(k):
                            ini = 0.0
                            if p:
                                ini = offs[-1] + esp[p - 1] + g
                                if prec is not None:
                                    for q in range(p):
                                        v = tp.get((b[q], b[q + 1], b[p], b[p + 1]))
                                        if v is None:
                                            v = vao_135(b[q], b[q + 1], b[p], b[p + 1])
                                        v = offs[q] + esp[q] + v
                                        if v > ini:  # max(ini, v)
                                            ini = v
                            offs.append(ini)
                            v = ini + esp[p]
                            if v > fim_t:  # max(fim_t, v)
                                fim_t = v
                        med = (esp, fim_t, max([compr[(b[x], b[x + 1])] for x in range(k)]),
                               _dist_estrutura(an, tipo, part))
                        if guardado is not None:
                            guardado[chave_f] = med
                    esp, fim_t, maior_f, dist = med
                    s_fit = min(tot_e / fim_t, tot_c / maior_f)
                    s = min(s_fit, s_cap)
                    score = s * (1 - pen * dist)
                    if melhor is None or score > melhor[0] + DESEMPATE:
                        melhor = (score, s, s_fit, tipo, part, esp)
                    return
                e_t = None
                r = k - j - 1  # as trilhas que faltam depois do filho (a cota dele)
                for fim in range(i + 1, n - (k - 1 - j) + 1):
                    x = esp_a[fim - 1]
                    e_t = x if e_t is None or x > e_t else e_t  # max(esp_a[i:fim])
                    soma, x = soma_e + e_t, compr[(i, fim)]
                    maior = x if x > maior_c else maior_c
                    # a cota do filho aqui, sem a chamada para o ramo cortado (sem melhor ainda, nada se corta):
                    # as mesmas contas de cota(fim, j + 1, soma, maior) e nao_passa, na mesma ordem
                    if melhor is not None:
                        e = soma + max_e[fim] + (r - 1) * min_e[fim]
                        c = max(maior, max_c[fim], (soma_c[fim] + g * (n - fim - r)) / r)
                        den_e = e + g * (k - 1)
                        s_ub = min(tot_e / den_e if den_e > 0 else math.inf, tot_c / c if c > 0 else math.inf, s_cap)
                        c = s_ub * fator if fator > 0 else 0.0
                        if c * (1 + FOLGA_COTA) + FOLGA_COTA <= melhor[0] + DESEMPATE:
                            continue
                    descer(fim, j + 1, cortes + [fim], esps + [e_t], soma, maior)

            if melhor is None or not nao_passa(cota(0, 0, 0.0, 0.0)):
                descer(0, 0, [], [], 0.0, 0.0)
    if guardado is not None:
        guardado[chave_b] = melhor
    return melhor


def _mesma_geometria(a, b):
    """Uma trilha so de um tipo e a mesma coisa que cada atomo numa trilha do outro tipo."""
    la, lb = [len(t) for t in a[4]], [len(t) for t in b[4]]
    n = sum(la)
    return (la == [n] and lb == [1] * n) or (lb == [n] and la == [1] * n)


# ------------------------------------------------------------------ colocar
def _isotonica(v):
    """Ajuste nao decrescente de minimos quadrados (juntar vizinhos que violam a ordem)."""
    blocos = []
    for x in v:
        blocos.append([x, 1])
        while len(blocos) > 1 and blocos[-2][0] > blocos[-1][0]:
            a, b = blocos.pop(), blocos.pop()
            blocos.append([(a[0] * a[1] + b[0] * b[1]) / (a[1] + b[1]), a[1] + b[1]])
    saida = []
    for m, n in blocos:
        saida += [m] * n
    return saida


def _empilhar(offs, tam, alvo, lo, hi):
    """Inicio de cada item empilhado em ordem num eixo, com os inicios relativos offs (os vaos e a 135), dentro de
    [lo, hi], com o centro o mais perto possivel (minimos quadrados) do alvo."""
    q = _isotonica([a - t / 2.0 - o for a, t, o in zip(alvo, tam, offs)])  # numero-neutro: centro do item
    topo = max(hi - offs[-1] - tam[-1], lo)
    return [min(max(x, lo), topo) + o for x, o in zip(q, offs)]


def _cruz(c0, c1, b0, b1, trilha, a):
    """Deslocamento do atomo atraves da trilha: o centro dele fica no lugar relativo que tinha na caixa do conteudo."""
    cr = ((c0 + c1) / 2.0 - b0) / (b1 - b0) if b1 > b0 else 0.5  # numero-neutro: centro
    return min(max(cr * trilha - a / 2.0, 0.0), max(trilha - a, 0.0))  # numero-neutro: centro


def _inicio_cruz(u0, b0, b1, trilha, a):
    """Deslocamento do atomo atraves da trilha quando ele comeca onde a uniao do grupo dele comecava na caixa do
    conteudo (_lado_a_lado)."""
    cr = (u0 - b0) / (b1 - b0) if b1 > b0 else 0.0
    return min(max(cr * trilha, 0.0), max(trilha - a, 0.0))


def _lado_a_lado(at, seq, k0):
    """{indice do atomo: caixa no KV do grupo dele, ou None quando ele esta sozinho} dos atomos da trilha seq: os itens
    da mesma funcao que ficavam lado a lado no KV (a fileira de icones, a grade de informacoes: sobrepostos ao longo
    da trilha, eixo k0) e agora vao um depois do outro formam um grupo, e todos comecam onde a uniao deles comecava,
    alinhados atraves da trilha. Sem isso, cada um guardava o lugar que tinha na fileira e a fileira virava escada. Os
    blocos de funcoes diferentes guardam o lugar de cada um, como antes."""
    pai = {i: i for i in seq}

    def raiz(k):
        while pai[k] != k:
            k = pai[k]
        return k
    for i, j in itertools.combinations(seq, 2):
        a, b = at[i]['caixa_kv'], at[j]['caixa_kv']
        mesma = {el['funcao'] for el in at[i]['els']} == {el['funcao'] for el in at[j]['els']}
        if mesma and _sobra(a[k0], a[k0 + 2], b[k0], b[k0 + 2]) > 0:
            pai[raiz(j)] = raiz(i)
    grupos = {}
    for i in seq:
        grupos.setdefault(raiz(i), []).append(i)
    return {i: _uniao([at[j]['caixa_kv'] for j in grupos[raiz(i)]]) if len(grupos[raiz(i)]) > 1 else None for i in seq}


def _grupos_de_alinhamento(at, seq, kc, tol):
    """{indice do atomo: (modo, ref, membros)} dos atomos de seq (os que nao estao num grupo de _lado_a_lado, que tem
    prioridade) alinhados no KV atraves da trilha (eixo kc): os que comecam juntos (modo 'inicio', ref o menor dos
    comecos), depois os que acabam juntos ('fim', o maior dos fins), depois os de mesmo centro ('centro', a media dos
    centros), cada um na caixa do KV. Ligacao simples na ordem do valor: dois vizinhos a menos de tol ficam no mesmo
    grupo; o atomo agrupado num criterio sai dos seguintes. So grupos de dois ou mais (n 216, 2: acaba a escada)."""
    saida = {}
    for modo, valor in (('inicio', lambda c: c[kc]), ('fim', lambda c: c[kc + 2]),
                        ('centro', lambda c: (c[kc] + c[kc + 2]) / 2.0)):  # numero-neutro: centro
        livres = sorted((valor(at[i]['caixa_kv']), i) for i in seq if i not in saida)
        grupo = []
        for v, i in livres + [(math.inf, None)]:
            if grupo and v - grupo[-1][0] > tol:
                if len(grupo) > 1:
                    vs = [x[0] for x in grupo]
                    ref = min(vs) if modo == 'inicio' else max(vs) if modo == 'fim' else statistics.mean(vs)
                    for _v, j in grupo:
                        saida[j] = (modo, ref, tuple(x[1] for x in grupo))
                grupo = []
            if i is not None:
                grupo.append((v, i))
    return saida


def _atraves(at, seq, grupo, dims, s, kc, trilha, bb, tol, centro, folga=0.0):
    """{indice do atomo: deslocamento atraves da trilha}. Sozinho, o centro relativo que tinha na caixa do conteudo
    (_cruz); no grupo de _lado_a_lado, o comeco da uniao do grupo (_inicio_cruz). Os alinhados no KV
    (_grupos_de_alinhamento; n 216, 2) ficam alinhados: o lugar relativo da referencia na caixa do conteudo, sem o
    maior do grupo passar da trilha; no grupo que comeca junto, sem passar da trilha mais a folga (o espaco livre
    depois dela, que colocar mede: a arte livre ate o quadro do membro). Sem a folga, o bloco que enche a trilha (o
    titulo da coluna do conteudo) levava o grupo todo para o comeco dela, e o recuo do KV sumia. centro (a versao
    centralizada da peca em pe, n 216, 3; so nas colunas): os atomos
    que nao sao marca centrados na trilha, e a marca no comeco do proximo atomo da trilha que nao e marca (do anterior,
    quando nao ha proximo) quando o centro dela ficava na metade do comeco da caixa do conteudo do KV; na metade do
    fim, no fim dele; a menos da tolerancia do meio, no eixo (n 225: o logo guarda o lado do KV). Dos dois lados, a
    marca mais larga que o texto fica no eixo, e nunca passa para a outra metade nem do fim da trilha (n 225). A marca
    que o KV alinhava ao comeco de um texto (com ou sem o fim) vai sempre ao comeco desse texto, com o mesmo piso (n
    225); a fileira de marcas de _lado_a_lado decide uma vez, pela uniao dela no KV, e vai junta (n 225), salvo a
    marca dela que o KV centrava no texto ou alinhava a outra borda dele, que segue a regra dela, e o que fica decide
    pela uniao do que ficou (n 225, 3a leva);
    a marca que o KV ja centrava no texto (no grupo de mesmo centro com
    um atomo que nao e marca, ou com o centro a menos da tolerancia do de um atomo de texto da trilha; n 217, 3) fica
    centrada na trilha, como o texto, e a marca que o KV alinhava ao fim do texto, e nao ao comeco dele, vai ao fim
    desse texto, sem passar do eixo para a metade do comeco e sem trocar de lado (n 218, 1 e n 225). O atomo e marca
    so quando todos os elementos dele sao de classe marca: o atomo misto (a chamada que divide o atomo com o logo ao
    lado dela, qualquer que seja o tamanho do logo) fica centralizado como um bloco so, como o bloco da base
    (_na_base). O atomo mais largo que a trilha (o fluxo no piso da 133) fica centrado nela tambem, com a sobra
    dividida pelos dois lados, e nao encostado no comeco: senao ele saia do eixo dos outros. So as caixas: as linhas do paragrafo mantem o alinhamento do KV."""
    a = {i: dims[i][kc] * s for i in seq}
    out = {}
    for i in seq:
        c, u = at[i]['caixa'], grupo[i]
        out[i] = _cruz(c[kc], c[kc + 2], bb[kc], bb[kc + 2], trilha, a[i]) if u is None else \
            _inicio_cruz(u[kc], bb[kc], bb[kc + 2], trilha, a[i])
    b0, b1 = bb[kc], bb[kc + 2]
    alinhados = _grupos_de_alinhamento(at, [i for i in seq if grupo[i] is None], kc, tol)
    if b1 > b0:
        for i, (modo, ref, membros) in alinhados.items():
            maior = max(a[j] for j in membros)
            cr = (ref - b0) / (b1 - b0)
            if modo == 'inicio':
                out[i] = min(max(cr * trilha, 0.0), max(trilha + folga - maior, 0.0))
            elif modo == 'fim':
                # o maior mais largo que a trilha comeca nela (o fim do grupo passa dela), e os outros acabam com ele
                out[i] = max(min(max(cr * trilha, maior), trilha), maior) - a[i]
            else:
                # o maior mais largo que a trilha fica centrado nela, com a sobra dividida pelos dois lados (como na
                # versao centralizada), e os outros no mesmo eixo; senao ele ficava no comeco, fora do eixo dos outros
                meio = min(max(cr * trilha, maior / 2.0), trilha - maior / 2.0)  # numero-neutro: centro
                if maior > trilha:
                    meio = trilha / 2.0  # numero-neutro: centro
                out[i] = meio - a[i] / 2.0  # numero-neutro: centro
    if centro:
        marca = {i for i in seq if all(el['classe'] == 'marca' for el in at[i]['els'])}
        for i in seq:
            if i not in marca:
                out[i] = (trilha - a[i]) / 2.0  # numero-neutro: centro

        def _junto_ao_texto(c, modo, membros, lado):
            # os atomos de texto da trilha a que a marca (a caixa c dela no KV) se alinhava no KV pelo lado (inicio,
            # fim ou centro; vazio quando nenhum): no grupo de alinhamento (n 216, 2) com ela, ou a menos da
            # tolerancia da n 168 dela, mesmo quando o texto entrou num grupo de outro criterio
            ponto = {'inicio': lambda x: x[kc], 'fim': lambda x: x[kc + 2],
                     'centro': lambda x: (x[kc] + x[kc + 2]) / 2.0}[lado]  # numero-neutro: centro
            return [j for j in seq if j not in marca and
                    ((modo == lado and j in membros) or abs(ponto(at[j]['caixa_kv']) - ponto(c)) <= tol)]

        def _borda(c, solta):
            # a borda do texto que a caixa c do KV segue, na ordem dos ramos abaixo ('centro', 'fim' ou 'inicio');
            # sem alinhamento com texto, None, ou o lado dela na caixa do conteudo do KV quando solta (o ramo do viz)
            if _junto_ao_texto(c, None, (), 'centro'):
                return 'centro'
            inicio = _junto_ao_texto(c, None, (), 'inicio')
            if _junto_ao_texto(c, None, (), 'fim') and not inicio:
                return 'fim'
            if inicio or not solta:
                return 'inicio' if inicio else None
            lado = (c[kc] + c[kc + 2]) / 2.0 - (b0 + b1) / 2.0  # numero-neutro: centro
            return 'centro' if abs(lado) <= tol else 'fim' if lado > 0 else 'inicio'
        # n 225 (3a leva): a marca da fileira que o KV centrava no texto (n 217, 3), ou alinhava a uma borda do texto
        # diferente da que a fileira segue, sai do bloco e segue a regra dela; as da mesma borda continuam juntas. Com
        # a fileira mandando sempre, o logo centrado no titulo ao lado de um que acabava com ele ia 284 px do eixo
        fileira = dict(grupo)

        def _do_bloco(i):
            # a caixa no KV do que ficou na fileira de i: a uniao dos que nao sairam. As marcas que sairam nao decidem
            # o lado nem a borda das que ficaram: pela uniao da fileira inteira, o logo solto da metade do comeco ia ao
            # fim do apoio com a fileira, depois de sair dela o logo que acabava com o apoio, e a ordem do KV virava
            return _uniao([at[j]['caixa_kv'] for j in seq if fileira[j] == fileira[i]])
        while True:
            # refeito ate estabilizar: sem uma marca que saiu, a uniao do que ficou pode seguir outra borda, e a marca
            # que seguia a borda de antes sai tambem (a centrada no titulo ia ao comeco do texto com o logo solto)
            saem = [i for i in seq if i in marca and fileira[i] is not None and
                    _borda(at[i]['caixa_kv'], False) not in (None, _borda(_do_bloco(i), True))]
            if not saem:
                break
            for i in saem:
                fileira[i] = None
        feitas = set()
        for n, i in enumerate(seq):
            if i in marca and i not in feitas:
                # n 225: a fileira de marcas que _lado_a_lado junta (os logos de parceiro lado a lado no KV) decide
                # uma vez, pela caixa da uniao dela no KV, e todas vao juntas a mesma referencia (o comeco do texto, o
                # eixo ou o fim do texto, com o mesmo piso, o do maior). Cada uma pelo proprio centro, a fileira virava
                # escada. A marca sozinha (ou que saiu da fileira) e o bloco de uma
                bloco = [i] if fileira[i] is None else [j for j in seq if j in marca and fileira[j] == fileira[i]]
                feitas.update(bloco)
                c = at[i]['caixa_kv'] if fileira[i] is None else _do_bloco(i)
                maior = max(a[j] for j in bloco)
                viz = [j for j in seq[n + 1:] if j not in marca] or [j for j in seq[:n][::-1] if j not in marca]
                modo, _ref, membros = alinhados.get(i, (None, None, ()))
                inicio = _junto_ao_texto(c, modo, membros, 'inicio')
                if _junto_ao_texto(c, modo, membros, 'centro'):
                    # n 217, 3: a marca que o KV ja centrava no texto (o grupo de mesmo centro da n 216, 2, ou o
                    # centro dela a menos da tolerancia da n 168 do de um atomo de texto da trilha, mesmo quando o
                    # texto entrou no grupo que comeca ou acaba junto) continua centrada, como o texto
                    for j in bloco:
                        out[j] = (trilha - a[j]) / 2.0  # numero-neutro: centro
                elif _junto_ao_texto(c, modo, membros, 'fim') and not inicio:
                    # n 218, 1 e n 225: a marca que o KV alinhava ao fim do texto (e nao ao comeco dele) vai ao fim
                    # do texto a que ela se alinhava (o primeiro depois dela na trilha; sem ele, o ultimo antes), como a
                    # marca solta da metade do fim, com o mesmo piso no eixo: mais larga que o texto, ela fica no
                    # eixo, e nunca passa para a metade do comeco. No comeco do texto, ela trocava de lado
                    fim = set(_junto_ao_texto(c, modo, membros, 'fim'))
                    t = next(j for j in seq[n + 1:] + seq[:n][::-1] if j in fim)
                    ref = max(out[t] + a[t], (trilha + maior) / 2.0)  # numero-neutro: centro
                    for j in bloco:
                        out[j] = ref - a[j]
                elif inicio:
                    # n 225: a marca que o KV alinhava ao comeco de um texto (com ou sem o fim, n 218, 1) vai ao
                    # comeco desse texto (o primeiro depois dela na trilha; sem ele, o ultimo antes), e nao ao do
                    # texto vizinho, qualquer que seja o lado dela no KV: no comeco do vizinho, o logo da metade do
                    # fim que acabava com o titulo e comecava com o apoio ia 250 px para a metade do comeco
                    ini = set(inicio)
                    t = next(j for j in seq[n + 1:] + seq[:n][::-1] if j in ini)
                    for j in bloco:
                        out[j] = min(out[t], (trilha - maior) / 2.0)  # numero-neutro: centro
                elif viz:
                    # n 225: a marca sem alinhamento com o texto guarda o lado do KV. Pelo centro dela na
                    # caixa do conteudo do KV: a menos da tolerancia do meio, no eixo central; na metade do fim, no
                    # fim do texto (o espelho do comeco); na metade do comeco, no comeco do texto, como antes
                    lado = (c[kc] + c[kc + 2]) / 2.0 - (b0 + b1) / 2.0  # numero-neutro: centro
                    if abs(lado) <= tol:
                        for j in bloco:
                            out[j] = (trilha - a[j]) / 2.0  # numero-neutro: centro
                    elif lado > 0:
                        # no fim do texto (que pode acabar depois da trilha, quando e mais largo que ela), sem passar
                        # do eixo para o outro lado: a marca mais larga que o texto (ou que a trilha) fica no eixo. No
                        # fim do texto mais estreito que ela, o centro dela ia para a metade do comeco, e a ordem do KV
                        # virava (o logo do canto ao lado do legal estreito: a versao centralizada saia da galeria)
                        ref = max(out[viz[0]] + a[viz[0]], (trilha + maior) / 2.0)  # numero-neutro: centro
                        for j in bloco:
                            out[j] = ref - a[j]
                    else:
                        # no comeco do texto (que pode comecar antes da trilha, quando e mais largo que ela), com o
                        # mesmo piso no eixo do lado do fim (n 225): a marca mais larga que o texto (ou que a trilha)
                        # fica no eixo, e nunca passa para a metade do fim (no comeco da chamada estreita, o logo
                        # largo passava ate 68 px do eixo); assim ela tambem nao passa do fim da trilha
                        for j in bloco:
                            out[j] = min(out[viz[0]], (trilha - maior) / 2.0)  # numero-neutro: centro
    return out


def colocar(an2, prec, quadro, s, tipo, part, esp, espelhar, distrib, centro=False, fim_livre=None):
    """Caixas dos elementos dos atomos efetivos para (tipo, particao) na escala s. espelhar: inverte ao longo do lado
    maior do quadro (a ordem das trilhas, quando elas correm nele; a ordem dentro de cada trilha, senao). distrib:
    'espalhada' (as trilhas com o mesmo espaco entre si e as bordas, quando esse espaco cumpre a 135; senao juntas pelo
    vao minimo, no centro), 'inicio' ou 'fim' (juntas contra aquele lado). Atraves da trilha, _atraves: os blocos
    alinhados no KV continuam alinhados (n 216, 2), e centro (a versao centralizada, n 216, 3) centra as colunas.
    fim_livre (so nas colunas): o x ate onde o espaco depois da ultima trilha esta livre (a arte livre no fim, _gerar);
    o grupo que comeca junto pode passar da trilha ate ele (ou ate o vao antes da proxima trilha) e guardar o recuo do
    KV. None: sem folga, como antes."""
    at, g = an2['atomos'], an2['vao']
    fx0, fy0, fx1, fy1 = quadro
    FW, FH = fx1 - fx0, fy1 - fy0
    dims = _dims(an2)
    colunas = tipo == 'colunas'
    trilhas_no_longo = colunas == (_eixo_longo(FW, FH) == 'x')
    ordem_t = list(range(len(part)))
    inverte_dentro = espelhar and not trilhas_no_longo
    if espelhar and trilhas_no_longo:
        ordem_t = ordem_t[::-1]
    main0, main_tot = (fx0, FW) if colunas else (fy0, FH)
    esp_s = [v * s for v in esp]
    sobra = main_tot - sum(esp_s)
    offs, tot_t = _trilhas(prec, [part[k] for k in ordem_t], [esp[k] for k in ordem_t], g)
    offs = [o * s for o in offs]
    tot_t *= s
    esp_o = [esp_s[k] for k in ordem_t]
    if distrib == 'espalhada':
        passo = sobra / (len(part) + 1) if len(part) > 1 else sobra / 2.0  # numero-neutro: centro
        iguais, p0 = [], main0 + passo
        for e_ in esp_o:
            iguais.append(p0)
            p0 += e_ + passo
        if all(iguais[k] - iguais[0] >= offs[k] - FOLGA_COTA for k in range(len(iguais))):
            inicio = {k: iguais[n_] for n_, k in enumerate(ordem_t)}
        else:
            base = main0 + max(0.0, (main_tot - tot_t) / 2.0)  # numero-neutro: centro
            inicio = {k: base + offs[n_] for n_, k in enumerate(ordem_t)}
    else:
        base = main0 if distrib == 'inicio' else main0 + main_tot - tot_t
        inicio = {k: base + offs[n_] for n_, k in enumerate(ordem_t)}
    un = len(part) > 1 or distrib != 'espalhada'
    bb = an2['bbox']
    lo_c, hi_c = (fy0, fy1) if colunas else (fx0, fx1)
    Dm = an2['Hm'] if colunas else an2['Wm']
    k0 = 1 if colunas else 0
    kc = 1 - k0
    # n 216, 2: a tolerancia da n 168 (a mesma do alinhar da edicao), sobre o lado maior do KV
    tol = limites.valor('derivacao.alinhamento_intencao_tolerancia') * max(an2['Wm'], an2['Hm'])
    caixas = {}
    for k in ordem_t:
        seq = list(part[k])
        larg = [dims[i][k0] * s for i in seq]
        alvo = [lo_c + (at[i]['caixa'][k0] + at[i]['caixa'][k0 + 2]) / 2.0 / Dm * (hi_c - lo_c) for i in seq]  # numero-neutro: centro
        # a marca que fecha a pilha vai para o fim dela (o fluxo B sem priors)
        if len(seq) > 1 and any(el['classe'] == 'marca' for el in at[seq[-1]]['els']):
            alvo[-1] = hi_c - larg[-1] / 2.0  # numero-neutro: centro
        if inverte_dentro:
            seq, larg = seq[::-1], larg[::-1]
            alvo = [lo_c + hi_c - a for a in alvo[::-1]]
        offs_t = [o * s for o in _offsets(dims, k0, prec, g, seq)[0]]
        grupo = _lado_a_lado(at, seq, k0)
        trilha = esp_s[k] if un else (FW if colunas else FH)
        folga = 0.0
        if colunas and fim_livre is not None:
            x_ini = inicio[k] if un else fx0
            depois = [inicio[j] for j in ordem_t if un and inicio[j] > x_ini]
            lim = min(depois) - g * s if depois else fim_livre
            folga = max(lim - (x_ini + trilha), 0.0)
        desl = _atraves(at, seq, grupo, dims, s, kc, trilha, bb, tol, centro and colunas, folga)
        for i, ini in zip(seq, _empilhar(offs_t, larg, alvo, lo_c, hi_c)):
            if colunas:
                x = (inicio[k] if un else fx0) + desl[i]
                y = ini
            else:
                y = (inicio[k] if un else fy0) + desl[i]
                x = ini
            for eid, m in at[i]['membros'].items():
                caixas[eid] = [x + s * m[0], y + s * m[1], x + s * m[2], y + s * m[3]]
    return caixas

# ------------------------------------------------------------------ cena e arte
def _fundo(e, bm, bf, W, H):
    """Elemento fora do fluxo (cena, arte que sangra): a escala da regra, crescida para cada lado que sangra continuar
    sangrando; posicao proporcional a da mestre, presa aos lados que sangram."""
    Wm, Hm = bm
    c, a = e['caixa'], e.get('caixa_asset') or e['caixa']
    s = mod_escala.escala(e['regra'], bm, bf) or 1.0
    sg = e['sangra']
    if sg['esq'] and sg['dir']:
        s = max(s, W / (a[2] - a[0]))
    if sg['topo'] and sg['base']:
        s = max(s, H / (a[3] - a[1]))
    w, h = (c[2] - c[0]) * s, (c[3] - c[1]) * s
    x0 = (c[0] + c[2]) / 2.0 / Wm * W - w / 2.0  # numero-neutro: centro
    y0 = (c[1] + c[3]) / 2.0 / Hm * H - h / 2.0  # numero-neutro: centro
    dl, dt, dr, db = (a[0] - c[0]) * s, (a[1] - c[1]) * s, (a[2] - c[2]) * s, (a[3] - c[3]) * s
    if sg['esq'] and sg['dir']:
        x0 = min(-dl, max(x0, W - w - dr))
    elif sg['esq']:
        x0 = -dl
    elif sg['dir']:
        x0 = W - w - dr
    if sg['topo'] and sg['base']:
        y0 = min(-dt, max(y0, H - h - db))
    elif sg['topo']:
        y0 = -dt
    elif sg['base']:
        y0 = H - h - db
    return [x0, y0, x0 + w, y0 + h]


def _fundo_da_figura(e, bm, bf, W, H):
    """(caixa, lados que sangram) da figura de fundo (figura_de_fundo; decisoes-v1.md, n 202): a escala da regra e a
    posicao de _fundo, sem passar da borda que nao sangra quando cabe. No eixo em que a figura e maior que o formato,
    ela fica centrada pelo centro dela e sangra dos dois lados desse eixo: o corte dela nunca fica a vista nem fora do
    quadro. O lado que ela passa a cruzar para continuar presa a borda que sangra tambem passa a sangrar."""
    c = _fundo(e, bm, bf, W, H)
    sg = dict(e['sangra'])
    for (k0, k1), D, ini, fim in (((0, 2), W, 'esq', 'dir'), ((1, 3), H, 'topo', 'base')):
        t = c[k1] - c[k0]
        if t > D:
            o = (D - t) / 2.0  # numero-neutro: centro
            sg[ini] = sg[fim] = True
        else:
            o = c[k0]
            if not sg[ini] and not sg[fim]:
                o = min(max(o, 0.0), D - t)
            elif not sg[ini] and o < 0.0:
                sg[ini] = True
            elif not sg[fim] and o + t > D:
                sg[fim] = True
        c[k0], c[k1] = o, o + t
    return c, sg


def arte_do_kv(an, fx):
    """('inicio' | 'fim', fracao do lado maior do KV ate onde vai o conteudo) quando o KV sem figura tem o conteudo
    todo de um lado e ao menos derivacao.galeria_arte_do_kv_livre_min do lado maior livre do outro: a arte do KV fica
    desse outro lado (23/11, n 204). None no resto."""
    if fx is not None or not an['atomos']:
        return None
    Wm, Hm = an['Wm'], an['Hm']
    b = _uniao([an['bbox']] + [e['caixa'] for e, _l in an['colados']])
    k0, k1, D = (0, 2, Wm) if _eixo_longo(Wm, Hm) == 'x' else (1, 3, Hm)
    livre = limites.valor('derivacao.galeria_arte_do_kv_livre_min')
    if (D - b[k1]) / D >= livre:
        return 'fim', b[k1] / D
    if b[k0] / D >= livre:
        return 'inicio', 1.0 - b[k0] / D
    return None


def fracao_do_conteudo(cf):
    """A parte do lado maior do quadro que o conteudo ocupa na versao com a imagem livre: derivacao.galeria_conteudo_fracao,
    ou, no KV com a arte de um lado (arte_do_kv; 23/11, n 204), a media entre a parte do KV e a que mantem a proporcao
    do bloco do conteudo do KV no formato, entre derivacao.galeria_conteudo_fracao_min_sobre_kv vezes a do KV e
    derivacao.galeria_conteudo_fracao."""
    teto = limites.valor('derivacao.galeria_conteudo_fracao')
    arte = cf.get('_arte_do_kv')
    if arte is None:
        return teto
    f = arte[1]
    Wm, Hm = cf['bm']
    W, H = cf['W'], cf['H']
    Lk, Ck = max(Wm, Hm), min(Wm, Hm)
    longo_f = _eixo_longo(W, H)
    Lf, Cf = (W, H) if longo_f == 'x' else (H, W)
    if longo_f == _eixo_longo(Wm, Hm):
        a = f * Lk * Cf / (Ck * Lf)
    else:
        a = Ck * Cf / (f * Lk * Lf)
    minimo = limites.valor('derivacao.galeria_conteudo_fracao_min_sobre_kv') * f
    return min(max((f + a) / 2.0, minimo), max(teto, minimo))  # numero-neutro: media


def tirados(kv):
    """Os grafismos que a galeria tira das versoes (23/11, n 204; o DA devolve na tela com um clique): [(id, motivo)].
    A caixa do conteudo e a que junta o texto e a marca do fluxo. Sai:
      - 'solto': o grafismo que nao sangra e fica inteiro fora da caixa do conteudo (as etiquetas soltas sobre a arte);
      - 'sob_o_conteudo': o grafismo que sangra num canto (um lado, ou dois lados vizinhos) e fica, em ao menos
        derivacao.galeria_arte_sob_conteudo_min da area dele, dentro da caixa do conteudo (o brilho atras do texto).
        O que sangra em dois lados opostos atravessa a peca (o filete entre o texto e a arte) e fica.
    So a funcao grafismo: a imagem, o sujeito, o fundo e o veu nunca saem. Na calibracao de 23/11, o DA tirou esses
    grafismos em todos os formatos que diagramou de novo."""
    cont = [e for e in kv['elementos'] if mod_solver.conteudo_da_derivacao(e) and em_fluxo(e)]
    if not cont:
        return []
    cz = _uniao([e['caixa'] for e in cont])
    frac = limites.valor('derivacao.galeria_arte_sob_conteudo_min')
    saida = []
    for e in kv['elementos']:
        if e['funcao'] != 'grafismo' or mod_solver.conteudo_da_derivacao(e):
            continue
        c, sg = e['caixa'], e['sangra']
        a = _area(c)
        if not a:
            continue
        if not any(sg.values()):
            if not _inter(c, cz):
                saida.append((e['id'], 'solto'))
        elif not (sg['esq'] and sg['dir']) and not (sg['topo'] and sg['base']) and _inter(c, cz) >= frac * a:
            saida.append((e['id'], 'sob_o_conteudo'))
    return saida


def _presos_ao_fundo(cf, caixas):
    """As caixas com os grafismos tirados (tirados) presos a arte: a mesma transformacao do fundo do canvas inteiro
    na versao (onde eles voltam quando o DA os devolve), ou a posicao de _fundo sem fundo."""
    tir = cf.get('_tirados') or ()
    if not tir:
        return caixas
    por = {e['id']: e for e in cf['kv_inteiro']['elementos']}
    fundo = next((e for e in cf['kv']['elementos'] if e['funcao'] == 'fundo' and all(e['sangra'].values())
                  and e['id'] in caixas), None)
    saida = dict(caixas)
    for k, _motivo in tir:
        e = por[k]
        if fundo is None:
            saida[k] = _fundo(e, cf['bm'], cf['bf'], cf['W'], cf['H'])
            continue
        f, fc, c = fundo['caixa'], caixas[fundo['id']], e['caixa']
        s = (fc[2] - fc[0]) / (f[2] - f[0]) if f[2] > f[0] else 1.0
        saida[k] = [fc[0] + (c[0] - f[0]) * s, fc[1] + (c[1] - f[1]) * s, fc[0] + (c[2] - f[0]) * s,
                    fc[1] + (c[3] - f[1]) * s]
    return saida


def frase_dos_tirados(cf):
    """A frase da versao que tirou grafismos (tirados), ou None."""
    tir = cf.get('_tirados') or ()
    if not tir:
        return None
    soltos = sum(1 for _k, m in tir if m == 'solto')
    partes = []
    if soltos:
        partes.append('o grafismo solto sobre a arte' if soltos == 1 else 'os %d grafismos soltos sobre a arte' % soltos)
    sob = sum(1 for _k, m in tir if m == 'sob_o_conteudo')
    if sob:
        partes.append('o grafismo atrás do conteúdo' if sob == 1 else 'os %d grafismos atrás do conteúdo' % sob)
    return 'O Vapt tirou %s desta versão. Para devolver, clique em "Devolver".' % _juntar(partes)


def arte_parcial(kv):
    """A maior base que sangra em parte dos lados (nao em todos) e cobre derivacao.galeria_arte_area_min do canvas:
    a arte que vira bloco na faixa da imagem livre."""
    A = float(kv['largura']) * float(kv['altura'])
    minimo = limites.valor('derivacao.galeria_arte_area_min')
    melhor = None
    for e in kv['elementos']:
        sg = e['sangra']
        if mod_solver.conteudo_da_derivacao(e) or e['classe'] != 'base' or not any(sg.values()) or all(sg.values()):
            continue
        c = e['caixa']
        area = (c[2] - c[0]) * (c[3] - c[1])
        if area >= minimo * A and (melhor is None or area > melhor[0]):
            melhor = (area, e)
    return melhor[1] if melhor else None


def _arte_em_banda(e, banda, longo, W, H):
    """A arte cobrindo a faixa livre, presa a borda de dentro (a que encosta no conteudo) e centrada atraves; sangra
    no lado de fora e nos dois lados atraves (o lado de dentro fica no canvas). Quando a arte precisa passar do
    comprimento da faixa para cobrir atraves, o que sobra sai pelo lado de fora da peca, nunca por baixo do conteudo."""
    c = e['caixa']
    w0, h0 = c[2] - c[0], c[3] - c[1]
    b0, b1, lado = banda
    if longo == 'x':
        s = max((b1 - b0) / w0, H / h0)
        w, h = w0 * s, h0 * s
        x0, y0 = (b0 if lado == 'fim' else b1 - w), (H - h) / 2.0  # numero-neutro: centro
        sg = {'esq': lado == 'inicio', 'dir': lado == 'fim', 'topo': True, 'base': True}
    else:
        s = max((b1 - b0) / h0, W / w0)
        w, h = w0 * s, h0 * s
        x0, y0 = (W - w) / 2.0, (b0 if lado == 'fim' else b1 - h)  # numero-neutro: centro
        sg = {'esq': True, 'dir': True, 'topo': lado == 'inicio', 'base': lado == 'fim'}
    return [x0, y0, x0 + w, y0 + h], sg


# ------------------------------------------------------------------ contexto do formato
def _contexto_da_galeria(ctx, kv, formato, specs=None, arquivo_specs=None, params=None):
    """O contexto das versoes da galeria (variantes, variante_para_grupo): o de _contexto montado sem os grafismos
    tirados (tirados; 23/11, n 204), que nao entram no fluxo, no solver, na nota nem na conferencia. kv_inteiro leva a
    mestre toda, para a versao sair com todos os elementos; o esperado da validacao e o da mestre toda, com os tirados
    como apagados."""
    tir = tirados(kv)
    if not tir:
        return _contexto(ctx, kv, formato, specs, arquivo_specs, params)
    fora = {k for k, _m in tir}
    reduzida = dict(kv, elementos=[e for e in kv['elementos'] if e['id'] not in fora])
    cf = _contexto(ctx, reduzida, formato, specs, arquivo_specs, params)
    bm, bf = cf['bm'], cf['bf']
    cf['regras'] = dict(cf['regras'], **{e['id']: mod_escala.escala(e['regra'], bm, bf) for e in kv['elementos']
                                         if e['id'] in fora})
    cf.update(kv_inteiro=kv, _tirados=tir, esperado=mod_nucleo._esperado(ctx, kv))
    return cf


def _contexto(ctx, kv, formato, specs=None, arquivo_specs=None, params=None):
    """O que a galeria precisa de um formato: composicao, areas da folha, base do calculo, regra de cada elemento,
    escala de referencia do conteudo, os blocos da mestre, a figura e as faixas de borda."""
    if specs is None:
        specs, arquivo_specs = mod_formatos.specs_do_job(ctx['pasta']) if ctx.get('pasta') else ({}, None)
    params = params or mod_formatos.parametros(ctx.get('pasta'), ctx['briefing'])
    W, H = (float(v) for v in mod_formatos.composicao(formato))
    areas = mod_formatos.areas(formato, specs.get(formato['chave']), arquivo_specs)
    bf = mod_formatos.base_do_formato(formato, areas, params['base']['valor'])
    bm = (float(kv['largura']), float(kv['altura']))
    regras = {e['id']: mod_escala.escala(e['regra'], bm, bf) for e in kv['elementos']}
    rc = [regras[e['id']] for e in kv['elementos'] if mod_solver.conteudo_da_derivacao(e) and regras[e['id']]]
    an = analisar(kv)
    an['rel_regra'] = regras_relativas(an, regras, statistics.median(rc) if rc else 1.0)
    base_q = (areas.get('area_segura') or areas.get('area_util') or {}).get('caixa') or [0.0, 0.0, W, H]
    ins = an['margem_rel'] * min(W, H)
    quadro = [max(base_q[0], ins), max(base_q[1], ins), min(base_q[2], W - ins), min(base_q[3], H - ins)]
    # n 216, 1: na peca em pe, as laterais do fluxo saem do respiro do conteudo do KV, e nao do item mais colado a borda.
    # n 217, 6 (revisa a 216, 1): no formato deitado, as laterais tambem saem do respiro do conteudo do KV, medido na
    # largura: a borda lateral mais perto da caixa do conteudo, em fracao da largura do KV, vezes a largura do formato
    # (com o teto da margem, derivacao.galeria_margem_max_lado_curto, e nunca abaixo da margem de antes). O topo, a base
    # e o quadrado ficam como antes (no quadrado, o respiro da peca em pe piorava o banner, e o da largura nao muda
    # nada medido). O quadro do membro (cf['quadro']: o alinhar a margem, o palco, a copia entre familias) nao muda
    quadro_do_fluxo = list(quadro)
    orient = mod_escala.orientacao(W, H)
    if orient == 'vertical':
        ins_c = an['margem_conteudo_rel'] * min(W, H)
        quadro_do_fluxo = [max(base_q[0], ins_c), quadro[1], min(base_q[2], W - ins_c), quadro[3]]
    elif orient == 'horizontal':
        b = an['bbox']
        borda = min(b[0], an['Wm'] - b[2]) / an['Wm']
        ins_x = max(ins, min(borda, limites.valor('derivacao.galeria_margem_max_lado_curto')) * W)
        quadro_do_fluxo = [max(base_q[0], ins_x), quadro[1], min(base_q[2], W - ins_x), quadro[3]]
    # o formato na familia do KV (na faixa, ou na mesma proporcao, como derivacao.nucleo decide): o layout dele copia o
    # do KV, e as relacoes de fundo do KV valem nele (_relacoes_de_fundo). Na troca de orientacao e fora da faixa, a
    # galeria reorganiza o conteudo sobre a cena de proposito (a imagem livre), e as relacoes do KV nao se aplicam
    fam = mod_formatos.familia(bm, bf, params['faixa']['valor'])
    copia = fam['na_faixa'] or abs(bm[1] * W / bm[0] - H) <= limites.valor('derivacao.mesma_proporcao_px')
    return {'ctx': ctx, 'kv': kv, 'formato': formato, 'W': W, 'H': H, 'areas': areas, 'bf': bf, 'bm': bm,
            'regras': regras, 'regra_ref': statistics.median(rc) if rc else 1.0, 'an': an, 'quadro': quadro,
            'quadro_do_fluxo': quadro_do_fluxo, 'base_q': list(base_q), 'copia_do_kv': bool(copia), '_figura': figura(kv), '_faixas': faixas_de_borda(an),
            '_arte_do_kv': arte_do_kv(an, figura(kv))}


# ------------------------------------------------------------------ uma candidata
def _particao(cf, an_base, idx, q, cap, modo, serie_girada, forcada):
    """(an efetivo, escolha, vaos da 135) com a hierarquia resolvida por ponto fixo (a escala do fluxo decide o peso).
    Guardada no contexto do formato pelo tamanho da area (a particao so depende dos lados dela, nunca da posicao): a
    versao espelhada e a banda do outro lado usam a mesma particao."""
    cache = cf.setdefault('_particoes', {})
    lados = (round(q[2] - q[0], 6), round(q[3] - q[1], 6))  # numero-neutro: casas da chave
    chave = (lados, tuple(idx), cap, modo, serie_girada, forcada)
    if chave not in cache:
        cache[chave] = _particao_calc(cf, an_base, idx, q, cap, modo, serie_girada, forcada)
    return cache[chave]


def _efetivos(cf, an_base, idx, g, serie_girada):
    """(an efetivo, prec, guardado) dos atomos idx com o peso g: guardado no contexto do formato, porque as candidatas,
    as voltas da 135 e as margens pedem os mesmos atomos em areas de lados diferentes. guardado e o dict de
    melhor_particao e avaliar_particao (o que nao depende da area). O an efetivo e so lido depois (colocar, descrever),
    e por isso pode ser o mesmo objeto em varias candidatas."""
    if an_base is not cf['an']:
        an2 = _an_efetivo(an_base, atomos_efetivos(an_base, idx, g, serie_girada))
        return an2, _precisa(cf, an2['atomos']), None
    cache = cf.setdefault('_efetivos', {})
    chave = (tuple(idx), g, serie_girada)
    if chave not in cache:
        an2 = _an_efetivo(an_base, atomos_efetivos(an_base, idx, g, serie_girada))
        cache[chave] = (an2, _precisa(cf, an2['atomos']), {})
    return cache[chave]


def _particao_calc(cf, an_base, idx, q, cap, modo, serie_girada, forcada):
    r = cf['regra_ref']
    memo = cf.setdefault('_trechos', {})  # comprimentos e vaos da 135 dos trechos, para todas as particoes do formato
    g, escolha, an2, prec = 1.0, None, None, None
    for _volta in range(VOLTAS_HIERARQUIA):
        an2, prec, guardado = _efetivos(cf, an_base, idx, g, serie_girada)
        if forcada is not None:
            tipo, tamanhos = forcada
            if sum(tamanhos) != len(an2['atomos']):
                return an2, None, prec
            cortes = list(itertools.accumulate(tamanhos))
            part = [list(range(a, b)) for a, b in zip([0] + cortes[:-1], cortes)]
            score, s, s_fit, esp = avaliar_particao(an2, q, cap, tipo, part, prec, memo=guardado)
            escolha = (score, s, s_fit, tipo, part, esp)
        else:
            melhor = melhor_particao(an2, q, cap, prec=prec, memo=memo, guardado=guardado)
            if melhor is None:
                return an2, None, prec
            escolha = melhor
            if modo != 'melhor':
                outro = 'linhas' if melhor[3] == 'colunas' else 'colunas'
                escolha = melhor_particao(an2, q, cap, tipos=(outro,), prec=prec, memo=memo, guardado=guardado)
                if escolha is not None and _mesma_geometria(melhor, escolha):
                    escolha = melhor_particao(an2, q, cap, tipos=(outro,), prec=prec, memo=memo, guardado=guardado,
                                              excluir={(outro, tuple(len(t) for t in escolha[4]))})
                    if escolha is not None and _mesma_geometria(melhor, escolha):
                        escolha = None
                if escolha is None:
                    return an2, None, prec
        g_novo = max(escolha[1] / r, 1.0) if r else 1.0
        if abs(g_novo - g) < FOLGA_PONTO_FIXO * g:
            break
        g = g_novo
    return an2, escolha, prec


def _faixa_de_borda(cf, an, i, lado, x0, x1, y_ref):
    """Caixas dos elementos da faixa de borda presa a borda (lado), na largura [x0, x1]: escala para a largura, com o
    teto sobre a regra; com dois ou mais elementos, o primeiro vai ao inicio e o ultimo ao fim. Devolve (caixas,
    espessura, escala); (None, 0, escala) quando a faixa so cabe abaixo do piso da 133 nesta largura."""
    a = an['atomos'][i]
    c = a['caixa']
    w0, h0 = c[2] - c[0], c[3] - c[1]
    s = min(limites.valor('derivacao.galeria_teto_sobre_regra') * cf['regra_ref'], (x1 - x0) / w0)
    if s < max(_piso_com_folga(cf, el, cf['regras'][el['id']] or cf['regra_ref']) for el in a['els']):
        return None, 0.0, s
    h = h0 * s
    y0 = y_ref if lado == 'topo' else y_ref - h
    caixas = {}
    els = sorted(a['els'], key=lambda e: e['caixa'][0])
    for k, el in enumerate(els):
        m = el['caixa']
        w = (m[2] - m[0]) * s
        if len(els) > 1 and k == len(els) - 1:
            ex = x1 - w
        elif len(els) > 1 and k == 0:
            ex = x0
        else:
            ex = x0 + (m[0] - c[0]) * s
        caixas[el['id']] = [ex, y0 + (m[1] - c[1]) * s, ex + w, y0 + (m[3] - c[1]) * s]
    return caixas, h, s


def _figura_na_banda(cf, e, eixo, lado, lim, fator):
    """Caixa da figura na banda: presa a borda que ela toca no KV, na altura cheia do espaco lim = [x0, y0, x1, y1] (ou
    na largura cheia, na banda de cima ou de baixo), sem passar de derivacao.galeria_figura_banda_max do lado em que a
    banda corre nem do teto sobre a regra dela. fator: quanto a figura ja cedeu ao conteudo (de 1 ate
    derivacao.galeria_figura_reducao_min); nunca abaixo do piso da 133. O lado que sangra passa da borda por
    derivacao.galeria_sujeito_sangria_extra do lado curto; a figura que sangra nos dois lados atraves da banda (em
    cima e embaixo, na banda de lado) cresce ate passar das duas bordas, como o fundo, para o corte nao ficar a vista.
    None na banda do lado oposto a um lado que sangra: o corte dele ficaria no meio da peca."""
    W, H = cf['W'], cf['H']
    c, a = e['caixa'], e.get('caixa_asset') or e['caixa']
    w0, h0 = c[2] - c[0], c[3] - c[1]
    sg = e['sangra']
    if sg[OPOSTO[lado]]:
        return None
    regra = cf['regras'][e['id']] or cf['regra_ref']
    banda_max = limites.valor('derivacao.galeria_figura_banda_max')
    teto = limites.valor('derivacao.galeria_figura_teto_sobre_regra') * regra
    extra = limites.valor('derivacao.galeria_sujeito_sangria_extra') * min(W, H)
    if eixo == 'x':
        s = min((lim[3] - lim[1]) / h0, banda_max * W / w0, teto)
    else:
        s = min((lim[2] - lim[0]) / w0, banda_max * H / h0, teto)
    s = max(s * fator, _piso_com_folga(cf, e, regra))
    # os dois lados atraves sangram: o asset passa das duas bordas (o teto e a banda maxima cedem; o corte a vista e
    # pior)
    cheia_x = eixo == 'x' and sg['topo'] and sg['base']
    cheia_y = eixo == 'y' and sg['esq'] and sg['dir']
    if cheia_x:
        s = max(s, (H + 2.0 * extra) / (a[3] - a[1]))  # numero-neutro: as duas bordas
    if cheia_y:
        s = max(s, (W + 2.0 * extra) / (a[2] - a[0]))  # numero-neutro: as duas bordas
    w, h = w0 * s, h0 * s
    dl, dt, dr, db = (a[0] - c[0]) * s, (a[1] - c[1]) * s, (a[2] - c[2]) * s, (a[3] - c[3]) * s
    Wm, Hm = cf['bm']
    if eixo == 'x':
        # atraves da banda: presa a borda que toca (sangra); senao, a distancia do KV a borda do lado dela
        x0 = (-dl - extra if sg['esq'] else min(c[0] * s, lim[0])) if lado == 'esq' else \
            (W - w - dr + extra if sg['dir'] else W - w - min((Wm - c[2]) * s, W - lim[2]))
        if cheia_x:
            y0 = (H - (a[3] - a[1]) * s) / 2.0 - dt  # numero-neutro: o asset centrado, passando das duas bordas
        elif sg['base']:
            y0 = max(H - h - db + extra, lim[1])
        elif sg['topo']:
            y0 = min(-dt - extra, lim[3] - h)
        else:
            y0 = (lim[1] + lim[3] - h) / 2.0  # numero-neutro: centro
    else:
        y0 = (-dt - extra if sg['topo'] else min(c[1] * s, lim[1])) if lado == 'topo' else \
            (H - h - db + extra if sg['base'] else H - h - min((Hm - c[3]) * s, H - lim[3]))
        cx = (c[0] + c[2]) / 2.0 / Wm  # numero-neutro: centro
        if cheia_y:
            x0 = (W - (a[2] - a[0]) * s) / 2.0 - dl  # numero-neutro: o asset centrado, passando das duas bordas
        elif sg['esq']:
            x0 = -dl - extra
        elif sg['dir']:
            x0 = W - w - dr + extra
        else:
            x0 = min(max(cx * W - w / 2.0, lim[0]), lim[2] - w)  # numero-neutro: centro
    return [x0, y0, x0 + w, y0 + h]


def _escala_colado(cf, e, s):
    """A escala do legal colado a borda: a do fluxo, sem ficar abaixo do piso da 133 da regra dele (o legal de regra
    constante nao encolhe com o conteudo)."""
    r = cf['regras'][e['id']]
    return max(s, _piso_com_folga(cf, e)) if r else s


def _reservar(cf, regiao, s, base=None, rm=None):
    """A regiao do fluxo sem a faixa de cada legal colado, na escala s. O legal fica do lado do conteudo: na regiao
    que sobra depois da figura e da imagem livre (com a figura ao lado, ele corre so na largura do conteudo; com a
    figura na mesma borda, ele fica entre o conteudo e ela). base: o fim de baixo de onde o legal colado da base fica,
    quando nao e o da regiao (a versao com a chamada na base, n 216, 3: a regiao ja acaba acima da linha da base, e o
    legal continua na margem de antes, embaixo dela). rm: a regiao dos legais colados (_caixa_do_colado), quando nao e
    a propria regiao: na peca em pe, o legal colado de lado fica na margem de antes (n 216, 1), e a faixa dele parte
    dali, e nao do respiro do conteudo (senao a distancia entre as duas margens entrava duas vezes: o vao entre o legal
    e o fluxo dobrava e o fluxo perdia largura)."""
    an = cf['an']
    ins = an['margem_rel'] * min(cf['W'], cf['H'])
    q = list(regiao)
    lados = regiao if rm is None else rm
    for e, lado in an['colados']:
        c = e['caixa']
        sc = _escala_colado(cf, e, s)
        # o vao ate o fluxo: o vao tipico do KV na escala do fluxo, sem passar da margem (o legal colado fica fora da
        # 135, decisoes-v1.md, 165)
        t = ((c[2] - c[0]) if lado in ('esq', 'dir') else (c[3] - c[1])) * sc + min(an['vao'] * s, ins)
        if lado == 'esq':
            q[0] = max(q[0], lados[0] + t)
        elif lado == 'dir':
            q[2] = min(q[2], lados[2] - t)
        elif lado == 'topo':
            q[1] = max(q[1], regiao[1] + t)
        else:
            q[3] = min(q[3], (regiao[3] if base is None else base) - t)
    return q


def _caixa_do_colado(cf, e, lado, s, rm):
    """A caixa do legal colado e (lado: a borda dele) com a escala do fluxo s: preso a borda de rm (a regiao dos
    legais colados) e, ao longo dela, no lugar proporcional do KV, sem sair de rm nem do quadro do membro."""
    W, H, bm, qm = cf['W'], cf['H'], cf['bm'], cf['quadro']
    c = e['caixa']
    sc = _escala_colado(cf, e, s)
    w, h = (c[2] - c[0]) * sc, (c[3] - c[1]) * sc
    cx, cy = (c[0] + c[2]) / 2.0 / bm[0] * W, (c[1] + c[3]) / 2.0 / bm[1] * H  # numero-neutro: centro
    if lado in ('esq', 'dir'):
        x0 = rm[0] if lado == 'esq' else rm[2] - w
        y0 = max(min(max(cy - h / 2.0, rm[1]), rm[3] - h), qm[1])  # numero-neutro: centro
    else:
        y0 = rm[1] if lado == 'topo' else rm[3] - h
        x0 = max(min(max(cx - w / 2.0, rm[0]), rm[2] - w), qm[0])  # numero-neutro: centro
    return [x0, y0, x0 + w, y0 + h]


def _vao_135(cf, colocados, s_a, s_b, minimo):
    """O vao entre um bloco ja colocado (colocados: {id: caixa}, na escala s_a) e o fluxo (escala ate s_b) para os
    pares vizinhos no KV nao ficarem abaixo do piso da 135; nunca abaixo de minimo (a margem)."""
    piso_d = _piso_135(cf)
    v = minimo
    for ia, ib, gap in vizinhos_135(cf):
        if (ia in colocados) != (ib in colocados):
            v = max(v, piso_d * gap * (s_a + s_b) / 2.0)  # numero-neutro: media das duas escalas
    return v


def gerar(cf, p, forcada=None, margens=True):
    """Uma candidata, antes do solver. p: {'fig': None | (eixo, lado), 'arte': None | 'inicio' | 'fim', 'faixa': None |
    'inteira' | 'conteudo', 'serie': bool, 'modo': 'melhor' | 'outra', 'espelhar': bool, e, na versao a mais (n 216,
    3), 'base': bool (a chamada na base) ou 'centro': bool (o texto e a chamada centralizados)}; as duas faltam na
    versao regular. forcada: (tipo, tamanhos das trilhas) tirada de outro membro do grupo. Devolve a variante ou None
    quando a estrutura nao existe neste KV.
    Piso por bloco: quando o conteudo so caberia abaixo do piso da 133, a figura cede primeiro (encolhe por
    derivacao.galeria_figura_reducao_passo ate derivacao.galeria_figura_reducao_min); se ainda nao couber, o conteudo
    fica no piso e a conferencia diz o que nao fecha.
    O fluxo vai no quadro do fluxo (cf['quadro_do_fluxo']: na peca em pe e no formato deitado, as laterais do respiro
    do conteudo; n 216, 1 e n 217, 6). No formato deitado, a foto na banda de lado fica na margem de antes, dos dois
    lados (n 218, 2): o respiro vale so para o texto. Se ele deixar algum bloco de conteudo do fluxo abaixo de derivacao.escala_conteudo_min_da_regra /
    derivacao.familia_ajuste_escala_min da regra dele (o que a copia da familia ainda pode encolher sem furar a 133), a
    candidata sai de novo no quadro de antes (cf['quadro']), e fica a de maior menor escala sobre a regra; no empate (o
    caso apertado, com as duas no piso da 133), a de antes. A candidata que nao sai no quadro do fluxo (o respiro mais
    estreito deixa a faixa de borda, a figura em banda ou a linha da base abaixo do piso) tambem sai no quadro de
    antes: o bloco pequeno demais volta a margem de antes nessa versao, e a versao nao some da galeria (n 216, 1).
    No formato deitado, a regular que sai no respiro sai tambem na margem de antes, e fica a de nota melhor
    (_melhor_das_margens; n 218, 5). A versao com a chamada na base (p['base']) tambem, comparada com ela mesma nas
    duas margens, nunca com a margem da regular: com a linha da base no alinhamento do KV nas duas, decide a nota; so
    numa, fica essa; fora nas duas, fica a de menor desvio (n 225), tambem com a mesma divisao do texto nas duas
    (n 225, 3a leva); a centralizada (p['centro'], so na peca em pe)
    fica no respiro. margens False: a regular sai so no respiro, com 'margem_pendente', e quem a usa chama
    _melhor_das_margens depois (variantes: so nas que vao ao solver, pelo tempo da previa)."""
    quadro = cf.get('quadro_do_fluxo') or cf['quadro']
    v = _gerar_no_quadro(cf, p, forcada, quadro)
    if quadro == cf['quadro']:
        return v
    if v is None:
        return _gerar_no_quadro(cf, p, forcada, cf['quadro'])
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra') / limites.valor('derivacao.familia_ajuste_escala_min')
    menor = _menor_sobre_a_regra(cf, v)
    if menor >= piso:
        if mod_escala.orientacao(cf['W'], cf['H']) != 'horizontal' or p.get('centro'):
            return v
        # n 225: a versao com a chamada na base tambem passa pela melhor das duas margens, comparada com ela mesma
        # no respiro e na margem de antes (_melhor_das_margens). Ela nunca segue a margem da regular:
        # isso a tirava da galeria quando a regular so ganhava um fio na margem de antes. A n 217, 2 (a nota dela
        # contra a da regular que ela tira) vale depois da escolha (_com_a_versao_a_mais)
        return dict(v, margem_pendente=True) if not margens else _melhor_das_margens(cf, p, forcada, v)
    v2 = _gerar_no_quadro(cf, p, forcada, cf['quadro'])
    # no empate (as duas presas no piso da 133, com a mesma menor escala), fica a margem de antes: o quadro do fluxo e
    # mais estreito e so deixa o conteudo igual ou pior
    return v2 if v2 is not None and _menor_sobre_a_regra(cf, v2) > menor - MESMA_ESCALA else v


def _melhor_das_margens(cf, p, forcada, v):
    """No formato deitado, a candidata v (no respiro do conteudo, n 217, 6) ou a mesma versao na margem de antes, a de
    nota melhor (n 218, 5): quando o respiro troca a divisao do texto (o tipo ou as trilhas da particao) e a nota antes
    do solver cai, fica a margem de antes. Com a mesma divisao, fica o respiro (a troca que o Duda escolheu na n 217,
    6: o texto so encolhe um pouco). Na versao com a chamada na base (p['base'], n 225), a nota so decide quando as
    duas margens tem a linha da base no alinhamento do KV (_linha_no_alinhamento; n 218, 6). Quando so uma tem, fica
    essa; quando a linha sai do alinhamento nas duas, fica a margem em que ela sai menos (_desvio_da_linha; n 225, 2a
    leva de 03/12). Essa regra da linha vale tambem com a mesma divisao nas duas margens (n 225, 3a leva de 03/12):
    com a linha no alinhamento nas duas, fica o respiro. Com a estrutura forcada igual a da versao livre (na margem de
    antes ou no respiro), sai a propria versao livre, na regular e na chamada na base (n 225); com outra estrutura, as
    duas margens tem a mesma divisao e ela fica no respiro, salvo a chamada na base, que segue a regra da linha."""
    v = {k: x for k, x in v.items() if k != 'margem_pendente'}
    if forcada is not None:
        # com a estrutura forcada (variante_para_grupo), as duas margens tem a mesma divisao e a versao ficava sempre no
        # respiro. Quando a estrutura e a da versao livre que foi a margem de antes, sai a propria versao livre: a
        # refeita com a estrutura forcada na margem de antes saia ate 1,2 px longe da galeria (revisao 11 de 29/11).
        # Com a estrutura de outro membro, fica no respiro, como a regra da mesma divisao manda: seguir a margem da
        # livre levava a margem de antes uma estrutura que la tinha nota pior (revisao do ponto c de 03/12).
        # n 225 (2a leva de 03/12): vale tambem na regular, que na familia saia no respiro ate 152 px longe da galeria
        # do formato sozinho (2560 x 160; 22 px no 970 x 250). Vale tambem com a versao livre no respiro: a refeita
        # com a estrutura forcada no respiro, com a mesma particao, saia com outra escala do fluxo, ate 149 px longe da
        # galeria do formato sozinho (KV CHAMADA_COM_LOGO no 3000 x 250; 114,6 px no 1920 x 192)
        livre = _gerar_no_quadro(cf, p, None, cf['quadro_do_fluxo'])
        escolhida = None if livre is None else _melhor_das_margens(cf, p, None, livre)
        if escolhida is not None and _divisao(escolhida) == (forcada[0], tuple(forcada[1])):
            return escolhida
        if not p.get('base'):
            return v
        # n 225 (3a leva de 03/12): com a estrutura de outro membro, a chamada na base segue a regra da linha como com
        # a mesma divisao no formato sozinho, abaixo
        v2 = _gerar_no_quadro(cf, p, forcada, cf['quadro'])
        return v if v2 is None else _pela_linha(cf, v, v2) or v
    v2 = _gerar_no_quadro(cf, p, forcada, cf['quadro'])
    if v2 is None:
        return v
    if p.get('base'):
        # n 225 (2a leva de 03/12): so uma margem com a linha da base no alinhamento do KV, fica essa; nenhuma, fica a
        # de menor desvio (no empate, o respiro); as duas, decide a nota, abaixo. Antes, a linha fora na margem de
        # antes deixava o respiro, mesmo com a linha mais fora la (KV CAMADAS_A_DIREITA no 1280 x 720: 154,7 px no
        # respiro, 101,9 px na margem de antes). n 225 (3a leva de 03/12): vale tambem com a mesma divisao nas duas
        # margens, antes da regra da mesma divisao; com a linha no alinhamento nas duas, fica o respiro (n 217, 6).
        # Antes, a mesma divisao deixava o respiro com a linha fora (KV CAMADAS_CENTRADAS no 1024 x 768: 31,76 px no
        # respiro, tolerancia 10,24 px, contra 0 px na margem de antes)
        pela_linha = _pela_linha(cf, v, v2)
        if pela_linha is not None:
            return pela_linha
    if _divisao(v2) == _divisao(v):
        return v
    return v2 if nota_previa(cf, v2) > nota_previa(cf, v) + MESMA_NOTA else v


def _pela_linha(cf, v, v2):
    """A regra da linha da base entre a candidata v (no respiro) e v2 (na margem de antes), na versao com a chamada na
    base (n 225): None com a linha no alinhamento do KV nas duas (decide o resto de _melhor_das_margens); senao, a de
    menor desvio da linha (so uma no alinhamento, fica essa; no empate, o respiro)."""
    if _linha_no_alinhamento(cf, v) and _linha_no_alinhamento(cf, v2):
        return None
    return v2 if _desvio_da_linha(cf, v2) < _desvio_da_linha(cf, v) else v


def _linha_no_alinhamento(cf, v):
    """A candidata v tem a linha da base, e ela continua no alinhamento do KV (n 225; n 218, 6): no modo 'fim', o fim
    da linha a menos da tolerancia da n 168 (derivacao.alinhamento_intencao_tolerancia sobre o lado maior do formato)
    do fim do titulo que o fluxo pos; no 'centro', o centro dela do centro dele. No modo 'inicio', ou sem titulo no
    fluxo, nada a conferir. Na margem de antes do formato deitado, o titulo pode acabar no fim do quadro, e a linha,
    mais larga que ele, para ali, fora do centro dele (o KV centrado no 1200 x 628, 34,6 px; no 300 x 150, 8,7 px)."""
    return _desvio_da_linha(cf, v) <= _tolerancia_da_linha(cf)


def _tolerancia_da_linha(cf):
    """A tolerancia da n 168 no formato: derivacao.alinhamento_intencao_tolerancia sobre o lado maior dele."""
    return limites.valor('derivacao.alinhamento_intencao_tolerancia') * max(cf['W'], cf['H'])


def _desvio_da_linha(cf, v):
    """Quanto a linha da base da candidata v sai do alinhamento do KV, em px (_linha_no_alinhamento; n 225): no modo
    'fim', a distancia do fim dela ao fim do titulo; no 'centro', a do centro dela ao centro dele. inf sem a linha da
    base; 0 no modo 'inicio' ou sem titulo no fluxo (nada a conferir)."""
    if not v['base_is']:
        return math.inf
    at = cf['an']['atomos']
    modo = _alinhamento_da_linha(cf['an'], v['base_is'])
    linha = [el['id'] for i in v['base_is'] for el in at[i]['els'] if el['id'] in v['caixas']]
    ids_t = [el['id'] for k, a in enumerate(at) if k not in v['base_is']
             and any(e['funcao'] == 'titulo' for e in a['els']) for el in a['els'] if el['id'] in v['caixas']]
    if modo not in ('fim', 'centro') or not ids_t or not linha:
        return 0.0
    t, u = _uniao([v['caixas'][i] for i in ids_t]), _uniao([v['caixas'][i] for i in linha])
    if modo == 'fim':
        return abs(u[2] - t[2])
    return abs(u[0] + u[2] - t[0] - t[2]) / 2.0  # numero-neutro: centro


def _divisao(v):
    """A divisao do texto da candidata: o tipo da particao e o tamanho de cada trilha."""
    return v['tipo'], tuple(len(t) for t in v['part'] or ())


def _menor_sobre_a_regra(cf, v):
    """A menor escala sobre a regra verdadeira entre os blocos de conteudo do fluxo da candidata (inf sem nenhum)."""
    esc = _escalas(cf['kv'], v['caixas'])
    rs = [esc[e['id']] / cf['regras'][e['id']] for e in cf['kv']['elementos']
          if em_fluxo(e) and mod_solver.conteudo_da_derivacao(e) and cf['regras'].get(e['id'])]
    return min(rs) if rs else math.inf


def _gerar_no_quadro(cf, p, forcada, quadro):
    passo = limites.valor('derivacao.galeria_figura_reducao_passo')
    minimo = limites.valor('derivacao.galeria_figura_reducao_min')
    fator = 1.0
    while True:
        v = _gerar_135(cf, p, fator, forcada, quadro)
        if v is None or not v['abaixo_do_piso'] or p['fig'] is None or fator <= minimo * (1.0 + FOLGA_RELATIVA):
            return v
        fator = max(minimo, fator * passo)


def _gerar_135(cf, p, fator, forcada, quadro=None):
    """_gerar com o vao da 135 entre a figura (ou a faixa) e o fluxo: o vao depende da escala do fluxo (s_viz) e a
    escala do fluxo do vao (mais vao, menos espaco). Comeca na regra e refaz com a maior escala que o fluxo deu, para
    cima ou para baixo: a estimada acima da do fluxo deixava o vao largo demais e o conteudo preso no piso com espaco
    vazio. Devolve a ultima candidata cujo vao cumpre a escala que o fluxo deu (a estimada nao fica abaixo dela); para
    quando a estimada e a do fluxo se encontram ou quando o ponto fixo fica cercado pelos dois lados. quadro: o do
    fluxo (gerar), ou cf['quadro'] quando falta."""
    s_viz = cf['regra_ref']
    v, cumpre, abaixo = None, None, None
    for _volta in range(VOLTAS_135):
        v = _gerar(cf, p, s_viz, fator, forcada, quadro)
        if v is None:
            return cumpre
        esc = _escalas(cf['kv'], v['caixas'])
        maior = max([esc[e['id']] for e in cf['kv']['elementos'] if em_fluxo(e)] or [s_viz])
        if maior <= s_viz * (1.0 + FOLGA_PONTO_FIXO):
            cumpre = v
            if maior >= s_viz * (1.0 - FOLGA_PONTO_FIXO) or abaixo is not None:
                break
        else:
            abaixo = s_viz
        s_viz = maior
    return cumpre or v


def _bloco_da_base(cf, p, fora=()):
    """O indice do atomo que fecha a leitura perto da base do KV (a chamada para acao), que fica preso a base do formato
    (_na_base; 23/11, n 204), ou None. So no KV deitado com a arte de um lado (arte_do_kv), no formato em pe e na
    versao com a imagem livre embaixo: o conteudo fica em cima, a arte no meio e o bloco na base, como o DA fez no
    banner de 23/11. O atomo e o mais baixo do KV, a menos de derivacao.galeria_faixa_distancia_max da base, com ao
    menos tres atomos."""
    an = cf['an']
    at = an['atomos']
    poucos = len(at) < 3  # numero-neutro: tres atomos
    if cf.get('_arte_do_kv') is None or p.get('arte') != 'fim' or poucos or \
            _eixo_longo(cf['W'], cf['H']) != 'y' or _eixo_longo(an['Wm'], an['Hm']) != 'x':
        return None
    i = max((k for k in range(len(at)) if k not in fora), key=lambda k: at[k]['caixa'][3], default=None)
    if i is None or (an['Hm'] - at[i]['caixa'][3]) / an['Hm'] > limites.valor('derivacao.galeria_faixa_distancia_max'):
        return None
    return i


def _blocos_da_base(cf, p, fora=()):
    """Os indices dos atomos presos a base do formato. Na versao regular (sem p['base']), a regra de _bloco_da_base:
    [i] ou []. Na versao a mais com a chamada na base (p['base']; n 216, 3), so no formato que nao e em pe: a chamada
    para acao (o atomo mais baixo do KV fora das faixas de borda, e no empate o que tem a chamada, com a cta ou o icone
    dela; empatam os de base a ate a tolerancia da n 168, derivacao.alinhamento_intencao_tolerancia sobre o lado longo
    da mestre, da base mais baixa; a menos de derivacao.galeria_faixa_distancia_max da base, com ao menos tres
    atomos) e o vizinho colado a ela
    no KV, quando ha
    (logo acima dela, com sobreposicao em x, ou logo a esquerda, com sobreposicao em y; a ate o vao tipico do KV; nem o
    titulo nem marca; o de menor vao), nessa ordem: [vizinho, chamada] ou [chamada]; [] quando o KV nao tem a chamada
    colada a base ou a figura fica na banda de baixo. As faixas de borda (cf['_faixas']) nunca entram, presas a borda
    ou nao; e, sem a faixa presa (p['faixa'] None), a faixa de borda da base fica no fluxo, acima da linha, e trocaria
    a ordem de leitura: nessa versao, a chamada nao desce ([])."""
    if not p.get('base'):
        i = _bloco_da_base(cf, p, fora)
        return [] if i is None else [i]
    if mod_escala.orientacao(cf['W'], cf['H']) == 'vertical':
        i = _bloco_da_base(cf, p, fora)
        return [] if i is None else [i]
    an = cf['an']
    at = an['atomos']
    faixas = cf.get('_faixas') or []
    if not p['faixa'] and any(lf == 'base' for _i, lf in faixas):
        return []
    de_borda = {i for i, _lf in faixas}
    cand = [k for k in range(len(at)) if k not in fora and k not in de_borda]
    if len(at) < 3 or not cand or (p['fig'] is not None and p['fig'][1] == 'base'):  # numero-neutro: tres atomos
        return []
    def tem_cta(k):
        return any(el['funcao'] in ('cta', 'icone_de_cta') for el in at[k]['els'])

    # no empate da base, fica o atomo com a chamada: o destaque ou o logo lado a lado com ela, com a base a ate a
    # tolerancia da n 168 da base mais baixa do KV (o logo 2 px abaixo da chamada nao tira a versao; n 216, 3)
    tol = limites.valor('derivacao.alinhamento_intencao_tolerancia') * max(an['Wm'], an['Hm'])
    fundo = max(at[k]['caixa'][3] for k in cand)
    empate = [k for k in cand if at[k]['caixa'][3] >= fundo - tol]
    i = max(empate, key=lambda k: (tem_cta(k), at[k]['caixa'][3]))
    if (an['Hm'] - at[i]['caixa'][3]) / an['Hm'] > limites.valor('derivacao.galeria_faixa_distancia_max') or \
            not tem_cta(i):
        return []
    ci = at[i]['caixa']
    melhor = None
    for k in cand:
        if k == i:
            continue
        ck = at[k]['caixa']
        if any(el['funcao'] == 'titulo' or el['classe'] == 'marca' for el in at[k]['els']):
            continue
        if _sobra(ck[0], ck[2], ci[0], ci[2]) > 0 and ck[3] <= ci[1]:
            vao = ci[1] - ck[3]
        elif _sobra(ck[1], ck[3], ci[1], ci[3]) > 0 and ck[2] <= ci[0]:
            vao = ci[0] - ck[2]
        else:
            continue
        if vao <= an['vao'] and (melhor is None or vao < melhor[0]):
            melhor = (vao, k)
    return [melhor[1], i] if melhor else [i]


def _base_y1(cf, c):
    """O fim de baixo da linha da base da versao com a chamada na base (_linha_da_base; c: a caixa da chamada no KV):
    a distancia propria dela a base no KV, sobre o lado curto e nunca abaixo de
    derivacao.galeria_margem_min_lado_curto, dentro da area segura (ou util) da folha (n 216, 3). O bloco da base da
    n 204 (_na_base) continua no fim do quadro: na peca em pe, a n 216 (1) so muda as laterais."""
    an, W, H = cf['an'], cf['W'], cf['H']
    margem_min = limites.valor('derivacao.galeria_margem_min_lado_curto')
    vao = max(margem_min, (an['Hm'] - c[3]) / min(an['Wm'], an['Hm'])) * min(W, H)
    base_q = cf.get('base_q') or [0.0, 0.0, W, H]
    return min(base_q[3], H - vao)


def _na_base(cf, i, s, q, quadro=None, centro=False):
    """As caixas do atomo i (_bloco_da_base) presas a base do quadro do membro (cf['quadro'], como antes da n 216: na
    peca em pe, a n 216, 1, so muda as laterais), alinhadas a esquerda do conteudo (q), ou centradas nele na versao
    centralizada (centro; n 216, 3), na escala do fluxo sobre a regra dele, sem passar da largura do quadro (o do
    fluxo, quadro, ou cf['quadro'])."""
    an = cf['an']
    quadro = quadro or cf['quadro']
    a = an['atomos'][i]
    c = a['caixa']
    rel = (an.get('rel_regra') or [1.0] * len(an['atomos']))[i]
    sb = min(s * rel, (quadro[2] - q[0]) / (c[2] - c[0])) if c[2] > c[0] else s * rel
    y0 = cf['quadro'][3] - (c[3] - c[1]) * sb
    x0 = (q[0] + q[2] - (c[2] - c[0]) * sb) / 2.0 if centro else q[0]  # numero-neutro: centro
    return {el['id']: [x0 + (m[0] - c[0]) * sb, y0 + (m[1] - c[1]) * sb, x0 + (m[2] - c[0]) * sb,
                       y0 + (m[3] - c[1]) * sb] for el in a['els'] for m in (el['caixa'],)}


def _alinhamento_da_linha(an, idxs):
    """'fim', 'centro' ou 'inicio': o alinhamento da linha da base (n 218, 6), o do KV. As caixas comparadas sao as dos
    atomos do titulo e as das fileiras dos atomos da linha (idxs; o destaque ao lado da chamada no KV forma uma fileira
    com ela, e o de cima, outra). Quando todas terminam juntas a direita, a ate a tolerancia da n 168
    (derivacao.alinhamento_intencao_tolerancia sobre o lado longo da mestre), 'fim'; com o mesmo centro, 'centro'; nos
    outros casos (e quando comecam juntas, que vem antes, como em _grupos_de_alinhamento), 'inicio', a partir do
    inicio do conteudo, como antes. Sem titulo, 'inicio'."""
    at = an['atomos']
    titulos = [at[k]['caixa'] for k in range(len(at)) if k not in idxs
               and any(el['funcao'] == 'titulo' for el in at[k]['els'])]
    if not titulos:
        return 'inicio'
    fileiras = []
    for j in idxs:
        c = at[j]['caixa']
        for n, f in enumerate(fileiras):
            if _sobra(f[1], f[3], c[1], c[3]) > 0:
                fileiras[n] = _uniao([f, c])
                break
        else:
            fileiras.append(list(c))
    cs = titulos + fileiras
    tol = limites.valor('derivacao.alinhamento_intencao_tolerancia') * max(an['Wm'], an['Hm'])
    for modo, valor in (('inicio', lambda c: c[0]), ('fim', lambda c: c[2]),
                        ('centro', lambda c: (c[0] + c[2]) / 2.0)):  # numero-neutro: centro
        vs = [valor(c) for c in cs]
        if max(vs) - min(vs) <= tol:
            return modo
    return 'inicio'


def _linha_da_base(cf, idxs, s, q, p=None, teto=None, rm=None, s_col=None):
    """(caixas, limite de baixo do fluxo, indices que ficaram na linha, (x0, fim, modo): o intervalo em x que a linha
    pode ocupar e o alinhamento dela, para _alinhar_ao_titulo) da linha da base da versao com a chamada na base
    (_blocos_da_base; n 216, 3), ou None quando ela nao cabe na largura: os atomos idxs lado a lado, na escala s da
    linha sobre a regra de cada um (_gerar escolhe s: o titulo que o fluxo deixa, nunca acima dele, ou a regra; nem a
    estimada do ponto fixo sem limite, que deixava a chamada a 4 vezes o titulo, no piso da 133, nem so a escala do
    fluxo, que a deixava menor que no layout do DA), a partir do inicio do conteudo (q[0]), ou, quando o titulo, o
    destaque e a chamada terminam juntos a direita no KV ou tem o mesmo centro, alinhados a direita ou ao centro do
    conteudo (_alinhamento_da_linha; n 218, 6), com o vao
    tipico do KV entre eles e alinhados pela base da chamada, que fica na distancia propria dela a base (_base_y1; n
    217, 4: o companheiro, destaque ou numero, nunca desce mais que ela, mesmo quando e mais alto), e acima de teto
    quando ha (o legal colado ou a faixa de borda da base embaixo dela). O legal colado a
    borda esquerda ou direita (rm: a regiao dos legais colados) que cruza a linha em y fica fora dela, com o vao de
    _reservar, medido na escala em que ele e posto (s_col, a do fluxo; sem ela, s). A linha pode passar por cima da
    arte, como o DA fez no banner de 23/11: ela encolhe so para caber ate o
    fim do quadro do membro, ou ate o fim do conteudo (q[2]) quando a figura fica na banda da direita (p['fig']), para
    nao passar por cima dela; se isso deixar algum bloco abaixo do piso da 133, so a chamada desce, e o companheiro
    volta ao fluxo (_gerar). O limite do fluxo e o topo da linha menos o vao da 135."""
    an = cf['an']
    at = an['atomos']
    rels = an.get('rel_regra') or [1.0] * len(at)
    ins = an['margem_rel'] * min(cf['W'], cf['H'])
    fim0 = q[2] if p is not None and p['fig'] is not None and p['fig'][1] == 'dir' else cf['quadro'][2]
    # n 217, 4: a distancia propria e a da chamada, tambem quando ela divide o atomo com o destaque ao lado dela (mais
    # alto, com a base abaixo da dela); o membro que cruza a chamada em y e acaba abaixo dela se alinha pela base dela.
    # Com um membro todo abaixo da chamada, o atomo fica inteiro pela base dele, como antes
    jc = idxs[-1]
    cc = at[jc]['caixa']
    ch = [el['caixa'] for el in at[jc]['els'] if el['funcao'] in ('cta', 'icone_de_cta')]
    pela_chamada = bool(ch) and not any(el['caixa'][1] >= _uniao(ch)[3] for el in at[jc]['els'])
    base_kv = _uniao(ch) if pela_chamada else cc
    for linha in (idxs, idxs[-1:]):
        ss = [s * rels[j] for j in linha]
        ws = [(at[j]['caixa'][2] - at[j]['caixa'][0]) * sj for j, sj in zip(linha, ss)]
        hs = [(at[j]['caixa'][3] - at[j]['caixa'][1]) * sj for j, sj in zip(linha, ss)]
        vao = an['vao'] * s
        y1 = _base_y1(cf, base_kv)
        if teto is not None:
            y1 = min(y1, teto)
        x0, fim = q[0], fim0
        # o legal colado de lado que cruza a linha em y (na altura dela sem encolher, a maior) fica fora dela
        for e, lado in an['colados'] if rm is not None else ():
            if lado not in ('esq', 'dir'):
                continue
            cl = _caixa_do_colado(cf, e, lado, s if s_col is None else s_col, rm)
            if _sobra(cl[1], cl[3], y1 - max(hs), y1) <= 0:
                continue
            if lado == 'esq':
                x0 = max(x0, cl[2] + min(vao, ins))
            else:
                fim = min(fim, cl[0] - min(vao, ins))
        if fim <= x0:
            return None
        tot = sum(ws) + vao * (len(linha) - 1)
        k = min(1.0, (fim - x0) / tot) if tot > 0 else 1.0
        if k < 1.0 and len(linha) > 1 and not all(
                ss[n] * k >= _piso_com_folga(cf, el) for n, j in enumerate(linha) for el in at[j]['els']
                if cf['regras'].get(el['id']) and mod_solver.conteudo_da_derivacao(el)):
            continue
        break
    ss, ws, hs, vao = [x * k for x in ss], [x * k for x in ws], [x * k for x in hs], vao * k
    # n 218, 6: a linha segue o alinhamento do KV. Terminando junto com o titulo a direita, ela acaba no fim do
    # conteudo (q[2]), ou antes, no fim que ela tem (o legal colado, a figura da direita); centrada, no centro do
    # conteudo. Nos dois, sem sair de [x0, fim]: mais larga, ela passa do conteudo para o lado do fim, como a que comeca
    # no inicio. Esta e a posicao provisoria: depois do fluxo, _alinhar_ao_titulo leva a linha ao fim (ou ao centro)
    # do titulo que o fluxo pos, dentro dos mesmos [x0, fim] devolvidos aqui
    larg = sum(ws) + vao * (len(linha) - 1)
    modo = _alinhamento_da_linha(an, idxs)
    lim_x = (x0, fim, modo)
    if modo == 'fim':
        x0 = max(x0, min(fim, q[2]) - larg)
    elif modo == 'centro':
        x0 = max(x0, min((q[0] + q[2] - larg) / 2.0, fim - larg))  # numero-neutro: centro
    x = x0
    caixas = {}
    for j, sj, wj, hj in zip(linha, ss, ws, hs):
        c = at[j]['caixa']
        # todos pela base da chamada (n 217, 4): o companheiro mais alto que ela sobe, e nao a leva para cima
        y0 = y1 - hj
        if j == jc and pela_chamada:
            y0 = y1 - (base_kv[3] - c[1]) * sj
        for el in at[j]['els']:
            m = el['caixa']
            sobe = max(0.0, y0 + (m[3] - c[1]) * sj - y1)
            caixas[el['id']] = [x + (m[0] - c[0]) * sj, y0 + (m[1] - c[1]) * sj - sobe, x + (m[2] - c[0]) * sj,
                                y0 + (m[3] - c[1]) * sj - sobe]
        x += wj + vao
    topo = min(b[1] for b in caixas.values())
    return caixas, topo - _vao_135(cf, caixas, min(ss), s, an['vao'] * s), list(linha), lim_x


def _alinhar_ao_titulo(cf, linha_base, caixas, outras):
    """As caixas da linha da base (linha_base: o que _linha_da_base devolve) levadas em x ao titulo que o fluxo pos
    (caixas; n 218, 6): no modo 'fim', o fim da linha no fim do titulo; no 'centro', o centro da linha no centro dele.
    O fluxo nem sempre poe o titulo no fim (ou no centro) do conteudo: nas colunas espalhadas, ou com o titulo no meio
    da trilha, a linha alinhada ao conteudo ficava ate 145 px fora do fim do titulo (a escada da n 216, 2). So x muda:
    a reserva do fluxo depende so da altura da linha. A linha fica nos [x0, fim] dela; se o deslocamento a puser em
    cima de outra caixa (outras: as do fluxo, a figura, as faixas e os legais colados) que ela nao cruzava, ela fica
    onde estava. Sem titulo no fluxo, ou no modo 'inicio', fica como esta."""
    lb = linha_base[0]
    x0, fim, modo = linha_base[3]
    if modo not in ('fim', 'centro') or not lb:
        return lb
    at = cf['an']['atomos']
    ids_t = [el['id'] for k, a in enumerate(at) if k not in linha_base[2]
             and any(e['funcao'] == 'titulo' for e in a['els']) for el in a['els'] if el['id'] in caixas]
    if not ids_t:
        return lb
    t = _uniao([caixas[i] for i in ids_t])
    u = _uniao(list(lb.values()))
    if modo == 'fim':
        dx = min(fim, t[2]) - u[2]
    else:
        dx = (t[0] + t[2] - u[0] - u[2]) / 2.0  # numero-neutro: centro
    dx = max(x0 - u[0], min(fim - u[2], dx))
    if abs(dx) < MESMO_PX or u[0] + dx < x0 - MESMO_PX or u[2] + dx > fim + MESMO_PX:
        return lb
    novas = {i: [c[0] + dx, c[1], c[2] + dx, c[3]] for i, c in lb.items()}

    def cruza(a, b):
        return _sobra(a[0], a[2], b[0], b[2]) > 0 and _sobra(a[1], a[3], b[1], b[3]) > 0
    for i, c in novas.items():
        for j, o in outras.items():
            if j not in lb and cruza(c, o) and not cruza(lb[i], o):
                return lb
    return novas


def _vao_entre(cf, ids_a, ids_b, s_a, s_b, minimo):
    """O vao entre dois grupos de blocos (ids_a na escala s_a, ids_b na escala s_b) para os pares vizinhos no KV de um
    grupo com o outro nao ficarem abaixo do piso da 135; nunca abaixo de minimo. _vao_135 conta os pares do grupo com
    todos os outros blocos."""
    piso_d = _piso_135(cf)
    v = minimo
    for ia, ib, gap in vizinhos_135(cf):
        if (ia in ids_a and ib in ids_b) or (ia in ids_b and ib in ids_a):
            v = max(v, piso_d * gap * (s_a + s_b) / 2.0)  # numero-neutro: media das duas escalas
    return v


def _linha_com_teto(cf, idxs, s, q, p, rm, faixa_base, s_col=None):
    """A linha da base (_linha_da_base) acima da faixa de borda da base presa a borda (faixa_base: (topo, ids, escala)
    dela, ou None; o vao e o da 135 entre ela e os blocos da linha) e do legal colado da base que cruza a linha em x: o
    legal continua na margem dele, e a linha sobe para acima dele, com o vao dele (o mesmo de _reservar). Na escala s
    da linha; o legal e medido na escala em que ele e posto (s_col, a do fluxo; sem ela, s): medido na da linha,
    abaixo da do fluxo, ele ficava mais estreito que o posto, a linha nao subia e a chamada caia em cima dele."""
    an = cf['an']
    ins = an['margem_rel'] * min(cf['W'], cf['H'])
    s_c = s if s_col is None else s_col
    teto_faixa = None
    if faixa_base is not None:
        topo_f, ids_f, s_f = faixa_base
        ids_l = {el['id'] for j in idxs for el in an['atomos'][j]['els']}
        teto_faixa = topo_f - _vao_entre(cf, ids_f, ids_l, s_f, s, min(an['vao'] * s, ins))
    linha = _linha_da_base(cf, idxs, s, q, p, teto_faixa, rm, s_c)
    if linha is None:
        return None
    ux = _uniao(list(linha[0].values()))
    teto = None
    for e, lado in an['colados']:
        if lado != 'base':
            continue
        cl = _caixa_do_colado(cf, e, lado, s_c, rm)
        if _sobra(cl[0], cl[2], ux[0], ux[2]) > 0:
            t = cl[1] - min(an['vao'] * s, ins)
            teto = t if teto is None else min(teto, t)
    if teto is None:
        return linha
    if teto_faixa is not None:
        teto = min(teto, teto_faixa)
    return _linha_da_base(cf, idxs, s, q, p, teto, rm, s_c)


def _gerar(cf, p, s_viz, fator, forcada, quadro=None):
    an, kv, W, H = cf['an'], cf['kv'], cf['W'], cf['H']
    quadro = quadro or cf['quadro']
    r = cf['regra_ref']
    cap = limites.valor('derivacao.galeria_teto_sobre_regra') * r
    ins = an['margem_rel'] * min(W, H)
    longo = _eixo_longo(W, H)
    caixas, sangra = {}, {}
    q = list(quadro)
    idx = list(range(len(an['atomos'])))
    fx = cf['_figura']
    faixas = list(cf['_faixas']) if p['faixa'] else []
    for i, _lado in faixas:
        idx.remove(i)
    # n 204: no formato em pe com a arte do KV embaixo, o bloco que fecha a leitura perto da base do KV fica preso a base
    # do formato, abaixo da arte. n 216, 3: na versao com a chamada na base, a chamada e o vizinho dela, numa linha
    base_is = _blocos_da_base(cf, p, [i for i, _l in faixas])
    for i in base_is:
        idx.remove(i)
    base_i = base_is[-1] if base_is else None

    def faixas_em(x0, x1, lim):
        """Coloca as faixas presas a borda delas na largura [x0, x1] e devolve lim sem elas (ou None)."""
        lim = list(lim)
        for i, lf in faixas:
            cx_f, h_f, s_f = _faixa_de_borda(cf, an, i, lf, x0, x1, lim[1] if lf == 'topo' else lim[3])
            if cx_f is None:
                return None
            caixas.update(cx_f)
            vao_f = _vao_135(cf, cx_f, s_f, s_viz, ins)
            if lf == 'topo':
                lim[1] += h_f + vao_f
            else:
                lim[3] -= h_f + vao_f
        return lim
    # 1. a figura na banda (com a faixa de ponta a ponta antes dela)
    fig_caixa = None
    if p['fig'] is not None:
        eixo, lado = p['fig']
        lim = list(quadro)
        if p['faixa'] == 'inteira':
            lim = faixas_em(quadro[0], quadro[2], quadro)
            if lim is None:
                return None
            q = list(lim)
        lim_f = lim if eixo == 'y' else [lim[0], lim[1] if p['faixa'] == 'inteira' else quadro[1], lim[2], lim[3]]
        if eixo == 'x' and mod_escala.orientacao(W, H) == 'horizontal':
            # n 218, 2: no formato deitado, a foto na banda de lado fica na margem de antes (cf['quadro']), dos dois
            # lados; o respiro do conteudo do KV (n 217, 6, o quadro do fluxo) vale so para o texto, que vem depois dela
            lim_f = [cf['quadro'][0], lim_f[1], cf['quadro'][2], lim_f[3]]
        fig_caixa = _figura_na_banda(cf, fx, eixo, lado, lim_f, fator)
        if fig_caixa is None:
            return None
        caixas[fx['id']] = fig_caixa
        s_fig = (fig_caixa[2] - fig_caixa[0]) / (fx['caixa'][2] - fx['caixa'][0])
        vao_g = _vao_135(cf, {fx['id']: fig_caixa}, s_fig, s_viz, ins)
        if lado == 'esq':
            q[0] = max(q[0], fig_caixa[2] + vao_g)
        elif lado == 'dir':
            q[2] = min(q[2], fig_caixa[0] - vao_g)
        elif lado == 'topo':
            q[1] = max(q[1], fig_caixa[3] + vao_g)
        else:
            q[3] = min(q[3], fig_caixa[1] - vao_g)
        if q[2] - q[0] <= 0 or q[3] - q[1] <= 0:
            return None
    # 2. a faixa de borda so sobre o conteudo (ou de ponta a ponta, sem figura)
    if faixas and (p['faixa'] == 'conteudo' or p['fig'] is None):
        q = faixas_em(q[0], q[2], q)
        if q is None or q[2] - q[0] <= 0 or q[3] - q[1] <= 0:
            return None
    # 3. a imagem livre (a arte que sangra em parte, ou a cena) num lado do lado maior
    banda = None
    if p['arte'] is not None:
        k0, k1 = (0, 2) if longo == 'x' else (1, 3)
        L, D = q[k1] - q[k0], (W if longo == 'x' else H)
        fr = fracao_do_conteudo(cf)
        if p['arte'] == 'fim':
            q[k1] = q[k0] + fr * L
            banda = (q[k1], D, 'fim')
        else:
            q[k0] = q[k1] - fr * L
            banda = (0.0, q[k0], 'inicio')
    # a regiao dos legais colados: a do fluxo antes da linha da base. n 216, 1: o legal colado continua na margem de
    # antes (cf['quadro']) em cada lado em que ela e o proprio quadro do fluxo
    regiao_m = list(q)
    qm = cf['quadro']
    rm = [qm[k] if regiao_m[k] == quadro[k] else regiao_m[k] for k in range(4)]  # numero-neutro: os quatro lados
    # 4. a linha da base da versao com a chamada na base (n 216, 3): o fluxo fica acima dela, com o vao da 135, e ela
    # fica na escala do titulo que o fluxo deixa, ou na regra (a escolha da escala, depois de _fluxo). Ela fica acima
    # da faixa de borda da base presa a borda, com o vao da 135 entre as duas, e do legal colado da base
    # (_linha_com_teto). O companheiro que nao coube na linha (so a chamada desce) volta ao fluxo
    pede_linha = list(base_is) if base_is and p.get('base') else None
    faixa_base = None
    for i, lf in faixas if pede_linha else ():
        if lf == 'base':
            els_f = an['atomos'][i]['els']
            esc_f = _escalas({'elementos': els_f}, caixas)
            faixa_base = (min(caixas[el['id']][1] for el in els_f), {el['id'] for el in els_f},
                          min(esc_f.values()))
    regiao0, idx0 = list(q), list(idx)
    # a estrutura forcada (variante_para_grupo) na versao com a chamada na base vale so no fluxo final, na escala da
    # linha que a busca achou sem ela, como a galeria acha: na busca (t0, a linha no titulo, a bisseccao), cada passo
    # escolhia a particao com a estrutura forcada, e a busca terminava em outra escala da linha; a versao refeita pelo
    # id no grupo saia diferente da galeria (ate 264 px num KV inventado) e podia vir com falha obrigatoria
    forcada_da_busca = None if pede_linha else forcada

    def _fluxo(s_lin, s_col=None, est=forcada_da_busca):
        """5. o fluxo, com a reserva do legal colado do lado do conteudo (na escala provisoria, refeita uma vez com a do
        fluxo) e, na versao com a chamada na base, com a linha da base na escala s_lin (s_lin None: sem a linha, com os
        blocos dela de volta no fluxo, o fluxo da regular de origem), que mede o legal colado na maior entre s_lin e
        s_col (a escala do fluxo em que ele e posto, quando ja se sabe). est: a estrutura forcada da particao (a da
        busca por padrao). (escolha, an2, prec, linha da base, q, idx, s_lin), ou None quando nao cabe."""
        s_prov, escolha, an2_, prec_, lb, qq, ii = r, None, _an_efetivo(an, []), None, None, None, None
        for _volta in range(2):  # numero-neutro: reserva o legal com a escala provisoria e refaz uma vez com a do fluxo
            regiao, ii = list(regiao0), list(idx0)
            if pede_linha and s_lin is None:
                ii = sorted(ii + pede_linha)
            elif pede_linha:
                lb = _linha_com_teto(cf, pede_linha, s_lin, regiao0, p, rm, faixa_base,
                                     s_lin if s_col is None else max(s_lin, s_col))
                if lb is None:
                    return None
                ii = sorted(ii + [i for i in pede_linha if i not in lb[2]])
                regiao[3] = min(regiao[3], lb[1])
                if regiao[3] - regiao[1] <= 0:
                    return None
            qq = _reservar(cf, regiao, s_prov, regiao_m[3] if lb is not None else None, rm)
            if qq[2] - qq[0] <= 0 or qq[3] - qq[1] <= 0:
                return None
            if not ii:
                return (s_prov, s_prov, s_prov, None, [], []), an2_, prec_, lb, qq, ii, s_lin
            # o fluxo da regular de origem (s_lin None, com os blocos da linha de volta) sai sem a estrutura forcada:
            # ela e a da versao com a linha (variante_para_grupo), conta os atomos sem os da linha e nao serve a este
            # fluxo; sem isto, o titulo da regular saia None e a versao refeita pelo id nao descia a linha como a
            # galeria (n 217, 1)
            an2_, escolha, prec_ = _particao(cf, an, ii, qq, cap, p['modo'], p['serie'],
                                             None if s_lin is None and pede_linha else est)
            if escolha is None:
                return None
            if abs(escolha[1] - s_prov) < MESMA_ESCALA:
                break
            s_prov = escolha[1]
        return escolha, an2_, prec_, lb, qq, ii, s_lin

    def _do_titulo(res):
        """A escala do maior bloco do fluxo sobre a regra dele, na unidade da linha (a de um bloco de regra relativa 1):
        a do titulo pesado pela hierarquia (n 200). None sem bloco no fluxo."""
        esc, an2_ = res[0], res[1]
        if not esc[4]:
            return None
        m = None
        for a in an2_['atomos']:
            rs = [cf['regras'][el['id']] for el in a['els']
                  if mod_solver.conteudo_da_derivacao(el) and cf['regras'].get(el['id'])]
            rel_a = max(rs) / r if rs and r else 1.0
            m = esc[1] * a['peso'] / rel_a if m is None else max(m, esc[1] * a['peso'] / rel_a)
        return m

    def _segura(res, s_lin):
        """O titulo que o fluxo deixa com a linha em s_lin nao fica abaixo dela."""
        t = None if res is None else _do_titulo(res)
        return t is not None and t >= s_lin * (1.0 - FOLGA_PONTO_FIXO)

    res = _fluxo(r)
    if res is None:
        return None
    t0 = _do_titulo(res) if pede_linha else None
    # n 216, 3: a escala da linha da base (o mesmo papel da estimada do ponto fixo, a do maior bloco, no bloco preso a
    # base). Na escala do fluxo, ela ficava menor que no layout do DA (o banner de 23/11); na estimada sem limite, a
    # chamada ficava a 4 vezes o titulo, que caia no piso da 133 (o KV inventado de test_galeria_versao_a_mais). Por
    # isso: com o titulo acima da regra, a linha fica no maior ponto fixo entre a regra e o titulo que ela deixa (a
    # maior escala em que o titulo nao fica abaixo dela), so quando o titulo da regular de origem tambem fica acima da
    # regra; se ele fica abaixo, a linha fica na regra (n 217, 1: a chamada do tamanho do KV, e o titulo sobe acima
    # dela sem a puxar). Com o titulo abaixo da regra, o ramo sai do titulo da regular de origem (o fluxo sem a
    # linha), e nao de t0, que ja e medido com a linha na regra e cai por causa dela: se o
    # titulo da regular fica acima da regra, a linha desce ate o maior ponto fixo abaixo da regra (o titulo nao fica
    # abaixo dela, n 200); se ele ja fica abaixo da regra sem a linha, a linha fica na regra, acima dele (como o DA fez
    # no 1080 x 1080; n 217, 1: a chamada fica do tamanho do KV, mesmo maior que o titulo). Com o titulo abaixo do que
    # a copia da familia ainda pode encolher sem furar a 133 (o piso da guarda do A1, em gerar), a linha so desce ao
    # ponto fixo de baixo quando isso tira o titulo do piso da 133; se ele fica no piso com a linha na regra ou abaixo
    # dela, a descida so derrubava a chamada, e a linha fica na regra. Nunca abaixo do piso da 133 dos blocos da linha
    piso_a1 = limites.valor('derivacao.escala_conteudo_min_da_regra') / limites.valor(
        'derivacao.familia_ajuste_escala_min')
    desce, so_fora_do_piso, res_regra, sobe = False, False, res, False
    if t0 is not None and (t0 < r * (1.0 - FOLGA_PONTO_FIXO) or t0 > r * (1.0 + FOLGA_PONTO_FIXO)):
        # o titulo da regular de origem (o fluxo sem a linha) decide os dois ramos: t0 ja e medido com a linha na regra
        # e sobe ou cai por causa dela (a chamada e o destaque saem do fluxo)
        res_reg = _fluxo(None)
        t_reg = None if res_reg is None else _do_titulo(res_reg)
        if t0 > r:
            # n 217, 1: com o titulo da regular abaixo da regra, a chamada fica do tamanho do KV, e a linha nao sobe
            # com o titulo que ela deixa
            sobe = t_reg is None or t_reg >= r
        else:
            desce = t_reg is not None and t_reg >= r
            if not desce and t0 < r * piso_a1:
                desce, so_fora_do_piso = True, True
    def _bisseccao(lo, hi, t_hi, melhor):
        """A maior escala segura da linha entre lo e hi (hi nao segura; t_hi: o titulo que a linha em hi deixa, ou
        None): (lo, melhor), com melhor None quando nenhum meio e seguro."""
        for _volta in range(VOLTAS_135 if lo < hi else 0):
            if t_hi is not None and lo * (1.0 + FOLGA_PONTO_FIXO) < t_hi < hi:
                # o titulo que a linha de cima deixou: o T salta quando a particao muda, e isso puxa para o ponto fixo
                # logo abaixo
                meio = t_hi
            else:
                meio = (lo + hi) / 2.0  # numero-neutro: bisseccao
            res_m = _fluxo(meio)
            if _segura(res_m, meio):
                lo, melhor = meio, res_m
            else:
                hi, t_hi = meio, None if res_m is None else _do_titulo(res_m)
        return lo, melhor

    if t0 is not None and (sobe or desce):
        if t0 > r:
            lo, hi, melhor, t_hi = r, t0, res, None
            # a linha no titulo que a da regra deixou: fica quando o titulo nao cai abaixo dela
            res_hi = _fluxo(hi)
            if _segura(res_hi, hi):
                lo, melhor = hi, res_hi
            elif res_hi is not None:
                t_hi = _do_titulo(res_hi)
            lo, melhor = _bisseccao(lo, hi, t_hi, melhor)
        else:
            rels = an.get('rel_regra') or [1.0] * len(an['atomos'])
            pisos = [_piso_com_folga(cf, el) / rels[j] for j in pede_linha for el in an['atomos'][j]['els']
                     if cf['regras'].get(el['id']) and mod_solver.conteudo_da_derivacao(el) and rels[j]]
            piso_lin = min(r, max(pisos)) if pisos else None
            lo, melhor = _bisseccao(min(r, max([t0] + pisos)), r, None, None)
            if melhor is None:
                # nenhum meio acima de lo e seguro, e lo (t0 ou o piso da 133) nao e conferido pela bisseccao: o
                # titulo salta quando a particao muda, e com a linha em t0 ele pode cair abaixo dela (n 217, 1: a
                # chamada passava do titulo). A linha em lo so fica se o titulo nao cai abaixo dela; senao, ela desce ao
                # maior ponto fixo entre o piso da 133 dos blocos dela e lo
                res_lo = _fluxo(lo)
                if _segura(res_lo, lo):
                    melhor = res_lo
                elif piso_lin is not None and piso_lin < lo:
                    lo, melhor = _bisseccao(piso_lin, lo, None if res_lo is None else _do_titulo(res_lo), None)
                    if melhor is None:
                        res_p = _fluxo(piso_lin)
                        melhor = res_p if _segura(res_p, piso_lin) else None
            if melhor is None:
                # sem ponto fixo acima do piso da 133: com o titulo da regular acima da regra, a versao nao sai (a
                # chamada passaria do titulo, n 217, 1); com o titulo no piso da guarda do A1, a linha fica na regra
                if not so_fora_do_piso:
                    return None
                melhor = res_regra
        res = melhor

    def _escala_final(res):
        """(escala do fluxo, abaixo do piso): o piso por bloco, nenhum bloco de conteudo do fluxo abaixo do piso da
        133 da regra verdadeira dele (com a folga do arredondamento das caixas)."""
        esc, an2_ = res[0], res[1]
        s_min = 0.0
        for a in an2_['atomos']:
            for el in a['els']:
                if cf['regras'][el['id']] and mod_solver.conteudo_da_derivacao(el):
                    s_min = max(s_min, _piso_com_folga(cf, el) / a['peso'])
        return (max(esc[1], s_min) if esc[4] else esc[1]), bool(esc[4]) and esc[1] < s_min

    if so_fora_do_piso and res is not res_regra and not (_escala_final(res_regra)[1] and not _escala_final(res)[1]):
        # n 217, 1: a descida nao tirou o titulo do piso da 133; a linha fica na regra
        res = res_regra
    if pede_linha and forcada is not None:
        # o fluxo final com a estrutura forcada, na escala da linha que a busca achou sem ela (acima)
        res = _fluxo(res[6], est=forcada)
        if res is None:
            return None

    def _colado_na_linha(lb, s_):
        """O legal colado, na escala s_ do fluxo em que ele e posto, cruza algum bloco da linha da base."""
        for e, lado in an['colados']:
            cl = _caixa_do_colado(cf, e, lado, s_, rm)
            if any(_sobra(c[0], c[2], cl[0], cl[2]) > 0 and _sobra(c[1], c[3], cl[1], cl[3]) > 0
                   for c in lb[0].values()):
                return True
        return False

    s, abaixo = _escala_final(res)
    if res[3] is not None and _colado_na_linha(res[3], s):
        # a linha mediu o legal colado na escala dela, abaixo da do fluxo em que ele e posto (mais largo): refeita uma
        # vez com o legal na escala do fluxo; se ainda cruza, a versao nao sai
        res = _fluxo(res[6], s, est=forcada)
        if res is None or res[3] is None:
            return None
        s, abaixo = _escala_final(res)
        if _colado_na_linha(res[3], s):
            return None
    escolha, an2, prec, linha_base, q, idx = res[:6]
    _score, _s_fluxo, s_fit, tipo, part, esp = escolha
    if linha_base is not None:
        base_is = linha_base[2]
    distrib = 'espalhada'
    if banda is not None and (tipo == 'colunas') == (longo == 'x'):
        # as trilhas correm no lado maior: juntas do lado do conteudo, longe da imagem
        distrib = 'inicio' if p['arte'] == 'fim' else 'fim'
    if part:
        # a arte livre no fim do formato deitado: o grupo alinhado pode passar por cima dela ate o quadro do membro,
        # como a linha da base (_linha_da_base) e o DA no banner de 23/11; com a figura em banda ou o legal colado a
        # direita, nao
        fim_livre = None
        if banda is not None and p['arte'] == 'fim' and longo == 'x' and p['fig'] is None and \
                not any(l_ == 'dir' for _e, l_ in an['colados']):
            fim_livre = cf['quadro'][2]
        caixas.update(colocar(an2, prec, q, s, tipo, part, esp, p['espelhar'], distrib, bool(p.get('centro')),
                              fim_livre))
    if linha_base is not None:
        # n 218, 6: a linha no fim (ou no centro) do titulo que o fluxo pos, sem cruzar o que ja esta posto nem os
        # legais colados (na escala s em que eles sao postos, abaixo)
        outras = dict(caixas)
        outras.update({e['id']: _caixa_do_colado(cf, e, lado, s, rm) for e, lado in an['colados']})
        caixas.update(_alinhar_ao_titulo(cf, linha_base, caixas, outras))
    elif base_i is not None:
        caixas.update(_na_base(cf, base_i, s, q, quadro, bool(p.get('centro'))))
    bm = cf['bm']
    for e, lado in an['colados']:
        caixas[e['id']] = _caixa_do_colado(cf, e, lado, s, rm)
    arte = arte_parcial(kv) if banda is not None else None
    de_fundo = figura_de_fundo(cf, p)
    for e in kv['elementos']:
        if e['id'] in caixas:
            continue
        if arte is not None and e['id'] == arte['id']:
            caixas[e['id']], sangra[e['id']] = _arte_em_banda(e, banda, longo, W, H)
        elif e['id'] == de_fundo:
            caixas[e['id']], sg = _fundo_da_figura(e, bm, cf['bf'], W, H)
            if sg != e['sangra']:
                sangra[e['id']] = sg
        else:
            caixas[e['id']] = _fundo(e, bm, cf['bf'], W, H)
    return {'id': None, 'p': p, 'caixas': caixas, 'sangra': sangra, 'falha_solver': None, 'arte': arte,
            'tipo': tipo, 'part': part, 'an2': an2, 'espelhar': p['espelhar'], 'lado_img': p['arte'], 's': s,
            's_fit': s_fit, 'eixo_quadro': _eixo_longo(q[2] - q[0], q[3] - q[1]), 'q': q, 'fig_caixa': fig_caixa,
            'faixas': faixas, 'abaixo_do_piso': abaixo, 'base_is': list(base_is),
            # a figura de fundo da versao (n 202), contada uma vez: a nota, a conferencia, o solver e a galeria leem
            # este campo (_fundo_da_candidata)
            'fundo': () if de_fundo is None else (de_fundo,)}


def _resolver(cf, caixas, sangra, fundo=()):
    """O fluxo vai ao solver do repositorio como mestre sintetica do tamanho do formato: as caixas do fluxo sao a
    mestre. A regra de cada bloco do fluxo (e da figura) e a escala que o fluxo deu: o solver so resolve o que o fluxo
    deixou em conflito (sobreposicao, margem, area). Sem isso, a regra fraca puxaria de volta a regra o que nenhuma
    relacao forte prende, e o piso forte da regra empurraria para cima o texto que o fluxo deixou abaixo dela. O resto
    leva a regra verdadeira dividida pela escala do fluxo. O piso obrigatorio da 133 continua contra a regra verdadeira
    (o maior entre ele e o da regra do fluxo): o solver nunca leva um bloco abaixo dele; quando o conteudo nao cabe
    sem isso, o solver nao fecha e a conferencia diz o que falha. So a variante da galeria passa por aqui: depois de
    uma edicao do DA no palco, nada refaz o encaixe (o que o DA nao mexeu fica parado, 0.9.5). fundo: os ids da figura
    de fundo da versao (figura_de_fundo, n 202): o conteudo pode ficar sobre ela, e o piso dela continua. Devolve
    (caixas, nome da obrigatoria que nao fecha ou None); sem fechar, ficam as caixas do fluxo."""
    W, H, kv = cf['W'], cf['H'], cf['kv']
    fx_id = (cf.get('_figura') or {}).get('id')
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra')
    sint, regras, pisos = [], [], []
    for e in kv['elementos']:
        c, m = caixas[e['id']], e['caixa']
        k = (c[2] - c[0]) / (m[2] - m[0]) if m[2] > m[0] else 1.0
        x = copy.deepcopy(e)
        x['caixa'] = list(c)
        a = e.get('caixa_asset') or m
        x['caixa_asset'] = [c[0] + k * (a[0] - m[0]), c[1] + k * (a[1] - m[1]), c[0] + k * (a[2] - m[0]),
                            c[1] + k * (a[3] - m[1])]
        if e['id'] in sangra:
            x['sangra'] = sangra[e['id']]
        sint.append(x)
        r = cf['regras'][e['id']]
        if r and k and (em_fluxo(e) or e['id'] == fx_id):
            regras.append(1.0)  # a escala do fluxo sobre a mestre sintetica, que ja esta nessa escala
            # o piso da regra verdadeira com a folga do arredondamento das caixas (o solver deixa o bloco no piso)
            pisos.append(max(piso, _piso_com_folga(cf, e) / k))
        else:
            regras.append((r / k) if r and k else r)
            pisos.append(None)
    try:
        resolvidas, _esc, _r = mod_solver.resolver(sint, (W, H), (W, H), cf['areas'], regras, pisos, fundo=fundo)
    except mod_solver.NaoFecha as ex:
        return caixas, ex.restricao['nome']
    return {e['id']: c for e, c in zip(kv['elementos'], resolvidas)}, None


# ------------------------------------------------------------------ a nota
def ordem_invertida(cf, caixas, fundo=(), linha=()):
    """Fracao dos pares (conteudo do fluxo, objeto solto e figura) que tinham uma ordem clara no KV num eixo (um
    inteiro antes do outro) e que, no formato, aparecem na ordem contraria naquele eixo (pelo centro, com a folga de
    derivacao.galeria_ordem_tolerancia do lado do formato). A figura de fundo (fundo, n 202) fica de fora: ela esta
    atras do conteudo, nunca antes ou depois dele. Os elementos da linha da base (linha: os ids dela, na versao com a
    chamada na base) ficam lado a lado, alinhados pela base da chamada (n 217, 4): entre dois deles, a ordem de cima
    para baixo e a da base: o destaque de altura menor que a chamada ao lado dela, com o centro abaixo do dela, nao
    conta como invertido."""
    fx = cf['_figura']
    tol = limites.valor('derivacao.galeria_ordem_tolerancia')
    els = [e for e in cf['kv']['elementos'] if e['id'] not in fundo and
           (em_fluxo(e) or (fx is not None and e['id'] == fx['id']))]
    tot = inv = 0
    for a, b in itertools.combinations(els, 2):
        ka, kb = a['caixa'], b['caixa']
        ca, cb = caixas[a['id']], caixas[b['id']]
        for k0, k1 in ((0, 2), (1, 3)):
            if ka[k1] <= kb[k0]:
                antes, depois = ca, cb
            elif kb[k1] <= ka[k0]:
                antes, depois = cb, ca
            else:
                continue
            tot += 1
            lado = cf['W'] if k0 == 0 else cf['H']
            if k0 == 1 and a['id'] in linha and b['id'] in linha:
                if antes[k1] - depois[k1] > tol * lado:
                    inv += 1
            elif (antes[k0] + antes[k1]) - (depois[k0] + depois[k1]) > 2.0 * tol * lado:  # numero-neutro: soma das bordas e o dobro do centro
                inv += 1
    return inv / tot if tot else 0.0


def serie_partida(cf, v):
    """1 quando os itens de uma serie de itens iguais ficam em trilhas diferentes junto com outros blocos (a lista
    quebrada no meio do fluxo); 0 senao."""
    an2, part = v.get('an2'), v['part']
    if not part or an2 is None:
        return 0.0
    for s in series(cf['an']):
        ids = {el['id'] for i in s for el in cf['an']['atomos'][i]['els']}
        trilhas = [t for t in part if any(el['id'] in ids for i in t for el in an2['atomos'][i]['els'])]
        if len(trilhas) > 1 and any(el['id'] not in ids for t in trilhas for i in t for el in an2['atomos'][i]['els']):
            return 1.0
    return 0.0


def _pares_sobre(cf):
    """Os pares que a conferencia nao deixa passar a se sobrepor (e que nao se sobrepunham no KV). Guardado no
    contexto do formato."""
    if '_pares_sobre' not in cf:
        pares = []
        for a, b in itertools.combinations(cf['kv']['elementos'], 2):
            ka, kb = a['caixa'], b['caixa']
            if mod_solver.par_que_nao_sobrepoe(a, b) and not (
                    _sobra(ka[0], ka[2], kb[0], kb[2]) > 0 and _sobra(ka[1], ka[3], kb[1], kb[3]) > 0):
                pares.append((a['id'], b['id']))
        cf['_pares_sobre'] = pares
    return cf['_pares_sobre']


def falhas_previstas(cf, caixas, sangra=None, fundo=()):
    """Quantas falhas obrigatorias a candidata tem antes do solver, pela mesma conta barata da conferencia: conteudo
    fora do formato, abaixo do piso da 133, sobreposicao nova e distancia da 135 contra o KV (sem a validacao do motor).
    Escolhe melhor as candidatas que vao ao solver. fundo: os ids da figura de fundo da versao (n 202): fora dos pares
    de sobreposicao e da 135; o quadro e a sangria dela continuam contando."""
    kv, W, H = cf['kv'], cf['W'], cf['H']
    sangra = sangra or {}
    tol = limites.valor('derivacao.enquadramento_tolerancia_px')
    tol_col = limites.valor('derivacao.colisao_tolerancia_px')
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra')
    piso_d = limites.valor('derivacao.distancia_entre_linhas_min')
    esc = _escalas(kv, caixas)
    n = 0
    for e in kv['elementos']:
        if not mod_solver.conteudo_da_derivacao(e):
            continue
        c, sg = caixas[e['id']], sangra.get(e['id'], e['sangra'])
        r = cf['regras'][e['id']]
        n += bool(r and esc[e['id']] < piso * r - FOLGA_PISO)
        n += bool((c[0] < -tol and not sg['esq']) or (c[1] < -tol and not sg['topo']) or
                  (c[2] > W + tol and not sg['dir']) or (c[3] > H + tol and not sg['base']))
        # o lado que sangra continua com o corte fora da peca (o enquadramento da validacao do motor)
        m = e['caixa']
        am, s_e = e.get('caixa_asset') or m, esc[e['id']]
        a = [c[k] + s_e * (am[k] - m[k]) for k in range(4)]  # numero-neutro: os quatro lados
        n += bool((sg['esq'] and a[0] > tol) or (sg['topo'] and a[1] > tol) or
                  (sg['dir'] and a[2] < W - tol) or (sg['base'] and a[3] < H - tol))
    for a, b in _pares_sobre(cf):
        if a in fundo or b in fundo:
            continue
        ca, cb = caixas[a], caixas[b]
        n += bool(_sobra(ca[0], ca[2], cb[0], cb[2]) > tol_col and _sobra(ca[1], ca[3], cb[1], cb[3]) > tol_col)
    for a, b, gap in vizinhos_135(cf, fundo):
        va, vb = caixas[a], caixas[b]
        sep = max(vb[0] - va[2], va[0] - vb[2], vb[1] - va[3], va[1] - vb[3])
        n += bool(sep < piso_d * gap * (esc[a] + esc[b]) / 2.0 - tol)  # numero-neutro: media das duas escalas
    return n


def nota(cf, v, falhas):
    """Nota geral da candidata (maior e melhor), com os pesos de derivacao.galeria_nota_pesos: a escala do conteudo
    sobre a regra (log, saturada em derivacao.galeria_nota_satura; o titulo ate derivacao.galeria_titulo_sobre_outros_max
    vezes isso), o menor corpo (log, sem corte no piso: o conteudo minusculo perde), a razao entre os blocos (97: o
    espalhamento das escalas, fora o titulo, o legal colado e a faixa de borda), a figura (escala, conteudo sobre ela,
    parte a vista e o lado do KV), o espaco vazio, a ordem do KV, a lista partida, o espelho e as falhas. Nada aqui olha
    um KV em particular. Na versao com a figura de fundo (figura_de_fundo, n 202), o conteudo sobre ela nao pesa, e
    ela fica fora da ordem do KV."""
    P = {x['termo']: x['peso'] for x in limites.valor('derivacao.galeria_nota_pesos')}
    kv, caixas = cf['kv'], v['caixas']
    fundo = _fundo_da_candidata(cf, v)
    esc = _escalas(kv, caixas)
    fx = cf['_figura']
    satura = limites.valor('derivacao.galeria_nota_satura')
    tit = limites.valor('derivacao.galeria_titulo_sobre_outros_max')
    fluxo = [e for e in kv['elementos'] if em_fluxo(e) and mod_solver.conteudo_da_derivacao(e)]
    fora_da_razao = {e['id'] for e, _l in cf['an']['colados']}
    fora_da_razao |= {el['id'] for i, _l in v.get('faixas') or () for el in cf['an']['atomos'][i]['els']}
    logs, rels, razoes = [], [], []
    for e in fluxo:
        rg = cf['regras'][e['id']]
        if not rg:
            continue
        rel = max(esc[e['id']] / rg, MINUSCULO)
        logs.append(math.log(min(rel, satura * (tit if e['funcao'] == 'titulo' else 1.0))))
        rels.append(rel)
        if e['funcao'] != 'titulo' and e['id'] not in fora_da_razao:
            razoes.append(math.log(rel))
    n = P['escala'] * (sum(logs) / len(logs) if logs else 0.0)
    if rels:
        n += P['menor'] * math.log(min(rels))
    if len(razoes) > 1:
        n -= P['razao'] * statistics.pstdev(razoes)
    if fx is not None:
        rg = cf['regras'][fx['id']]
        if rg:
            n += P['figura'] * math.log(min(max(esc[fx['id']] / rg, MINUSCULO),
                                            limites.valor('derivacao.galeria_figura_teto_sobre_regra')))
        fc = caixas[fx['id']]
        tot = sum(_area(caixas[e['id']]) for e in fluxo)
        if tot and fx['id'] not in fundo:
            # o conteudo sobre a figura de fundo nao e defeito (n 202)
            n -= P['cobre'] * sum(_inter(caixas[e['id']], fc) for e in fluxo) / tot
        if _area(fc):
            vis = _inter(fc, [0.0, 0.0, cf['W'], cf['H']]) / _area(fc)
            n -= P['cobre'] * max(0.0, limites.valor('derivacao.galeria_figura_visivel_min') - vis)
        if v['p']['fig'] is not None:
            Wm, Hm = cf['bm']
            c = fx['caixa']
            eixo, lado = v['p']['fig']
            # o centro da figura no KV, de -1/2 (encostada no comeco) a 1/2; no meio (com a folga da ordem), nenhum lado
            # e o do KV
            tol = limites.valor('derivacao.galeria_ordem_tolerancia')
            k0, k1, D = (0, 2, Wm) if eixo == 'x' else (1, 3, Hm)
            rel = (c[k0] + c[k1]) / 2.0 / D - 0.5  # numero-neutro: centro
            do_kv = None if abs(rel) <= tol else (('esq' if eixo == 'x' else 'topo') if rel < 0 else
                                                  ('dir' if eixo == 'x' else 'base'))
            if do_kv is not None and lado != do_kv:
                n -= P['lado']
    q = v['q']
    aq = _area(q)
    if fluxo and aq:
        u = _uniao([caixas[e['id']] for e in fluxo])
        n -= P['vazio'] * (1.0 - min(_inter(u, q) / aq, 1.0))
    linha = ()
    if v['p'].get('base') and len(v.get('base_is') or ()) > 1:
        linha = {el['id'] for i in v['base_is'] for el in cf['an']['atomos'][i]['els']}
    n -= P['ordem'] * ordem_invertida(cf, caixas, fundo, linha)
    n -= P['serie_partida'] * serie_partida(cf, v)
    if v['espelhar']:
        n -= P['espelho']
    # no KV com a arte de um lado (n 204), a versao que nao deixa a arte livre desse lado cobre a arte
    arte = cf.get('_arte_do_kv')
    if arte is not None and v['p'].get('arte') != arte[0]:
        n -= P['arte']
    return n - P['falha'] * falhas


def nota_previa(cf, v):
    """A nota da candidata v antes do solver: a nota com as falhas previstas (falhas_previstas), a figura de fundo da
    versao fora dos pares. Ordena as candidatas que vao ao solver (variantes) e escolhe a margem
    (_melhor_das_margens)."""
    return nota(cf, v, falhas_previstas(cf, v['caixas'], v['sangra'], _fundo_da_candidata(cf, v)))


# ------------------------------------------------------------------ a frase do DA
def _rotulos_dos_atomos(an, idx):
    vistos = []
    for i in idx:
        for el in an['atomos'][i]['els']:
            r = _rotulo(el)
            if r not in vistos:
                vistos.append(r)
    return vistos


def _plural(rotulo):
    """O rotulo no plural, com o artigo: o grafismo vira os grafismos, e o nome terminado em ao (com til) troca o fim
    por oes; o rotulo ja no plural fica como esta."""
    artigo, _, nome = rotulo.partition(' ')
    if artigo in ('os', 'as') or not nome:
        return rotulo
    if nome.endswith('ão'):
        nome = nome[:-2] + 'ões'
    elif nome.endswith('m'):
        nome = nome[:-1] + 'ns'
    elif nome.endswith('l'):
        nome = nome[:-1] + 'is'
    elif nome[-1] in 'aeiouáéíóúâêô':
        nome += 's'
    else:
        nome += 'es'
    return artigo + 's ' + nome


def descrever(cf, v):
    """Uma linha curta em portugues para o DA: onde fica a figura, a faixa de borda, como o conteudo se arruma (com a
    lista girada e a ordem invertida) e a imagem; na versao a mais, a mudanca dela no fim (_frase_a_mais). Os pedacos
    de cada eixo saem de EIXOS, na ordem da tabela: os de antes do conteudo (a figura e as faixas), os de dentro da
    frase do conteudo (o lado oposto da figura, a lista girada e a ordem invertida) e os de depois (a imagem livre). O
    pedaco da figura de fundo sai de TIPOS. O fundo como no KV (sem banda e sem a imagem livre) fica aqui: ele cruza
    dois eixos."""
    part = v['part']
    fx = cf['_figura']
    pedacos = []
    for e in EIXOS:
        if e['antes'] is not None:
            pedacos += e['antes'](cf, v)
    if part:
        # 'o resto' quando a figura ou uma faixa ja tomou o comeco da frase
        resto = 'o resto' if pedacos else None
        if len(part) == 1:
            modo = 'em linha' if v['tipo'] == 'linhas' else 'empilhado'
            txt = '%s %s' % (resto or 'tudo', modo)
        else:
            txt = '%s em %d %s' % (resto or 'o conteúdo', len(part), 'colunas' if v['tipo'] == 'colunas' else 'linhas')
        for e in EIXOS:
            if e['no_conteudo'] is not None:
                txt += e['no_conteudo'](cf, v)
        pedacos.append(txt)
    for e in EIXOS:
        if e['depois'] is not None:
            pedacos += e['depois'](cf, v)
    p = v['p']
    if _fundo_da_candidata(cf, v):
        pedacos.append(TIPO['de_fundo']['pedaco_da_frase'](cf, v))
    elif p['arte'] is None and p['fig'] is None:
        pedacos.append('%s de fundo' % ('a imagem' if fx is None else _rotulo(fx)))
    if not pedacos:
        return 'Só a imagem'
    return _maiuscula('; '.join(pedacos)) + _frase_a_mais(cf, v)


def _frase_a_mais(cf, v):
    """O fim da frase da versao a mais (n 216, 3), pelo tipo dela em TIPOS, ou '' na regular."""
    p = v['p']
    # com as duas chaves (so o id feito a mao junta os dois sufixos, parametros_do_id), a frase e a do centro, e o id e
    # o 'a_mais' da saida sao os da base
    for t in reversed(A_MAIS):
        if p.get(t['chave']):
            return t['fim_da_frase'](cf, v)
    return ''


def _frase_da_figura(cf, v):
    """[o rotulo da figura e o lado da banda dela], ou [] sem figura numa banda."""
    fig = v['p']['fig']
    return [] if fig is None else ['%s %s' % (_rotulo(cf['_figura']), LADO_NA_FRASE[fig[1]])]


def _frase_do_lado_oposto(cf, v):
    """' a direita' (o lado oposto ao da figura), dentro da frase do conteudo, ou '' sem figura numa banda."""
    fig = v['p']['fig']
    return '' if fig is None else ' ' + LADO_NA_FRASE[OPOSTO[fig[1]]]


def _frase_das_faixas(cf, v):
    """Um pedaco por faixa de borda presa (v['faixas'], na ordem de cf['_faixas']): ' de ponta a ponta' so quando a
    faixa passa por cima da banda da figura (p['faixa'] 'inteira')."""
    p = v['p']
    pedacos = []
    for i, lf in v['faixas']:
        nome = _juntar(_rotulos_dos_atomos(cf['an'], [i]))
        ponta = ' de ponta a ponta' if p['faixa'] == 'inteira' and p['fig'] is not None else ''
        pedacos.append('%s %s%s' % (nome, 'no topo' if lf == 'topo' else 'na base', ponta))
    return pedacos


def _frase_da_serie(cf, v):
    """', com as informacoes lado a lado' (ou uma embaixo da outra), dentro da frase do conteudo, pela primeira serie
    que ficou junta no conteudo (v['an2']), ou '': o item da serie que foi para uma faixa ou para a base desfaz a serie
    (atomos_efetivos), e a frase nao fala dela, mesmo com p['serie']."""
    seri = [a for a in v['an2']['atomos'] if a.get('serie')]
    if not seri:
        return ''
    c = seri[0]['caixa']
    plural = _plural(_rotulo(seri[0]['els'][0]))
    # a concordancia com o genero do rotulo: as informacoes uma embaixo da outra
    em_pilha = 'uma embaixo da outra' if plural.startswith('as ') else 'um embaixo do outro'
    return ', com %s %s' % (plural, 'lado a lado' if c[2] - c[0] >= c[3] - c[1] else em_pilha)


def _frase_do_espelho(cf, v):
    """', na ordem invertida', dentro da frase do conteudo, ou ''. Le v['espelhar'], e nao p: os testes montam
    candidatas a mao."""
    return ', na ordem invertida' if v['espelhar'] else ''


def _frase_da_arte(cf, v):
    """[a arte (ou a imagem) livre de um lado do lado maior do formato], ou [] sem imagem livre."""
    p = v['p']
    if p['arte'] is None:
        return []
    inicio, fim = ('à esquerda', 'à direita') if _eixo_longo(cf['W'], cf['H']) == 'x' else ('em cima', 'embaixo')
    return ['%s livre %s' % ('a arte' if v['arte'] is not None else 'a imagem', fim if p['arte'] == 'fim' else inicio)]


def _frase_do_fundo(cf, v):
    """O pedaco da versao de fundo (n 202): a foto do KV deitado fica de fundo no formato em pe ou quadrado, e o
    conteudo vai por cima dela."""
    return '%s fica de fundo, atrás do conteúdo' % _rotulo(cf['_figura'])


def _frase_do_centro(cf, v):
    """", com o texto e a chamada centralizados", ou ", com o texto centralizado" quando o KV nao tem chamada fora das
    faixas de borda."""
    fora = {i for i, _l in v['faixas']}
    chamada = any(el['funcao'] in ('cta', 'icone_de_cta') for n, a in enumerate(cf['an']['atomos'])
                  if n not in fora for el in a['els'])
    return ', com o texto e a chamada centralizados' if chamada else ', com o texto centralizado'


def _frase_da_base(cf, v):
    """", com o destaque e a chamada na base", ou '': cada bloco que ficou na linha da base, v['base_is'], pelo rotulo
    do maior elemento dele, pela area da caixa no KV; o bloco com a cta ou o icone dela sempre nomeia a chamada, que e
    o que a versao leva para a base, e, ao lado dela, o maior dos outros elementos dele, na ordem do KV."""
    rotulos = []
    for i in v['base_is']:
        els = cf['an']['atomos'][i]['els']
        chamada = [el for el in els if el['funcao'] in ('cta', 'icone_de_cta')]
        resto = [el for el in els if el['funcao'] not in ('cta', 'icone_de_cta')]
        nomes = [max(resto, key=lambda e: _area(e['caixa']))] if resto else []
        if chamada:
            nomes.append(chamada[0])
        for el in sorted(nomes, key=els.index):
            r = ROTULO['cta'] if el in chamada else _rotulo(el)
            if r not in rotulos:
                rotulos.append(r)
    return ', com %s na base' % _juntar(rotulos) if rotulos else ''

# ------------------------------------------------------------------ conferencia
def _eixos(c, m):
    """(sx, sy) da caixa c sobre a caixa m na mestre (decisao 222); o lado zero usa o outro eixo, e sem os dois vale
    (1, 1)."""
    return mod_validacao.eixos_da_caixa(c, m)


def _escalas(kv, caixas, esticados=()):
    """{id: escala} de cada elemento: a largura sobre a largura na mestre (a altura so com a largura zero). Decisao
    222: o elemento esticado pelo DA (esticados) e medido pelo menor eixo (_eixos)."""
    est = set(esticados)
    saida = {}
    for e in kv['elementos']:
        c, m = caixas[e['id']], e['caixa']
        if e['id'] in est:
            saida[e['id']] = min(_eixos(c, m))
        else:
            saida[e['id']] = transf.escala_da_caixa(c, m)
    return saida


def _escalas_xy(kv, caixas, esticados=()):
    """{id: (sx, sy)} (decisao 222): _eixos nos esticados; (s, s) com o s de _escalas nos outros (o mesmo float)."""
    est = set(esticados)
    esc = _escalas(kv, caixas)
    return {e['id']: _eixos(caixas[e['id']], e['caixa']) if e['id'] in est else (esc[e['id']], esc[e['id']])
            for e in kv['elementos']}


def _item(codigo, texto, elementos, **medidas):
    d = {'codigo': codigo, 'texto': texto, 'elementos': list(elementos)}
    if medidas:
        d['medidas'] = medidas
    return d


def sem_elementos(cf, apagados):
    """O contexto do formato sem os elementos que o DA apagou no palco (decisoes-v1.md, 169)."""
    if not apagados:
        return cf
    if 'esperado' not in cf:
        cf['esperado'] = mod_nucleo._esperado(cf['ctx'], cf['kv'])
    kv = dict(cf['kv'], elementos=[e for e in cf['kv']['elementos'] if e['id'] not in set(apagados)])
    return dict(cf, kv=kv, kv_inteiro=cf.get('kv_inteiro') or cf['kv'])


def contexto_do_formato(ctx, kv, formato, *, specs=None, arquivo_specs=None, params=None):
    """O contexto que a galeria monta para um formato (para a edicao no palco reaproveitar entre as edicoes)."""
    cf = _contexto(ctx, kv, formato, specs, arquivo_specs, params)
    cf['esperado'] = mod_nucleo._esperado(ctx, kv)
    return cf


def conferir_edicao(cf, caixas, sangra, apagados=(), geometria=None, fundo=(), esticados=()):
    """(falhas, avisos, validacoes reprovadas) do layout editado pelo DA, contra a mestre verdadeira; o elemento
    apagado sai da conta e o inventario o registra. geometria (0.9.6): as caixas que dao a escala de cada elemento,
    quando caixas leva a caixa visivel do texto editado (as linhas do DA, decisao 196). Sem ela, as proprias caixas.
    fundo: os ids da figura de fundo da versao de partida neste formato (fundo_da_versao; n 202). esticados (decisao
    222): os ids dos elementos esticados pelo DA, medidos por eixo."""
    return _conferir(sem_elementos(cf, apagados), caixas, sangra, apagados=apagados, com_validacoes=True,
                     geometria=geometria, fundo=fundo, esticados=esticados)


def decisoes_do_da(cf, falhas, do_da, da_partida=()):
    """(falhas que ficam, decisoes do DA) do layout editado no palco (M7b, D5; pergunta 10 do plano). A falha de piso
    (PISOS_DO_DA: a escala abaixo do piso da 133, a distancia menor que a da 135) com um elemento que o DA mexeu ou
    escalou (do_da) e decisao dele: sai das falhas e ganha o texto com o valor a vista. Depois da edicao, nada refaz o
    encaixe (0.9.5): o elemento que o DA nao mexeu fica parado, e so a edicao do DA muda o layout. O resto (fora do
    quadro, area segura, sobreposicao, validacao do motor) continua falha. Revisao 1 da fase D: o piso que a versao de
    partida ja furava (da_partida: os pares (codigo, elementos ordenados) das falhas dela) continua falha, porque o DA
    nao o furou; a distancia de duas caixas que se sobrepoem (zero ou menos) tambem, porque a sobreposicao ja pede
    ajuste e px negativo nao diz nada ao DA. A relacao de fundo quebrada (relacao_quebrada, decisao 199, 3) com um
    elemento que o DA mexeu tambem e decisao dele, com a mesma frase. A ordem das listas e a das falhas."""
    do_da = set(do_da)
    da_partida = set(da_partida)
    por_id = {e['id']: e for e in cf['kv']['elementos']}
    ficam, decisoes = [], []
    for f in falhas:
        els = set(f['elementos'])
        m = f.get('medidas') or {}
        if f['codigo'] == 'relacao_quebrada' and els & do_da and (f['codigo'], tuple(sorted(els))) not in da_partida:
            # a relacao de fundo que o proprio DA desfez no palco e o layout que ele aprova (199, 3): decisao dele,
            # com a frase a vista
            decisoes.append(dict(f))
            continue
        if f['codigo'] not in PISOS_DO_DA or not els & do_da or \
                (f['codigo'], tuple(sorted(els))) in da_partida or \
                (f['codigo'] == 'distancia_menor_que_na_mestre' and float(m.get('distancia_px', 1)) <= 0):
            ficam.append(f)
            continue
        nomes = [_rotulo(por_id[k]) if k in por_id else ROTULO_GERAL for k in f['elementos']]
        if f['codigo'] == 'abaixo_do_piso_da_regra':
            piso = m.get('minimo_da_regra', limites.valor('derivacao.escala_conteudo_min_da_regra'))
            # decisao 222: no elemento esticado, a frase diz o eixo (o menor)
            texto = '%s fica com %d%% da escala prevista%s. O mínimo é %d%%.' % (
                # a falha so existe abaixo do piso, e a medida dela e arredondada
                _maiuscula(nomes[0]), _porcento_da_regra(min(m['fracao_da_regra'], piso - FOLGA_PISO), piso),
                ' na %s' % m['eixo'] if m.get('eixo') else '', round(piso * 100))  # numero-neutro: porcentagem
        else:
            texto = '%s ficam a %s px um do outro. O KV pede pelo menos %s px.' % (
                _maiuscula(_juntar(nomes)), _numero(m['distancia_px']), _numero(m['minimo_px']))
        decisoes.append(dict(f, texto=texto))
    return ficam, decisoes


def corte_a_mostra(cf, falhas, cortes):
    """As falhas do layout editado no palco com o corte do KV a vista (revisao 1 da fase D do M7b). cortes: {id:
    [lados]} dos elementos que o DA tirou da borda em que o asset deles acaba no KV (o compositor corta na borda do
    documento). Cada um ganha a falha corte_a_mostra, com a frase que diz onde estava o corte, no lugar da conferencia
    generica do motor (validacao_reprova do enquadramento so dele); a validacao obrigatoria continua devolvendo o
    formato. As outras falhas ficam na ordem delas."""
    por_id = {e['id']: e for e in cf['kv']['elementos']}
    ficam = [f for f in falhas if not (f['codigo'] == 'validacao_reprova' and
                                       (f.get('medidas') or {}).get('validacao') == 'enquadramento' and
                                       len(f['elementos']) == 1 and f['elementos'][0] in cortes)]
    for k in sorted(cortes):
        nome = _rotulo(por_id[k]) if k in por_id else ROTULO_GERAL
        onde = _juntar([BORDAS_DO_KV[lado] for lado in cortes[k]])
        ficam.append(_item('corte_a_mostra', '%s acaba %s do KV, onde a imagem foi cortada. Nesta posição, esse corte '
                           'aparece na peça.' % (_maiuscula(nome), onde), [k], lados=list(cortes[k])))
    return ficam


def fora_da_peca(cf, falhas, ids):
    """As falhas do layout editado no palco com os elementos que o DA levou inteiros para fora da peca (revisao 2 da
    fase D do M7b; vapt.layout.edicao.fora_da_peca). Cada um ganha a falha fora_do_quadro com a frase que diz o que
    fazer, no lugar da conferencia generica (fora_do_quadro e validacao_reprova do enquadramento so dele); a validacao
    obrigatoria continua devolvendo o formato. As outras falhas ficam na ordem delas."""
    if not ids:
        return falhas
    por_id = {e['id']: e for e in cf['kv']['elementos']}
    ids = set(ids)
    ficam = [f for f in falhas if not (len(f['elementos']) == 1 and f['elementos'][0] in ids and (
        f['codigo'] == 'fora_do_quadro' or (f['codigo'] == 'validacao_reprova' and
                                            (f.get('medidas') or {}).get('validacao') == 'enquadramento')))]
    for k in sorted(ids):
        nome = _rotulo(por_id[k]) if k in por_id else ROTULO_GERAL
        varios = nome.split(' ', 1)[0] in ('os', 'as')
        ficam.append(_item('fora_do_quadro', '%s %s fora do formato e não %s nele. Arraste de volta ou use Apagar.' % (
            _maiuscula(nome), 'ficaram' if varios else 'ficou', 'aparecem' if varios else 'aparece'), [k]))
    return ficam


def elementos_do_layout(cf, caixas, sangra, apagados=(), esticados=()):
    """Os elementos do layout editado, na forma dos elementos de derivacao/<formato>.json. esticados (decisao 222): os
    ids dos elementos esticados pelo DA, com a transformacao por eixo (sx, sy)."""
    return _elementos(sem_elementos(cf, apagados), {'caixas': caixas, 'sangra': sangra}, esticados=esticados)


def _tinta_da_base(cf, e):
    """(tinta na mestre, tinta no espaco do KV, caixa de partida, sem silhueta) da base e (vapt.derivacao.silhueta),
    guardada no contexto do formato: a mesma em todas as conferencias dele."""
    cache = cf.setdefault('_tintas', {})
    if e['id'] not in cache:
        kv = cf['kv']
        canvas = [float(v) for v in (kv.get('canvas_doc') or [0.0, 0.0, kv['largura'], kv['altura']])]
        de = [float(v) for v in (e.get('caixa_kv') or e['caixa'])]
        partes = mod_silhueta.partes_do_elemento(cf['ctx'], e, canvas)
        tinta, sem = mod_silhueta.tinta_do_elemento(partes, de, canvas[2] - canvas[0], canvas[3] - canvas[1])
        mestre = mod_silhueta.tinta_no_layout(tinta, de, e['caixa'], float(kv['largura']), float(kv['altura']))
        cache[e['id']] = (mestre, tinta, de, sem)
    return cache[e['id']]


def _relacoes_de_fundo(cf, caixas, cont, tol):
    """O ponto cego da conferencia (decisao 199, 3): o par conteudo x base que ja se sobrepunha na mestre fica fora do
    "nao sobrepor" acima, e a assinatura podia ir para cima do azul sem falha. Agora o par e conferido pela tinta da
    base (a silhueta que o preparo gravou; sem ela, a caixa): quando, na mestre, o conteudo estava dentro da tinta ou
    livre dela, a relacao tem de continuar no formato, com a folga do pixel (tol). O fundo puro (a tinta cobre ao
    menos derivacao.bloco_fundo_fracao do canvas da mestre) fica de fora: o conteudo nunca sai de cima dele. So no
    formato que copia o layout do KV (copia_do_kv, em _contexto); a variante da galeria reorganiza de proposito. Devolve
    ([(conteudo, base, relacao, fracao do conteudo sobre a tinta no formato)], [bases conferidas pela caixa])."""
    kv, W, H = cf['kv'], cf['W'], cf['H']
    Wm, Hm = float(kv['largura']), float(kv['altura'])
    fundo_min = limites.valor('derivacao.bloco_fundo_fracao')
    quebradas, pela_caixa = [], []
    for b in kv['elementos']:
        if mod_solver.conteudo_da_derivacao(b) or b['classe'] != 'base' or b['id'] not in caixas:
            continue
        kb = b['caixa']
        pares = [c for c in cont if _sobra(c['caixa'][0], c['caixa'][2], kb[0], kb[2]) > 0 and
                 _sobra(c['caixa'][1], c['caixa'][3], kb[1], kb[3]) > 0]
        if not pares:
            continue
        mestre, tinta, de, sem = _tinta_da_base(cf, b)
        if mod_silhueta.cobertura([0.0, 0.0, Wm, Hm], mestre) >= fundo_min:
            continue
        no_formato = None
        for c in pares:
            rel = mod_silhueta.relacao(c['caixa'], mestre, tol)
            if rel is None:
                continue
            if sem and b not in pela_caixa:
                pela_caixa.append(b)
            if no_formato is None:
                no_formato = mod_silhueta.tinta_no_layout(tinta, de, caixas[b['id']], W, H)
            if mod_silhueta.quebrada(rel, caixas[c['id']], no_formato, tol):
                quebradas.append((c, b, rel, mod_silhueta.cobertura(caixas[c['id']], no_formato)))
    return quebradas, pela_caixa


def _conferir(cf, caixas, sangra, apagados=(), com_validacoes=False, geometria=None, fundo=(), esticados=()):
    """Falhas obrigatorias contra a mestre verdadeira e avisos de elemento. Devolve (falhas, avisos); com_validacoes,
    (falhas, avisos, nomes das validacoes do motor que reprovam). geometria: as caixas que dao a escala (0.9.6; sem
    ela, caixas); a posicao, a sobreposicao e o enquadramento usam caixas, a caixa que o DA ve. fundo: os ids da figura
    de fundo da versao (figura_de_fundo; decisoes-v1.md, n 202): o conteudo sobre ela nao e sobreposicao nova, e ela
    nao entra na distancia da 135; o quadro, a area segura e o piso dela continuam conferidos. esticados (decisao
    222): os ids dos elementos esticados pelo DA. O piso da 133 mede o menor eixo e diz qual (medidas['eixo']); a
    distancia da 135 usa a escala do eixo dela; as validacoes e os avisos vao por eixo. Sem eles, a conta de antes."""
    fundo = set(fundo)
    est = set(esticados)
    kv, W, H, areas = cf['kv'], cf['W'], cf['H'], cf['areas']
    els = kv['elementos']
    tol = limites.valor('derivacao.enquadramento_tolerancia_px')
    tol_col = limites.valor('derivacao.colisao_tolerancia_px')
    seg = (areas.get('area_segura') or {}).get('caixa')
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra')
    piso_d = limites.valor('derivacao.distancia_entre_linhas_min')
    geo = caixas if geometria is None else geometria
    esc, regra = _escalas(kv, geo, est), cf['regras']
    # decisao 222: (sx, sy) de cada elemento; fora dos esticados, (s, s) com o s de antes
    xy = _escalas_xy(kv, geo, est) if est else {k: (v, v) for k, v in esc.items()}
    eixos = {k: xy[k] for k in est if k in xy}
    cont = [e for e in els if mod_solver.conteudo_da_derivacao(e)]
    fora, fora_seg, abaixo, sobre, perto = [], [], [], [], []
    for e in cont:
        c = caixas[e['id']]
        # o lado que sangra (no KV, ou por decisao do DA no palco, M7b, D4) pode passar da borda: o quadro corta
        sg = sangra.get(e['id'], e['sangra'])
        if (c[0] < -tol and not sg['esq']) or (c[1] < -tol and not sg['topo']) or \
                (c[2] > W + tol and not sg['dir']) or (c[3] > H + tol and not sg['base']):
            fora.append(e)
        if seg is not None and e['classe'] in mod_solver.CLASSES_AREA_SEGURA and (
                c[0] < seg[0] - tol or c[1] < seg[1] - tol or c[2] > seg[2] + tol or c[3] > seg[3] + tol):
            fora_seg.append(e)
        if regra[e['id']] and esc[e['id']] < piso * regra[e['id']] - FOLGA_PISO:
            abaixo.append((e, esc[e['id']] / regra[e['id']]))
    for a, b in itertools.combinations(els, 2):
        if not mod_solver.par_que_nao_sobrepoe(a, b) or a['id'] in fundo or b['id'] in fundo:
            continue
        ka, kb = a['caixa'], b['caixa']
        if _sobra(ka[0], ka[2], kb[0], kb[2]) > 0 and _sobra(ka[1], ka[3], kb[1], kb[3]) > 0:
            continue  # ja se sobrepoem na mestre
        ca, cb = caixas[a['id']], caixas[b['id']]
        if _sobra(ca[0], ca[2], cb[0], cb[2]) > tol_col and _sobra(ca[1], ca[3], cb[1], cb[3]) > tol_col:
            sobre.append((a, b))
    # a figura de fundo fica fora dos pares daqui para baixo (a relacao de fundo e a 135)
    cont = [e for e in cont if e['id'] not in fundo]
    quebradas, pela_caixa = _relacoes_de_fundo(cf, caixas, cont, tol) if cf.get('copia_do_kv') else ([], [])
    # 135 contra a mestre verdadeira: o vizinho de conteudo mais perto em cada eixo, na mestre do KV (como o solver o
    # escolhe); na variante, o par fica a pelo menos piso_d da distancia da mestre na escala media dos dois. O legal
    # colado a borda fica fora (decisoes-v1.md, 165): a distancia dele na mestre vem da largura do KV, e ele segue preso
    # a borda com a margem minima
    colados = {e['id'] for e, _lado in cf['an']['colados']}
    for a in cont:
        if a['id'] in colados:
            continue
        ca = a['caixa']
        for i, ((k0, k1), (o0, o1)) in enumerate((((0, 2), (1, 3)), ((1, 3), (0, 2)))):
            melhor = None
            for b in cont:
                cb = b['caixa']
                if b is a or b['id'] in colados or _sobra(ca[o0], ca[o1], cb[o0], cb[o1]) <= 0:
                    continue
                gap = cb[k0] - ca[k1]
                if gap > 0 and (melhor is None or gap < melhor[0]):
                    melhor = (gap, b)
            if melhor is None:
                continue
            gap, b = melhor
            va, vb = caixas[a['id']], caixas[b['id']]
            sep = max(vb[0] - va[2], va[0] - vb[2], vb[1] - va[3], va[1] - vb[3])
            # decisao 222: a escala do eixo da distancia (i: 0 na largura, 1 na altura); sem esticar, (s, s)
            minimo = piso_d * gap * (xy[a['id']][i] + xy[b['id']][i]) / 2.0  # numero-neutro: media das duas escalas
            if sep < minimo - tol:
                perto.append((a, b, sep, minimo))
    val = _validacoes(cf, caixas, sangra, esc, apagados, fundo, eixos=eixos)
    falhas = []
    for e in fora:
        falhas.append(_item('fora_do_quadro', '%s sai do formato.' % _maiuscula(_rotulo(e)), [e['id']]))
    for e in fora_seg:
        falhas.append(_item('fora_da_area_segura', '%s passa da área segura.' % _maiuscula(_rotulo(e)), [e['id']]))
    for e, fr in abaixo:
        if e['id'] in est:
            # decisao 222: o esticado e medido pelo menor eixo, e a frase diz qual (no empate, a largura)
            eixo = 'largura' if xy[e['id']][0] <= xy[e['id']][1] else 'altura'
            falhas.append(_item('abaixo_do_piso_da_regra', '%s fica com %d%% da escala prevista na %s, abaixo do '
                                'mínimo de %d%%.' % (_maiuscula(_rotulo(e)), _porcento_da_regra(fr, piso), eixo,
                                                      round(piso * 100)), [e['id']],  # numero-neutro: porcentagem
                                fracao_da_regra=round(fr, 4), minimo_da_regra=piso, eixo=eixo))  # numero-neutro: casas da medida
            continue
        falhas.append(_item('abaixo_do_piso_da_regra', '%s fica com %d%% da escala prevista, abaixo do mínimo de %d%%.'
                             % (_maiuscula(_rotulo(e)), _porcento_da_regra(fr, piso), round(piso * 100)), [e['id']],  # numero-neutro: porcentagem
                             fracao_da_regra=round(fr, 4), minimo_da_regra=piso))  # numero-neutro: casas da medida
    for a, b in sobre:
        falhas.append(_item('sobreposicao_nova', '%s e %s passam a se sobrepor.' % (_maiuscula(_rotulo(a)), _rotulo(b)),
                             [a['id'], b['id']]))
    for c, b, rel, cob in quebradas:
        base, nome = _rotulo(b), _rotulo(c)
        if rel['tipo'] == mod_silhueta.LIVRE:
            texto = '%s passa por cima %s, e no KV ficava fora %s.' % (
                _maiuscula(nome), mod_familia._contrair('de', base), mod_familia._dela(base))
        else:
            texto = '%s deixa de ficar %s sobre %s, como estava no KV.' % (
                _maiuscula(nome), INTEIRO.get(nome.partition(' ')[0], 'inteiro'), base)
        falhas.append(_item('relacao_quebrada', texto, [c['id'], b['id']], relacao=rel['tipo'],
                             fracao_sobre_a_forma=round(cob, 4)))  # numero-neutro: casas da medida
    for a, b, sep, minimo in perto:
        falhas.append(_item('distancia_menor_que_na_mestre', '%s e %s ficam mais perto do que o KV permite.'
                             % (_maiuscula(_rotulo(a)), _rotulo(b)), [a['id'], b['id']],
                             distancia_px=round(sep, 1), minimo_px=round(minimo, 1)))
    por_id = {e['id']: e for e in els}
    for v in mod_validacao.reprovadas(val):
        if v['nome'] == FUNDO_ACIMA:
            # a foto de fundo acima de um conteudo na pilha do PSD (n 202): a frase diz a causa, que mexer no palco nao
            # resolve; a validacao continua reprovando no "Salvar e seguir"
            for a, b in v['medidas']['pares']:
                foto, nome = _rotulo(por_id[a]), _rotulo(por_id[b])
                falhas.append(_item(FUNDO_ACIMA, '%s fica acima %s na ordem das camadas do PSD e sai por cima %s. '
                                    'Escolha uma versão com %s ao lado do conteúdo ou mude a ordem das camadas no PSD.'
                                    % (_maiuscula(foto), mod_familia._contrair('de', nome), mod_familia._dela(nome),
                                       foto), [a, b]))
            continue
        falhas.append(_item('validacao_reprova', 'A conferência do motor reprova esta versão.', v['elementos'],
                             validacao=v['nome']))
    avisos = _avisos_de_elemento(cf, caixas, sangra, esc, eixos=eixos)
    for b in pela_caixa:
        base = _rotulo(b)
        avisos.append(_item(mod_silhueta.AVISO_CAIXA, 'O Vapt conferiu %s pela caixa, porque não tem o desenho %s.'
                            % (base, mod_familia._dela(base)), [b['id']]))
    if com_validacoes:
        return falhas, avisos, sorted({v['nome'] for v in mod_validacao.reprovadas(val)})
    return falhas, avisos


def _validacoes(cf, caixas, sangra, esc, apagados=(), fundo=(), eixos=None):
    """As validacoes do motor (vapt.derivacao.validacao) do layout, contra a mestre verdadeira; o elemento apagado
    pelo DA sai da conta do inventario. A origem da colisao e a do motor: os elementos do KV, tambem quando a mestre
    tem a caixa medida da quebra de linha (elementos_de_origem, vapt.derivacao.nucleo._com_quebras). Assim a previa
    mostra a colisao que o "Salvar e seguir" acha (previa igual ao Salvar, M7b). fundo: os ids da figura de fundo da
    versao (n 202), na validacao do motor. eixos (decisao 222): {id: (sx, sy)} so dos esticados pelo DA, levado a
    validacao do motor; vazio ou None, nenhum elemento vai por eixo."""
    kv, W, H, areas = cf['kv'], cf['W'], cf['H'], cf['areas']
    els, regra = kv['elementos'], cf['regras']
    aplicados = mod_nucleo._aplicados(kv, [regra[e['id']] for e in els])
    for x in aplicados:
        if x['id'] in sangra:
            x['sangra'] = sangra[x['id']]
    if 'esperado' not in cf:
        cf['esperado'] = mod_nucleo._esperado(cf['ctx'], kv)
    inteiro = cf.get('kv_inteiro') or kv
    origem = {e['id']: e for e in inteiro.get('elementos_de_origem') or inteiro['elementos']}
    return mod_validacao.validar((W, H), areas, aplicados, [caixas[e['id']] for e in els], [esc[e['id']] for e in els],
                                 origem, cf['esperado'], apagados=apagados, fundo=fundo, eixos=eixos)


def validacoes_do_layout(cf, caixas, sangra, apagados=(), geometria=None, fundo=(), esticados=()):
    """As validacoes do motor do layout editado pelo DA, na forma de derivacao/<formato>.json (para a derivacao gravar
    a proposta confirmada; vapt.derivacao.proposta). geometria: as caixas que dao a escala (0.9.6), como em
    conferir_edicao. fundo: os ids da figura de fundo (n 202), como em conferir_edicao. esticados (decisao 222): como
    em conferir_edicao."""
    cf = sem_elementos(cf, apagados)
    geo = caixas if geometria is None else geometria
    est = set(esticados)
    eixos = {k: v for k, v in _escalas_xy(cf['kv'], geo, est).items() if k in est} if est else None
    return _validacoes(cf, caixas, sangra, _escalas(cf['kv'], geo, est), apagados, fundo, eixos=eixos)


def _fundo_sem_desenho(cf, e):
    """O fundo cujo corte no formato nao tira nada do KV: o de cor chapada (so camadas de cor solida ou de
    preenchimento, vapt.derivacao.elementos.TIPOS_DE_COR) ou o que cobre o canvas inteiro do KV (sangra nos quatro
    lados: a troca de proporcao sempre corta parte dele). Nele, o aviso de fundo pouco visivel nao diz nada ao DA; o
    fundo com imagem que nao cobre o canvas continua com o aviso."""
    if all(e['sangra'].get(lado) for lado in mod_elementos.LADOS):
        return True
    tipos = cf.get('_tipos_das_camadas')
    if tipos is None:
        laudo = cf['ctx'].get('laudo') or {}
        tipos = {c['identidade']['layer_id']: c.get('tipo') for c in laudo.get('camadas') or ()}
        cf['_tipos_das_camadas'] = tipos
    ids = e.get('layer_ids') or ()
    return bool(ids) and all(tipos.get(lid) in mod_elementos.TIPOS_DE_COR for lid in ids)


def _avisos_de_elemento(cf, caixas, sangra, esc, eixos=None):
    """Os avisos de elemento do layout. eixos (decisao 222): {id: (sx, sy)} dos esticados; neles o grafismo acima da
    regra usa o maior eixo (o aviso e de grande demais)."""
    eixos = eixos or {}
    kv, W, H, regra = cf['kv'], cf['W'], cf['H'], cf['regras']
    corpo_min = limites.valor('derivacao.corpo_minimo_legal_px')
    vis_min = limites.valor('derivacao.galeria_fundo_visivel_min')
    graf_max = limites.valor('derivacao.galeria_grafismo_sobre_regra_max')
    pequenos, fundos, grafismos = [], [], []
    for e in kv['elementos']:
        if e['classe'] == 'texto' and e.get('corpo_px'):
            corpo = float(e['corpo_px']) * esc[e['id']] * float(e.get('escala_na_mestre') or 1.0)
            if corpo < corpo_min:
                pequenos.append((corpo, e))
        if mod_solver.conteudo_da_derivacao(e) or not any(sangra.get(e['id'], e['sangra']).values()):
            continue
        c = caixas[e['id']]
        area = max(0.0, c[2] - c[0]) * max(0.0, c[3] - c[1])
        vis = max(0.0, min(c[2], W) - max(c[0], 0.0)) * max(0.0, min(c[3], H) - max(c[1], 0.0))
        if e['funcao'] == 'fundo' and area and vis / area < vis_min and not _fundo_sem_desenho(cf, e):
            fundos.append((vis / area, e))
        g = max(eixos[e['id']]) if e['id'] in eixos else esc[e['id']]
        if e['funcao'] == 'grafismo' and regra[e['id']] and g / regra[e['id']] > graf_max:
            grafismos.append((g / regra[e['id']], e))
    avisos = []
    if pequenos:
        corpo, e = min(pequenos, key=lambda x: x[0])
        avisos.append(_item(vmot.TEXTO_ABAIXO_DE_8PX, '%s fica com corpo de %s px, abaixo de %s px.'
                             % (_maiuscula(_rotulo(e)), _numero(corpo), _numero(corpo_min)),
                             [x[1]['id'] for x in pequenos], menor_corpo_px=round(corpo, 1)))
    if fundos:
        fr = min(x[0] for x in fundos)
        avisos.append(_item(vmot.FUNDO_POUCO_VISIVEL, 'Só %d%% do fundo aparece no formato, menos de %d%%.'
                             % (round(fr * 100), round(vis_min * 100)), [x[1]['id'] for x in fundos],  # numero-neutro: porcentagem
                             fracao_visivel=round(fr, 3)))  # numero-neutro: casas da medida
    if grafismos:
        r = max(x[0] for x in grafismos)
        avisos.append(_item(vmot.GRAFISMO_ACIMA_DA_REGRA, 'O grafismo fica com %s vezes a escala da regra dele.' % _numero(r),
                             [x[1]['id'] for x in grafismos], vezes_a_regra=round(r, 2)))
    return avisos


def conferir(ctx, kv, formato, elementos, *, specs=None, arquivo_specs=None, params=None):
    """Confere um layout do formato (os elementos de uma variante, ajustados ou nao) contra a mestre verdadeira.
    Devolve {'falhas_obrigatorias', 'avisos'}; nao grava nada."""
    cf = _contexto(ctx, kv, formato, specs, arquivo_specs, params)
    caixas = {e['id']: [float(x) for x in e['caixa']] for e in elementos}
    por_id = {e['id']: e for e in kv['elementos']}
    sangra = {e['id']: dict(e['transformacao']['sangra']) for e in elementos
              if e.get('transformacao') and e['transformacao'].get('sangra') != por_id[e['id']]['sangra']}
    falhas, avisos = _conferir(cf, caixas, sangra)
    return {'falhas_obrigatorias': falhas, 'avisos': avisos}


def _avisos_da_variante(cf, v):
    avisos = []
    # a figura de fundo que passa a sangrar (n 202) nao e a arte da parte livre: o aviso e so da arte
    arte = sorted(k for k in v['sangra'] if k not in _fundo_da_candidata(cf, v))
    if arte:
        avisos.append(_item(vmot.SANGRIA_DA_ARTE_MUDOU, 'A arte vira um bloco na parte livre e muda os lados em que sangra.',
                             arte))
    q = v['s_fit'] / cf['regra_ref'] if cf['regra_ref'] else 1.0
    piso = limites.valor('derivacao.escala_conteudo_min_da_regra')
    # so o conteudo abaixo do piso da 133: o solver que nao fecha ja volta como falha solver_nao_fecha, com o nome dele.
    # O piso por bloco sobe o conteudo ao minimo (_gerar): a frase diz a escala que a versao mostra, nao a que cabia
    if q < piso:
        pct = round(piso * 100)  # numero-neutro: porcentagem
        avisos.append(_item(vmot.CONTEUDO_NAO_CABE, 'O conteúdo fica no mínimo de %d%% da escala prevista e passa do espaço '
                             'livre. Vale ver se algum texto secundário pode sair.' % pct, [],
                             fracao_que_cabe=round(q, 3)))  # numero-neutro: casas da medida
    return avisos


def distancia(cf, a, b):
    """Media do deslocamento do centro de cada elemento de conteudo entre duas variantes, sobre a diagonal. A figura
    de fundo (n 202) fica fora da media quando uma das duas e de fundo: entre duas de fundo ela fica no mesmo lugar, e
    entre a de fundo e a com a figura numa banda so a foto muda; a de fundo com o texto quase igual ao de outra versao
    e repetida (n 217, 7)."""
    diag = math.hypot(cf['W'], cf['H'])
    fora = set(_fundo_da_candidata(cf, a)) | set(_fundo_da_candidata(cf, b))
    ds = []
    for e in cf['kv']['elementos']:
        if mod_solver.conteudo_da_derivacao(e) and e['id'] not in fora:
            ca, cb = a['caixas'][e['id']], b['caixas'][e['id']]
            ds.append(math.hypot((ca[0] + ca[2] - cb[0] - cb[2]) / 2.0, (ca[1] + ca[3] - cb[1] - cb[3]) / 2.0) / diag)  # numero-neutro: centro
    return statistics.mean(ds) if ds else 0.0


def _repete(cf, v, k, duplicada):
    """True quando a candidata v repete a k (distancia abaixo de duplicada). A versao com a figura numa banda nunca
    repete uma de fundo (n 202; n 217, 7): entre as duas com o texto quase igual, quem sai e a de fundo, seja qual
    for a ordem em que chegam (cede_a_gemea, TIPOS)."""
    return distancia(cf, v, k) < duplicada and not (_tipo_da_candidata(cf, k)['cede_a_gemea'] and
                                                    not _tipo_da_candidata(cf, v)['cede_a_gemea'])


def _distancia_max(cf, a, b):
    """O maior deslocamento do centro de um elemento de conteudo entre duas saidas (_saida), sobre a diagonal: so para
    a versao a mais (n 216, 3), que muda alguns blocos e deixa o resto no lugar. A media de distancia a tirava como
    repetida quando so a chamada e o destaque andam."""
    diag = math.hypot(cf['W'], cf['H'])
    ca = {e['id']: e['caixa'] for e in a['elementos']}
    cb = {e['id']: e['caixa'] for e in b['elementos']}
    ds = [math.hypot((x[0] + x[2] - y[0] - y[2]) / 2.0, (x[1] + x[3] - y[1] - y[3]) / 2.0) / diag  # numero-neutro: centro
          for e in cf['kv']['elementos'] if mod_solver.conteudo_da_derivacao(e) and e['id'] in ca and e['id'] in cb
          for x, y in ((ca[e['id']], cb[e['id']]),)]
    return max(ds) if ds else 0.0


# ------------------------------------------------------------------ saida
def _elementos(cf, v, esticados=()):
    """Os elementos no formato, na forma dos elementos de derivacao/<formato>.json (caixa, escala, transformacao).
    esticados (decisao 222): os ids dos elementos esticados pelo DA. Neles a transformacao leva sx e sy (a largura e a
    altura sobre as da mestre, cada uma vezes escala_na_mestre, arredondadas), e s = escala = min(sx, sy); nos outros,
    so s, a conta de antes."""
    ctx, q, casas_e = cf['ctx'], mod_nucleo.CASAS_PX, mod_nucleo.CASAS_ESCALA
    est = set(esticados)
    esc = _escalas(cf['kv'], v['caixas'])
    saida = []
    for e in cf['kv']['elementos']:
        c = [mod_nucleo._q(x, q) for x in v['caixas'][e['id']]]
        esm = float(e.get('escala_na_mestre') or 1.0)
        por_eixo = {}
        if e['id'] in est:
            ex, ey = _eixos(v['caixas'][e['id']], e['caixa'])
            sx, sy = mod_nucleo._q(ex * esm, casas_e), mod_nucleo._q(ey * esm, casas_e)
            s = min(sx, sy)
            por_eixo = {'sx': sx, 'sy': sy}
        else:
            s = mod_nucleo._q(esc[e['id']] * esm, casas_e)
        doc = e['caixa_doc']
        r = cf['regras'][e['id']]
        origem = next((ctx['resolvidas'][x]['por'] for x in e['layer_ids']
                       if x in ctx['resolvidas'] and ctx['resolvidas'][x]['raiz'] == e['raiz']),
                      (ctx['resolvidas'].get(e['layer_ids'][0]) or {}).get('por'))
        saida.append({'id': e['id'], 'raiz': e['raiz'], 'funcao': e['funcao'], 'classe': e['classe'],
                      'layer_ids': e['layer_ids'], 'texto': e['texto'], 'regra': e['regra'],
                      'escala_regra': None if r is None else round(r, casas_e), 'ancora': list(e['ancora']),
                      'caixa_mestre': [mod_nucleo._q(x, q) for x in e['caixa']], 'caixa': c, 'escala': s,
                      'transformacao': dict({'s': s}, **por_eixo, origem_doc=[doc[0], doc[1]], destino=c[:2],
                                            recorte_doc=e.get('caixa_asset_doc') or doc,
                                            sangra=dict(v['sangra'].get(e['id'], e['sangra']))),
                      'corpo_px': None if e.get('corpo_px') is None else round(e['corpo_px'] * s, 4),  # numero-neutro: casas do corpo
                      'quebras': e.get('quebras') or ('congeladas_da_mestre' if e['texto'] else None),
                      'origem_funcao': origem})
        if e.get('texto_como_imagem'):
            saida[-1]['texto_como_imagem'] = list(e['texto_como_imagem'])  # 0.9.1, como em derivacao.nucleo
            saida[-1]['caixas_texto_como_imagem'] = mod_nucleo._caixas_como_imagem(ctx, e['texto_como_imagem'],
                                                                                  doc, c, s)
    return saida


def _saida(cf, v, ordem):
    # a conferencia ve as caixas que a variante leva (arredondadas em _elementos), as mesmas que a derivacao da familia
    # confirmada grava e confere (vapt.derivacao.proposta.layout_do_membro): o par que o solver deixa a
    # exatamente a tolerancia da colisao nunca vira falha so na tela (previa igual ao Salvar, M7b)
    # os grafismos tirados (n 204) saem na versao com a caixa presa a arte e ficam fora da conferencia, como apagados
    tir = [k for k, _m in cf.get('_tirados') or ()]
    elementos = _elementos(dict(cf, kv=cf['kv_inteiro']) if tir else cf, v)
    caixas = {e['id']: [float(x) for x in e['caixa']] for e in elementos}
    fundo = _fundo_da_candidata(cf, v)
    falhas, avisos = _conferir(cf, caixas, v['sangra'], apagados=tir, fundo=fundo)
    if tir:
        avisos.append(_item('tirado_pelo_vapt', frase_dos_tirados(cf), tir))
    if v['falha_solver']:
        falhas.append(_item('solver_nao_fecha', 'As restrições da folha e do KV não fecham nesta versão.', [],
                             restricao=v['falha_solver']))
    if v.get('esmagados'):
        por_id = {e['id']: e for e in cf['kv']['elementos']}
        rotulos = [_rotulo(por_id[k]) for k in v['esmagados']]
        nomes = []
        for r in rotulos:
            nome = _plural(r) if rotulos.count(r) > 1 else r
            if nome not in nomes:
                nomes.append(nome)
        falhas.append(_item('bloco_esmagado', 'Nesta versão, o ajuste final encolhe demais %s.' % _juntar(nomes),
                             list(v['esmagados'])))
    p = v['p']
    return {'id': v['id'], 'ordem': ordem, 'descricao': descrever(cf, v), 'elementos': elementos,
            'avisos': avisos + _avisos_da_variante(cf, v), 'falhas_obrigatorias': falhas, 'tirados': tir,
            'estrutura': {'tipo': v['tipo'], 'trilhas': [len(t) for t in v['part']], 'espelhada': v['espelhar'],
                          'imagem_livre': v['lado_img'], 'figura': p['fig'] and p['fig'][1],
                          'faixa_de_borda': p['faixa'], 'serie_girada': p['serie'],
                          # o id da figura que fica de fundo nesta versao (n 202), ou None: 'figura' None nao diz
                          # se a versao nao tem figura ou se a figura e o fundo
                          'figura_de_fundo': fundo[0] if fundo else None},
            # n 216, 3: a versao a mais ('chamada_na_base' ou 'centralizado'), ou None na regular
            'a_mais': _a_mais(p),
            'situacao': 'proposta' if not v['falha_solver'] else 'proposta_sem_solver',
            'escala_do_conteudo': round(v['s'], mod_nucleo.CASAS_ESCALA)}


# ------------------------------------------------------------------ os eixos e os tipos da galeria
def _do_prefixo(partes, prefixo, valores):
    """O valor do primeiro pedaco do id (pela ordem alfabetica, para o id com o eixo repetido dar sempre o mesmo) que
    comeca por prefixo e cujo resto esta em valores, ou None."""
    n = len(prefixo)
    return next((x[n:] for x in sorted(partes) if x.startswith(prefixo) and x[n:] in valores), None)


# a figura numa banda: o eixo da banda e o lado, na ordem do produto (_parametros); a volta do id
# (parametros_do_id) acha o par pelo lado
FIGURA_NA_BANDA = (('x', 'esq'), ('x', 'dir'), ('y', 'topo'), ('y', 'base'))


def _figura_do_id(partes):
    lado = _do_prefixo(partes, 'figura_', OPOSTO)
    return next((f for f in FIGURA_NA_BANDA if f[1] == lado), None)


# os eixos que geram as candidatas (_parametros), na ordem do produto: no empate da nota previa, a ordenacao estavel
# (variantes, _finais) fica com a que vem antes, e por isso a ordem dos eixos e a dos valores dentro de cada um decidem
# a galeria. A mesma ordem e a dos pedacos no id (_id_regular) e a das frases de cada lugar (descrever). Cada eixo:
#   chave: a chave nos parametros (p);
#   valores(cf, livre): a condicao e os valores do eixo neste formato, na ordem (livre: so_imagem_livre);
#   pedaco_do_id(valor): o pedaco do id, ou None no valor que nao entra no id;
#   do_id(partes): o valor, de volta, pelos pedacos do id (parametros_do_id; o pedaco que nao e da galeria fica fora);
#   nota: os termos de derivacao.galeria_nota_pesos em que o valor do eixo pesa. A nota le os pesos direto: o campo
#     so declara, e test_galeria_tabelas confere que as tabelas e os termos sem eixo nem tipo (escala, menor,
#     figura, vazio e falha) cobrem os pesos;
#   antes, no_conteudo, depois: a frase do eixo (cf, v) antes da frase do conteudo (lista de pedacos), dentro dela
#     (texto), ou depois dela (lista de pedacos); None sem frase naquele lugar.
EIXOS = (
    # a figura numa banda, de cada lado, ou sem banda (de fundo); a lista so imagem livre e da figura que nao cabe em
    # banda nenhuma (variantes). Na nota, o lado do KV; o cobre e a ordem leem a figura de fundo (TIPOS)
    {'chave': 'fig',
     'valores': lambda cf, livre: [None] if cf['_figura'] is None or livre else list(FIGURA_NA_BANDA) + [None],
     'pedaco_do_id': lambda x: None if x is None else 'figura_%s' % x[1],
     'do_id': _figura_do_id,
     'nota': ('lado',), 'antes': _frase_da_figura, 'no_conteudo': _frase_do_lado_oposto, 'depois': None},
    # a imagem livre de cada lado do lado maior: so sem figura, ou so ela com a figura que nao cabe em banda nenhuma
    {'chave': 'arte',
     'valores': lambda cf, livre: ['inicio', 'fim'] if livre else [None, 'inicio', 'fim'] if cf['_figura'] is None else
     [None],
     'pedaco_do_id': lambda x: None if x is None else 'imagem_livre_%s' % x,
     'do_id': lambda partes: _do_prefixo(partes, 'imagem_livre_', ('inicio', 'fim')),
     'nota': ('arte',), 'antes': None, 'no_conteudo': None, 'depois': _frase_da_arte},
    # a faixa de borda presa a borda, de ponta a ponta ou so sobre o conteudo, ou no fluxo (None). Na nota, as faixas
    # ficam fora da razao entre os blocos
    {'chave': 'faixa',
     'valores': lambda cf, livre: [None, 'inteira', 'conteudo'] if cf['_faixas'] else [None],
     'pedaco_do_id': lambda x: 'faixa_%s' % x if x else None,
     'do_id': lambda partes: _do_prefixo(partes, 'faixa_', ('inteira', 'conteudo')),
     'nota': ('razao',), 'antes': _frase_das_faixas, 'no_conteudo': None, 'depois': None},
    # a lista de itens iguais girada para o outro eixo (bool: o valor entra na chave do cache das particoes)
    {'chave': 'serie',
     'valores': lambda cf, livre: [False, True] if series(cf['an']) else [False],
     'pedaco_do_id': lambda x: 'serie_girada' if x else None,
     'do_id': lambda partes: 'serie_girada' in partes,
     'nota': ('serie_partida',), 'antes': None, 'no_conteudo': _frase_da_serie, 'depois': None},
    # a melhor particao ou a melhor do outro tipo; a frase so ve o efeito, pelo tipo e pelas trilhas
    {'chave': 'modo',
     'valores': lambda cf, livre: ['melhor', 'outra'],
     'pedaco_do_id': lambda x: 'outra_estrutura' if x == 'outra' else None,
     'do_id': lambda partes: 'outra' if 'outra_estrutura' in partes else 'melhor',
     'nota': (), 'antes': None, 'no_conteudo': None, 'depois': None},
    # a ordem do KV ou espelhada
    {'chave': 'espelhar',
     'valores': lambda cf, livre: [False, True],
     'pedaco_do_id': lambda x: 'espelhado' if x else None,
     'do_id': lambda partes: 'espelhado' in partes,
     'nota': ('espelho',), 'antes': None, 'no_conteudo': _frase_do_espelho, 'depois': None},
)
CHAVES_DOS_EIXOS = tuple(e['chave'] for e in EIXOS)
# o par de valores que _parametros nao gera: sem figura, a faixa so sobre o conteudo e a faixa de ponta a ponta dao a
# mesma versao (_gerar arruma as faixas do mesmo jeito nas duas)
PARES_FORA = ((('fig', None), ('faixa', 'conteudo')),)
# o id da versao sem pedaco nenhum
ID_SEM_PEDACO = 'reorganizado'

# os tipos de versao na galeria. A regular e o que sobra: sem chave nos parametros e sem a figura de fundo. A de fundo
# nao tem chave nem pedaco no id: e a versao sem banda do KV com a figura (figura_de_fundo, chamada pelo nome, que os
# testes trocam), no KV e no formato que a linha dela admite. A versao a mais (n 216, 3) tem a chave nos parametros, o
# pedaco no fim do id e o valor de 'a_mais' na saida, nesta ordem (a base antes do centro). Cada tipo:
#   nome; chave: a chave nos parametros, ou None; sufixo: o pedaco do id e o 'a_mais' da saida, ou None;
#   kv, orientacoes: as orientacoes do KV e do formato em que o tipo existe (None: qualquer). A de fundo le as duas
#     (fundo_elegivel), e a versao a mais, a do formato (_com_a_versao_a_mais);
#   particao, com_a_linha_da_base: o resto da admissao da versao a mais, pelo tipo da particao da regular de onde ela
#     sai (None: qualquer) e pela linha da base nao vazia; None na regular e na de fundo;
#   abre_a_passada, teto, cede_a_gemea, conta_no_minimo: a admissao da regular e da de fundo entre as regulares da
#     galeria (_tipo_da_candidata; None na versao a mais, que entra depois delas). abre_a_passada: a melhor do tipo
#     pode abrir cada passada de _finais; teto: o limite do registro que conta quantas do tipo entram antes das
#     outras (_finais; None: so o limite da galeria); cede_a_gemea: sai para a do outro tipo com o texto quase igual
#     (_finais, _repete), e volta quando o teto tira essa gemea (_com_a_de_fundo_de_volta); conta_no_minimo: conta
#     para o minimo de versoes limpas que para o envio ao solver (_regulares);
#   nota: os termos de derivacao.galeria_nota_pesos em que o tipo pesa (so declara, como no eixo);
#   pedaco_da_frase (cf, v): o pedaco da frase do tipo, antes do fim; fim_da_frase (cf, v): o fim da frase; None
#     sem frase.
TIPOS = (
    # a partida de quem nao escolheu versao: a melhor regular abre a galeria
    {'nome': 'regular', 'chave': None, 'sufixo': None, 'kv': None, 'orientacoes': None, 'particao': None,
     'com_a_linha_da_base': None, 'abre_a_passada': True, 'teto': None, 'cede_a_gemea': False,
     'conta_no_minimo': True, 'nota': (), 'pedaco_da_frase': None, 'fim_da_frase': None},
    # n 202: so no KV deitado e no formato em pe ou quadrado; uma opcao a mais, nunca o lugar das versoes com a figura
    # numa banda (o teto, a passada e o minimo; n 217, 7 e n 218, 3 na gemea). Na nota, o conteudo sobre a figura de
    # fundo nao cobre, e ela fica fora da ordem do KV
    {'nome': 'de_fundo', 'chave': None, 'sufixo': None, 'kv': ('horizontal',), 'orientacoes': ('vertical', 'quadrado'),
     'particao': None, 'com_a_linha_da_base': None, 'abre_a_passada': False, 'teto': 'derivacao.galeria_fundo_max',
     'cede_a_gemea': True, 'conta_no_minimo': False, 'nota': ('cobre', 'ordem'), 'pedaco_da_frase': _frase_do_fundo,
     'fim_da_frase': None},
    # no formato deitado ou quadrado; na nota, a linha da base com mais de um bloco fica fora da ordem do KV
    {'nome': 'chamada_na_base', 'chave': 'base', 'sufixo': 'chamada_na_base', 'kv': None,
     'orientacoes': ('horizontal', 'quadrado'), 'particao': None, 'com_a_linha_da_base': True,
     'abre_a_passada': None, 'teto': None, 'cede_a_gemea': None, 'conta_no_minimo': None, 'nota': ('ordem',),
     'pedaco_da_frase': None, 'fim_da_frase': _frase_da_base},
    # na peca em pe, so de uma regular em colunas: o centro so age nas colunas (colocar), e a gemea de uma regular em
    # linhas so mexeria no bloco da base
    {'nome': 'centralizado', 'chave': 'centro', 'sufixo': 'centralizado', 'kv': None, 'orientacoes': ('vertical',),
     'particao': 'colunas', 'com_a_linha_da_base': False, 'abre_a_passada': None, 'teto': None,
     'cede_a_gemea': None, 'conta_no_minimo': None, 'nota': (), 'pedaco_da_frase': None,
     'fim_da_frase': _frase_do_centro},
)
TIPO = {t['nome']: t for t in TIPOS}
A_MAIS = tuple(t for t in TIPOS if t['chave'] is not None)
# o pedaco do id (e o 'a_mais' da saida) da versao a mais, pela chave dela nos parametros: o motor le A_MAIS, e o
# dict fica para os testes que tiram dele as chaves da versao a mais
SUFIXO_A_MAIS = {t['chave']: t['sufixo'] for t in A_MAIS}


# ------------------------------------------------------------------ a galeria
def _parametros(cf, so_imagem_livre=False):
    """Os arquetipos que geram candidatas (nenhum e escolhido pela proporcao: todos passam pela nota, decisao 166). A
    figura: cada um dos quatro lados, ou de fundo como no KV; sem figura, a imagem livre de cada lado do lado maior, ou
    de fundo; a faixa de borda presa a borda (de ponta a ponta ou so sobre o conteudo) ou no fluxo; a lista girada ou
    nao; a melhor particao ou a melhor do outro tipo; a ordem do KV ou espelhada. so_imagem_livre: so a imagem livre
    com a figura de fundo (para a figura que nao cabe em banda nenhuma, variantes). Os eixos, os valores e a ordem
    saem de EIXOS, e o par que nao se gera, de PARES_FORA."""
    valores = [e['valores'](cf, so_imagem_livre) for e in EIXOS]
    saida = []
    for combinacao in itertools.product(*valores):
        p = dict(zip(CHAVES_DOS_EIXOS, combinacao))
        if any(all(p[k] == x for k, x in par) for par in PARES_FORA):
            continue
        saida.append(p)
    return saida


def _id(p):
    """O id da versao, feito dos parametros dela (parametros_do_id desfaz): a tela le a versao escolhida por ele. A
    versao a mais (n 216, 3) e o id da regular de onde ela sai com '__chamada_na_base' ou '__centralizado' no fim; os
    ids das regulares nao mudam."""
    vid = _id_regular(p)
    for t in A_MAIS:
        if p.get(t['chave']):
            vid += '__' + t['sufixo']
    return vid


def _a_mais(p):
    """O 'a_mais' da saida: o sufixo do primeiro tipo de A_MAIS com a chave em p (a base antes do centro, como no id),
    ou None na regular. A frase (_frase_a_mais) testa na ordem inversa."""
    return next((t['sufixo'] for t in A_MAIS if p.get(t['chave'])), None)


def _id_regular(p):
    partes = [e['pedaco_do_id'](p[e['chave']]) for e in EIXOS]
    return '__'.join(x for x in partes if x is not None) or ID_SEM_PEDACO


def parametros_do_id(vid):
    """O inverso de _id: os parametros da versao (para variante_para_grupo refazer a mesma versao nos membros do
    grupo). O pedaco que nao e desta galeria fica de fora. Os pedacos da versao a mais viram p['base'] e p['centro'],
    falsos quando faltam (n 216, 3)."""
    partes = set(vid.split('__')) if vid != ID_SEM_PEDACO else set()
    p = {e['chave']: e['do_id'](partes) for e in EIXOS}
    p.update({t['chave']: t['sufixo'] in partes for t in A_MAIS})
    return p


def figura_de_fundo(cf, p):
    """O id da figura que fica de fundo nesta versao (decisoes-v1.md, n 202, revendo a 96 so neste caso), ou None: o
    KV com a figura (figura(kv)), o KV e o formato que a linha de fundo de TIPOS admite (fundo_elegivel) e a versao sem
    a figura numa banda (p['fig'] None). Nela, o conteudo pode ficar sobre a foto, e isso nao e falha. A versao com
    banda, o KV e o formato fora da linha de fundo e o KV sem figura nao tem figura de fundo. Os ids das versoes nao
    mudam."""
    fx = cf.get('_figura')
    if fx is None or p['fig'] is not None:
        return None
    return fx['id'] if fundo_elegivel(cf) else None


def fundo_elegivel(cf):
    """True quando a figura pode ficar de fundo neste formato (n 202): o KV e o formato nas orientacoes da linha de
    fundo de TIPOS (o KV deitado e o formato em pe ou quadrado). A copia do layout de outra familia (decisao 215) usa
    a mesma regra para levar a figura de fundo copiada aos outros arquivos da familia."""
    if '_fundo_elegivel' not in cf:
        # guardado no contexto do formato: a nota e a distancia das candidatas perguntam muitas vezes
        de_fundo = TIPO['de_fundo']
        cf['_fundo_elegivel'] = mod_escala.orientacao(*cf['bm']) in de_fundo['kv'] and \
            mod_escala.orientacao(cf['W'], cf['H']) in de_fundo['orientacoes']
    return cf['_fundo_elegivel']


def fundo_da_versao(cf, vid):
    """(id da figura de fundo,) da versao de id vid neste formato (figura_de_fundo), ou (): o conjunto que a
    conferencia, as validacoes e o solver recebem. vid None (sem versao): ()."""
    return _fundo_de(cf, parametros_do_id(vid)) if vid else ()


def _fundo_de(cf, p):
    fx = figura_de_fundo(cf, p)
    return () if fx is None else (fx,)


def _fundo_da_candidata(cf, v):
    """(id da figura de fundo,) da candidata v, ou (): o campo que _gerar grava, ou a conta pelos parametros quando a
    candidata vem montada sem ele (os testes montam candidatas a mao)."""
    fundo = v.get('fundo')
    return _fundo_de(cf, v['p']) if fundo is None else fundo


def _tipo_da_candidata(cf, v):
    """A linha de TIPOS da candidata regular v: a de fundo quando ela tem a figura de fundo (_fundo_da_candidata),
    senao a regular. A admissao entre as regulares (_finais, _repete, a volta do fundo e o minimo dos lotes) le dela.
    A versao a mais nunca tem a figura de fundo (_com_a_versao_a_mais tira a que tem): perguntada na volta do fundo,
    ela e regular."""
    return TIPO['de_fundo'] if _fundo_da_candidata(cf, v) else TIPO['regular']


def _resolvida(cf, v):
    """A candidata depois do solver: as caixas resolvidas, o nome da restricao que nao fecha e os ids dos blocos que o
    solver esmagou (ficaram com menos que o piso da 133 da escala que o fluxo planejou). O bloco esmagado e falha
    (_saida): o solver nao segura o piso do objeto solto (o grafismo), e o icone de 2 px nao pode abrir a galeria como
    versao limpa."""
    kv = cf['kv']
    planejada = _escalas(kv, v['caixas'])
    caixas, falha = _resolver(cf, v['caixas'], v['sangra'], _fundo_da_candidata(cf, v))
    esc = _escalas(kv, caixas)
    # os grafismos tirados (n 204) voltam presos a arte, no lugar em que o DA os ve quando os devolve
    caixas = _presos_ao_fundo(cf, caixas)
    fx_id = (cf.get('_figura') or {}).get('id')
    deformado = limites.valor('derivacao.escala_conteudo_min_da_regra')
    esmagados = [e['id'] for e in kv['elementos'] if (em_fluxo(e) or e['id'] == fx_id) and
                 esc[e['id']] < deformado * planejada[e['id']] - FOLGA_PISO]
    return dict(v, caixas=caixas, falha_solver=falha, esmagados=esmagados)


def _falhas_na_nota(r, out):
    """Quantas falhas a nota conta: as da conferencia, com cada bloco esmagado contado uma vez (a falha bloco_esmagado
    junta todos numa frase so)."""
    n = len(out['falhas_obrigatorias'])
    return n - 1 + len(r['esmagados']) if r.get('esmagados') else n


# ------------------------------------------------------------------ a pilha da galeria
# A galeria de um formato sai de passos em ordem fixa, todos escritos aqui: variantes roda PILHA, e
# _com_a_versao_a_mais roda PASSOS_DA_VERSAO_A_MAIS em cada candidata a versao a mais, ate uma entrar. A ordem decide
# o resultado: a nota da versao a mais (n 217, 2) enfrenta as regulares que a volta do fundo tira, que podem ser outras
# que as que _galeria_com tira, e a volta refaz as regulares com o limite da galeria. A regra de cada passo fica na
# funcao dele, e a admissao de cada tipo de versao, em TIPOS. Cada passo:
#   nome: o nome do passo;
#   faz(e): o que o passo grava no estado e (dict), lido do que os passos anteriores gravaram.
# A lambda chama a funcao do passo pelo nome, na hora, com os argumentos na posicao: os testes trocam _finais,
# _galeria_com, _com_a_de_fundo_de_volta e _com_a_versao_a_mais por monkeypatch (pelo nome e pela posicao), e a troca
# vale em toda chamada, tambem na de dentro de outro passo (a volta do fundo chama _finais e _galeria_com, e a troca
# de _com_a_versao_a_mais leva os passos da versao a mais junto).
PILHA = (
    # as candidatas de todos os arquetipos, com a nota antes do solver: a ordem dos lotes sai dela
    {'nome': 'candidatas', 'faz': lambda e: {'candidatas': _candidatas(e['cf'])}},
    # as regulares ate o limite (_finais, refeita a cada lote que vai ao solver): as limpas primeiro, e a de fundo
    # como opcao a mais (TIPOS). Vem antes da versao a mais, que sai de uma regular e nunca e a 1a
    {'nome': 'regulares',
     'faz': lambda e: _nomeado(('final', 'prontas'), _regulares(e['cf'], e['candidatas'], e['limite'], e['minimo']))},
    # as regulares ate derivacao.galeria_variantes_max, tambem com limite menor, das mesmas prontas: a candidata a
    # versao a mais e a regra da repetida saem delas, para o limite tirar a ultima regular e nunca a versao a mais
    {'nome': 'regulares_ate_o_maximo',
     'faz': lambda e: {'regulares': _regulares_ate_o_maximo(e['cf'], e['final'], e['prontas'], e['limite'])}},
    # a versao a mais do formato (n 216, 3), por PASSOS_DA_VERSAO_A_MAIS: depois de todas as regulares, porque o teto
    # dela tira a ultima regular e a volta do fundo refaz as regulares com as prontas
    {'nome': 'versao_a_mais',
     'faz': lambda e: {'final': _com_a_versao_a_mais(e['cf'], e['final'], e['limite'], e['regulares'], e['prontas'],
                                                     e['minimo'])}},
    # o lugar de cada versao, so com a galeria inteira
    {'nome': 'ordem', 'faz': lambda e: {'galeria': _na_ordem(e['final'])}},
)
PASSOS_DA_VERSAO_A_MAIS = (
    # primeiro, porque a volta do fundo parte das regulares que o teto tira: a versao a mais entra no lugar dela e o
    # limite tira a ultima regular, nunca ela (n 216, 4)
    {'nome': 'galeria_com',
     'faz': lambda e: _nomeado(('saida', 'tiradas'), _galeria_com(e['final'], e['a_mais'], e['limite']))},
    # depois do teto, porque so o teto tira a gemea: a de fundo que saiu para a gemea com banda (_finais) volta
    # quando a gemea sai, e as regulares que saem sao as da volta (n 218, 3). So com as prontas (variantes)
    {'nome': 'volta_do_fundo',
     'faz': lambda e: {} if e['prontas'] is None else _nomeado(('saida', 'tiradas'), _com_a_de_fundo_de_volta(
         e['cf'], e['final'], e['a_mais'], e['limite'], e['prontas'], e['minimo'], e['saida'], e['tiradas']))},
    # por ultimo, contra as regulares que saem depois da volta: a de fundo que volta tambem empurra uma regular para
    # fora. Ela so entra se a nota dela nao for menor que a de cada uma (n 217, 2; nas faixas muito alongadas, a
    # linha da base come metade da altura e o texto fica pequeno)
    {'nome': 'nota_contra_as_tiradas', 'faz': lambda e: {'entra': _nota_nao_menor(e['a_mais'], e['tiradas'])}},
)


def _pela_pilha(passos, e):
    """O estado e depois dos passos (PILHA, PASSOS_DA_VERSAO_A_MAIS), na ordem: cada um grava em e o que faz(e)
    devolve."""
    for passo in passos:
        e.update(passo['faz'](e))
    return e


def _nomeado(nomes, valores):
    """{nome: valor} do passo que devolve varios valores. A funcao trocada nos testes que devolve outra quantidade
    falha aqui, no passo dela, e nao num passo seguinte que leia a chave que faltou."""
    valores = tuple(valores)
    if len(valores) != len(nomes):
        raise ValueError('o passo devolve %d valores, e a pilha espera %d (%s)'
                         % (len(valores), len(nomes), ', '.join(nomes)))
    return dict(zip(nomes, valores))


def _nota_nao_menor(a_mais, tiradas):
    """n 217, 2: True quando a versao a mais (a_mais: (candidata, saida)) pode entrar, com a nota que nao e menor que
    a de nenhuma regular que sai da galeria com ela (tiradas: [(candidata, saida)], a do teto e, depois da volta do
    fundo, a que a de fundo empurra ao voltar). Sem regular que saia, nada a comparar."""
    return not any(a_mais[0]['nota'] < k['nota'] - MESMA_NOTA for k, _o in tiradas)


def _finais(cf, prontas, limite, minimo):
    """As versoes da galeria: as limpas primeiro, da melhor nota para a pior, ate limite; a versao com falha so entra
    para chegar ao minimo. Sai a quase igual a uma escolhida (derivacao.galeria_duplicada_distancia_max) e a de mesma
    frase. A versao com a figura de fundo (figura_de_fundo; decisoes-v1.md, n 202) e uma opcao a mais, nunca o lugar
    das versoes com a figura numa banda: em cada passada (as limpas, depois as com falha), a melhor sem a figura de
    fundo vem primeiro, e so derivacao.galeria_fundo_max versoes de fundo entram antes das outras com banda; as outras
    de fundo, so na vaga que sobra. A de fundo com o texto quase igual ao de uma versao com banda da mesma passada sai
    para ela, tambem quando chegou antes e a passada ja estava cheia (n 217, 7): a com banda entra no fim. Quem abre a
    passada, o teto de cada tipo e quem cede a gemea saem de TIPOS (_tipo_da_candidata)."""
    duplicada = limites.valor('derivacao.galeria_duplicada_distancia_max')
    # quantas versoes de cada tipo com teto (a de fundo: derivacao.galeria_fundo_max) entram antes das outras
    teto_do_tipo = {t['nome']: int(limites.valor(t['teto'])) for t in TIPOS if t['teto'] is not None}
    ordem = sorted(prontas, key=lambda x: (bool(x[1]['falhas_obrigatorias']), -x[0]['nota']))
    final = []

    def repetida(v, out, entre=None):
        return any(out['descricao'] == o['descricao'] or distancia(cf, v, k) < duplicada
                   for k, o in (final if entre is None else entre))
    for com_falha, vagas in ((False, limite), (True, minimo)):
        da_vez = [x for x in ordem if bool(x[1]['falhas_obrigatorias']) == com_falha]
        # a melhor do tipo que abre a passada (a regular) vem primeiro: a partida de quem nao escolheu versao e
        # sempre uma regular
        primeira = next((x for x in da_vez if _tipo_da_candidata(cf, x[0])['abre_a_passada']), None)
        if primeira is not None:
            da_vez = [primeira] + [x for x in da_vez if x is not primeira]
        adiadas = []
        for v, out in da_vez:
            tipo = _tipo_da_candidata(cf, v)
            if not tipo['cede_a_gemea']:
                # a de fundo desta passada que so repete esta versao com banda sai, e a com banda entra (n 217, 7;
                # n 202): a regra da repetida nao depende da ordem
                gemeas = [x for x in final if _tipo_da_candidata(cf, x[0])['cede_a_gemea'] and
                          bool(x[1]['falhas_obrigatorias']) == com_falha and distancia(cf, v, x[0]) < duplicada]
                outras = [x for x in final if not any(x is g for g in gemeas)]
                if gemeas and not repetida(v, out, outras):
                    final[:] = outras
            if len(final) >= vagas:
                # cheia, a passada so segue para a com banda que ainda tira a gemea de fundo
                continue
            if repetida(v, out):
                continue
            if tipo['nome'] in teto_do_tipo and \
                    sum(1 for k, _o in final if _tipo_da_candidata(cf, k) is tipo) >= teto_do_tipo[tipo['nome']]:
                adiadas.append((v, out))
                continue
            final.append((v, out))
        # a do tipo alem do teto dele so ocupa a vaga que as outras deixam
        for v, out in adiadas:
            if len(final) >= vagas:
                break
            if not repetida(v, out):
                final.append((v, out))
    return final


def _com_a_de_fundo_de_volta(cf, final, a_mais, limite, prontas, minimo, saida, tiradas):
    """(galeria, regulares que saem) com a versao a mais (a_mais), sem perder a versao de fundo que saiu para a gemea
    com banda (_finais; n 218, 3): quando o teto tira essa gemea (_galeria_com), a de fundo so saiu por causa dela e
    volta. As regulares sao refeitas por _finais sem a gemea tirada (a mesma regra de ordem, de repetida e do teto), e a
    versao a mais entra nelas como antes. As regulares que saem (n 217, 2) sao as da galeria regular (final) que ficam
    fora: a gemea e a que a de fundo tirou ao voltar. Sem de fundo que volte, fica a galeria de _galeria_com.
    prontas: as candidatas depois do solver (variantes); minimo: o de _finais."""
    duplicada = limites.valor('derivacao.galeria_duplicada_distancia_max')
    fora, base, pelo_teto = [], final, list(tiradas)
    saida_0, tiradas_0, mudou = saida, tiradas, False
    for _volta in range(len(prontas)):
        na_base = [x for x, _o in base]
        # so a tirada pelo teto que tirou uma de fundo em _finais pode trazer essa de fundo de volta; a de fundo que ja
        # esta na galeria regular nao saiu por causa dela
        gemeas = [k for k, ok in tiradas if not _tipo_da_candidata(cf, k)['cede_a_gemea'] and any(
            _tipo_da_candidata(cf, f)['cede_a_gemea'] and
            bool(fo['falhas_obrigatorias']) == bool(ok['falhas_obrigatorias']) and
            not any(f is x for x in na_base) and distancia(cf, k, f) < duplicada for f, fo in prontas)]
        if not gemeas:
            break
        fora += gemeas
        base = _finais(cf, [x for x in prontas if not any(x[0] is g for g in fora)], limite, minimo)
        saida_n, tiradas = _galeria_com(base, a_mais, limite)
        pelo_teto += tiradas
        # sem uma de fundo que volte na galeria refeita, a volta nao muda nada e o laco acaba
        if not any(_tipo_da_candidata(cf, k)['cede_a_gemea'] and not any(k is x for x, _o in saida)
                   for k, _o in saida_n):
            break
        saida, mudou = saida_n, True
    novas = [o for k, o in saida if not any(k is x for x, _o in final) and k is not a_mais[0]]
    if not mudou or any(_distancia_max(cf, a_mais[1], o) < duplicada for o in novas):
        # sem de fundo que volte, ou com ela repetindo a versao a mais (a gemea que fica na galeria e a versao a
        # mais): a galeria de _galeria_com
        return saida_0, tiradas_0
    ficam = [k for k, _o in saida]
    # a regular com falha que so saiu por ja nao completar o minimo nao conta, como em _galeria_com
    return saida, [x for x in final if not any(x[0] is k for k in ficam) and
                   (not x[1]['falhas_obrigatorias'] or any(x[0] is k for k, _o in pelo_teto))]


def _com_a_versao_a_mais(cf, final, limite, regulares=None, prontas=None, minimo=None):
    """As versoes da galeria (final: [(candidata, saida)] das regulares, na ordem, ate limite) com a versao a mais do
    formato (decisoes-v1.md, n 216, 3), quando ha: a 1a regular com uma mudanca so, a chamada (e o destaque ao lado
    dela) na base no formato deitado ou quadrado (p['base']), ou o texto e a chamada centralizados na peca em pe
    (p['centro'], so de uma regular em colunas, em que o centro move o texto). Sem a 1a, depois a 2a, a 3a e a 4a
    regular: entra a primeira limpa (sem falha obrigatoria e sem a figura de fundo) que nao repete nenhuma regular
    (_distancia_max) e cuja nota nao e menor que a da regular que ela tira pelo teto (n 217, 2; sem regular que saia,
    nada a comparar). A galeria com ela sai dos passos de PASSOS_DA_VERSAO_A_MAIS, na ordem de la. Nada entra quando a
    1a regular tem falha (a versao a mais nunca vira a partida de quem nao escolheu, proposta.versao_de_partida) nem
    com limite abaixo de dois. Ela fica logo depois da 1a, ou depois da 2a quando a 2a e a versao de fundo (n 202), e o
    limite e o teto total: sai a ultima regular, nunca a versao a mais (n 216, 4). regulares: as regulares ate
    derivacao.galeria_variantes_max (sem limite, final): as candidatas e a regra da repetida saem delas, e nao so das
    que cabem no limite, para o limite tirar a ultima regular e nunca a versao a mais que sairia de uma regular depois
    dele. A regular com falha que so estava ali para chegar ao minimo sai quando as limpas, com a versao a mais, ja
    chegam a ele. O id e o da regular com o sufixo (_id), e variante_para_grupo a refaz por ele. prontas e minimo
    (os de _finais em variantes): a versao de fundo que saiu para a gemea com banda volta quando o teto tira a gemea
    (_com_a_de_fundo_de_volta; n 218, 3)."""
    if limite < 2 or not final or final[0][1]['falhas_obrigatorias']:  # numero-neutro: a 1a e a versao a mais
        return final
    regulares = final if regulares is None else regulares
    orientacao = mod_escala.orientacao(cf['W'], cf['H'])
    a_mais_do_formato = next(t for t in A_MAIS if orientacao in t['orientacoes'])
    duplicada = limites.valor('derivacao.galeria_duplicada_distancia_max')
    a_mais = None
    for v, _out in regulares:
        if a_mais_do_formato['particao'] is not None and v['tipo'] != a_mais_do_formato['particao']:
            continue
        p = dict(v['p'], **{a_mais_do_formato['chave']: True})
        nova = gerar(cf, p)
        if nova is None or (a_mais_do_formato['com_a_linha_da_base'] and not nova['base_is']):
            continue
        nova['id'] = _id(p)
        r = _resolvida(cf, nova)
        out = _saida(cf, r, 0)
        if out['falhas_obrigatorias'] or out['estrutura']['figura_de_fundo'] or \
                any(_distancia_max(cf, out, o) < duplicada for _k, o in regulares):
            continue
        r['nota'] = nota(cf, r, _falhas_na_nota(r, out))
        # a galeria com ela, pelos passos de PASSOS_DA_VERSAO_A_MAIS; recusada pela nota, tenta a regular seguinte
        e = _pela_pilha(PASSOS_DA_VERSAO_A_MAIS, {'cf': cf, 'final': final, 'a_mais': (r, out), 'limite': limite,
                                                  'prontas': prontas, 'minimo': minimo})
        if not e['entra']:
            continue
        out['nota'] = round(r['nota'], 4)  # numero-neutro: casas da nota
        a_mais = e['saida']
        break
    return final if a_mais is None else a_mais


def _galeria_com(final, a_mais, limite):
    """(a galeria com a versao a mais, [as regulares que saem pelo teto]): a versao a mais logo depois da 1a, ou
    depois da 2a quando a 2a e a versao de fundo (n 202); a regular com falha que ja nao completa o minimo sai; e o
    limite e o teto total: sai a ultima regular, nunca a versao a mais (n 216, 4)."""
    pos = 1  # numero-neutro: logo depois da primeira
    if len(final) > 1 and final[1][1]['estrutura']['figura_de_fundo']:
        pos = 2  # numero-neutro: logo depois da versao de fundo, a segunda
    saida = final[:pos] + [a_mais] + final[pos:]
    # a regular com falha so entra para chegar ao minimo (_finais): com a versao a mais, que e limpa, sai a que ja nao
    # completa minimo nenhum
    minimo = min(int(limites.valor('derivacao.galeria_variantes_min')), limite)
    limpas = sum(1 for _v, o in saida if not o['falhas_obrigatorias'])
    for x in [x for x in saida if x[1]['falhas_obrigatorias']][max(0, minimo - limpas):]:
        saida.remove(x)
    tiradas = []
    while len(saida) > limite:
        tiradas.append(saida.pop(max(n for n, x in enumerate(saida) if x is not a_mais)))
    return saida, tiradas


def _candidatas(cf):
    """As candidatas de todos os arquetipos (_parametros), com o id e a nota antes do solver (nota_previa), da melhor
    para a pior."""
    cands = []
    for so_imagem_livre in (False, True):
        # a figura que nao cabe em banda nenhuma (a foto que cobre quase o KV todo, a que sangra dos dois lados de um
        # formato alongado) fica de fundo, e a imagem livre da as outras versoes ate o minimo
        if so_imagem_livre and (cf['_figura'] is None or any(v['p']['fig'] for v in cands)):
            break
        for p in _parametros(cf, so_imagem_livre):
            # no formato deitado, a margem de antes (n 218, 5) so e tentada nas que vao ao solver
            v = gerar(cf, p, margens=False)
            if v is None:
                continue
            v['id'] = _id(p)
            v['nota_previa'] = nota_previa(cf, v)
            cands.append(v)
    cands.sort(key=lambda v: -v['nota_previa'])
    return cands


def _regulares(cf, candidatas, limite, minimo):
    """(final, prontas): as regulares da galeria ate limite (_finais) e as candidatas que passaram pelo solver, cada
    uma (candidata resolvida, saida). As candidatas vao ao solver em lotes de derivacao.galeria_candidatas_ao_solver,
    da melhor nota previa para a pior, sem a que repete uma ja enviada (_repete), e mais um lote vai enquanto faltar
    versao limpa para o minimo."""
    lote = int(limites.valor('derivacao.galeria_candidatas_ao_solver'))
    duplicada = limites.valor('derivacao.galeria_duplicada_distancia_max')
    fila, enviadas, prontas, final = iter(candidatas), [], [], []
    while True:
        novas = 0
        for v in fila:
            if v.get('margem_pendente'):
                # a mesma candidata que gerar(cf, p) da: a de nota melhor entre o respiro e a margem de antes. Antes
                # da regra da repetida: no respiro, a versao pode repetir outra e, na margem de antes, nao
                vid = v['id']
                v = _melhor_das_margens(cf, v['p'], None, v)
                if v.get('id') != vid:
                    v['id'] = vid
                    v['nota_previa'] = nota_previa(cf, v)
            # a versao com banda que so fica perto de uma de fundo ja enviada vai ao solver: em _finais, a de fundo
            # sai para ela (n 217, 7)
            if any(_repete(cf, v, k, duplicada) for k in enviadas):
                continue
            enviadas.append(v)
            r = _resolvida(cf, v)
            out = _saida(cf, r, 0)
            r['nota'] = nota(cf, r, _falhas_na_nota(r, out))
            out['nota'] = round(r['nota'], 4)  # numero-neutro: casas da nota
            prontas.append((r, out))
            novas += 1
            if novas >= lote:
                break
        final = _finais(cf, prontas, limite, minimo)
        # mais um lote enquanto faltar versao limpa para o minimo: a versao com falha que completa o minimo nao segura
        # a limpa que ainda nao passou pelo solver. A limpa com a figura de fundo (n 202) nao conta (conta_no_minimo,
        # TIPOS): as versoes com a figura numa banda continuam indo ao solver (_finais)
        if sum(1 for v, out in final if not out['falhas_obrigatorias'] and
               _tipo_da_candidata(cf, v)['conta_no_minimo']) >= minimo or not novas:
            break
    return final, prontas


def _regulares_ate_o_maximo(cf, final, prontas, limite):
    """As regulares ate derivacao.galeria_variantes_max: as da galeria quando o limite chega ao maximo, senao as de
    _finais refeitas com o maximo e as mesmas prontas."""
    maximo = int(limites.valor('derivacao.galeria_variantes_max'))
    return final[:maximo] if limite >= maximo else \
        _finais(cf, prontas, maximo, min(int(limites.valor('derivacao.galeria_variantes_min')), maximo))


def _na_ordem(final):
    """As saidas da galeria, cada uma com o lugar dela ('ordem', de 1 em diante)."""
    for n, (_v, out) in enumerate(final, 1):
        out['ordem'] = n
    return [out for _v, out in final]


def variantes(ctx, kv, formato, limite=None, *, specs=None, arquivo_specs=None, params=None):
    """A galeria de um formato: [{'id', 'ordem', 'descricao', 'elementos', 'avisos', 'falhas_obrigatorias',
    'estrutura', 'a_mais', 'situacao', 'escala_do_conteudo', 'nota'}], de derivacao.galeria_variantes_min a limite
    (derivacao.galeria_variantes_max) versoes diferentes (a quase igual a uma anterior, a menos de
    derivacao.galeria_duplicada_distancia_max, sai). As regulares vem com as limpas primeiro e da melhor nota para a
    pior. Todas as candidatas ganham a nota antes do solver (com as falhas previstas); as
    derivacao.galeria_candidatas_ao_solver melhores e diferentes vao ao solver e a conferencia, e mais vao enquanto
    faltar versao limpa para o minimo. Depois, a versao a mais do formato (_com_a_versao_a_mais; n 216, 3), quando ha:
    em 2o lugar (3o depois da versao de fundo), e o limite continua o teto total (sai a ultima regular). ctx e kv: o
    contexto da derivacao e a mestre do KV (derivacao.nucleo.contexto e mestre_do_kv); formato: o do briefing. Sem
    specs, le as do job (ctx['pasta']). So previa: nao grava nada. Os passos, na ordem: PILHA."""
    limite = int(limites.valor('derivacao.galeria_variantes_max') if limite is None else limite)
    minimo = min(int(limites.valor('derivacao.galeria_variantes_min')), limite)
    cf = _contexto_da_galeria(ctx, kv, formato, specs, arquivo_specs, params)
    return _pela_pilha(PILHA, {'cf': cf, 'limite': limite, 'minimo': minimo})['galeria']


def variante_para_grupo(ctx, kv, formatos, escolha, *, specs=None, arquivo_specs=None, params=None):
    """Uma estrutura so para todos os membros de um grupo de proporcao (derivacao.grupo_proporcao_dif_max): a versao
    escolhida (id, refeita pelos parametros dele, parametros_do_id) com a estrutura (tipo e trilhas) de um dos membros,
    a que deixa o pior membro melhor (mais membros sem falha obrigatoria, depois a maior escala do pior membro relativa
    a mesma versao sozinha nele). Devolve {'variante', 'estrutura', 'membros': {id do formato: variante},
    'membros_sem_falha', 'pior_escala_relativa', 'candidatas'}; ValueError quando nenhuma estrutura serve a todos. So
    previa: nao grava nada."""
    p = parametros_do_id(escolha)
    cfs = [(f['id'], _contexto_da_galeria(ctx, kv, f, specs, arquivo_specs, params)) for f in formatos]
    proprias = {fid: gerar(cf, p) for fid, cf in cfs}
    estruturas = []
    for fid, _cf in cfs:
        v = proprias[fid]
        if v is not None and v['tipo'] is not None:
            e = (v['tipo'], tuple(len(t) for t in v['part']))
            if e not in estruturas:
                estruturas.append(e)
    candidatas = []
    for est in estruturas or [None]:
        membros, sem_falha, pior = {}, 0, None
        for fid, cf in cfs:
            v = gerar(cf, p, forcada=est) if est is not None else proprias[fid]
            if v is None:
                break
            saida = _saida(cf, _resolvida(cf, dict(v, id=escolha)), 1)
            membros[fid] = saida
            sem_falha += 0 if saida['falhas_obrigatorias'] else 1
            propria = proprias[fid]
            rel = v['s'] / propria['s'] if propria is not None and propria['s'] else 1.0
            pior = rel if pior is None else min(pior, rel)
        else:
            candidatas.append({'estrutura': None if est is None else {'tipo': est[0], 'trilhas': list(est[1])},
                               'membros_sem_falha': sem_falha, 'pior_escala_relativa': round(pior, 6),  # numero-neutro: casas da escala
                               'membros': membros})
    melhor = max(candidatas, key=lambda c: (c['membros_sem_falha'], c['pior_escala_relativa']))
    return {'variante': escolha, 'estrutura': next(iter(melhor['membros'].values()))['estrutura'],
            'membros': melhor['membros'], 'membros_sem_falha': melhor['membros_sem_falha'],
            'pior_escala_relativa': melhor['pior_escala_relativa'],
            'candidatas': [{k: c[k] for k in ('estrutura', 'membros_sem_falha', 'pior_escala_relativa')} for c in candidatas]}
