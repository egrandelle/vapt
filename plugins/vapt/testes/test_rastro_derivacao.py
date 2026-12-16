# -*- coding: utf-8 -*-
"""O rastro das falhas engolidas na derivacao (0.23.1): um teste por sitio de vapt.derivacao.

Cada teste forca a excecao por monkeypatch na funcao chamada dentro do try e confere tres coisas: o retorno ou o
efeito e o de antes; sai a linha de rastro (evento, onde no frame do try, tipo e quadros); a mensagem da excecao (o
sentinela) nao vai ao arquivo. O job e o de nucleo.criar, so com o estado.json: nenhuma fase roda. Material sintetico.
"""
import pytest

from apoio import derivacao as ap
from apoio.leitura import linhas_do_rastro, rastro_do_job
from vapt import __version__, arquivos, contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import formatos as mod_formatos
from vapt.derivacao import galeria as mg
from vapt.derivacao import medida_quebras
from vapt.derivacao import nucleo as nd
from vapt.derivacao import proposta as mod_proposta
from vapt.derivacao import quebras as mq
from vapt.derivacao import silhueta as mod_silhueta

SENTINELA = 'TEXTO-DA-PECA-123'


@pytest.fixture
def job(tmp_path, kv_psd):
    from vapt.job import nucleo
    pasta = tmp_path / 'job'
    nucleo.criar(pasta, kv_psd)
    assert (pasta / 'estado.json').is_file()
    return pasta


def _erro_contrato(*_a, **_k):
    raise contratos.ErroContrato('teste/1', SENTINELA, onde=SENTINELA, origem=SENTINELA + '.json')


def _texto(arq):
    return arq.read_text(encoding='utf-8') if arq.is_file() else ''


def _sem_sentinela(arq):
    assert SENTINELA not in _texto(arq)


def _log(pasta):
    return pasta / 'log' / 'eventos.jsonl'


def _conferir(linhas, evento, modulo, funcao, tipo, n=1):
    achadas = [x for x in linhas if x['evento'] == evento]
    assert len(achadas) == n, linhas
    for x in achadas:
        mod, _sep, qual = x['onde'].partition(':')
        assert mod == 'vapt.derivacao.%s' % modulo, x['onde']
        assert qual == funcao, x['onde']
        assert x['tipo'] == tipo, x
        assert isinstance(x['quadros'], list) and x['quadros'], x
        for q in x['quadros']:
            assert isinstance(q, list) and len(q) == 3, q
            assert isinstance(q[0], str) and isinstance(q[1], int) and isinstance(q[2], str), q
        assert any(q[0].startswith('vapt/derivacao/') for q in x['quadros']), x['quadros']
        assert x['motor'] == __version__
    return achadas


# ------------------------------------------------------------------ formatos
def test_chaves_por_confirmar_com_rascunho_ilegivel(job, monkeypatch):
    arq = job / mb.ARQUIVO_RASCUNHO_SPECS
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text('{}', encoding='utf-8')

    def quebra(_caminho):
        raise OSError(SENTINELA)
    with monkeypatch.context() as m:
        m.setattr(arquivos, 'ler_json', quebra)
        assert mod_formatos.chaves_por_confirmar(job) == set()
    _conferir(rastro_do_job(job), 'rascunho_de_specs_ilegivel', 'formatos', 'chaves_por_confirmar', 'OSError')
    _sem_sentinela(_log(job))


# ------------------------------------------------------------------ nucleo
def test_derivar_em_memoria_formato_que_quebra(job, monkeypatch):
    def quebra(*_a, **_k):
        raise RuntimeError(SENTINELA)
    monkeypatch.setattr(nd, 'derivar_formato', quebra)
    ctx = nd.contexto(ap.laudo(), ap.briefing(), pasta=job)
    r = nd.derivar_em_memoria(ctx, specs={}, arquivo_specs='specs/rascunho.json')
    for d in r['formatos'].values():
        assert d['situacao'] == 'devolvido' and d['devolucao']['motivo'] == 'erro_no_formato'
        assert d['devolucao']['medidas']['erro'] == 'RuntimeError'
        contratos.validar(d, 'derivacao/1')
    _conferir(rastro_do_job(job), 'formato_quebrou_na_derivacao', 'nucleo', 'derivar_em_memoria', 'RuntimeError',
              n=len(r['formatos']))
    _sem_sentinela(_log(job))


