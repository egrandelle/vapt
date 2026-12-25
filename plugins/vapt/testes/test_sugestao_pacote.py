# -*- coding: utf-8 -*-
"""Pacote para o modelo (pacote-modelo/2), refeito quando o PSD muda ou quando o pacote gravado nao e o do motor
(M7c, S2). Desde a decisao 229 (decisoes-v1.md) o pacote sai sempre com metadados, textos e as miniaturas
permitidas, sem modo de dados."""
import json

import pytest

from vapt import arquivos, contratos
from vapt.laudo import conteudo as mod_conteudo
from vapt.sugestao import miniaturas as mod_miniaturas
from vapt.sugestao import pacote
from apoio.sugestao import (ARQUIVO_CLIENTE, CAMINHO_CLIENTE, FONTE_PS, camada, laudo, laudo_cheio_de_conteudo,
                                 segredos_falsos)

CHAVES_DO_REFAZER = {'camadas', 'miniaturas', 'segredos_bloqueados', 'pacote_modelo', 'pacote_specs',
                     'sugestoes_apagadas'}


def _estado(**antigos):
    """estado/1 sem os campos de modo. Com `antigos` (modo_dados, teto_modo_dados), o estado de um job de antes da
    0.23.0."""
    estado = {'esquema': 'estado/1', 'job_id': '0' * 32, 'criado_em': '2026-10-29T10:00:00-03:00',
              'atualizado_em': '2026-10-29T10:00:00-03:00', 'motor_versao': '0.1.0', 'entradas': {}, 'fases': {},
              'proxima': {'tipo': 'concluido', 'fase': None, 'o_que_fazer': 'nada'}}
    estado.update(antigos)
    return estado


def test_pacote_valida_e_nunca_leva_segredo():
    la, _, falsos = laudo_cheio_de_conteudo()
    p, achados = pacote.montar_pacote(la, job_id='0' * 32)
    contratos.validar(p, 'pacote-modelo/2')
    bruto = json.dumps(p, ensure_ascii=False)
    for s in falsos:
        assert s not in bruto
    assert len(achados) == 2 * len(falsos) == p['contagens']['segredos_bloqueados']
    bloqueadas = [c for c in p['camadas'] if c.get('segredo_bloqueado')]
    assert len(bloqueadas) == 2 * len(falsos)
    assert all('nome' not in c and 'textos' not in c for c in bloqueadas)
    assert p['miniaturas'] == [] and p['exposto']['miniaturas'] is False
    assert ARQUIVO_CLIENTE not in bruto and CAMINHO_CLIENTE not in bruto


def test_pacote_sempre_leva_metadados_e_textos():
    la, _, _ = laudo_cheio_de_conteudo()
    p, _ = pacote.montar_pacote(la)
    assert 'modo_dados' not in p
    assert p['exposto'] == {'metadados': True, 'textos': True, 'miniaturas': False}
    por_id = {c['layer_id']: c for c in p['camadas']}
    assert por_id[2]['textos'] == ['Promoção Fictícia Lilás'] and por_id[2]['nome']
    assert por_id[4]['regras'] == ['D8'] and por_id[6]['pai_id'] == 5
    assert p['fontes_usadas'][0]['fonte_ps'] == FONTE_PS
    assert 'quadros' in p['documento']


def test_esquema_recusa_nome_em_camada_com_segredo():
    la, _, _ = laudo_cheio_de_conteudo()
    p, _ = pacote.montar_pacote(la)
    i = next(i for i, c in enumerate(p['camadas']) if c.get('segredo_bloqueado'))
    p['camadas'][i]['nome'] = 'Nome Ficticio'
    with pytest.raises(contratos.ErroContrato):
        contratos.validar(p, 'pacote-modelo/2')


def test_pacote_antigo_com_modo_dados_continua_valido():
    """O pacote gravado antes da 0.23.0 traz modo_dados; o esquema o aceita, inclusive fechado no modo c."""
    la = laudo([camada(1, 'Fundo Ficticio'), camada(2, 'Titulo Ficticio', tipo='texto', texto='Oferta')])
    p, _ = pacote.montar_pacote(la)
    for modo in ('a', 'b'):
        contratos.validar(dict(p, modo_dados=modo), 'pacote-modelo/2')
    fechado = {k: v for k, v in p.items() if k != 'fontes_usadas'}
    fechado['documento'] = {k: v for k, v in p['documento'].items() if k != 'quadros'}
    fechado['camadas'] = [{k: c[k] for k in ('layer_id', 'pai_id', 'tipo', 'situacao', 'regras')}
                          for c in p['camadas']]
    fechado.update(modo_dados='c', exposto={'metadados': False, 'textos': False, 'miniaturas': False})
    contratos.validar(fechado, 'pacote-modelo/2')
    with pytest.raises(contratos.ErroContrato):
        contratos.validar(dict(p, modo_dados='z'), 'pacote-modelo/2')


