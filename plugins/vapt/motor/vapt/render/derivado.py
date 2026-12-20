# -*- coding: utf-8 -*-
"""Contrato da composicao (composicao/1) de um formato derivado (M5), a partir de derivacao/<formato>.json.

O contrato da origem (vapt.render.contrato) da as entradas de baixo para cima; aqui cada entrada recebe a
transformacao do elemento a que a camada pertence (escala por eixo, sx e sy, e deslocamento; s nos dois eixos sem
eles, arquitetura-v1.md, 4.10; decisao 222):
  - pilha: as camadas da pilha da origem sao separadas pelo elemento de cada uma (as vizinhas do mesmo elemento ficam
    juntas) e cada pedaco vira uma pilha com a transformacao do elemento e o recorte da caixa da mestre (o asset sai do
    canvas da mestre e acaba na borda dele);
  - texto: a matriz da camada recebe a escala e o deslocamento do elemento (as quebras e o tracking ficam os da
    mestre, so o tamanho muda); a regiao da pagina e a da origem transformada, com a margem do render;
  - texto editado pelo DA no palco (decisoes-v1.md, 169, 171 e 214; M7b, A7): o texto novo nos trechos da regra R3
    (cada caractere com o estilo e a cor de um trecho do KV; o KV de um estilo so da um trecho so), no paragrafo do
    primeiro trecho com tinta e so nas linhas do DA (Linhas do DA, 0.9.4: nunca quebra na largura da caixa); a caixa
    validada e a tinta medida na derivacao (caixa_texto_editado). O texto que passa da borda do formato sai cortado
    na borda, como o palco mostrou ao DA que confirmou a familia (0.9.6, aprovacao soberana), com o registro
    texto_editado_cortado_pelo_da (nunca calado). Sem a medida, a pagina cobre o formato inteiro. O cmap da face
    do job de cada trecho e conferido como na edicao, e a tinta e conferida depois de compor;
  - quebra de linha da familia da tela (M7b, C2): junta as quebras gravadas e insere quebra nos espacos (a mesma
    insercao por posicao da mestre propria), no texto do KV ou no texto editado pelo DA na familia;
  - linkado: o quadrilatero de colocacao e a caixa recebem a transformacao.
Camada "fora da peca" nao entra em entrada nenhuma. Camada sem elemento (estrutura, fora do quadro ou fora do
canvas) sai do formato com registro. O ajuste global entra no bloco da cena que ele cobre; o que cobre conteudo, e o
bloco que a pilha parte (outro elemento entre um efeito e o que ele pega), devolvem o formato na derivacao
(decisoes-v1.md, 95 e 99). Se ainda assim um efeito de um elemento abrir um pedaco de pilha separado do que ele pega,
o render recusa (elemento_partido_no_render): pedaco de efeito sozinho nunca sai em silencio. Formato com rotacao
renderiza a composicao (largura e altura trocadas nos 90 e 270 graus); a entrega gira o master para o arquivo.

Funcao pura dos arquivos do job.
"""
import json
import math
from pathlib import Path

from vapt import arquivos_do_job, contratos, limites, rastro
from vapt.briefing import modelo as mb
from vapt.derivacao import impressao as mi
from vapt.derivacao import nucleo as nd
from vapt.layout import transformacao as transf
from vapt.render import contrato as mc
from vapt.texto import regras
from vapt.vocabulario import motivos as vmot

# 0.9.6: o texto editado que passa da borda do formato, na familia que o DA confirmou: o render corta na borda
CORTADO_PELO_DA = 'texto_editado_cortado_pelo_da'
DESCRICOES = {
    'formato_sem_derivacao': 'O formato não tem derivacao/<formato>.json. O "Salvar e seguir" do DA, na tela, '
                             'deriva os formatos.',
    vmot.FORMATO_DEVOLVIDO: 'A derivação devolveu este formato ao DA (veja derivacao/devolucoes.json): não há '
                            'layout para renderizar.',
    'texto_editado_fora_da_fonte': 'O texto editado na tela tem caractere que a fonte do job não tem, e o render não '
                                   'desenha o texto sem ele. Troque o caractere na tela ou envie a fonte que o tenha.',
    'derivacao_desatualizada': 'A derivação gravada não é a que o briefing, as specs, os parâmetros e os limites de agora '
                               'dão (arquivo mexido ou entrada mudada). O "Salvar e seguir" do DA, na tela, deriva de '
                               'novo.',
    'briefing_desatualizado': 'O briefing é de outra versão do laudo, das specs, do design system ou das fontes.',
    'elemento_partido_no_render': 'Um efeito de um elemento (ajuste, mesclagem ou camada clipada) ficaria num pedaço de '
                                  'pilha separado do que ele pega. A derivação devia ter devolvido o formato: o "Salvar '
                                  'e seguir" do DA, na tela, deriva de novo; mande o caso para a Trezion.',
    'mesclagem_sem_o_fundo_de_outro_elemento': 'Há camada com mesclagem diferente da normal. No formato derivado, cada '
                                               'elemento é composto sozinho: a mesclagem não pega os elementos de '
                                               'baixo. É decisão do DA aceitar.',
    # decisao 222: defesas do elemento esticado (so com derivacao forjada ou com erro do motor)
    'texto_esticado': 'Um texto ficou achatado ou esticado na derivação, e texto só muda de tamanho por igual. O '
                      '"Salvar e seguir" do DA, na tela, deriva de novo; mande o caso para a Trezion.',
    'caixa_fora_da_escala': 'A caixa de um elemento achatado ou esticado não bate com a escala de cada lado dele na '
                            'derivação. O "Salvar e seguir" do DA, na tela, deriva de novo; mande o caso para a '
                            'Trezion.',
}