def test_derivar_um_da_familia_que_quebra(job, monkeypatch):
    original = nd.derivar_formato

    def quebra(ctx, kv, mestres, formato, *a, **k):
        if formato['id'] == 'perto':
            raise RuntimeError(SENTINELA)
        return original(ctx, kv, mestres, formato, *a, **k)
    vistos = []

    def aplicar(ctx, kv, resultados, derivar_um, **_kw):
        vistos.append(derivar_um(next(f for f in ctx['briefing']['formatos'] if f['id'] == 'perto')))
        return resultados
    monkeypatch.setattr(nd, 'derivar_formato', quebra)
    monkeypatch.setattr(mod_proposta, 'aplicar', aplicar)
    b = ap.briefing()
    b['composicoes'] = [{'familia': 'familia-teste', 'formatos': ['perto']}]
    ctx = nd.contexto(ap.laudo(), b, pasta=job)
    r = nd.derivar_em_memoria(ctx, specs={}, arquivo_specs='specs/rascunho.json', so=['mesmo'])
    assert r['formatos']['mesmo']['situacao'] == 'derivado'
    assert len(vistos) == 1
    assert vistos[0]['situacao'] == 'devolvido' and vistos[0]['devolucao']['motivo'] == 'erro_no_formato'
    assert vistos[0]['devolucao']['medidas']['erro'] == 'RuntimeError'
    _conferir(rastro_do_job(job), 'formato_quebrou_na_derivacao', 'nucleo', 'derivar_em_memoria.<locals>.derivar_um',
              'RuntimeError')
    _sem_sentinela(_log(job))


def test_derivar_com_derivacao_gravada_fora_do_contrato(job, monkeypatch):
    ctx = nd.contexto(ap.laudo(), ap.briefing(), pasta=job, job_id=ap.JOB)
    monkeypatch.setattr(nd, 'preparar', lambda _pasta, *a, **k: ctx)
    gravada = job / nd.PASTA / 'perto.json'
    gravada.parent.mkdir(parents=True)
    gravada.write_text('{}', encoding='utf-8')
    original = contratos.ler

    def ler(caminho, nome_versao):
        if str(caminho).endswith('perto.json'):
            _erro_contrato()
        return original(caminho, nome_versao)
    with monkeypatch.context() as m:
        m.setattr(contratos, 'ler', ler)
        r = nd.derivar(job, so=['mesmo'])
    assert set(r['formatos']) == {'mesmo'}
    assert all(x['formato'] != 'perto' for x in r['devolucoes'])
    assert (job / nd.PASTA / 'mesmo.json').is_file()
    assert gravada.read_text(encoding='utf-8') == '{}'
    _conferir(rastro_do_job(job), 'derivacao_gravada_fora_do_contrato', 'nucleo', 'derivar',
              'vapt.contratos.ErroContrato')
    _sem_sentinela(_log(job))


def test_impressao_de_agora_sem_leitura(job, monkeypatch):
    b = ap.briefing()
    d = {'formato': {'id': 'mesmo'}}
    with monkeypatch.context() as m:
        m.setattr(contratos, 'ler', _erro_contrato)
        assert nd.impressao_de_agora(job, d, briefing=b) is None
    _conferir(rastro_do_job(job), 'impressao_sem_leitura', 'nucleo', 'impressao_de_agora',
              'vapt.contratos.ErroContrato')
    _sem_sentinela(_log(job))


def test_impressao_de_agora_com_laudo_ausente_nao_registra(job):
    assert not (job / mb.ARQUIVO_LAUDO).exists()
    assert nd.impressao_de_agora(job, {'formato': {'id': 'mesmo'}}, briefing=ap.briefing()) is None
    assert rastro_do_job(job) == []


