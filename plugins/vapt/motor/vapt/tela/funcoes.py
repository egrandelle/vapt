# -*- coding: utf-8 -*-
"""Passo 2 da tela, "Funcoes", e o passo "Design system" (M7a, fatia 3; decisoes-v1.md, 10, rotular por grupo de
29/10, 161 e 162; proposta do M7, secao 4, fatia a6a).

O DA da a funcao a um grupo do PSD (ela passa para as camadas de dentro) ou a uma camada (vale sobre a do grupo), aceita
ou inverte a sugestao da regra da decisao 10 nas camadas cobertas e, no Design system, escolhe a regra de escala e a
ancora de cada funcao usada (e de cada elemento indeterminado). Tudo fica no rascunho da tela (briefing/rascunho.json,
vapt.tela.rascunho), salvo sozinho; nada disto e o briefing confirmado.

Regras:
  - nenhum campo tem valor inicial: as opcoes saem do esquema briefing/1 (opcoes), e a tela abre sem nada marcado;
  - a heranca e a do motor: o rascunho vira um briefing parcial (briefing_parcial) e a funcao de cada camada sai de
    vapt.briefing.modelo.resolver, a mesma que layout, validacao e teste leem;
  - indeterminado pede a observacao do DA: o rascunho grava a escolha mesmo sem ela, e a falta dela e uma pendencia
    do passo 2, que trava seguir ate o DA escrever;
  - pendencias: o que ainda falta no passo 2 e no Design system, a lista que o "Faltam N" da tela mostra, uma por
    camada sem funcao, por coberta sem decisao, por indeterminado sem observacao e por funcao sem regra ou sem ancora;
    pendencias_na_tela da a mesma lista com o texto e o alvo de cada item, como a pagina mostra;
  - decisoes_minimas: o menor conjunto de escolhas por grupo e por camada que reproduz uma rotulagem camada a camada
    (a conta da rotulagem por grupo, taxonomia-funcoes.md: de 112 para 82 decisoes no gabarito).

Funcao pura dos dados do laudo e do rascunho: nao abre PSD, fonte nem imagem.
"""
from vapt import caminhos_do_job, contratos
from vapt.briefing import modelo as mb
from vapt.vocabulario import funcoes_de_camada as vf
from vapt.vocabulario import regras_de_escala as vreg

ESQUEMA_BRIEFING = 'briefing/1'
CHAVES_DO_PASSO = ('funcoes', 'cobertas', 'design', 'design_camadas')
ORIGEM = {'tipo': 'da', 'ref': 'rascunho da tela'}


def _sem_nulo(valores):
    return [v for v in valores if v is not None]


def opcoes():
    """As opcoes de cada campo do passo 2 e do Design system, lidas do esquema briefing/1 (a tela nunca inventa
    opcao nem valor padrao): funcoes (com a classe e se pede geometria), regras de escala, ancora x, ancora y e a
    decisao das cobertas."""
    esq = contratos.carregar_esquema(ESQUEMA_BRIEFING)
    props = esq['properties']

    def valores(no):
        return _sem_nulo(no['allOf'][1]['properties']['valor']['enum'])
    ancora = props['ancoras']['items']['properties']
    from vapt import limites
    # decisao 232: as funcoes e as regras saem dos donos em vapt.vocabulario, na ordem dos botoes. O esquema cita os
    # mesmos valores por $ref, e um teste de paridade amarra os dois
    return {'funcoes': [{'id': f, 'classe': mb.CLASSES.get(f), 'geometria': f not in mb.SEM_GEOMETRIA}
                        for f in vf.IDS],
            'regras': list(vreg.IDS),
            'ancora_x': valores(ancora['x']), 'ancora_y': valores(ancora['y']),
            # 0.15.0 (decisoes-v1.md, 206): a ancora sugerida pelo KV segue a regra da familia (vapt.derivacao.familia.
            # _ancora): a borda mais perto, ou o centro quando as duas margens empatam ate esta fracao do lado maior
            'ancora_empate': limites.valor('derivacao.alinhamento_intencao_tolerancia'),
            # F4 (0.32.0): o desenho de cada regra no Design system acha o elemento que sangra como o motor
            # (vapt.derivacao.elementos: o lado que encosta na borda do KV, ate esta folga)
            'sangria_tolerancia': limites.valor('derivacao.enquadramento_tolerancia_px'),
            # e o conteudo (texto, marca, sujeito, indeterminado) fica com pelo menos esta fracao da regra (forte no
            # solver), acima da ancora e da margem do KV
            'escala_conteudo_forte': limites.valor('derivacao.escala_conteudo_forte_da_regra'),
            'cobertas': valores(props['cobertas']['items']['properties']['decisao'])}


