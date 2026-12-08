# -*- coding: utf-8 -*-
"""Camada e laudo/1 completos, montados a mao e validados contra o contrato do motor.

Os construtores de apoio.derivacao e de apoio.sugestao chamam daqui, cada um com o seu sha e os seus nomes, para
nenhum hash comparado mudar. Quem precisa de um laudo fora do contrato monta o seu com nome proprio; daqui so sai
laudo valido (validar=False so para medir o construtor)."""
from vapt import contratos

ESQUEMA = 'laudo/1'
SHA_KV = 'cd' * 32
ARQUIVO_KV = 'Peca Ficticia.psd'
FONTE_PS = 'FonteFicticiaPro-Bold'
# o laudo.montar grava o blend com o nome do psd-tools, em maiuscula
BLEND = 'NORMAL'
# a fonte da regra das cobertas (decisoes-v1.md, 29/10, 10), citada na sugestao
FONTE_DECISAO_10 = {'arquivo': 'decisoes-v1.md', 'secao': '29/10, 10'}
_SEM = object()


def validar_camada(c):
    erro = next(iter(contratos.validador_de_parte(ESQUEMA, '/$defs/camada').iter_errors(c)), None)
    if erro is not None:
        raise contratos.ErroContrato(ESQUEMA, erro.message, onde='/$defs/camada')
    return c


def coberta(funcao=None, *, fracao_coberta=None, ocupa_canvas=False, fracao_canvas=None, limites=()):
    """A coberta_no_kv inteira; funcao vira a sugestao citada da regra (decisao-10)."""
    return {'coberta': True, 'fracao_coberta': fracao_coberta, 'ocupa_canvas': ocupa_canvas,
            'fracao_canvas': fracao_canvas,
            'sugestao_da_regra': None if funcao is None else {'funcao': funcao, 'regra': 'decisao-10',
                                                              'fonte': dict(FONTE_DECISAO_10)},
            'limites': list(limites)}


def _coberta_completa(c):
    """str: a funcao sugerida. dict: o que falta entra com o padrao de coberta(), na ordem de depois."""
    if c is None or isinstance(c, str):
        return c if c is None else coberta(c)
    c = dict(c)
    sug = c.get('sugestao_da_regra')
    if isinstance(sug, dict):
        sug = c['sugestao_da_regra'] = dict(sug)
        sug.setdefault('regra', 'decisao-10')
        sug.setdefault('fonte', dict(FONTE_DECISAO_10))
    for k, v in coberta().items():
        c.setdefault(k, v)
    return c


def camada(lid, tipo='pixel', caixa=(0, 0, 10, 10), *, nome=None, pais=(), quadro=_SEM, visivel=True,
           coberta=None, texto=None, corpo=None, fonte_ps=FONTE_PS, situacao='lida', regras=(), blend=BLEND,
           caixa_tinta=_SEM, sha=SHA_KV, validar=True):
    """Camada laudo/1 completa.

    texto: None, um dict ja montado, ou o conteudo (str), que vira conteudo e um run com inicio, fim, texto e
    fonte_ps (mais corpo_efetivo, se houver corpo). quadro so entra na camada quando passado. caixa_tinta: padrao
    igual a caixa; None vale. coberta: None, a funcao sugerida (str) ou um dict, completado por coberta()."""
    if isinstance(texto, str):
        run = {'inicio': 0, 'fim': len(texto), 'texto': texto, 'fonte_ps': fonte_ps}
        if corpo is not None:
            run['corpo_efetivo'] = float(corpo)
        texto = {'conteudo': texto, 'runs': [run]}
    motivos = [{'regra': r, 'descricao': 'motivo sintetico', 'medida': None, 'limite': None,
                'fonte': {'arquivo': 'arquitetura-v1.md', 'secao': '4.4'}} for r in regras]
    c = {'identidade': {'arquivo_sha256': sha, 'layer_id': lid}, 'nome': 'camada-%d' % lid if nome is None else nome,
         'tipo': tipo, 'pai_id': pais[-1] if pais else None, 'caminho_ids': list(pais)}
    if quadro is not _SEM:
        c['quadro'] = quadro
    c.update({'aparencia': {'visivel_efetiva': visivel, 'visivel_propria': visivel, 'opacidade': 255,
                            'preenchimento': 255, 'blend': blend, 'clipping': False, 'efeitos': []},
              'geometria': {'caixa': list(caixa), 'caixa_tinta': list(caixa) if caixa_tinta is _SEM else caixa_tinta,
                            'coberta_no_kv': _coberta_completa(coberta)},
              'texto': texto, 'smart_object': None, 'situacao': situacao, 'motivos': motivos})
    return validar_camada(c) if validar else c


def fontes_usadas(camadas):
    """Uma entrada por fonte citada nos runs, com as camadas que a usam."""
    por_fonte = {}
    for c in camadas:
        for r in (c.get('texto') or {}).get('runs') or []:
            if r.get('fonte_ps'):
                ids = por_fonte.setdefault(r['fonte_ps'], [])
                if c['identidade']['layer_id'] not in ids:
                    ids.append(c['identidade']['layer_id'])
    return [{'fonte_ps': f, 'camadas': ids, 'situacao': 'nao_conferida'} for f, ids in por_fonte.items()]


def laudo(camadas, *, largura=1920, altura=1080, quadros=(), pct=0.5, feita=True, psd_tools='1.26.0', tempo_s=1.5,
          limiar=None, sha=SHA_KV, arquivo=ARQUIVO_KV, fontes=None, validar=True):
    """laudo/1 completo. O resumo sai das camadas; fontes (as fontes_usadas) tambem, quando nao vem pronta."""
    por = {'lida': 0, 'degradada': 0, 'bloqueante': 0}
    for c in camadas:
        por[c['situacao']] += 1
    quadros = quadros if isinstance(quadros, list) else list(quadros)
    for n, q in enumerate(quadros):
        # o quadro montado so com id, regra e caixa ganha a camada da prancheta e a visibilidade
        q.setdefault('layer_id', 9000 + n)
        q.setdefault('visivel_ao_salvar', True)
    la = {
        'esquema': ESQUEMA,
        'origem': {'arquivo': arquivo, 'sha256': sha, 'bytes': 1234,
                   'gravado_por': {'programa': 'Programa Ficticio', 'versao': '1.0'}, 'psd_tools': psd_tools,
                   'motor': '0.1.0'},
        'documento': {'largura': largura, 'altura': altura, 'formato': 'PSD', 'modo': 'RGB', 'bits': 8, 'icc': None,
                      'pranchetas': [], 'layer_comps': [], 'tem_previa': True, 'quadros': quadros,
                      'variantes_ocultas': []},
        'camadas': camadas,
        'fontes_usadas': fontes_usadas(camadas) if fontes is None else fontes,
        'prova_pixel': {'feita': feita, 'motivo': None if feita else 'orcamento', 'limiar': limiar or {
            'limite_id': 'prova_pixel.limiar_diferenca', 'valor': 24, 'unidade': 'nivel', 'fonte': None,
            'situacao': 'medido', 'efeito': 'registra'}, 'pct_px_acima_qualquer_canal': pct if feita else None},
        'regras': {},
        'recusas': [],
        'recursos': {'tempo_s': tempo_s, 'orcamento_bytes': 1 << 30},
        'resumo': {'n_camadas': len(camadas), 'por_situacao': por, 'por_situacao_visiveis': dict(por), 'por_regra': {},
                   'n_quadros': len(quadros)},
    }
    return contratos.validar(la, ESQUEMA) if validar else la