# ------------------------------------------------------------------ proposta
def test_tintas_editadas_com_a_medida_que_quebra(job, monkeypatch):
    def quebra(*_a, **_k):
        raise RuntimeError(SENTINELA)
    monkeypatch.setattr(mod_proposta, 'alinhamentos_do_da', lambda *a, **k: {})
    monkeypatch.setattr(mod_proposta, '_quebras_do_editado', lambda *a, **k: None)
    monkeypatch.setattr(mod_proposta, '_caixas_editadas', quebra)
    monkeypatch.setattr(mq, 'texto_editado', lambda _edicoes, _eid: 'texto novo')
    ctx = {'pasta': job, 'laudo': ap.laudo()}
    kv = {'elementos': [{'id': 'e1', 'layer_ids': [11]}]}
    assert mod_proposta.tintas_editadas(ctx, kv, [{'acao': 'editar_texto'}], 'mesmo') == {}
    _conferir(rastro_do_job(job), 'medida_do_texto_editado_quebrou', 'proposta', 'tintas_editadas', 'RuntimeError')
    _sem_sentinela(_log(job))


def test_layout_da_familia_com_a_copia_que_quebra(job, monkeypatch):
    from vapt.layout import edicao

    def quebra(*_a, **_k):
        raise RuntimeError(SENTINELA)
    monkeypatch.setattr(mod_proposta, 'arquivo_de_edicao', lambda formatos, *a, **k: 'f1')
    monkeypatch.setattr(mod_proposta, 'membros_na_composicao',
                        lambda formatos: [{'id': f['id'], 'W': 100, 'H': 100} for f in formatos])
    monkeypatch.setattr(mod_proposta, 'caixas_que_valem', lambda edicoes, ref, medida: (edicoes, None))
    monkeypatch.setattr(mod_proposta, 'edicoes_efetivas', lambda tirados, edicoes: edicoes)
    monkeypatch.setattr(mod_proposta, 'sem_esticar_recusado', lambda kv, edicoes: edicoes)
    monkeypatch.setattr(mod_proposta, 'mestre_do_membro', lambda *a, **k: {})
    monkeypatch.setattr(mod_proposta, 'layout_do_membro', lambda *a, **k: {'apagados': [], 'copiados': []})
    monkeypatch.setattr(mod_proposta, 'alinhamentos_do_da', lambda *a, **k: {})
    monkeypatch.setattr(mod_proposta, '_modelo', lambda *a, **k: {})
    monkeypatch.setattr(mod_proposta, 'quadros_do_membro', lambda cf: [])
    monkeypatch.setattr(mod_proposta, '_copia', quebra)
    monkeypatch.setattr(edicao, 'fundo_copiado', lambda edicoes: None)
    monkeypatch.setattr(mg, 'contexto_do_formato', lambda *a, **k: {})
    monkeypatch.setattr(mg, 'fundo_da_versao', lambda cf, vid: ())
    ctx = {'pasta': job, 'briefing': {'formatos': [{'id': 'f1'}, {'id': 'f2'}]}}
    kv = {'elementos': [], 'largura': 100, 'altura': 100}
    derivado = {'situacao': 'derivado', 'elementos': [], 'caminho': 'transform'}
    saida = mod_proposta.layout_da_familia(
        ctx, kv, {'familia': 'a', 'formatos': ['f1', 'f2'], 'versao': None, 'edicoes': []},
        derivados={'f1': dict(derivado), 'f2': dict(derivado)}, specs={}, arquivo_specs=None, params={})
    assert saida['f2'] == {'erro': 'RuntimeError'}
    assert saida['f1']['arquivo_de_edicao'] == 'f1'
    _conferir(rastro_do_job(job), 'copia_da_familia_quebrou', 'proposta', 'layout_da_familia', 'RuntimeError')
    _sem_sentinela(_log(job))


def _texto_editado():
    return [{'id': 'e1', 'layer_ids': [11], 'texto_editado': 'texto novo', 'quebras': None}]