def test_coberta_no_kv_leva_so_a_sugestao_citada():
    cob = {'coberta': True, 'fracao_coberta': 1.0, 'ocupa_canvas': True, 'fracao_canvas': 1.0, 'limites': [],
           'sugestao_da_regra': {'funcao': 'estrutura', 'regra': 'decisao-10',
                                 'fonte': {'arquivo': 'decisoes-v1.md', 'secao': '29/10, 10'}}}
    p, _ = pacote.montar_pacote(laudo([camada(1, 'Fundo', tipo='cor_solida', coberta=cob)]))
    assert p['camadas'][0]['coberta_no_kv'] == {'coberta': True, 'ocupa_canvas': True,
                                                 'sugestao_da_regra': {'funcao': 'estrutura', 'regra': 'decisao-10'}}


def test_gravar_pacote_de_estado_antigo_com_teto_sai_aberto(tmp_path):
    """O teto_modo_dados de um estado.json antigo nao fecha mais o pacote (decisoes-v1.md, 229)."""
    la, textos, falsos = laudo_cheio_de_conteudo()
    try:
        contratos.validar(la, 'laudo/1')
    except contratos.ErroContrato as e:
        pytest.fail('o laudo sintetico deixou de valer contra laudo/1: %s' % e)
    contratos.gravar(tmp_path / 'estado.json', _estado(modo_dados='a', teto_modo_dados='c'), 'estado/1')
    contratos.gravar(tmp_path / 'laudo' / 'laudo.json', la, 'laudo/1')
    destino, n = pacote.gravar_pacote(tmp_path)
    p = contratos.ler(destino, 'pacote-modelo/2')
    assert 'modo_dados' not in p and n == 2 * len(falsos)
    assert p['exposto']['textos'] is True
    bruto = destino.read_text(encoding='utf-8')
    assert 'Promoção Fictícia Lilás' in bruto
    for s in falsos:
        assert s not in bruto
    assert ARQUIVO_CLIENTE not in bruto and CAMINHO_CLIENTE not in bruto
    assert (tmp_path / 'sugestoes' / 'segredos-bloqueados.json').is_file()


def test_conteudo_para_resultado():
    la = laudo([camada(1, 'A'), camada(2, 'B', tipo='texto', texto='Olá')])
    assert mod_conteudo.conteudo_para_resultado(la) == {'camadas': [
        {'layer_id': 1, 'nome': 'A', 'tipo': 'pixel', 'situacao': 'lida', 'textos': []},
        {'layer_id': 2, 'nome': 'B', 'tipo': 'texto', 'situacao': 'lida', 'textos': ['Olá']}]}


# ------------------------------------------------------------------ pacote-modelo/2 (M7c, S2)
MINI = [{'layer_id': 1, 'sha256': 'c' * 64}]


def test_esquema_2_amarra_as_miniaturas_ao_exposto():
    la = laudo([camada(1, 'Fundo Ficticio')])
    p, _ = pacote.montar_pacote(la, miniaturas=MINI)
    assert p['miniaturas'] == ['sugestoes/miniaturas/1.png'] and p['exposto']['miniaturas'] is True
    contratos.validar(p, 'pacote-modelo/2')
    for ruim in (['laudo/miniaturas/1.png'], ['sugestoes/miniaturas/../kv.png'], ['sugestoes/miniaturas/idx3.png']):
        with pytest.raises(contratos.ErroContrato):
            contratos.validar(dict(p, miniaturas=ruim), 'pacote-modelo/2')
    with pytest.raises(contratos.ErroContrato):
        contratos.validar(dict(p, exposto=dict(p['exposto'], miniaturas=False)), 'pacote-modelo/2')
    q, _ = pacote.montar_pacote(la)
    assert q['miniaturas'] == [] and q['exposto']['miniaturas'] is False
    with pytest.raises(contratos.ErroContrato):
        contratos.validar(dict(q, exposto=dict(q['exposto'], miniaturas=True)), 'pacote-modelo/2')


def test_miniatura_de_camada_com_segredo_nunca_entra():
    falso = segredos_falsos()['chave de acesso da AWS']
    la = laudo([camada(1, 'Fundo Ficticio'), camada(2, 'Logo %s' % falso)])
    p, _ = pacote.montar_pacote(la, miniaturas=[{'layer_id': 1, 'sha256': 'c' * 64},
                                                {'layer_id': 2, 'sha256': 'd' * 64}])
    assert p['miniaturas'] == ['sugestoes/miniaturas/1.png']


