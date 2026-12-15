# -*- coding: utf-8 -*-
"""Foto do layout de quatro KVs sinteticos, um sha por campo.

Cada KV vira um job (fixture de modulo, um job por KV). A familia com galeria e lida pela previa do Editor em dois
casos: a versao None sem edicao e uma versao da galeria com sete edicoes: escalar, esticar, duas caixas copiadas com a
caixa de origem (doc) diferente da mestre de agora, uma por igual e outra por eixo (esticado), mover um grupo e
alinhar na margem. Depois o caso e confirmado no briefing, o job deriva, e o contrato do render
(render.derivado.montar) de cada arquivo da familia entra na foto.

Campos: a caixa, a transformacao, o recorte, as linhas, edicao.hash_dos_layouts e o contrato do render. A foto e o
repr de cada valor com o tipo dele, entao 5 e 5.0 dao shas diferentes.

Os shas de FOTOS ficam fixos. So se regravam com o numero de uma decisao do Duda, citado no commit que os troca.
Tudo sintetico, gerado na hora numa pasta temporaria."""
import json
import time

import pytest

from apoio import confirmacao as aconf
from apoio import derivacao as ap
from apoio.foto import sha
from apoio import job as ajob
from apoio import leitura as alei
from apoio import material as amat
from sinteticos import kv_a_b as KAB
from sinteticos import kv_diagonal as KD
from vapt import contratos
from vapt import plataforma
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.render import derivado
from vapt.tela import edicao
from vapt.tela import estado as te

PLAT = plataforma.obter()
TETO_S = 240.0  # segundos: tudo o que roda do arquivo, com qualquer -k
SEM_LADOS = {'esq': False, 'topo': False, 'dir': False, 'base': False}
EM = '2026-12-14T10:00:00-03:00'
# os shas da origem do contrato que mudam com o job_id
DO_JOB = ('laudo_sha256', 'conferencia_sha256', 'derivacao_impressao')

# por KV: os formatos, o arquivo da familia com galeria e os papeis de cada edicao
KVS = {
    'packshot': {'formatos': [('h3', 880, 400), ('v1', 400, 800)], 'arquivo': 'v1',
                 'escalar': 'titulo', 'esticar': 'circulo', 'caixa': 'garrafa', 'caixa_esticada': 'copo',
                 'grupo': ('titulo', 'circulo'), 'alinhar': ('titulo', 'margem_esquerda')},
    'kv_a': {'formatos': [('p2048', 2048, 720), ('v1080x1920', 1080, 1920)], 'arquivo': 'v1080x1920',
             'escalar': 'titulo', 'esticar': 'circulo', 'caixa': 'garrafa', 'caixa_esticada': 'copo',
             'grupo': ('lata', 'assinatura'), 'alinhar': ('apoio', 'margem_esquerda')},
    'kv_b': {'formatos': [('p2048', 2048, 720), ('v1080x1920', 1080, 1920)], 'arquivo': 'v1080x1920',
             'escalar': 'titulo', 'esticar': 'circulo', 'caixa': 'garrafa', 'caixa_esticada': 'copo',
             'grupo': ('lata', 'assinatura'), 'alinhar': ('apoio', 'margem_esquerda')},
    'diagonal': {'formatos': [('f1080x1920', 1080, 1920), ('f1920x1080', 1920, 1080)], 'arquivo': 'f1920x1080',
                 'escalar': 'titulo', 'esticar': 'verde', 'caixa': 'assinatura', 'caixa_esticada': 'azul',
                 'grupo': ('titulo', 'texto'), 'alinhar': ('texto', 'base')},
}

CAMPOS = ('caixa', 'transformacao', 'recorte', 'linhas', 'hash_dos_layouts', 'contrato')