def test_medidas_editadas_com_a_medida_que_falha(job, monkeypatch):
    def quebra(*_a, **_k):
        raise OSError(SENTINELA)
    monkeypatch.setattr(medida_quebras, 'medir_editados', quebra)
    por_el, medidas, motivo = mod_proposta._medidas_editadas({'pasta': job, 'laudo': ap.laudo()}, _texto_editado())
    assert list(por_el) == ['e1'] and medidas == {} and motivo == 'sem_medida'
    _conferir(rastro_do_job(job), 'medida_dos_editados_falhou', 'proposta', '_medidas_editadas', 'OSError')
    _sem_sentinela(_log(job))


def test_medidas_editadas_sem_estado_nao_registra(tmp_path, rastro_sem_job, monkeypatch):
    def nunca(*_a, **_k):
        raise AssertionError('sem estado, a medida nem e pedida')
    monkeypatch.setattr(medida_quebras, 'medir_editados', nunca)
    pasta = tmp_path / 'sem-estado'
    pasta.mkdir()
    _por_el, medidas, motivo = mod_proposta._medidas_editadas({'pasta': pasta, 'laudo': ap.laudo()},
                                                              _texto_editado())
    assert medidas == {} and motivo == 'sem_medida'
    assert linhas_do_rastro(rastro_sem_job / 'rastro.jsonl') == []
    assert not (pasta / 'log').exists()


def test_alinhamentos_medidos_com_a_medida_que_falha(job, monkeypatch):
    def quebra(*_a, **_k):
        raise OSError(SENTINELA)
    monkeypatch.setattr(medida_quebras, 'medir_alinhados', quebra)
    x = {'id': 'e1', 'layer_ids': [11], 'alinhamento_do_da': {'alinhamento': 'centro'},
         'quebras': {'familia': [{'layer_id': 11, 'aprovadas': [], 'inseridas': []}]}}
    registros = mod_proposta._alinhamentos_medidos({'pasta': job, 'laudo': ap.laudo()}, [x], {}, {})
    assert registros == [{'codigo': 'texto_alinhado_sem_medida', 'medidas': {'elemento': 'e1', 'motivo': 'sem_medida'}}]
    assert x['alinhamento_do_da']['camadas'] == [{'layer_id': 11, 'justificacao': 'CENTER'}]
    _conferir(rastro_do_job(job), 'medida_dos_alinhados_falhou', 'proposta', '_alinhamentos_medidos', 'OSError')
    _sem_sentinela(_log(job))


def test_conhecidos_gravados_com_derivacao_ilegivel(job, monkeypatch):
    arq = job / nd.PASTA / 'f1.json'
    arq.parent.mkdir(parents=True)
    arq.write_text('{}', encoding='utf-8')
    with monkeypatch.context() as m:
        m.setattr(contratos, 'ler', _erro_contrato)
        assert mod_proposta._conhecidos_gravados({'pasta': job}, {'formatos': ['f1'], 'familia': 'a'}) is None
    _conferir(rastro_do_job(job), 'derivacao_gravada_ilegivel', 'proposta', '_conhecidos_gravados',
              'vapt.contratos.ErroContrato')
    _sem_sentinela(_log(job))


def _aplicar(monkeypatch, job, d, **trocas):
    """aplicar com uma familia de um formato so (f1, o arquivo de edicao) e as funcoes de dentro trocadas."""
    padrao = {'arquivo_de_edicao': lambda formatos, *a, **k: 'f1',
              'galeria_dos_devolvidos': lambda *a, **k: ({}, None, []),
              'tintas_editadas': lambda *a, **k: {},
              'layout_da_familia': lambda *a, **k: {},
              '_origem_do_apagado': lambda *a, **k: 'da',
              '_derivacao': lambda *a, **k: {'situacao': 'derivado', 'novo': True}}
    padrao.update(trocas)
    for nome, funcao in padrao.items():
        monkeypatch.setattr(mod_proposta, nome, funcao)
    comp = {'familia': 'a', 'versao': None, 'formatos': ['f1'], 'confirmada': False,
            'edicoes': [{'acao': 'mover'}], 'arquivo_de_edicao': 'f1'}
    ctx = {'pasta': job, 'briefing': {'formatos': [{'id': 'f1'}], 'composicoes': [comp]}}
    resultados = {'f1': d}
    saida = mod_proposta.aplicar(ctx, {'elementos': []}, resultados, lambda f: None, specs={}, arquivo_specs=None,
                                 params={})
    assert saida is resultados
    return resultados