def _bloqueio(codigo, **medidas):
    return {'codigo': codigo, 'descricao': DESCRICOES[codigo], 'medidas': medidas}


def _ponto(tr, x, y):
    # decisao 222: sx em x e sy em y no elemento esticado; sem eles, s nos dois (o mesmo float)
    return transf.ponto(tr, x, y)


TOL_CAIXA_ESTICADA = 1.0  # numero-neutro: um pixel do formato


def _caixas_conferem(d):
    """Os ids dos elementos esticados (com sx ou sy na transformacao; decisao 222) cuja caixa no formato nao bate com
    a caixa na mestre e a razao sy/sx: a altura difere de largura x (altura/largura na mestre) x (sy/sx) por mais de
    TOL_CAIXA_ESTICADA. O elemento sem sx e sy nao e conferido."""
    saida = []
    for e in d['elementos']:
        tr = e.get('transformacao') or {}
        if 'sx' not in tr and 'sy' not in tr:
            continue
        sx, sy = transf.escalas(tr, float)
        c, m = [float(v) for v in e['caixa']], [float(v) for v in e['caixa_mestre']]
        cw, ch, mw, mh = c[2] - c[0], c[3] - c[1], m[2] - m[0], m[3] - m[1]
        if mw <= 0 or mh <= 0 or sx <= 0:
            continue
        if abs(ch - cw * (mh / mw) * (sy / sx)) > TOL_CAIXA_ESTICADA:
            saida.append(e['id'])
    return saida


def _caixa(tr, c):
    return transf.caixa(tr, c)


def _regiao(tr, regiao, W, H):
    m = int(limites.valor('render.margem_regiao_px'))
    c = _caixa(tr, regiao)
    r = [int(math.floor(c[0])) - m, int(math.floor(c[1])) - m, int(math.ceil(c[2])) + m, int(math.ceil(c[3])) + m]
    r = [max(r[0], 0), max(r[1], 0), min(r[2], W), min(r[3], H)]
    return r if r[2] > r[0] and r[3] > r[1] else None


def _sem_carimbo(d):
    # o sha do briefing e so registro de quando o formato foi derivado: a impressao_formato (comparada aqui) e que diz
    # se o que alimenta o formato mudou (M7b, A2). Da proposta sai o que a impressao tambem deixa fora (o carimbo da
    # confirmacao e o id da familia): o salvar seletivo (A6) guarda o arquivo do formato que so ganhou um destes
    d = {k: v for k, v in d.items() if k not in ('gerado_em', 'inventario_entre_formatos', 'briefing_sha256')}
    if 'proposta' in d:
        d['proposta'] = mi.sem_carimbo(d['proposta'])
    return d


def _derivacao_confere(pasta, formato, gravada):
    """A derivacao e deterministica: o render refaz a do formato com o briefing, as specs, os parametros e os limites
    de agora e so segue se sai igual ao arquivo gravado (arquivo mexido, parametro ou limite mudado: rode o derivar)."""
    from vapt.derivacao import formatos as mod_formatos
    try:
        ctx = nd.preparar(pasta)
        specs, arq = mod_formatos.specs_do_job(pasta)
        r = nd.derivar_em_memoria(ctx, specs=specs, arquivo_specs=arq,
                                  params=mod_formatos.parametros(pasta, ctx['briefing']), so=[formato])
    except nd.ErroDerivacao:
        return False
    except (contratos.ErroContrato, mod_formatos.ErroFormatos) as e:
        rastro.registrar('derivacao_nao_refeita', e, pasta)
        return False
    novo = json.loads(json.dumps(r['formatos'][formato]))
    return _sem_carimbo(novo) == _sem_carimbo(gravada)