def nos(laudo, quadro=None):
    """Os grupos e as camadas do passo 2, na ordem do painel do Photoshop (de cima para baixo): [{'camada', 'nome',
    'tipo', 'pai', 'nivel', 'folha', 'coberta'}]. folha: camada desenhavel (precisa de funcao); grupo: so passa a
    funcao. coberta: a sugestao da regra da decisao 10 ({'sugestao': funcao ou None}) na camada coberta no KV, que
    nunca herda a funcao do grupo."""
    camadas = mb.camadas_do_laudo(laudo)
    # os mesmos nos em que a heranca cobra a observacao do indeterminado (vapt.briefing.modelo.resolver)
    usados = mb.camadas_da_peca(camadas, quadro)
    por_pai = {}
    for c in reversed(laudo['camadas']):  # o painel: de cima para baixo, o grupo antes das camadas de dentro
        lid = c['identidade']['layer_id']
        if lid not in usados:
            continue
        folha = c.get('tipo') not in mb.TIPOS_SEM_DESENHO
        cob = (c.get('geometria') or {}).get('coberta_no_kv') or {}
        coberta = None
        if folha and cob.get('coberta'):
            coberta = {'sugestao': (cob.get('sugestao_da_regra') or {}).get('funcao')}
        pai = c.get('pai_id') if c.get('pai_id') in usados else None
        por_pai.setdefault(pai, []).append({'camada': lid, 'nome': c.get('nome') or '', 'tipo': c.get('tipo'),
                                            'pai': pai, 'nivel': 0, 'folha': folha, 'coberta': coberta})
    saida = []

    def descer(pai, nivel):
        for n in por_pai.get(pai, []):
            n['nivel'] = nivel
            saida.append(n)
            descer(n['camada'], nivel + 1)
    descer(None, 0)
    return saida


def _decisao(valor, origem=None):
    return {'valor': valor, 'situacao': 'confirmado', 'origem': dict(origem or ORIGEM)}


def briefing_parcial(dados, quadro=None):
    """O rascunho do passo 2 e do Design system na forma do briefing/1 (so os campos de funcao, cobertas, regras e
    ancoras), para a heranca e a conferencia do motor. Toda regra e ancora leva a origem do DA."""
    dados = dados or {}
    funcoes = [{'layer_id': int(k), 'funcao': _decisao(v['funcao']), 'observacao': v.get('observacao')}
               for k, v in sorted((dados.get('funcoes') or {}).items(), key=lambda kv: int(kv[0]))]
    cobertas = [{'layer_id': int(k), 'decisao': _decisao(v)}
                for k, v in sorted((dados.get('cobertas') or {}).items(), key=lambda kv: int(kv[0]))]
    regras, ancoras, regras_ind = [], [], []
    for f, d in sorted((dados.get('design') or {}).items()):
        if d.get('regra') is not None:
            regras.append({'funcao': f, 'regra': _decisao(d['regra'])})
        if d.get('x') is not None and d.get('y') is not None:
            ancoras.append({'funcao': f, 'x': _decisao(d['x']), 'y': _decisao(d['y'])})
    for k, d in sorted((dados.get('design_camadas') or {}).items(), key=lambda kv: int(kv[0])):
        if d.get('regra') is not None:
            regras_ind.append({'layer_id': int(k), 'regra': _decisao(d['regra'])})
        if d.get('x') is not None and d.get('y') is not None:
            ancoras.append({'layer_id': int(k), 'x': _decisao(d['x']), 'y': _decisao(d['y'])})
    q = {'valor': quadro, 'situacao': 'confirmado' if quadro else 'pendente', 'origem': dict(ORIGEM)}
    return {'quadro': q, 'funcoes': funcoes, 'cobertas': cobertas, 'regras_escala': regras,
            'regras_indeterminado': regras_ind, 'ancoras': ancoras}