# A foto fixa. So se regrava com o numero de uma decisao do Duda.
FOTOS = {
    'diagonal': {
        'sem': {
            'caixa': '42006b1c5c2df7e6cd198dca1192ef6da3dffda343f6f1988ff8db4440609e03',
            'transformacao': 'e90d16511dca84c21e93744ff315fdf3547ad5c0c9f3b19399e4f01abf5bb7a5',
            'recorte': '05384019c85db78212a6d009a8561d7d39472b1dd27a1e89653d1222f03a0978',
            'linhas': '650d3da63687fbd376640ac1e24fe6e449744817b031b92a7185dd56b3558d0b',
            'hash_dos_layouts': '81061b3604ad37f3c8d0d519452db713b0ecc924c92dfdc5146907741d527e82',
            'contrato': '939a93c4ce510d0d872cc03498581e64a730356c9c39a124b1b1e89c273c2e34',
        },
        'com': {
            'caixa': '5449e1ec9ea87bcec3d9f69aadd8fa6bca2dc30247a936fcd98d82ed8fcd08e7',
            'transformacao': '0f2e1c5a89adaa427ae7b87b0e93a966882adddd15116a83bbe91b8a7c15a32c',
            'recorte': 'e564bf4c2491dae88a9ff5c5ff8a52cdb60ad6a1b70c834c7f18134d8c5197cd',
            'linhas': '7fded40f8d0cd8b6baac08470e8983d95549dc8c07790941456bd20b6b96d958',
            'hash_dos_layouts': '9a83847194e8b8578094a2edbc570ef71cc7391cdd99ee1084ed644d7d7c567c',
            'contrato': '440f87f66994df1923ed30231b7b6d473a1be9dfbe32b641613237de7da3de17',
        },
    },
    'kv_a': {
        'sem': {
            'caixa': '7c517355e82d21fec8754b306df2b8e7e4e999f039bb9bd5f53cef730a4de245',
            'transformacao': '355f5c0f607572c22e66bf20b1aa5c6aec2fb6850258779dbe7b22d5183e3bb4',
            'recorte': '183466aeb035cd50b84642a7db8bf76aad841a09674caf2e78268b95ab0fa2e4',
            'linhas': '597bf281491a69c938f09a4a77d025b610d4926215f891911d450e4a9d2d49b8',
            'hash_dos_layouts': '96fb6fca8e491ea71c7411b0d5f7dfe828cdc94a714d55e77a6f100c4c03d378',
            'contrato': 'acc4980b5997ef3fecc24308c3008f7f8cf902a228d69c7dadd41a50a98ff082',
        },
        'com': {
            'caixa': 'fdc8f90e02399c59da8ff921933782cbd843bcab519e5dd8e197d21a48e2c056',
            'transformacao': 'fe5eb5f5630dee567a2a1d94f9753b2f782e366dcf461fff6e1dc991f5bc77f9',
            'recorte': '4868562a790559afe5b8534cbcf7808c6eb4fc72c08f339c57660f50b9cb7f11',
            'linhas': 'c9dbbd662fdce1d1642e068a3df7a13e0c6c8763ee706843b0b04017600d10d2',
            'hash_dos_layouts': 'c6a88993f3b59878ee5079b299d8442b30cbda5c819a04ddbcb29f70ea9265b7',
            'contrato': 'f519ec7174cbc99e5e318eaca1b9f25d49a0d4a3405eb0a1c2225d1c1ce6cb09',
        },
    },
    'kv_b': {
        'sem': {
            'caixa': '516360476ba3d8f847ef90a92d424097972de0f9e31bcfceff88cc878d3f3834',
            'transformacao': 'bcfce91786a70e334de9c46d1e39121c7c1683a6015a379899510507d34a8703',
            'recorte': '5af51128ce436fcbaa6cd4737b7439e5a7d95e668a8cefb312f66d8f29c9541c',
            'linhas': '786393fdab8e19ecb5ac0b8602dfdb654a3232671d6e6f04ea964f28d7585a4d',
            'hash_dos_layouts': '5696740dd63009d634fbca05ccec30a175ffc5f06240a252a7fa0a3f751ed5a7',
            'contrato': 'ad72ff564f32200990caa476c5484536a717a499d82fa48f2b03131f4a39ecd5',
        },
        'com': {
            'caixa': '8fdb291203e86c44e21d5cd6499bd4e2e9463f1ac1d5b2938f2cd6f3fd3fb7c3',
            'transformacao': 'ea5f714ca70f139b700def73734bac5b181acaec8e17e4d3bb5661b9c0b0251a',
            'recorte': 'b74d99dc3b1a854d4d8428ec12b53717ed318e8b438b1d858c089a0debae8c91',
            'linhas': 'bc9ea1b9571768e544996cedf7151ae34e32c78109eb7a7b067bdb2738cd0b69',
            'hash_dos_layouts': '1bb1d5a8e5a8d0cb3e92e8211c3d975be6dbfd6a58d1cf7682dc0f7089310d00',
            'contrato': '3b7723c91d3bd90d9d28c122302eb7a48a1fc6274e61d6b15790f1e36688a26e',
        },
    },
    'packshot': {
        'sem': {
            'caixa': '6fa54fe086fbfdf400112437f209b30c14c97c9fb399385be5a656480781c81e',
            'transformacao': 'a99f4e69cef2cd36229d811b594efb3172a40fa13d594f721d7d813121bbe732',
            'recorte': '07262c6ce9ccce904c8aebe20823a8e61be41fe4d0795a90e04b79a7eb239367',
            'linhas': '5e241100c7e708fd5b74628c17b255e542d08a253fc42669cfce6fbceb34aa69',
            'hash_dos_layouts': '0c96ed3a0b6535249f88714a7b74dc645f9b07b9175363257e464b683b83fb55',
            'contrato': '30997ffcedd718bcc1d06ca0dc9da887bcc13a2e792af6aefc30b9cc85f460de',
        },
        'com': {
            'caixa': '2d5732c9f2fbd5ad2740f1338db73270eb8abd42280984768c6c9bd2da0338e7',
            'transformacao': '9bd78029dbaf6481b8296580d7dc428fdca6a4be8df5b26b54556175e1566b2c',
            'recorte': '071138e5802bb1f6d43b5bebe5ae50ca7c10dd3d65c2a90402487058e1e1a39f',
            'linhas': '6c82729d359119618ce6269adaa2ed1229fd1f5e7bb4a3068e1f5d04dc5f7634',
            'hash_dos_layouts': '078338e43399a399fbf082b62e5c8646ad798b3ebaa34aa34ba8eed328d34635',
            'contrato': '293a98459a4ff91482d109f7273edb0701086a16e7db953333c22f8974b2c3d5',
        },
    },
}