def test_sem_a_nota_do_m1():
    p, _ = pacote.montar_pacote(laudo([camada(1, 'Fundo')]))
    assert 'nota' not in p and 'Rascunho' not in json.dumps(p, ensure_ascii=False)


def test_pacote_1_de_job_antigo_continua_legivel(tmp_path):
    p, _ = pacote.montar_pacote(laudo([camada(1, 'Fundo')]))
    antigo = dict(p, esquema='pacote-modelo/1', modo_dados='b', nota='Rascunho antigo.')
    contratos.gravar(tmp_path / 'pacote-modelo.json', antigo, 'pacote-modelo/1')
    assert pacote.ler_pacote(tmp_path / 'pacote-modelo.json')['esquema'] == 'pacote-modelo/1'


# ------------------------------------------------------------------ job falso com laudo e miniaturas do leitor
OFERTA = 'Oferta Ficticia Ametista'


def _job_falso(tmp_path, la, pngs=(), **antigos):
    job = tmp_path / 'job'
    estado = _estado(**antigos)
    estado['entradas'] = {'entrada/kv.psd': {'sha256': la['origem']['sha256'], 'bytes': 1234,
                                             'congelada_em': '2026-10-29T10:00:00-03:00'}}
    contratos.gravar(job / 'estado.json', estado, 'estado/1')
    contratos.gravar(job / 'laudo' / 'laudo.json', la, 'laudo/1')
    for lid in pngs:
        arq = job / 'laudo' / 'miniaturas' / ('%d.png' % lid)
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_bytes(b'png-sintetico-%d' % lid)
    return job


def _laudo_misto():
    falso = segredos_falsos()['chave de acesso da AWS']
    la = laudo([camada(1, 'Fundo Ficticio Turquesa'), camada(2, 'Titulo Ficticio', tipo='texto', texto=OFERTA),
                camada(3, 'Logo %s' % falso), camada(4, 'Oculta Ficticia', visivel=False)])
    return la, falso


def _textos_do_claude(job):
    """Tudo o que o Claude pode ler em sugestoes/ (a skill deixa), como texto."""
    pasta = job / 'sugestoes'
    if not pasta.exists():
        return ''
    return '\n'.join(p.read_bytes().decode('utf-8', 'replace') for p in sorted(pasta.rglob('*'))
                     if p.is_file() and p.name != 'segredos-bloqueados.json')


def _eventos(job):
    arq = job / 'log' / 'eventos.jsonl'
    return [json.loads(x) for x in arq.read_text(encoding='utf-8').splitlines()] if arq.is_file() else []


def _pacote(job):
    return contratos.ler(job / 'sugestoes' / 'pacote-modelo.json', 'pacote-modelo/2')


def test_gravar_pacote_lista_so_as_miniaturas_do_indice(tmp_path):
    la, falso = _laudo_misto()
    job = _job_falso(tmp_path, la, pngs=(1, 2, 3, 4))
    velha = job / 'sugestoes' / 'miniaturas' / '2.png'
    velha.parent.mkdir(parents=True)
    velha.write_bytes(b'de antes')
    destino, n = pacote.gravar_pacote(job)
    p = contratos.ler(destino, 'pacote-modelo/2')
    assert 'modo_dados' not in p and n == 1
    assert p['miniaturas'] == ['sugestoes/miniaturas/1.png'] and p['exposto']['miniaturas'] is True
    indice = json.loads((job / 'sugestoes' / 'miniaturas' / 'indice.json').read_text(encoding='utf-8'))
    assert [i['layer_id'] for i in indice['miniaturas']] == [1]
    assert sorted(x.name for x in (job / 'sugestoes' / 'miniaturas').iterdir()) == ['1.png', 'indice.json']
    # o registro do que foi exposto: so layer_id, sha256 e as contagens
    ev = [e for e in _eventos(job) if e['evento'] == 'pacote_modelo_exposto'][-1]
    assert 'modo' not in ev and ev['miniaturas'] == indice['miniaturas']
    assert set(ev) <= {'quando', 'evento', 'miniaturas', 'camadas', 'textos', 'segredos_bloqueados'}
    log = (job / 'log' / 'eventos.jsonl').read_text(encoding='utf-8')
    for termo in ('Fundo Ficticio', OFERTA, falso, 'Titulo Ficticio'):
        assert termo not in log
    assert falso not in _textos_do_claude(job)
    assert OFERTA in _textos_do_claude(job)