def _quebra(*_a, **_k):
    raise RuntimeError(SENTINELA)


def test_aplicar_com_a_galeria_que_quebra(job, monkeypatch):
    d = {'situacao': 'devolvido', 'devolucao': {'motivo': 'troca_forte_de_orientacao'}, 'registros': []}
    r = _aplicar(monkeypatch, job, d, galeria_dos_devolvidos=_quebra)
    assert r['f1'] is d
    assert d['registros'] == [{'codigo': 'erro_na_galeria', 'medidas': {'erro': 'RuntimeError'}}]
    _conferir(rastro_do_job(job), 'galeria_da_familia_quebrou', 'proposta', 'aplicar', 'RuntimeError')
    _sem_sentinela(_log(job))


def test_aplicar_com_a_proposta_da_familia_que_quebra(job, monkeypatch):
    d = {'situacao': 'derivado', 'registros': []}
    r = _aplicar(monkeypatch, job, d, layout_da_familia=_quebra)
    assert r['f1'] is d
    assert d['registros'] == [{'codigo': 'erro_na_proposta', 'medidas': {'erro': 'RuntimeError'}}]
    _conferir(rastro_do_job(job), 'proposta_da_familia_quebrou', 'proposta', 'aplicar', 'RuntimeError')
    _sem_sentinela(_log(job))


def test_aplicar_com_a_proposta_do_formato_que_quebra(job, monkeypatch):
    d = {'situacao': 'derivado', 'registros': []}
    r = _aplicar(monkeypatch, job, d, layout_da_familia=lambda *a, **k: {'f1': {'cf': {}, 'caminho': 'familia'}},
                 _derivacao=_quebra)
    assert r['f1'] is d
    assert d['registros'] == [{'codigo': 'erro_na_proposta', 'medidas': {'erro': 'RuntimeError'}}]
    _conferir(rastro_do_job(job), 'proposta_do_formato_quebrou', 'proposta', 'aplicar', 'RuntimeError')
    _sem_sentinela(_log(job))


# ------------------------------------------------------------------ quebras (sem job)
def test_alinhamento_do_kv_com_linhas_ilegiveis(rastro_sem_job, monkeypatch):
    from vapt.texto import desenho as rt

    def quebra(*_a, **_k):
        raise ValueError(SENTINELA)
    monkeypatch.setattr(rt, 'linhas_da_camada', quebra)
    camada = {'texto': {'paragrafos': [{'justificacao': 'CENTER'}]}}
    assert mq.alinhamento_do_kv(camada) == 'centro'
    arq = rastro_sem_job / 'rastro.jsonl'
    _conferir(linhas_do_rastro(arq), 'linhas_do_kv_ilegiveis', 'quebras', 'alinhamento_do_kv', 'ValueError')
    _sem_sentinela(arq)


# ------------------------------------------------------------------ silhueta
def test_carregar_silhueta_fora_do_contrato(job, monkeypatch):
    raiz = job / mod_silhueta.PASTA
    raiz.mkdir(parents=True)
    (raiz / ('ab' * 32 + '.json')).write_text('{}', encoding='utf-8')
    with monkeypatch.context() as m:
        m.setattr(contratos, 'ler', _erro_contrato)
        assert mod_silhueta.carregar(job) == {}
    _conferir(rastro_do_job(job), 'silhueta_fora_do_contrato', 'silhueta', 'carregar', 'vapt.contratos.ErroContrato')
    _sem_sentinela(_log(job))