# ------------------------------------------------------------------ os jobs
def _job_packshot(base, formatos):
    from vapt.job import nucleo
    from vapt.render import autoteste
    base = base / 'kv-packshot'
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    nucleo.criar(job, amat.psd_packshot(base / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    por_nome = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    ids = {papel: por_nome[nome] for papel, nome in amat.NOMES.items()}
    funcoes = {ids['fundo']: 'fundo', ids['titulo']: 'titulo', ids['circulo']: 'grafismo', ids['garrafa']: 'sujeito',
               ids['copo']: 'sujeito'}
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h) for i, w, h in formatos])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    return {'job': job, 'ids': ids}


def _criar(nome, base):
    formatos = KVS[nome]['formatos']
    if nome == 'packshot':
        return _job_packshot(base, formatos)
    if nome == 'diagonal':
        return KD.criar_job(base, formatos)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(KAB, 'FORMATOS', formatos)
        return KAB.criar_job(base, nome[-1])


# ------------------------------------------------------------------ os campos
def _campos(previa, lays, gid, familias):
    caixa, transf, recorte, linhas = {}, {}, {}, {}
    for m in previa['membros']:
        fid = m['formato']
        lay = lays[fid]
        palco = m['palco']
        caixa[fid] = {'layout': {e['id']: e['caixa'] for e in lay['elementos']},
                      'visiveis': dict(lay.get('caixas_visiveis') or {}),
                      'palco': {e['id']: e['caixa'] for e in palco['elementos']},
                      'pecas': [(p['elemento'], p['camada'], p['caixa']) for p in palco['pecas']],
                      'mundo': palco['mundo']}
        transf[fid] = {e['id']: e['transformacao'] for e in lay['elementos']}
        recorte[fid] = {'palco': {e['id']: e['recorte'] for e in palco['elementos']},
                        'pecas': [(p['elemento'], p['camada'], p['recorte']) for p in palco['pecas']]}
        linhas[fid] = [(p['elemento'], p['camada'], p['linhas']) for p in palco['pecas'] if 'linhas' in p]
    assert sorted(caixa) == sorted(familias[gid]['formatos'])
    return {'caixa': caixa, 'transformacao': transf, 'recorte': recorte, 'linhas': linhas,
            'hash_dos_layouts': edicao.hash_dos_layouts(previa)}


