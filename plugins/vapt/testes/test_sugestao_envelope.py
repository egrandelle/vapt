# -*- coding: utf-8 -*-
"""Envelope de saida: conteudo so com job e detector de segredos sempre, pela funcao unica de impressao.

O teste principal roda a impressao sobre um laudo sintetico cheio de nomes e textos e confere, por varredura
da linha impressa, que sem job nada disso aparece, e que segredo nunca aparece (decisoes-v1.md, 229).
"""
import hashlib
import io
import json

from vapt import cli, contratos, segredos
from vapt.laudo import conteudo as mod_conteudo
from vapt.resultado import Codigo, Resultado
from vapt.sugestao import envelope
from apoio.sugestao import CAMINHO_CLIENTE, laudo_cheio_de_conteudo


def _resultado(laudo, pasta_job=None, **extra):
    return Resultado(comando='ler', fase='ler', o_que_fazer='Leitura concluída. Confira o laudo na tela.',
                     contagens={'camadas': len(laudo['camadas'])}, ids={'arquivo_sha256': laudo['origem']['sha256']},
                     numeros={'tempo_s': 1.5}, conteudo=mod_conteudo.conteudo_para_resultado(laudo), pasta_job=pasta_job,
                     linhas_humanas=['Arquivo: ' + CAMINHO_CLIENTE], **extra)


def _imprimir(resultado, **opcoes):
    fluxo = io.StringIO()
    env = envelope.imprimir(resultado, fluxo=fluxo, **opcoes)
    linha = fluxo.getvalue()
    assert linha.endswith('\n') and linha.count('\n') == 1
    dados = json.loads(linha)
    contratos.validar(dados, 'envelope/1')
    assert dados == env
    return linha, dados


def _variantes(texto):
    """O texto e o jeito como ele sairia escapado no JSON."""
    return {texto, json.dumps(texto, ensure_ascii=False)[1:-1], json.dumps(texto)[1:-1]}


def test_sem_job_nao_imprime_nome_texto_nem_caminho():
    laudo, textos, falsos = laudo_cheio_de_conteudo()
    linha, env = _imprimir(_resultado(laudo))
    assert 'conteudo' not in env and 'modo_dados' not in env
    for texto in textos + falsos:
        for v in _variantes(texto):
            assert v not in linha, 'vazou sem job: %r' % texto
    assert env['segredos_bloqueados'] == 2 * len(falsos)
    assert env['contagens'] == {'camadas': len(laudo['camadas'])}


def test_job_sai_com_conteudo_sem_escolha_nenhuma(tmp_path):
    """Nenhuma escolha de modo no job, nenhum teto: o envelope de um comando com job leva as camadas limpas."""
    laudo, _, falsos = laudo_cheio_de_conteudo()
    linha, env = _imprimir(_resultado(laudo, pasta_job=tmp_path))
    assert 'modo_dados' not in env
    camadas = {c['layer_id']: c for c in env['conteudo']['camadas']}
    assert set(camadas) == {1, 2, 3, 4, 5, 6}
    assert camadas[2]['textos'] == ['Promoção Fictícia Lilás'] and camadas[2]['nome'] == 'Titulo Principal Ficticio'
    assert env['conteudo']['miniaturas'] == []
    for s in falsos:
        assert s not in linha
    # o caminho do arquivo do cliente esta so nas linhas humanas, que o envelope nunca leva
    for v in _variantes(CAMINHO_CLIENTE):
        assert v not in linha


def test_com_conteudo_explicito_vale_sobre_o_job(tmp_path):
    laudo, _, _ = laudo_cheio_de_conteudo()
    _, env = _imprimir(_resultado(laudo, pasta_job=tmp_path), com_conteudo=False)
    assert 'conteudo' not in env


def test_segredo_nunca_sai_e_vai_so_para_o_arquivo_do_da(tmp_path):
    laudo, _, falsos = laudo_cheio_de_conteudo()
    linha, env = _imprimir(_resultado(laudo, pasta_job=tmp_path))
    for s in falsos:
        for v in _variantes(s):
            assert v not in linha
    assert env['segredos_bloqueados'] == 2 * len(falsos)
    arquivo = tmp_path / 'sugestoes' / 'segredos-bloqueados.json'
    dados = contratos.ler(arquivo, 'segredos-bloqueados/1')
    assert dados['total'] == 2 * len(falsos)
    bruto = arquivo.read_text(encoding='utf-8')
    for s in falsos:
        assert s not in bruto
    # nada foi para o log do job
    assert not (tmp_path / 'log').exists()