def mesclas_sem_fundo(pedacos, regs, ja_tem_embaixo=False):
    """Camadas em mesclagem diferente da normal que ficam sem o fundo no formato derivado: cada pedaco de pilha e
    composto sozinho, entao so perde o fundo a camada que abre um pedaco com algo desenhado embaixo dela. Dentro de um
    bloco (decisoes-v1.md, 95), a luz e o ajuste ficam no mesmo pedaco do que eles pegam, como no KV."""
    saida = []
    for k, (el, indices, lids) in enumerate(pedacos):
        i, lid = indices[0], lids[0]
        blend = regs[i].get('blend')
        if blend not in ('NORMAL', 'PASS_THROUGH', None) and (k > 0 or ja_tem_embaixo):
            saida.append({'layer_id': lid, 'blend': blend, 'elemento': el['id'] if isinstance(el, dict) else el})
    return saida


def _item_da_familia(el, layer_id):
    q = el.get('quebras')
    if not isinstance(q, dict):
        return None
    return next((x for x in q.get('familia') or [] if x['layer_id'] == layer_id), None)


def _juntar_e_inserir(texto, item):
    from vapt.derivacao import quebras as mq
    saida = {'quebras_juntadas': mq.juntadas({'texto': texto}, item['aprovadas'])}
    if item.get('inseridas'):
        # a quebra da familia da tela (M7b, C2): os espacos que viram quebra, como na mestre propria
        saida['quebras_inseridas'] = list(item['inseridas'])
    return saida


def quebras_da_entrada(el, entrada):
    """Quebras aprovadas que o render aplica no texto da entrada (revisao 3, A3 e M5): as da familia (indices das
    quebras que ficam; o render calcula as posicoes que viram espaco, e a quebra da familia da tela, M7b, C2, tambem
    as posicoes de espaco que viram quebra) e a lista de posicoes da mestre propria (espacos que viram quebra). Cada
    texto do elemento com a sua."""
    item = _item_da_familia(el, entrada['layer_id'])
    if item is not None:
        return _juntar_e_inserir(entrada['texto'], item)
    q = el.get('quebras')
    if isinstance(q, list) and el.get('quebras_camada') == entrada['layer_id']:
        return {'quebras_inseridas': list(q)}
    return {}


def quebras_do_texto_editado(el, layer_id):
    """A quebra da familia da tela sobre o texto editado pelo DA (M7b, C2): as quebras do texto novo que viram espaco
    e os espacos dele que viram quebra, contados no texto como o render o desenha (CR LF e CR viram LF,
    texto_editado_na_entrada). {} sem quebra da familia: o texto leva so as quebras dele."""
    from vapt.derivacao import quebras as mq
    item = _item_da_familia(el, layer_id)
    if item is None or el.get('texto_editado') is None:
        return {}
    return _juntar_e_inserir({'conteudo': mq.normalizar_editado(el['texto_editado'])}, item)


def _tolerancia_tinta(caixa):
    lado = max(caixa[2] - caixa[0], caixa[3] - caixa[1])
    return max(float(limites.valor('render.tolerancia_tinta_texto_min_px')),
               float(limites.valor('render.tolerancia_tinta_texto')) * lado)


def _camada_alinhada(el, layer_id):
    """A camada do alinhamento do DA (0.12.0) do texto layer_id no elemento da derivacao, ou None."""
    return next((c for c in (el.get('alinhamento_do_da') or {}).get('camadas') or [] if c.get('layer_id') == layer_id),
                None)


def alinhar_na_entrada(entrada, camada):
    """A entrada de texto do contrato com o alinhamento das linhas escolhido pelo DA (0.12.0): todos os paragrafos na
    justificacao nova e a origem da matriz (ja no formato) andando o desvio no eixo x do texto. No texto de ponto a
    ancora de toda linha e a origem da matriz: a linha mais larga fica no lugar, e as outras vao a borda esquerda, ao
    meio ou a borda direita dela (derivacao.quebras.camada_alinhada faz a mesma conta na medida). A pagina do texto
    (texto.desenho.montar_svg) nao muda."""
    from vapt.derivacao import quebras as mq
    novo = json.loads(json.dumps(entrada))
    t = novo['texto']
    j, d = camada['justificacao'], float(camada['desvio'])
    pars = t.get('paragrafos') or []
    if pars:
        t['paragrafos'] = [dict(p, justificacao=j) for p in pars]
    else:
        t['paragrafos'] = [{'inicio': 0, 'fim': len(mq._conteudo({'texto': t})) + 1, 'justificacao': j}]
    m = [float(v) for v in t['matriz']]
    m[4] += m[0] * d  # numero-neutro: tx anda xx vezes o desvio
    m[5] += m[1] * d  # numero-neutro: ty anda xy vezes o desvio
    t['matriz'] = m
    novo['alinhamento_do_da'] = {'justificacao': j, 'desvio': d}
    return novo