def resolver(laudo, dados, quadro=None):
    """(resolvidas, erros) da heranca do motor (vapt.briefing.modelo.resolver) sobre o rascunho."""
    resolvidas, erros, _info = mb.resolver(laudo, briefing_parcial(dados, quadro))
    return resolvidas, erros


# o codigo do erro da heranca (vapt.briefing.modelo.resolver) de cada tipo de pendencia por camada
TIPO_DO_ERRO = {'camada_sem_funcao': 'funcao', 'coberta_sem_decisao': 'coberta',
                'indeterminado_sem_observacao': 'observacao'}
# o texto de cada item na lista do que falta, o mesmo na pagina (vapt.tela.vocabulario_da_pagina) e no estado
# (F5 da critica da tela, S9: o texto da camada coberta diz o que ela e e o que fazer)
TEXTOS_DAS_PENDENCIAS = {'funcao': 'Escolha a função da camada.',
                         'coberta': 'Esta camada fica escondida atrás de outras no KV. Escolha o que fazer com ela.',
                         'observacao': 'Escreva a observação.', 'regra': 'Escolha a regra de escala.',
                         'ancora': 'Escolha a âncora.'}
# o nome do elemento indeterminado no detalhe do item do Design system
OUTRA_FUNCAO = 'Outra função: '


def pendencias(laudo, dados, quadro=None):
    """O que falta no passo 2 e no Design system, na ordem do painel: [{'tipo', 'camada' ou 'funcao'}], tipo
    'funcao' (camada sem funcao, nem propria nem do grupo), 'coberta' (camada coberta sem a decisao do DA),
    'observacao' (camada ou pasta com indeterminado e sem a observacao), 'regra' e 'ancora' (por funcao usada com
    geometria; por camada, a raiz do elemento, no indeterminado)."""
    dados = dados or {}
    resolvidas, erros = resolver(laudo, dados, quadro)
    sem = {e['medidas']['layer_id']: TIPO_DO_ERRO[e['codigo']] for e in erros if e['codigo'] in TIPO_DO_ERRO}
    saida = [{'tipo': sem[n['camada']], 'camada': n['camada']} for n in nos(laudo, quadro) if n['camada'] in sem]
    design = dados.get('design') or {}
    design_camadas = dados.get('design_camadas') or {}
    vistas = []
    for n in nos(laudo, quadro):
        r = resolvidas.get(n['camada'])
        if r is None or r['funcao'] in mb.SEM_GEOMETRIA:
            continue
        chave = ('camada', r['raiz']) if r['funcao'] == mb.FUNCAO_INDETERMINADO else ('funcao', r['funcao'])
        if chave not in vistas:
            vistas.append(chave)
    for tipo, alvo in vistas:
        d = (design_camadas.get(str(alvo)) if tipo == 'camada' else design.get(alvo)) or {}
        if d.get('regra') is None:
            saida.append({'tipo': 'regra', tipo: alvo})
        if d.get('x') is None or d.get('y') is None:
            saida.append({'tipo': 'ancora', tipo: alvo})
    return saida


def _maiuscula(t):
    return t[:1].upper() + t[1:]


def pendencias_na_tela(laudo, dados, quadro=None):
    """As pendencias como a pagina as mostra, na mesma ordem: [{'tipo', 'texto', 'detalhe', 'ir'}]. detalhe: o nome
    da camada ou da pasta, ou o nome da funcao no Design system ("Outra funcao" e o nome da camada no indeterminado).
    ir: o lugar do "Ir", {'passo': 'funcoes', 'camada'} ou {'passo': 'design', 'chave'}, com a chave do cartao do
    Design system ('f' e a funcao, ou 'c' e a camada no indeterminado)."""
    nomes = {n['camada']: n['nome'] for n in nos(laudo, quadro)}
    saida = []
    for x in pendencias(laudo, dados, quadro):
        if x['tipo'] in ('funcao', 'coberta', 'observacao'):
            detalhe, ir = nomes[x['camada']], {'passo': 'funcoes', 'camada': x['camada']}
        elif 'funcao' in x:
            f = x['funcao']
            detalhe = _maiuscula(vf.ROTULO.get(f) or f.replace('_', ' '))
            ir = {'passo': 'design', 'chave': 'f' + f}
        else:
            detalhe = OUTRA_FUNCAO + nomes[x['camada']]
            ir = {'passo': 'design', 'chave': 'c%d' % x['camada']}
        saida.append({'tipo': x['tipo'], 'texto': TEXTOS_DAS_PENDENCIAS[x['tipo']], 'detalhe': detalhe, 'ir': ir})
    return saida