def test_camadas_limpas_e_miniatura_fora_do_indice_nao_sai(tmp_path):
    laudo, _, _ = laudo_cheio_de_conteudo()
    resultado = _resultado(laudo, pasta_job=tmp_path)
    resultado.conteudo['miniaturas'] = ['sugestoes/miniaturas/1.png']
    _, env = _imprimir(resultado)
    camadas = {c['layer_id']: c for c in env['conteudo']['camadas']}
    assert set(camadas) == {1, 2, 3, 4, 5, 6}
    assert camadas[2]['textos'] == ['Promoção Fictícia Lilás']
    assert camadas[4]['situacao'] == 'degradada'
    assert env['conteudo']['miniaturas'] == []


def _indice(job, ids, corromper=()):
    """sugestoes/miniaturas/ como gravar_miniaturas deixa (M7c, S1), com PNG sintetico."""
    pasta = job / 'sugestoes' / 'miniaturas'
    pasta.mkdir(parents=True, exist_ok=True)
    itens = []
    for lid in ids:
        dados = b'png-sintetico-%d' % lid
        (pasta / ('%d.png' % lid)).write_bytes(dados + (b'!' if lid in corromper else b''))
        itens.append({'layer_id': lid, 'sha256': hashlib.sha256(dados).hexdigest()})
    (pasta / 'indice.json').write_text(json.dumps({'miniaturas': itens}), encoding='utf-8')


def test_so_miniaturas_de_camadas_sem_texto(tmp_path):
    laudo, _, _ = laudo_cheio_de_conteudo()
    _indice(tmp_path, [1, 2, 4, 6])
    resultado = _resultado(laudo, pasta_job=tmp_path)
    resultado.conteudo['miniaturas'] = ['sugestoes/miniaturas/1.png', 'sugestoes/miniaturas/2.png',
                                        {'layer_id': 4, 'arquivo': 'sugestoes/miniaturas/4.png'},
                                        'laudo/miniaturas/6.png', 'sugestoes/miniaturas/10.png',
                                        'sugestoes/miniaturas/../../kv.png']
    _, env = _imprimir(resultado)
    # a 2 e de texto: esta no indice, mas nunca sai
    assert env['conteudo']['miniaturas'] == ['sugestoes/miniaturas/1.png', 'sugestoes/miniaturas/4.png']


def test_sem_indice_nao_lista_miniatura(tmp_path):
    # M7c, S2: o envelope lista so o que esta no indice.json do job
    laudo, _, _ = laudo_cheio_de_conteudo()
    resultado = _resultado(laudo, pasta_job=tmp_path)
    resultado.conteudo['miniaturas'] = ['sugestoes/miniaturas/1.png', 'sugestoes/miniaturas/4.png']
    _, env = _imprimir(resultado)
    assert env['conteudo']['miniaturas'] == []
    _, env = _imprimir(_resultado(laudo), com_conteudo=True)
    assert env['conteudo']['miniaturas'] == []


def test_fora_do_indice_ou_com_sha_trocado_fica_de_fora(tmp_path):
    laudo, _, _ = laudo_cheio_de_conteudo()
    _indice(tmp_path, [1, 4], corromper={4})
    (tmp_path / 'sugestoes' / 'miniaturas' / '6.png').write_bytes(b'fora do indice')
    resultado = _resultado(laudo, pasta_job=tmp_path)
    resultado.conteudo['miniaturas'] = ['sugestoes/miniaturas/1.png', 'sugestoes/miniaturas/4.png',
                                        'sugestoes/miniaturas/6.png']
    _, env = _imprimir(resultado)
    assert env['conteudo']['miniaturas'] == ['sugestoes/miniaturas/1.png']


def test_sem_lista_no_conteudo_usa_o_indice(tmp_path):
    # o conteudo do ler nao traz miniaturas: o envelope lista as do indice, so de camada sem texto
    laudo, _, _ = laudo_cheio_de_conteudo()
    _indice(tmp_path, [1, 2, 6])
    _, env = _imprimir(_resultado(laudo, pasta_job=tmp_path))
    assert env['conteudo']['miniaturas'] == ['sugestoes/miniaturas/1.png', 'sugestoes/miniaturas/6.png']


def test_miniatura_de_camada_com_texto_nunca_sai(tmp_path):
    """As camadas 2 e 3 sao de texto e as 11, 13, ... tem texto com segredo: nenhuma sai, nem citada pelo conteudo,
    nem pelo indice."""
    laudo, _, _ = laudo_cheio_de_conteudo()
    com_texto = [c['identidade']['layer_id'] for c in laudo['camadas'] if c['texto']]
    _indice(tmp_path, com_texto)
    resultado = _resultado(laudo, pasta_job=tmp_path)
    _, env = _imprimir(resultado)
    assert env['conteudo']['miniaturas'] == []
    resultado.conteudo['miniaturas'] = ['sugestoes/miniaturas/%d.png' % lid for lid in com_texto]
    _, env = _imprimir(resultado)
    assert env['conteudo']['miniaturas'] == []