def _com_alinhamento(entrada, el, layer_id, registros):
    """A entrada com o alinhamento do DA do elemento (0.12.0), com o registro; sem o desvio medido, a entrada fica
    como o KV a desenha, e o registro diz que o alinhamento ficou sem medida."""
    alinhado = el.get('alinhamento_do_da') or {}
    camada = _camada_alinhada(el, layer_id)
    if not alinhado:
        return entrada
    if camada is None or camada.get('desvio') is None:
        registros.append({'codigo': 'texto_alinhado_sem_medida', 'layer_id': layer_id,
                          'medidas': {'elemento': el['id'], 'alinhamento': alinhado.get('alinhamento')}})
        return entrada
    registros.append({'codigo': 'texto_alinhado_pelo_da', 'layer_id': layer_id,
                      'medidas': {'elemento': el['id'], 'alinhamento': alinhado.get('alinhamento')}})
    return alinhar_na_entrada(entrada, camada)


def caixa_validada_do_texto(el, layer_id, caixa_doc):
    """A caixa que a derivacao validou para o texto layer_id do elemento, no formato: a medida da quebra por familia,
    a caixa do DA na mestre propria (elemento de um texto so), ou caixa_doc (a tinta da camada no KV) transformada. A
    quebra da familia da tela no texto editado (M7b, C2) nao tem caixa medida: fica a tinta da camada."""
    tr = el['transformacao']
    alinhada = _camada_alinhada(el, layer_id)
    if alinhada is not None and alinhada.get('caixa_doc') is not None:
        # 0.12.0: o texto do KV com o alinhamento do DA: a tinta medida com a justificacao nova
        return _caixa(tr, alinhada['caixa_doc'])
    fam = _item_da_familia(el, layer_id)
    if fam is not None and fam.get('caixa_doc') is not None:
        return _caixa(tr, fam['caixa_doc'])
    if el.get('quebras_camada') == layer_id and isinstance(el.get('quebras'), list):
        return list(el['caixa'])
    return _caixa(tr, caixa_doc)


def regiao_da_pagina_de_texto(tr, regiao, cv, W, H):
    """Regiao da pagina de um texto no formato: a caixa validada cv com folga, unida a regiao da origem
    transformada, dentro do formato. O texto nunca e cortado no recorte do elemento (a tela de briefing usa esta
    mesma regiao como recorte do texto)."""
    reg = _regiao(tr, regiao, W, H)
    folga = int(limites.valor('render.margem_regiao_px')) + int(math.ceil(_tolerancia_tinta(cv)))
    alvo = [int(math.floor(cv[0])) - folga, int(math.floor(cv[1])) - folga, int(math.ceil(cv[2])) + folga,
            int(math.ceil(cv[3])) + folga]
    alvo = [max(alvo[0], 0), max(alvo[1], 0), min(alvo[2], W), min(alvo[3], H)]
    if reg is not None:
        alvo = [min(alvo[0], reg[0]), min(alvo[1], reg[1]), max(alvo[2], reg[2]), max(alvo[3], reg[3])]
    return alvo


def tinta_fora_da_caixa(entradas, estatisticas, W, H):
    """Textos cuja tinta real (medida no filho) passa da caixa validada pela derivacao alem da tolerancia, ou encosta
    na borda da regiao da pagina (cortada) sem que a caixa validada chegue ali (revisao 3, C1 e A1)."""
    por_id = {s['id']: s for s in estatisticas if s.get('tipo') == 'texto'}
    saida = []
    for e in entradas:
        cv = e.get('caixa_validada')
        st = por_id.get(e['id'])
        if e['tipo'] != 'texto' or cv is None or st is None or not st.get('tinta'):
            continue
        tol = _tolerancia_tinta(cv)
        t = st['tinta']
        excesso = max(cv[0] - t[0], cv[1] - t[1], t[2] - cv[2], t[3] - cv[3])
        reg = e['regiao']
        cortes = [lado for lado in st.get('toca_regiao') or []
                  if not ({'esq': reg[0] <= 0 and cv[0] <= tol, 'topo': reg[1] <= 0 and cv[1] <= tol,
                           'dir': reg[2] >= W and cv[2] >= W - tol, 'base': reg[3] >= H and cv[3] >= H - tol}[lado])]
        if e.get('texto_editado'):
            # o texto editado nunca sangra: tinta na borda da pagina (o formato, ou a caixa medida com folga) e corte.
            # O excesso sobre a caixa medida (caixa_texto_editado, 0.9.4) e conferido como nos outros textos.
            # Revisao 0.9.4: com a caixa medida, a regra da borda e a da derivacao, do preparo e da tela
            # (proposta.lados_fora com derivacao.enquadramento_tolerancia_px): a caixa que chega a borda do formato
            # dentro dessa tolerancia passou, e a tinta na ultima linha ou coluna de pixel ali nao para o render. Sem a
            # medida (a caixa e o formato inteiro), toda tinta na borda e corte
            cortes = list(st.get('toca_regiao') or [])
            if [float(v) for v in cv] != [0.0, 0.0, float(W), float(H)]:
                te = float(limites.valor('derivacao.enquadramento_tolerancia_px'))
                cortes = [lado for lado in cortes
                          if not ({'esq': reg[0] <= 0 and cv[0] <= te, 'topo': reg[1] <= 0 and cv[1] <= te,
                                   'dir': reg[2] >= W and cv[2] >= W - te, 'base': reg[3] >= H and cv[3] >= H - te}[lado])]
        if excesso > tol or cortes:
            saida.append({'layer_id': e['layer_id'], 'excesso_px': round(excesso, 2), 'tolerancia_px': round(tol, 2),
                          'cortada_na_regiao': cortes})
    return saida