def _escrito_pelo_claude(job):
    for nome in ('sugestoes.json', 'sugestoes-validadas.json', 'mapeamento-specs.json'):
        (job / 'sugestoes' / nome).write_text(json.dumps({'texto': OFERTA}), encoding='utf-8')


def test_conferir_pacotes_nao_mexe_no_pacote_em_dia(tmp_path):
    la, _ = _laudo_misto()
    job = _job_falso(tmp_path, la, pngs=(1,))
    pacote.gravar_pacote(job)
    _escrito_pelo_claude(job)
    assert pacote.conferir_pacotes(job) is False
    assert (job / 'sugestoes' / 'miniaturas' / '1.png').is_file()
    assert (job / 'sugestoes' / 'sugestoes.json').is_file()
    assert pacote.conferir_pacotes(job) is False


def test_conferir_pacotes_com_zero_miniaturas_permitidas_fica_estavel(tmp_path):
    """Sem nenhuma miniatura permitida, a pasta existe so com o indice e o pacote lista nada: a segunda conferencia
    nao refaz (antes, o pacote era refeito em toda conferencia)."""
    la = laudo([camada(1, 'Titulo Ficticio', tipo='texto', texto=OFERTA), camada(2, 'Oculta', visivel=False)])
    job = _job_falso(tmp_path, la, pngs=(1, 2))
    assert pacote.conferir_pacotes(job) is True
    p = _pacote(job)
    assert p['miniaturas'] == [] and p['exposto']['miniaturas'] is False
    assert pacote.conferir_pacotes(job) is False
    assert pacote.conferir_pacotes(job) is False


def test_conferir_pacotes_depois_de_erro_na_copia_nao_refaz_para_sempre(tmp_path, monkeypatch):
    la, _ = _laudo_misto()
    job = _job_falso(tmp_path, la, pngs=(1,))

    def copia_errada(destino, dados):
        arquivos.gravar_bytes_atomico(destino, dados + b'-mexida')
    monkeypatch.setattr(mod_miniaturas, '_gravar_copia', copia_errada)
    pacote.gravar_pacote(job)
    # a copia nao bateu com a origem: a pasta foi apagada e o pacote saiu sem miniatura
    assert not (job / 'sugestoes' / 'miniaturas').exists()
    assert _pacote(job)['miniaturas'] == []
    antes = (job / 'sugestoes' / 'pacote-modelo.json').read_bytes()
    assert pacote.conferir_pacotes(job) is False
    assert pacote.conferir_pacotes(job) is False
    assert (job / 'sugestoes' / 'pacote-modelo.json').read_bytes() == antes


def test_conferir_pacotes_refaz_quando_a_pasta_some_com_miniatura_listada(tmp_path):
    import shutil
    la, _ = _laudo_misto()
    job = _job_falso(tmp_path, la, pngs=(1,))
    pacote.gravar_pacote(job)
    shutil.rmtree(job / 'sugestoes' / 'miniaturas')
    assert pacote.conferir_pacotes(job) is True
    assert (job / 'sugestoes' / 'miniaturas' / '1.png').is_file()
    assert pacote.conferir_pacotes(job) is False


def test_conferir_pacotes_refaz_quando_a_pasta_existe_sem_pacote(tmp_path):
    la, _ = _laudo_misto()
    job = _job_falso(tmp_path, la, pngs=(1,))
    pacote.gravar_pacote(job)
    (job / 'sugestoes' / 'pacote-modelo.json').unlink()
    assert pacote.conferir_pacotes(job) is True
    assert _pacote(job)['miniaturas'] == ['sugestoes/miniaturas/1.png']
    assert pacote.conferir_pacotes(job) is False


def test_conferir_pacotes_refaz_o_pacote_1_de_job_antigo(tmp_path):
    la, _ = _laudo_misto()
    job = _job_falso(tmp_path, la, pngs=(1,))
    p, _ = pacote.montar_pacote(la)
    contratos.gravar(job / 'sugestoes' / 'pacote-modelo.json', dict(p, esquema='pacote-modelo/1', modo_dados='b'),
                     'pacote-modelo/1')
    assert pacote.conferir_pacotes(job) is True
    novo = _pacote(job)
    assert novo['esquema'] == 'pacote-modelo/2' and 'modo_dados' not in novo
    assert pacote.conferir_pacotes(job) is False