def conferir(dados, laudo=None):
    """Codigos de recusa do rascunho do passo 2 (lista vazia quando vale): camada que o laudo nao tem e decisao de
    coberta numa camada que nao e coberta. O indeterminado sem observacao grava: a falta dela e uma pendencia
    (pendencias). laudo None: nada a conferir."""
    erros = []
    if laudo is None:
        return erros
    camadas = mb.camadas_do_laudo(laudo)
    for chave in ('funcoes', 'cobertas', 'design_camadas'):
        for k in dados.get(chave) or {}:
            if int(k) not in camadas:
                erros.append('camada_inexistente')
    for k in dados.get('cobertas') or {}:
        c = camadas.get(int(k)) or {}
        if not ((c.get('geometria') or {}).get('coberta_no_kv') or {}).get('coberta'):
            erros.append('coberta_sem_cobertura')
    return sorted(set(erros))


def decisoes_minimas(laudo, alvo, quadro=None):
    """O menor conjunto de escolhas {layer_id: funcao} (por grupo e por camada) que, pela heranca do motor, da a cada
    camada desenhavel a funcao de alvo ({layer_id: funcao}). A camada coberta no KV nao herda do grupo e conta sempre
    uma escolha. No empate, fica sem escolha no grupo (a heranca de cima vale)."""
    lista = nos(laudo, quadro)
    filhos = {}
    for n in lista:
        filhos.setdefault(n['pai'], []).append(n)
    memo = {}

    def candidatas(n):
        if n['folha']:
            return {alvo.get(n['camada'])}
        out = set()
        for f in filhos.get(n['camada'], []):
            out |= candidatas(f)
        return out

    def custo(n, herdada):
        chave = (n['camada'], herdada)
        if chave in memo:
            return memo[chave]
        if n['folha']:
            precisa = n['coberta'] is not None or herdada != alvo.get(n['camada'])
            res = (1, {n['camada']: alvo.get(n['camada'])}) if precisa else (0, {})
        else:
            sem_n, sem_e = 0, {}
            for f in filhos.get(n['camada'], []):
                c, e = custo(f, herdada)
                sem_n += c
                sem_e.update(e)
            res = (sem_n, sem_e)
            for g in sorted(x for x in candidatas(n) if x is not None):
                if g == herdada:
                    continue
                total, escolhas = 1, {n['camada']: g}
                for f in filhos.get(n['camada'], []):
                    c, e = custo(f, g)
                    total += c
                    escolhas.update(e)
                if total < res[0]:
                    res = (total, escolhas)
        memo[chave] = res
        return res
    escolhas = {}
    for n in filhos.get(None, []):
        escolhas.update(custo(n, None)[1])
    return escolhas


# F5 da critica da tela (S7, 0.33.0): a frase vem com o botao "Copiar o pedido", que copia "quero sugestões", a frase
# que a skill sugerir-funcoes conhece
FRASE_PEDIR_SUGESTOES = 'Quer sugestões de função? Copie o pedido e cole no chat do Claude.'
# decisoes-v1.md, 190 (Q7) e 192, mantidas pela 229 (2): o risco da miniatura que a tela avisa ao DA (texto da F5, S8)
AVISO_MINIATURA = ('O Claude recebe uma miniatura do KV sem as camadas de texto. Uma letra desenhada, em imagem ou em '
                   'forma, pode ir junto, porque o Vapt não a reconhece como texto.')


def _sem_sugestao():
    return {'sha256': None, 'sugestoes': []}