def texto_editado_na_entrada(entrada, texto, item=None):
    """A entrada de texto do contrato com o texto editado pelo DA (M7b, A7; decisoes-v1.md, 214): os trechos da regra
    R3 (vapt.derivacao.quebras.runs_do_editado, a mesma da previa da tela e da medida), em que cada caractere herda o
    estilo, a cor e a face de um trecho do KV, sem kerning manual; o paragrafo e o do primeiro trecho com tinta. O KV
    de uma cor e um estilo da um trecho so, como antes. Linhas do DA (0.9.4): linhas_do_da, e nunca largura_quebra; o
    render nao quebra a linha na largura da caixa (vapt.texto.desenho.largura_da_quebra), nem na caixa de paragrafo. A
    matriz e a da entrada (ja no formato). item: o item da quebra da familia do texto (_item_da_familia), ou None. A R3
    roda sobre as linhas finais, ja com essa quebra (derivacao.quebras.linhas_editadas, como a tela e a medida), e os
    trechos levam o texto sem ela (a troca e de 1 caractere por 1): o render aplica a quebra depois, pelas posicoes de
    quebras_do_texto_editado."""
    from vapt.derivacao import quebras as mq
    from vapt.texto import desenho as rt
    texto = regras.normalizar_quebras(texto)
    t = entrada['texto']
    r0 = next(r for r in t['runs'] if r.get('tem_tinta'))
    par = rt._paragrafo_de(t.get('paragrafos') or [], r0['inicio'])
    # a cor fica fora do run no contrato (cores_por_trecho): entra num campo do run para contar no estilo da R3 (sem
    # ele, dois trechos que so mudam de cor seriam juntados) e sai depois, com a chave do inicio novo
    com_cor = [dict(r, cor=entrada['cores_por_trecho'][str(r['inicio'])]) for r in t['runs']]
    runs = mq.runs_do_editado(com_cor, mq.linhas_editadas(texto, item), '\n')
    novo = json.loads(json.dumps(entrada))
    por_trecho = {}
    for r in runs:
        por_trecho[str(r['inicio'])] = r.pop('cor')
        r['texto'] = texto[r['inicio']:r['fim']]
    cores = list(dict.fromkeys(por_trecho.values()))
    ps = list(dict.fromkeys(r.get('fonte_ps') for r in runs))
    novo['texto']['runs'] = runs
    novo['texto']['paragrafos'] = [dict(par, inicio=0, fim=len(texto) + 1)] if par else []
    novo['cores'] = cores
    novo['cores_por_trecho'] = por_trecho
    novo['valores_cor'] = {c: entrada['valores_cor'][c] for c in cores}
    novo['faces'] = {k: entrada['faces'][k] for k in ps if k in entrada['faces']}
    novo.pop('largura_quebra', None)
    novo['linhas_do_da'] = True
    novo['texto_editado'] = True
    return novo


def caracteres_fora_da_face(entrada, faces_do_job):
    """Os caracteres do texto editado da entrada que a face do job nao cobre (a conferencia da edicao na tela,
    vapt.fontes.casamento.caracteres_que_faltam, pelo cmap lido pelo filho das fontes), em ordem e sem repetir: cada
    trecho (decisoes-v1.md, 214) conferido contra a sua face e com o seu font_caps. O trecho sem face no job fica de
    fora."""
    from vapt.fontes import casamento
    saida = []
    for r in entrada['texto']['runs']:
        face = next((f for f in faces_do_job if f['id'] == entrada['faces'].get(r.get('fonte_ps'))), None)
        if face is None:
            continue
        for ch in casamento.caracteres_que_faltam(r['texto'], face, regras.pede_caixa_alta(r)):
            if ch not in saida:
                saida.append(ch)
    return saida