def test_campos_fixos_fora_do_contrato_sao_descartados():
    r = Resultado(comando='Comando Estranho', fase='Fase/1', contagens={'ok': 2, 'Chave Ruim': 3, 'flag': True,
                                                                       'texto': 'x'},
                  ids={'arquivo_sha256': 'ab' * 32, 'caminho': CAMINHO_CLIENTE, 'layer_id': 4, 'lista': [1, 2],
                       'sujo': [1, 'a']},
                  numeros={'tempo_s': 1.25, 'nan': float('nan'), 'texto': 'x'})
    _, env = _imprimir(r)
    assert env['comando'] == 'vapt' and env['fase'] is None
    assert env['contagens'] == {'ok': 2, 'flag': 1}
    assert env['ids'] == {'arquivo_sha256': 'ab' * 32, 'layer_id': 4, 'lista': [1, 2]}
    assert env['numeros'] == {'tempo_s': 1.25, 'nan': None}
    assert 'conteudo' not in env
    _, env = _imprimir(r, com_conteudo=True)
    assert env['conteudo'] == {'camadas': [], 'miniaturas': []}


def test_o_que_fazer_com_segredo_e_retido():
    falso = laudo_cheio_de_conteudo()[2][0]
    r = Resultado(comando='teste', o_que_fazer='Use a chave ' + falso)
    _, env = _imprimir(r)
    assert falso not in json.dumps(env) and env['o_que_fazer'] == envelope.O_QUE_FAZER_RETIDO
    assert env['segredos_bloqueados'] == 1


def test_envelope_seguro_nunca_tem_conteudo(tmp_path):
    laudo, textos, _ = laudo_cheio_de_conteudo()
    env = envelope.envelope_seguro(_resultado(laudo, pasta_job=tmp_path))
    contratos.validar(env, 'envelope/1')
    assert 'conteudo' not in env and 'modo_dados' not in env
    linha = json.dumps(env, ensure_ascii=False)
    for t in textos:
        assert t not in linha


def test_envelope_sem_modo_dados_vale_e_o_antigo_tambem():
    env = envelope.campos_fixos(Resultado(comando='teste'))
    assert 'modo_dados' not in env
    contratos.validar(env, 'envelope/1')
    contratos.validar(dict(env, modo_dados='c'), 'envelope/1')


def _campos_fixos_de_antes(resultado):
    """O corpo de envelope.campos_fixos antes da 0.24.0, copiado: sem a chave pede."""
    situacao = resultado.situacao if resultado.situacao in envelope.SITUACOES else 'erro'
    codigo = resultado.codigo if envelope._inteiro(resultado.codigo) else int(Codigo.ERRO_INTERNO)
    return {'esquema': envelope.CONTRATO,
            'comando': envelope._texto_fixo(resultado.comando, envelope._COMANDO) or 'vapt',
            'fase': envelope._texto_fixo(resultado.fase, envelope._FASE),
            'situacao': situacao, 'codigo': int(codigo),
            'o_que_fazer': resultado.o_que_fazer if isinstance(resultado.o_que_fazer, str) else None,
            'contagens': envelope._contagens(resultado.contagens), 'ids': envelope._ids(resultado.ids),
            'numeros': envelope._numeros(resultado.numeros), 'segredos_bloqueados': 0}


def _resultados_sem_pede(pasta_job):
    laudo, _, _ = laudo_cheio_de_conteudo()
    return [_resultado(laudo), _resultado(laudo, pasta_job=pasta_job), Resultado(comando='teste'),
            Resultado(comando='Comando Estranho', fase='Fase/1', codigo=int(Codigo.RECUSADO), situacao='recusado',
                      contagens={'ok': 2, 'Chave Ruim': 3, 'flag': True}, ids={'caminho': CAMINHO_CLIENTE},
                      numeros={'nan': float('nan')})]


def test_sem_pede_a_linha_e_a_de_antes(tmp_path, monkeypatch):
    """Sem pede, a linha impressa tem os mesmos bytes que a do campos_fixos de antes da 0.24.0."""
    for r in _resultados_sem_pede(tmp_path):
        assert envelope.para_linha(envelope.campos_fixos(r)) == envelope.para_linha(_campos_fixos_de_antes(r))
        assert 'pede' not in envelope.envelope_seguro(r)
        agora, _ = _imprimir(r, gravar_bloqueios=False)
        with monkeypatch.context() as m:
            m.setattr(envelope, 'campos_fixos', _campos_fixos_de_antes)
            antes, _ = _imprimir(r, gravar_bloqueios=False)
        assert agora == antes