def _contrato(job, gid, fids, dados):
    """O caso confirmado no briefing, o job derivado e o contrato do render de cada arquivo da familia. O job_id e
    sorteado na criacao do job, e o sha do laudo, da conferencia e da impressao da derivacao vem de arquivos que o
    levam: os quatro saem da foto."""
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    b['composicoes'] = [{'familia': gid, 'formatos': list(fids), 'versao': dados['versao'],
                         'edicoes': list(dados['edicoes']), 'confirmada': True,
                         'confirmacao': aconf.confirmacao(em=EM)}]
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')
    nd.derivar(job)
    saida = {}
    for fid in sorted(fids):
        contrato, bloqueios, confirmar = derivado.montar(job, fid)
        assert contrato is not None and bloqueios == [], (fid, bloqueios)
        c = {k: v for k, v in contrato.items() if k != 'job_id'}
        c['origem'] = {k: v for k, v in c['origem'].items() if k not in DO_JOB}
        saida[fid] = {'contrato': c, 'confirmar': confirmar}
    return saida


def _doc(m):
    """A caixa do elemento na mestre de origem, diferente da mestre de agora: menor e deslocada."""
    w, h = m[2] - m[0], m[3] - m[1]
    return [m[0] + 0.1 * w, m[1] + 0.1 * h, m[2] - 0.15 * w, m[3] - 0.05 * h]


def _copiada(eid, alvo, cfg, W, H, esticado=False):
    """A caixa copiada (decisao 215): a caixa do elemento na versao, deslocada, com a doc diferente da mestre."""
    c = [float(v) for v in alvo['caixa']]
    dx, dy = 0.02 * W, -0.01 * H
    c = [c[0] + dx, c[1] + dy, c[2] + dx + (0.1 * (c[2] - c[0]) if esticado else 0.0), c[3] + dy]
    ed = {'elemento': eid, 'acao': 'caixa', 'arquivo': cfg['arquivo'], 'medida': [W, H],
          'caixa': [c[0] / W, c[1] / H, c[2] / W, c[3] / H],
          'doc': _doc([float(v) for v in alvo['caixa_mestre']]), 'sangra': dict(SEM_LADOS)}
    if esticado:
        ed['esticado'] = True
    return ed


def _edicoes(cfg, el, lay, W, H):
    """Escalar, esticar, as duas caixas copiadas, mover o grupo e alinhar na margem."""
    por_id = {x['id']: x for x in lay['elementos']}
    a, b = (el[p] for p in cfg['grupo'])
    quem, alvo = cfg['alinhar']
    return [{'elemento': el[cfg['escalar']], 'acao': 'escalar', 'fator': 0.9, 'fx': 0, 'fy': 0},
            {'elemento': el[cfg['esticar']], 'acao': 'esticar', 'fator_x': 1.3, 'fator_y': 1.0, 'fx': 0, 'fy': 0.5},
            _copiada(el[cfg['caixa']], por_id[el[cfg['caixa']]], cfg, W, H),
            _copiada(el[cfg['caixa_esticada']], por_id[el[cfg['caixa_esticada']]], cfg, W, H, esticado=True),
            {'elemento': a, 'acao': 'mover', 'elementos': [a, b], 'dx': 0.015, 'dy': 0.02},
            {'elemento': el[quem], 'acao': 'alinhar', 'alvo': alvo, 'referencia': 'margem'}]