def test_conferir_pacotes_abre_o_pacote_antigo_do_modo_c(tmp_path):
    """Pacote gravado em c antes da 0.23.0, com o estado e a escolha antigos: a conferencia seguinte refaz o pacote
    uma vez, aberto e sem modo; depois fica estavel."""
    la, _ = _laudo_misto()
    job = _job_falso(tmp_path, la, pngs=(1,), modo_dados='c', teto_modo_dados='c')
    arquivos.gravar_json_atomico(job / 'briefing' / 'modo-dados.json', {'origem': 'da', 'valor': 'c'})
    p, _ = pacote.montar_pacote(la)
    fechado = {k: v for k, v in p.items() if k != 'fontes_usadas'}
    fechado['documento'] = {k: v for k, v in p['documento'].items() if k != 'quadros'}
    fechado['camadas'] = [{k: c[k] for k in ('layer_id', 'pai_id', 'tipo', 'situacao', 'regras')}
                          for c in p['camadas']]
    fechado.update(modo_dados='c', exposto={'metadados': False, 'textos': False, 'miniaturas': False})
    contratos.gravar(job / 'sugestoes' / 'pacote-modelo.json', fechado, 'pacote-modelo/2')
    assert OFERTA not in _textos_do_claude(job)
    assert pacote.conferir_pacotes(job) is True
    novo = _pacote(job)
    assert 'modo_dados' not in novo and novo['exposto']['textos'] is True
    assert novo['miniaturas'] == ['sugestoes/miniaturas/1.png']
    assert OFERTA in _textos_do_claude(job)
    assert pacote.conferir_pacotes(job) is False


def test_kv_trocado_antes_da_releitura_fecha_o_que_o_claude_le(tmp_path):
    la, _ = _laudo_misto()
    job = _job_falso(tmp_path, la, pngs=(1,))
    pacote.gravar_pacote(job)
    _escrito_pelo_claude(job)
    estado = contratos.ler(job / 'estado.json', 'estado/1')
    estado['entradas']['entrada/kv.psd']['sha256'] = 'cd' * 32
    contratos.gravar(job / 'estado.json', estado, 'estado/1')
    # o laudo e do KV antigo: nada do pacote velho fica legivel ate a fase ler rodar de novo, nem as sugestoes de
    # funcao feitas sobre ele; a proposta das specs nao depende do KV e fica
    assert pacote.conferir_pacotes(job) is True
    assert not (job / 'sugestoes' / 'pacote-modelo.json').exists()
    assert not (job / 'sugestoes' / 'miniaturas').exists()
    assert not (job / 'sugestoes' / 'sugestoes.json').exists()
    assert not (job / 'sugestoes' / 'sugestoes-validadas.json').exists()
    assert (job / 'sugestoes' / 'mapeamento-specs.json').is_file()
    assert pacote.conferir_pacotes(job) is False


def test_conferir_pacotes_que_falha_fecha_tudo(tmp_path, monkeypatch):
    la, _ = _laudo_misto()
    job = _job_falso(tmp_path, la, pngs=(1,))
    pacote.gravar_pacote(job)
    _escrito_pelo_claude(job)
    # um pacote mexido fora do motor: a conferencia tenta refazer
    arq = job / 'sugestoes' / 'pacote-modelo.json'
    arq.write_bytes(arq.read_bytes() + b'\n')

    def quebra(*_a, **_k):
        raise OSError('disco')
    monkeypatch.setattr(pacote, 'gravar_pacote', quebra)
    assert pacote.conferir_pacotes(job) is True
    assert _textos_do_claude(job) == ''


def test_refazer_pacotes_refaz_tambem_o_pacote_das_specs(tmp_path):
    from apoio import specs as apoio
    from apoio.material import psd_minimo
    from vapt.job import nucleo
    from vapt.specs import importar
    origem = tmp_path / 'origem-specs' / 'globo'
    origem.mkdir(parents=True)
    (origem / 'vertical.html').write_text(apoio.html_vertical(), encoding='utf-8')
    (tmp_path / 'kv.psd').write_bytes(psd_minimo())
    job = tmp_path / 'job'
    nucleo.criar(job, tmp_path / 'kv.psd', specs=tmp_path / 'origem-specs')
    importar.importar(job)
    antes = contratos.ler(job / 'sugestoes' / 'pacote-specs.json', 'pacote-specs/1')
    assert 'modo_dados' not in antes
    assert antes['exposto']['textos'] and antes['trechos']
    r = pacote.refazer_pacotes(job)
    assert set(r) == CHAVES_DO_REFAZER
    depois = contratos.ler(job / 'sugestoes' / 'pacote-specs.json', 'pacote-specs/1')
    assert r['pacote_specs'] == 1 and depois == antes
    # sem laudo (a fase ler ainda nao rodou), nao ha pacote-modelo
    assert r['pacote_modelo'] == 0
    assert not (job / 'sugestoes' / 'pacote-modelo.json').exists()