def test_com_pede_a_chave_vem_depois_dos_segredos_e_antes_do_conteudo(tmp_path):
    laudo, _, _ = laudo_cheio_de_conteudo()
    for pede in ('seguir_job', 'doctor'):
        linha, env = _imprimir(_resultado(laudo, pasta_job=tmp_path, pede=pede), gravar_bloqueios=False)
        assert list(env)[-3:] == ['segredos_bloqueados', 'pede', 'conteudo']
        assert env['pede'] == pede
        assert linha.index('"segredos_bloqueados"') < linha.index('"pede"') < linha.index('"conteudo"')
        _, env = _imprimir(_resultado(laudo, pede=pede))
        assert list(env)[-2:] == ['segredos_bloqueados', 'pede']
        seguro = envelope.envelope_seguro(_resultado(laudo, pede=pede))
        assert list(seguro)[-2:] == ['segredos_bloqueados', 'pede']
        contratos.validar(seguro, 'envelope/1')


def test_pede_fora_dos_pedidos_nao_sai():
    r = Resultado(comando='teste')
    for ruim in ('x', '', 3):
        r.pede = ruim  # o Resultado recusa no construtor; aqui o campo foi trocado depois
        _, env = _imprimir(r)
        assert 'pede' not in env


def test_falha_interna_devolve_envelope_seguro(tmp_path):
    laudo, textos, _ = laudo_cheio_de_conteudo()

    class Quebrado:
        def achado_em(self, *a, **k):
            raise RuntimeError('quebrou')

    env = envelope.montar(_resultado(laudo, pasta_job=tmp_path), detector=Quebrado())
    contratos.validar(env, 'envelope/1')
    assert 'conteudo' not in env
    linha = json.dumps(env, ensure_ascii=False)
    for t in textos:
        assert t not in linha


def test_cli_usa_este_modulo(tmp_path):
    laudo, _, falsos = laudo_cheio_de_conteudo()
    env = cli.montar_envelope(_resultado(laudo, pasta_job=tmp_path))
    contratos.validar(env, 'envelope/1')
    assert env['segredos_bloqueados'] == 2 * len(falsos) and 'conteudo' in env
    env = cli.montar_envelope(_resultado(laudo))
    assert env['segredos_bloqueados'] == 2 * len(falsos) and 'conteudo' not in env


def test_cli_no_modo_envelope_sem_job_sai_sem_conteudo(capsys, monkeypatch):
    laudo, textos, _ = laudo_cheio_de_conteudo()
    import vapt.limites as modulo_limites

    def registrar(sub):
        p = sub.add_parser('teste-envelope')
        p.set_defaults(executar=lambda a: _resultado(laudo), nome_comando='teste-envelope')

    monkeypatch.setattr(modulo_limites, 'registrar', registrar)
    # so o componente do teste: os outros podem estar em construcao por outros agentes
    monkeypatch.setattr(cli, 'COMPONENTES', (('vapt.limites', ('limites',)),))
    codigo = cli.principal(['--envelope', 'teste-envelope'])
    saida = capsys.readouterr().out
    assert codigo == int(Codigo.OK)
    env = json.loads(saida)
    contratos.validar(env, 'envelope/1')
    assert 'conteudo' not in env and 'modo_dados' not in env
    for t in textos:
        assert t not in saida


def test_detector_roda_mesmo_sem_pasta_do_job():
    laudo, _, falsos = laudo_cheio_de_conteudo()
    env = envelope.montar(_resultado(laudo), detector=segredos.Detector())
    assert env['segredos_bloqueados'] == 2 * len(falsos) and 'conteudo' not in env


def test_avisos_de_segredo_para_o_terminal_do_da(tmp_path):
    laudo, textos, falsos = laudo_cheio_de_conteudo()
    linhas = envelope.avisos_de_segredo(_resultado(laudo, pasta_job=tmp_path))
    assert len(linhas) == 2 * len(falsos)
    texto = '\n'.join(linhas)
    for s in falsos:
        assert s not in texto
    # o aviso nunca leva o conteudo do job, so onde e qual padrao
    for t in textos:
        assert t not in texto
    assert chr(0x2014) not in texto and chr(0x2013) not in texto
    assert (tmp_path / 'sugestoes' / 'segredos-bloqueados.json').is_file()
    assert envelope.avisos_de_segredo(Resultado(comando='x')) == []