# revisao do S4: o laudo nao muda com a tela aberta, e a rota leve e consultada a cada poucos segundos. O que ela usa do
# laudo (o sha256 do KV e os layer_id) fica guardado por arquivo e so e lido e validado de novo quando o arquivo muda
# (data de modificacao ou tamanho).
_LAUDO_DAS_SUGESTOES = {}
_LAUDOS_GUARDADOS = 16  # numero-neutro: so limita a memoria do processo; uma tela usa um laudo


def _laudo_das_sugestoes(pasta):
    """(sha256 do KV, frozenset dos layer_id) do laudo do job, lidos e validados uma vez por versao do arquivo."""
    from vapt import arquivos_do_job
    arq = pasta / caminhos_do_job.LAUDO
    st = arq.stat()
    chave = (st.st_mtime_ns, st.st_size)
    guardado = _LAUDO_DAS_SUGESTOES.get(str(arq))
    if guardado is not None and guardado[0] == chave:
        return guardado[1], guardado[2]
    laudo = arquivos_do_job.ler_laudo(pasta)
    sha, ids = (laudo.get('origem') or {}).get('sha256'), frozenset(mb.camadas_do_laudo(laudo))
    if len(_LAUDO_DAS_SUGESTOES) >= _LAUDOS_GUARDADOS:
        _LAUDO_DAS_SUGESTOES.clear()
    _LAUDO_DAS_SUGESTOES[str(arq)] = (chave, sha, ids)
    return sha, ids


def sugestoes_na_tela(pasta):
    """M7c, S4 (decisoes-v1.md, 162 e 190, Q4): o que a tela mostra ao lado de cada funcao, lido de
    sugestoes/sugestoes-validadas.json (o arquivo que o motor gravou depois de conferir o do Claude;
    vapt.sugestao.importar). {'sha256': o do arquivo mostrado ou None, 'sugestoes': [{'layer_id', 'funcao',
    'alternativa'}] pela ordem do layer_id}. Nada aparece quando o arquivo e de outro job ou de outro KV, ou quando
    nao se le; o alvo que o laudo nao tem mais sai. O modo_dados do arquivo de antes da 0.23.0 e ignorado. So ids e o
    enum de funcoes: nenhum nome nem texto. Le e nunca grava: a sugestao so vira valor com o clique do DA. O arquivo
    validado acima de LIMITE_BYTES da importacao nao se le, e o laudo so e lido de novo quando muda
    (_laudo_das_sugestoes)."""
    import hashlib
    import json
    from pathlib import Path

    from vapt import arquivos_do_job
    from vapt.sugestao import importar
    pasta = Path(pasta)
    try:
        estado = arquivos_do_job.ler_estado(pasta)
    except (contratos.ErroContrato, OSError, ValueError):
        return _sem_sugestao()
    arq = pasta / importar.ARQUIVO_VALIDADAS
    try:
        if arq.is_symlink() or not arq.is_file() or arq.stat().st_size > importar.LIMITE_BYTES:
            return _sem_sugestao()
        bruto = arq.read_bytes()
        if len(bruto) > importar.LIMITE_BYTES:
            return _sem_sugestao()
        dados = contratos.validar(json.loads(bruto.decode('utf-8')), importar.CONTRATO)
        kv_sha256, ids = _laudo_das_sugestoes(pasta)
    except (contratos.ErroContrato, OSError, ValueError, UnicodeDecodeError):
        return _sem_sugestao()
    if dados.get('job_id') != estado.get('job_id') or dados.get('arquivo_sha256') != kv_sha256:
        return _sem_sugestao()
    itens = sorted(({'layer_id': x['layer_id'], 'funcao': x['funcao'], 'alternativa': x['alternativa']}
                    for x in dados['sugestoes'] if x['layer_id'] in ids), key=lambda x: x['layer_id'])
    return {'sha256': hashlib.sha256(bruto).hexdigest(), 'sugestoes': itens}


def rascunho_de_escolhas(escolhas, observacao='observacao do teste'):
    """{layer_id: funcao} na forma do rascunho da tela (as chaves em texto; indeterminado com observacao)."""
    return {str(k): {'funcao': f, 'observacao': observacao if f == mb.FUNCAO_INDETERMINADO else None}
            for k, f in escolhas.items()}