def _efeitos_partidos(entradas, regs):
    """Camadas que abrem um pedaco de pilha de um elemento que ja tem outro pedaco embaixo e que so atuam sobre o que
    esta embaixo (ajuste, mesclagem diferente da normal, camada clipada) e tocam o que o elemento tem nos pedacos de
    baixo: compostas sozinhas, sairiam sem efeito. E a mesma conta da derivacao (elementos._partido), pelo render."""
    embaixo, saida = {}, []
    for e in entradas:
        el = e.get('elemento')
        if e['tipo'] != 'pilha':
            continue
        i, lid = e['indices'][0], e['layer_ids'][0]
        r = regs[i]
        mescla = r.get('blend') not in ('NORMAL', 'PASS_THROUGH', None)
        caixas = embaixo.setdefault(el, [])
        if caixas and r.get('ajuste'):
            saida.append({'layer_id': lid, 'elemento': el})
        elif caixas and (mescla or r.get('clipping')):
            c = r.get('caixa') or [0, 0, 0, 0]
            if any(min(c[2], b[2]) > max(c[0], b[0]) and min(c[3], b[3]) > max(c[1], b[1]) for b in caixas):
                saida.append({'layer_id': lid, 'elemento': el})
        caixas.extend(regs[k].get('caixa') or [0, 0, 0, 0] for k in e['indices'])
    return saida


# motivos da conferencia de fontes que falam do conteudo do texto do KV (o caractere sem glifo e a face que o Chromium
# usou para desenhar aquele texto). No texto que o DA editou no formato o conteudo e outro, e a conferencia propria do
# texto editado (caracteres_fora_da_face, texto_editado_fora_da_fonte) pega o caractere sem face
MOTIVOS_DO_CONTEUDO_DO_KV = ('glifo_faltando', 'fallback', 'face_cdp_divergente')


def _bloqueios_da_origem(bloqueios, elemento_de):
    """Os bloqueios do contrato da origem que valem no formato derivado. Os por camada ja vem restritos ao formato (a
    camada sem elemento nele e fora da peca no contrato da origem) e passam como vieram, como os do job inteiro. A
    excecao e o fonte_bloqueante do texto que o DA editou no formato: ele perde os motivos de conteudo do texto do KV
    e so fica se sobra motivo que bloqueia (os da face, ou face_com_bloqueio), como o contrato da origem decide."""
    saida = []
    for b in bloqueios:
        medidas = b.get('medidas') or {}
        el = elemento_de.get(medidas.get('layer_id'))
        if b['codigo'] != 'fonte_bloqueante' or el is None or el.get('texto_editado') is None:
            saida.append(b)
            continue
        motivos = [m for m in medidas.get('motivos') or [] if m not in MOTIVOS_DO_CONTEUDO_DO_KV]
        if set(motivos) & set(mc.MOTIVOS_QUE_BLOQUEIAM) or 'face_com_bloqueio' in motivos:
            saida.append(dict(b, medidas=dict(medidas, motivos=motivos)))
    return saida