@pytest.fixture(scope='module', params=sorted(KVS))
def foto(request, tmp_path_factory):
    if PLAT.nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')
    nome = request.param
    cfg = KVS[nome]
    j = _criar(nome, tmp_path_factory.mktemp('caracterizacao-%s' % nome))
    job = j['job']
    el = {papel: 'el%d' % lid for papel, lid in j['ids'].items()}
    conteudo = te.montar(job)
    ed = conteudo['editar'].__self__
    gid = alei.familia_de(conteudo, cfg['arquivo'])
    familias = conteudo['familias']
    versoes = familias[gid].get('versoes') or []
    assert versoes, (nome, familias)
    assert ed.arquivo_de_edicao(gid) == cfg['arquivo']
    W, H = next((float(w), float(h)) for i, w, h in cfg['formatos'] if i == cfg['arquivo'])
    versao = versoes[-1]
    lay_v = ed._layouts({'familia': gid, 'versao': versao, 'edicoes': []})['lays'][cfg['arquivo']]
    casos = {'sem': {'familia': gid, 'versao': None, 'edicoes': []},
             'com': {'familia': gid, 'versao': versao, 'edicoes': _edicoes(cfg, el, lay_v, W, H)}}
    saida, previas = {}, {}
    for caso, dados in sorted(casos.items()):
        previa = conteudo['editar'](dados, antes=dados['edicoes'])
        assert previa is not None and previa['recusas'] == [], (nome, caso)
        lays = ed._layouts(dados, antes=dados['edicoes'])['lays']
        campos = _campos(previa, lays, gid, familias)
        campos['contrato'] = _contrato(job, gid, familias[gid]['formatos'], dados)
        saida[caso] = {k: sha(v) for k, v in campos.items()}
        previas[caso] = campos
    return {'nome': nome, 'shas': saida, 'campos': previas, 'el': el, 'cfg': cfg, 'edicoes': casos['com']['edicoes']}


# ------------------------------------------------------------------ as fotos
def test_edicoes_valem_na_versao_da_galeria(foto):
    """As edicoes mudam o layout: os dois esticados levam sx e sy, a caixa copiada vai a mestre de agora (nao fica na
    caixa da edicao), e cada campo muda entre os dois casos."""
    cfg, el = foto['cfg'], foto['el']
    tr = foto['campos']['com']['transformacao'][cfg['arquivo']]
    esticados = {el[cfg['esticar']], el[cfg['caixa_esticada']]}
    for k in esticados:
        assert 'sx' in tr[k] and 'sy' in tr[k] and tr[k]['sx'] != tr[k]['sy'], (k, tr[k])
    assert all('sx' not in t for k, t in tr.items() if k not in esticados)
    W, H = next((float(w), float(h)) for i, w, h in cfg['formatos'] if i == cfg['arquivo'])
    caixas = foto['campos']['com']['caixa'][cfg['arquivo']]['layout']
    for ed in foto['edicoes']:
        if ed['acao'] == 'caixa':
            f = ed['caixa']
            da_edicao = [f[0] * W, f[1] * H, f[2] * W, f[3] * H]
            assert max(abs(float(x) - y) for x, y in zip(caixas[ed['elemento']], da_edicao)) > 1.0, ed
    for campo in CAMPOS:
        if campo != 'linhas':
            assert foto['shas']['sem'][campo] != foto['shas']['com'][campo], campo


@pytest.mark.parametrize('caso', ['sem', 'com'])
@pytest.mark.parametrize('campo', CAMPOS)
def test_foto_do_layout(foto, caso, campo):
    esperado = FOTOS.get(foto['nome'], {}).get(caso, {}).get(campo)
    assert foto['shas'][caso][campo] == esperado, (foto['nome'], caso, campo, json.dumps(foto['shas'], indent=1))


@pytest.fixture(scope='module', autouse=True)
def teto_do_arquivo():
    """O teto vale para tudo o que roda do arquivo, com qualquer -k: mede do primeiro teste selecionado ao fim da
    desmontagem dos jobs e falha na desmontagem do modulo."""
    inicio = time.perf_counter()
    yield
    gasto = time.perf_counter() - inicio
    assert gasto < TETO_S, 'o arquivo levou %.1f s; o teto e %.1f s' % (gasto, TETO_S)