def montar(pasta_job, formato):
    """(contrato, bloqueios, pede_confirmacao) do formato derivado, como vapt.render.contrato.montar. Os bloqueios do
    contrato da origem valem no formato (_bloqueios_da_origem) e vao junto dos bloqueios proprios do derivado, tambem
    nas paradas depois da montagem do contrato da origem (texto esticado, texto editado fora da fonte e elemento
    partido): a mensagem do render sai com todos. As paradas de antes dela (sem derivacao, formato devolvido, briefing
    ou derivacao desatualizados, caixa fora da escala) devolvem so o bloqueio proprio."""
    pasta = Path(pasta_job).resolve()
    d = arquivos_do_job.ler_derivacao(pasta, formato)
    if d is None:
        return None, [_bloqueio('formato_sem_derivacao')], []
    if d['situacao'] != 'derivado':
        return None, [_bloqueio(vmot.FORMATO_DEVOLVIDO, motivo=d['devolucao']['motivo'])], []
    briefing = mb.ler(pasta)
    bloqueios, confirmar = [], []
    if briefing is None or mb.desatualizado(pasta, briefing):
        bloqueios.append(_bloqueio('briefing_desatualizado'))
    elif d.get('impressao_formato') is None or nd.impressao_de_agora(pasta, d, briefing) != d['impressao_formato']:
        # a impressao do formato (M7b, A2): a mudanca do briefing que nao alimenta este formato nao trava o render dele
        bloqueios.append(_bloqueio('derivacao_desatualizada'))
    if not bloqueios and not _derivacao_confere(pasta, formato, d):
        bloqueios.append(_bloqueio('derivacao_desatualizada'))
    if bloqueios:
        return None, bloqueios, confirmar
    # decisao 222: a defesa da caixa do elemento esticado (so ele; o elemento sem sx e sy nunca ganha bloqueio novo)
    fora_da_escala = _caixas_conferem(d)
    if fora_da_escala:
        return None, [_bloqueio('caixa_fora_da_escala', elementos=fora_da_escala)], confirmar
    laudo = arquivos_do_job.ler_laudo(pasta)
    camadas_laudo = mb.camadas_do_laudo(laudo)
    resolvidas, _e, _i = mb.resolver(laudo, briefing)
    elemento_de = {}
    for e in d['elementos']:
        for lid in e['layer_ids']:
            elemento_de[lid] = e
    # a funcao que o contrato da origem usa: fora da peca para tudo que nao tem elemento neste formato
    funcoes = {}
    for c in laudo['camadas']:
        lid = c['identidade']['layer_id']
        r = resolvidas.get(lid)
        if r is not None and r['funcao'] == mb.FUNCAO_FORA:
            funcoes[lid] = mb.FUNCAO_FORA
        elif lid not in elemento_de and c.get('tipo') not in mb.TIPOS_SEM_DESENHO:
            funcoes[lid] = mb.FUNCAO_FORA
    origem, bloqueios, confirmar = mc.montar(pasta, funcoes=funcoes, formato=formato)
    if origem is None:
        return None, _bloqueios_da_origem(bloqueios, elemento_de), confirmar
    # o master e a composicao, como o publico ve (girada nos 90 e 270 graus): o giro para o arquivo e da entrega,
    # sem reamostrar (decisoes-v1.md, 139; vapt.entrega.codificar)
    W, H = (int(v) for v in d['formato']['composicao'])
    estrutura, _arq = mc.estrutura_do_documento(pasta, laudo)
    regs = estrutura['camadas']
    por_lid = {}
    for r in regs:
        por_lid.setdefault(r['layer_id'], r)
    # camada clipada vai com o elemento da base (o psd-tools so desenha a camada clipada junto da base)
    registros = list(origem['registros'])
    for lid, r in por_lid.items():
        base = r.get('base_do_clip') if r.get('clipping') else None
        if base is not None and lid in elemento_de and base in elemento_de and \
                elemento_de[lid]['id'] != elemento_de[base]['id']:
            registros.append({'codigo': 'camada_clipada_vai_com_o_elemento_da_base', 'layer_id': lid,
                              'medidas': {'elemento': elemento_de[lid]['id'], 'elemento_da_base': elemento_de[base]['id']}})
            elemento_de[lid] = elemento_de[base]
    # o elemento de cada camada e o do desenho (a camada clipada no da base): a regra do texto editado so tira motivo
    # do texto que sai com o texto do DA, conferido por caracteres_fora_da_face
    da_origem = _bloqueios_da_origem(bloqueios, elemento_de)
    entradas, mesclas = [], []
    kv = origem['origem']['kv_sha256']
    faces_do_job, fora_da_fonte, passa = None, {}, []

    def nova_id():
        return 'e%02d' % (len(entradas) + 1)

    for e in origem['entradas']:
        if e['tipo'] == 'pilha':
            pedacos = []
            for i, lid in zip(e['indices'], e['layer_ids']):
                el = elemento_de.get(lid)
                if el is None:
                    continue
                if pedacos and pedacos[-1][0]['id'] == el['id']:
                    pedacos[-1][1].append(i)
                    pedacos[-1][2].append(lid)
                else:
                    pedacos.append((el, [i], [lid]))
            mesclas.extend(mesclas_sem_fundo(pedacos, regs, ja_tem_embaixo=bool(entradas)))
            for el, indices, lids in pedacos:
                entradas.append({'id': nova_id(), 'tipo': 'pilha', 'indices': indices, 'layer_ids': lids,
                                 'chave': mc._sha_texto({'kv': kv, 'indices': indices}),
                                 'elemento': el['id'], 'transformacao': el['transformacao']})
        elif e['tipo'] == 'texto':
            el = elemento_de.get(e['layer_id'])
            if el is None:
                continue
            tr = el['transformacao']
            if 'sx' in tr or 'sy' in tr:
                # decisao 222: texto nunca e esticado (o filtro da familia tira o esticar dele); so a derivacao forjada
                # chega aqui
                return None, da_origem + [_bloqueio('texto_esticado', elementos=[el['id']])], []
            s = float(tr['s'])
            xx, xy, yx, yy, tx, ty = e['texto']['matriz']
            nx, ny = _ponto(tr, tx, ty)
            novo = json.loads(json.dumps(e))
            novo['id'] = nova_id()
            novo['texto']['matriz'] = [xx * s, xy * s, yx * s, yy * s, nx, ny]
            ct = (camadas_laudo.get(e['layer_id']) or {}).get('geometria') or {}
            if el.get('texto_editado') is not None:
                novo = texto_editado_na_entrada(novo, el['texto_editado'], _item_da_familia(el, e['layer_id']))
                novo.update(quebras_do_texto_editado(el, e['layer_id']))
                novo = _com_alinhamento(novo, el, e['layer_id'], registros)
                if faces_do_job is None:
                    faces_do_job = mc.faces_do_job(pasta, arquivos_do_job.ler_estado(pasta))
                for ch in caracteres_fora_da_face(novo, faces_do_job):
                    if ch not in fora_da_fonte.setdefault(el['id'], []):
                        fora_da_fonte[el['id']].append(ch)
                medida = el.get('caixa_texto_editado')
                if medida is not None:
                    # Linhas do DA (0.9.4): a caixa validada e a tinta medida das linhas do DA, com o mesmo corpo. O
                    # texto que passa da borda do formato sai cortado nessa borda, com o registro (0.9.6: a aprovacao
                    # do DA e soberana; nada recusa o formato por isso)
                    cv = [float(v) for v in medida]
                    from vapt.derivacao import proposta as mp
                    lados = mp.lados_fora(cv, W, H, float(limites.valor('derivacao.enquadramento_tolerancia_px')))
                    if lados:
                        passa.append({'elemento': el['id'], 'layer_id': e['layer_id'], 'lados': lados})
                    alvo = regiao_da_pagina_de_texto(tr, e['regiao'], cv, W, H)
                else:
                    # sem a medida: a pagina e o formato inteiro, e a tinta e conferida na borda dele depois de compor
                    # (tinta_fora_da_caixa)
                    cv = alvo = [0, 0, W, H]
                registros.append({'codigo': 'texto_editado_desenhado', 'layer_id': e['layer_id'],
                                  'medidas': {'elemento': el['id']}})
            else:
                novo.update(quebras_da_entrada(el, e))
                novo = _com_alinhamento(novo, el, e['layer_id'], registros)
                # a caixa que a derivacao validou para este texto, no formato: a medida da quebra por familia, a caixa
                # do DA na mestre propria (elemento de um texto so), ou a tinta da camada no KV transformada
                cv = caixa_validada_do_texto(el, e['layer_id'], ct.get('caixa_tinta') or e['regiao'])
                alvo = regiao_da_pagina_de_texto(tr, e['regiao'], cv, W, H)
            if alvo[2] <= alvo[0] or alvo[3] <= alvo[1]:
                registros.append({'codigo': 'texto_fora_do_formato', 'layer_id': e['layer_id']})
                continue
            # a regiao da pagina cobre a caixa validada com folga: a tinta alem dela e conferida depois de compor
            # (tinta_fora_da_caixa), nunca cortada em silencio
            novo['regiao'] = alvo
            novo['caixa_validada'] = [round(v, 2) for v in cv]
            novo['corpo_dispositivo_px'] = round(float(e['corpo_dispositivo_px']) * s, 4)
            novo['sharp_pequeno'] = bool(e['antialiasing'] == 'antiAliasSharp' and
                                         novo['corpo_dispositivo_px'] <= limites.valor('render.corpo_sharp_pequeno_px'))
            novo['elemento'] = el['id']
            novo['transformacao'] = tr
            entradas.append(novo)
        elif e['tipo'] == 'linkado':
            el = elemento_de.get(e['layer_id'])
            if el is None:
                continue
            tr = el['transformacao']
            novo = dict(e, id=nova_id(), elemento=el['id'], transformacao=tr)
            if e.get('colocacao'):
                q = e['colocacao']
                pts = [_ponto(tr, q[k], q[k + 1]) for k in range(0, len(q), 2)]  # numero-neutro: pares x, y
                novo['colocacao'] = [v for p in pts for v in p]
            if e.get('caixa'):
                novo['caixa'] = [int(round(v)) for v in _caixa(tr, e['caixa'])]
            entradas.append(novo)
    if fora_da_fonte:
        caracteres = [c for k in sorted(fora_da_fonte) for c in fora_da_fonte[k]]
        return None, da_origem + [_bloqueio('texto_editado_fora_da_fonte', elementos=sorted(fora_da_fonte),
                                            caracteres=caracteres)], []
    if passa:
        # a aprovacao do DA e soberana (0.9.6): o texto que passa da borda sai cortado nela, como o palco mostrou na
        # familia que ele confirmou. O corte fica registrado, a vista no master e no passo 5
        registros.append({'codigo': CORTADO_PELO_DA, 'medidas': {'textos': passa}})
    partidos = _efeitos_partidos(entradas, regs)
    if partidos:
        return None, da_origem + [_bloqueio('elemento_partido_no_render', camadas=partidos)], []
    if mesclas:
        confirmar.append(_bloqueio('mesclagem_sem_o_fundo_de_outro_elemento', camadas=mesclas))
    for lid in d['sem_geometria']:
        registros.append({'codigo': 'estrutura_sem_desenho_no_formato', 'layer_id': lid})
    fora = sorted(set(d['fora_da_peca']))
    contrato = dict(origem)
    contrato['formato'] = {'chave': formato, 'largura': W, 'altura': H,
                           'escala': round(W / float((d.get('mestre') or {}).get('largura') or W), 6)}
    # a impressao, e nao o sha do arquivo (que leva o carimbo): derivar de novo sem mudar o formato deixa o contrato igual
    contrato['origem'] = dict(origem['origem'], funcoes='derivacao', derivacao_impressao=d['impressao_formato'])
    contrato['entradas'] = entradas
    contrato['fora_da_peca'] = fora
    contrato['registros'] = registros
    return contrato, da_origem, confirmar
