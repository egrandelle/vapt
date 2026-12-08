# -*- coding: utf-8 -*-
"""M7b: a previa da tela e o "Salvar e seguir" mostram e gravam o mesmo layout do formato devolvido (decisoes-v1.md,
166, 167 e 175; docs/m1-interfaces.md, "Previa igual ao Salvar (M7b)"), escrito antes do codigo.

Defeito achado no D6: a tela montava a galeria para todo formato devolvido, e a derivacao so a aplicava na troca de
orientacao e na proporcao fora da faixa. O formato devolvido pela validacao obrigatoria aparecia na tela numa versao da
galeria, e o "Salvar e seguir" o devolvia de novo. A conferencia da galeria tambem media a colisao contra a mestre com a
quebra de linha, e o motor mede contra o KV: o texto quebrado que crescia sobre os icones saia limpo na previa.

Criterios cobertos aqui:
  - uma regra so (vapt.derivacao.proposta.usa_galeria) diz se o formato devolvido parte da galeria;
  - o formato que o motor devolve pela validacao obrigatoria sai da versao da galeria que a tela mostrou, com o mesmo
    layout e as mesmas falhas da previa (caso visto 2 do D6: o 800x600 do KV B do primeiro desenho);
  - o texto quebrado em duas linhas que cresce sobre os icones aparece na previa como "Pede ajuste", com a colisao do
    motor, e o "Salvar e seguir" grava o mesmo (caso visto 1 do D6: o 1008x432 do KV A do segundo desenho).
Tudo sintetico: os KVs A e B de testes/sinteticos/kv_a_b.py com as caixas dos dois desenhos de antes, gerados na hora,
e a fonte de autoteste do motor."""
import pytest

from apoio import leitura as alei
from apoio import previa as apre
from apoio import servidor as asrv
from vapt import contratos
from vapt.derivacao import proposta
from vapt.derivacao import validacao as mv
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import servidor as ts
from sinteticos import kv_a_b as kv


# ------------------------------------------------------------------ a regra
def test_uma_regra_so_diz_se_o_formato_parte_da_galeria():
    def dv(motivo):
        return {'situacao': 'devolvido', 'devolucao': {'motivo': motivo}}
    for motivo in ('troca_forte_de_orientacao', 'troca_de_orientacao_quadrado', 'fora_da_faixa_de_familia',
                   'validacao_obrigatoria_reprovou'):
        assert proposta.usa_galeria(dv(motivo)), motivo
    # as guardas do motor e a medida por confirmar nunca saem da galeria
    for motivo in ('formato_sem_folha', 'dimensao_diferente_da_folha', 'indeterminado_sem_regra',
                   'bloco_partido_na_pilha', 'spec_por_confirmar', 'mestre_por_confirmar', 'quebra_sem_medida',
                   'erro_no_formato'):
        assert not proposta.usa_galeria(dv(motivo)), motivo
    assert not proposta.usa_galeria({'situacao': 'derivado', 'devolucao': None})
    assert not proposta.usa_galeria(None)


# ------------------------------------------------------------------ caso visto 2 do D6
def test_devolvido_pela_validacao_obrigatoria_grava_a_versao_que_a_tela_mostrou(tmp_path, monkeypatch):
    j = apre.job(tmp_path, monkeypatch, 'b', apre.CAIXAS_B_PRIMEIRO)
    conteudo = te.montar(j['job'])
    p = conteudo['previas']['p800']
    assert p['situacao'] == 'devolvido' and p['devolucao']['motivo'] == 'validacao_obrigatoria_reprovou'
    gid = alei.familia_de(conteudo, 'p800')
    versoes = conteudo['familias'][gid]['versoes']
    assert versoes, 'a tela oferece a galeria'
    # cada versao da galeria, escolhida com um clique (a familia com galeria so e confirmada com uma versao)
    for versao in versoes:
        # a tela aberta de novo a cada vez, como o DA a ve depois de "Salvar e seguir"
        conteudo = te.montar(j['job'])
        esc = apre.escolhas(conteudo, gid, versao)
        m = apre.previa(conteudo, gid, 'p800', esc[gid])
        d = apre.salvar(j, conteudo, esc)['p800']
        apre.confere_igual(m, d)
        assert any(r['codigo'] == 'proposta_da_galeria' for r in d['registros']), d['registros']


# ------------------------------------------------------------------ caso visto 1 do D6
def test_apoio_quebrado_sobre_os_icones_pede_ajuste_na_previa_e_no_salvar(tmp_path, monkeypatch):
    from vapt.derivacao import medida_quebras
    medida_quebras.limpar_cache()
    try:
        j = apre.job(tmp_path, monkeypatch, 'a', apre.CAIXAS_A_SEGUNDO)
        conteudo = te.montar(j['job'])
        gid = alei.familia_de(conteudo, 'p1008')
        esc = apre.escolhas(conteudo, gid, None, [apre.quebra(j['ids'])])
        m = apre.previa(conteudo, gid, 'p1008', esc[gid])
        apoio, icone = 'el%d' % j['ids']['apoio'], 'el%d' % j['ids']['icone1']
        caixas = {e['id']: e['caixa'] for e in m['palco']['elementos']}
        a, i = caixas[apoio], caixas[icone]
        sobre = min(a[2], i[2]) > max(a[0], i[0]) and min(a[3], i[3]) > max(a[1], i[1])
        if sobre:
            # o apoio que cresce sobre o icone e colisao nova contra o KV, como o motor mede
            assert 'colisao_nova_contra_a_origem' in m['validacoes_reprovadas'], m['falhas']
        d = apre.salvar(j, conteudo, esc)['p1008']
        apre.confere_igual(m, d)
    finally:
        medida_quebras.limpar_cache()


# ------------------------------------------------------------------ revisao da correcao
def test_sem_a_medida_da_quebra_a_previa_mostra_o_membro_devolvido_como_o_salvar(tmp_path, monkeypatch):
    """Sem a medida da quebra de linha da familia (o Chromium que nao mede), a galeria nao sai: a previa mostra o
    membro devolvido, com a falha que diz por que, e o "Salvar e seguir" o grava devolvido (revisao da correcao, 1)."""
    from vapt.chromium import navegador
    from vapt.derivacao import medida_quebras
    monkeypatch.setattr(kv, 'FORMATOS', [('h1', 2048, 720), ('v1', 400, 800), ('v2', 440, 800)])

    def nao_mede(*_a, **_k):
        raise navegador.ErroNavegador('chromium que nao mede, simulado')
    medida_quebras.limpar_cache()
    monkeypatch.setattr(medida_quebras, '_conferir', nao_mede)
    try:
        j = kv.criar_job(tmp_path, 'a')
        conteudo = te.montar(j['job'])
        gid = alei.familia_de(conteudo, 'v1')
        assert conteudo['previas']['v1']['devolucao']['motivo'] == 'troca_forte_de_orientacao'
        versao = conteudo['familias'][gid]['versoes'][0]
        esc = apre.escolhas(conteudo, gid, versao, [apre.quebra(j['ids'])])
        r = conteudo['editar']({'familia': gid, 'versao': versao, 'edicoes': [], 'quebras': esc[gid]['quebras']},
                               'fixture_de_teste')
        membros = {m['formato']: m for m in r['membros']}
        ds = apre.salvar(j, conteudo, esc)
        for fid in ('v1', 'v2'):
            m, d = membros[fid], ds[fid]
            # decisao 199: a galeria sai so no arquivo de edicao (o v2, o maior); o v1 copiaria o layout dele e grava
            # o mesmo motivo, vindo do arquivo de edicao (antes, cada um gravava a quebra sem medida na galeria dele)
            if fid == 'v2':
                assert d['situacao'] == 'devolvido' and any(x['codigo'] == 'quebra_sem_medida' for x in d['registros'])
            else:
                assert d['situacao'] == 'devolvido' and [
                    x['medidas'] for x in d['registros'] if x['codigo'] == 'familia_sem_arquivo_de_edicao'] == [
                    {'arquivo_de_edicao': 'v2', 'motivo': 'quebra_sem_medida'}], d['registros']
            # a previa mostra o mesmo: o membro devolvido, sem versao da galeria, e pede ajuste
            assert m['situacao'] == 'devolvido', m['situacao']
            assert [f['codigo'] for f in m['falhas']] == ['quebra_sem_medida'], m['falhas']
            assert m['palco']['selo'] == 'devolvido'
    finally:
        medida_quebras.limpar_cache()


@pytest.mark.parametrize('fid, w, h, posicao', [('f1', 1920, 192, 0), ('f1', 1920, 192, -1),
                                                ('f2000', 2000, 150, 1), ('f2000', 2000, 150, -1)])
def test_as_falhas_da_versao_na_galeria_sao_as_que_o_salvar_grava(tmp_path, monkeypatch, fid, w, h, posicao):
    """A versao da galeria que o DA escolhe sem editar: as falhas que a galeria mostra sao as da conferencia das caixas
    que a derivacao grava (arredondadas), e nao as do ruido do solver (revisao da correcao, 2). Desde 19/11 os ids e
    a ordem das versoes saem da nota: a versao e escolhida pela posicao na galeria (a primeira, a segunda e a
    ultima)."""
    monkeypatch.setattr(kv, 'FORMATOS', [(fid, w, h)])
    j = kv.criar_job(tmp_path, 'a')
    conteudo = te.montar(j['job'])
    gid = alei.familia_de(conteudo, fid)
    v = conteudo['previas'][fid]['galeria']['variantes'][posicao]
    versao = v['id']
    bruto = conteudo['editar'].__self__.brutos[fid][versao]
    na_tela = sorted({f['codigo'] for f in v['falhas']})
    validacoes_na_tela = sorted({f['medidas']['validacao'] for f in bruto['falhas_obrigatorias']
                                 if f['codigo'] == 'validacao_reprova'})
    d = apre.salvar(j, conteudo, apre.escolhas(conteudo, gid, versao))[fid]
    registro = next((r for r in d['registros'] if r['codigo'] == 'proposta_com_falha'), None)
    assert na_tela == (registro['medidas']['falhas'] if registro else []), (v['falhas'], d['registros'])
    assert validacoes_na_tela == sorted({x['nome'] for x in mv.reprovadas(d['validacoes'])})
    tela = {e['id']: [float(x) for x in e['caixa']] for e in v['palco']['elementos']}
    for e in d['elementos']:
        assert [float(x) for x in e['caixa']] == pytest.approx(tela[e['id']], abs=apre.TOL)


def test_versao_gravada_que_a_galeria_nao_tem_mais_nao_trava_a_familia(tmp_path):
    """O rascunho da tela de antes guarda uma versao numa familia que hoje nao tem galeria. A pagina confirma a familia
    sem versao, como ela a mostra, e o "Salvar e seguir" passa (revisao da correcao, 3)."""
    import json

    from vapt.briefing import salvar
    from vapt.tela import rascunho as tr
    j = kv.criar_job(tmp_path, 'a')
    job = j['job']
    conteudo = te.montar(job)
    sem_galeria = [g for g, f in conteudo['familias'].items() if not f['versoes']]
    assert sem_galeria
    gid = sem_galeria[0]
    s = ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=conteudo)).iniciar()
    try:
        biscoito = asrv.entrar(s)
        familias = {g: {'versao': ('espelhado' if g == gid else f['versoes'][0] if f['versoes'] else None),
                        'confirmada': False, 'edicoes': [], 'quebras': []}
                    for g, f in conteudo['familias'].items()}
        corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': familias},
                     **kv.passo_2(j['funcoes']))
        assert asrv.escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200
        for g, f in familias.items():
            # o que a pagina manda: sem galeria, a versao vai nula (tela.js, atualizarBotaoFamilia)
            apre.ato(s, biscoito, 'familia', {'familia': g, 'versao': None if g == gid else f['versao'], 'edicoes': [],
                                          'quebras': []})
        dados = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))
        assert dados['familias'][gid]['confirmada'] and dados['familias'][gid]['versao'] is None
        assert [x for x in salvar.pendencias(job, conteudo) if x.get('familia') == gid] == []
    finally:
        s.parar()


def test_confirmacao_da_tela_de_antes_da_previa_igual_ao_salvar_cai(tmp_path):
    """A impressao da confirmacao leva a regra da previa: a familia confirmada pela tela de antes da correcao (a
    impressao sem a regra) pede a confirmacao de novo, porque a previa agora pode mostrar falha que antes nao mostrava
    (decisao 175; revisao da correcao, 4)."""
    import hashlib
    import json

    from vapt.briefing import salvar
    from vapt.tela import rascunho as tr

    def impressao_de_antes(fids, formatos, versoes):
        # a impressao das pecas como a tela de antes (cf50eb3) a gravava
        itens = []
        for f in fids:
            d = formatos.get(f) or {}
            a = d.get('areas') or {}
            au, seg = a.get('area_util'), a.get('area_segura')
            itens.append([f, (d.get('formato') or {}).get('composicao'), d.get('situacao'),
                          (d.get('devolucao') or {}).get('motivo'), au and au.get('caixa'),
                          [[x.get('lado'), x.get('px'), x.get('caixa')] for x in a.get('faixas') or []],
                          seg and [seg.get('caixa'), seg.get('lados')]])
        texto = json.dumps({'formatos': itens, 'versoes': sorted(versoes)}, sort_keys=True, ensure_ascii=True)
        return hashlib.sha256(texto.encode('utf-8')).hexdigest()
    j = kv.criar_job(tmp_path, 'a')
    job = j['job']
    conteudo = te.montar(job)
    s = ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=conteudo)).iniciar()
    try:
        biscoito = asrv.entrar(s)
        familias = {g: {'versao': f['versoes'][0] if f['versoes'] else None, 'confirmada': False, 'edicoes': [],
                        'quebras': []} for g, f in conteudo['familias'].items()}
        corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': familias},
                     **kv.passo_2(j['funcoes']))
        assert asrv.escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200
        for g, e in familias.items():
            apre.ato(s, biscoito, 'familia', {'familia': g, 'versao': e['versao'], 'edicoes': [], 'quebras': []})
    finally:
        s.parar()
    assert [x for x in salvar.pendencias(job, conteudo) if x.get('familia')] == []
    # o mesmo rascunho com a impressao que a tela de antes gravava
    derivados = conteudo['editar'].__self__.derivados
    dados = json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))
    for g, f in dados['familias'].items():
        f['confirmacao']['pecas'] = impressao_de_antes(conteudo['familias'][g]['formatos'], derivados,
                                                       conteudo['familias'][g]['versoes'])
    contratos.gravar(job / tr.ARQUIVO, dados, tr.ESQUEMA)
    conteudo = te.montar(job)
    pend = sorted(x['familia'] for x in salvar.pendencias(job, conteudo)
                  if x.get('codigo') == 'familia_sem_confirmacao')
    assert pend == sorted(conteudo['familias']), pend


# ------------------------------------------------------------------ 0.12.0: o alinhamento das linhas do texto
@pytest.mark.parametrize('com_texto', [False, True])
def test_alinhamento_do_texto_na_previa_e_o_do_salvar(tmp_path, com_texto):
    """O alinhamento das linhas que o DA escolhe no palco (0.12.0) vale em todo arquivo da familia: a previa e o
    "Salvar e seguir" dao as mesmas caixas e as mesmas falhas, a derivacao grava o alinhamento com o desvio medido, e o
    render desenha o texto com a justificacao nova. No texto do KV e no texto editado pelo DA."""
    from vapt.derivacao import medida_quebras
    from vapt.render import derivado as rd
    medida_quebras.limpar_cache()
    try:
        j = kv.criar_job(tmp_path, 'a')
        conteudo = te.montar(j['job'])
        gid = alei.familia_de(conteudo, 'p2048')
        titulo = 'el%d' % j['ids']['titulo']
        edicoes = [{'elemento': titulo, 'acao': 'texto', 'texto': 'HOX\nVOX AH'}] if com_texto else []
        edicoes.append({'elemento': titulo, 'acao': 'alinhar_texto', 'alinhamento': 'direita'})
        esc = apre.escolhas(conteudo, gid)
        esc[gid]['edicoes'] = edicoes
        r = conteudo['editar']({'familia': gid, 'versao': None, 'edicoes': edicoes, 'quebras': []},
                               'fixture_de_teste')
        assert r['recusas'] == [] and [a['alinhamento'] for a in r['alinhamentos_do_da']] == ['direita']
        membros = {m['formato']: m for m in r['membros']}
        ds = apre.salvar(j, conteudo, esc)
        for fid in conteudo['familias'][gid]['formatos']:
            m, d = membros[fid], ds[fid]
            apre.confere_igual(m, d)
            [peca] = [p for p in m['palco']['pecas'] if p['elemento'] == titulo and p['tipo'] == 'texto']
            assert peca['alinhamento'] == 'direita' and peca['alinhamento_kv'] == 'esquerda'
            x = next(e for e in d['elementos'] if e['id'] == titulo)
            [camada] = x['alinhamento_do_da']['camadas']
            assert x['alinhamento_do_da']['alinhamento'] == 'direita' and camada['justificacao'] == 'RIGHT'
            assert camada['layer_id'] == j['ids']['titulo'] and camada['desvio'] > 0
            assert ('caixa_doc' in camada) is (not com_texto)
            contrato, bloqueios, _c = rd.montar(j['job'], fid)
            assert bloqueios == [], bloqueios
            e = next(x for x in contrato['entradas'] if x['tipo'] == 'texto' and x['layer_id'] == j['ids']['titulo'])
            assert {p['justificacao'] for p in e['texto']['paragrafos']} == {'RIGHT'}
            assert e['alinhamento_do_da']['desvio'] == pytest.approx(camada['desvio'])
            assert any(g['codigo'] == 'texto_alinhado_pelo_da' for g in contrato['registros'])
            contratos.validar(contrato, 'composicao/1')
        # os outros elementos e as outras familias nao levam alinhamento
        for fid, d in ds.items():
            assert all('alinhamento_do_da' not in e for e in d['elementos'] if e['id'] != titulo or
                       fid not in conteudo['familias'][gid]['formatos'])
        # o job aberto de novo: o rascunho e o briefing guardam a edicao, e a previa gravada mostra o mesmo palco
        import json

        from vapt.briefing import modelo as mb
        from vapt.tela import edicao
        from vapt.tela import rascunho as tr
        f = json.loads((j['job'] / tr.ARQUIVO).read_text(encoding='utf-8'))['familias'][gid]
        assert f['edicoes'] == edicoes and f['confirmada']
        comp = next(c for c in contratos.ler(j['job'] / mb.ARQUIVO, 'briefing/1')['composicoes']
                    if c['familia'] == gid)
        assert comp['edicoes'] == edicoes
        de_novo = te.montar(j['job'])
        r2 = edicao.previa_gravada(de_novo['editar'], gid, f)
        assert edicao.hash_dos_layouts(r2) == edicao.hash_dos_layouts(r) == f['confirmacao']['layouts']
    finally:
        medida_quebras.limpar_cache()


def test_alinhamento_do_kv_de_novo_deixa_o_palco_igual_ao_sem_edicao(tmp_path):
    """Escolher o alinhamento do KV de novo volta ao KV (0.12.0): o palco de cada arquivo e o mesmo da familia sem
    edicao (o hash da confirmacao nao muda), e o alinhamento recusado no elemento sem texto vem com a frase."""
    from vapt.tela import edicao
    j = kv.criar_job(tmp_path, 'a')
    conteudo = te.montar(j['job'])
    gid = alei.familia_de(conteudo, 'p2048')
    titulo = 'el%d' % j['ids']['titulo']
    sem = conteudo['editar']({'familia': gid, 'versao': None, 'edicoes': [], 'quebras': []})
    kv_de_novo = conteudo['editar']({'familia': gid, 'versao': None, 'quebras': [], 'edicoes': [
        {'elemento': titulo, 'acao': 'alinhar_texto', 'alinhamento': 'direita'},
        {'elemento': titulo, 'acao': 'alinhar_texto', 'alinhamento': 'esquerda'}]})
    assert edicao.hash_dos_layouts(kv_de_novo) == edicao.hash_dos_layouts(sem)
    assert kv_de_novo['alinhamentos_do_da'] == []
    icone = 'el%d' % j['ids']['icone1']
    r = conteudo['editar']({'familia': gid, 'versao': None, 'quebras': [], 'edicoes': [
        {'elemento': icone, 'acao': 'alinhar_texto', 'alinhamento': 'centro'}]})
    assert r['recusas'] == [{'elemento': icone, 'acao': 'alinhar_texto', 'texto': edicao.TEXTO_SEM_UM_TEXTO_PARA_ALINHAR}]
    assert edicao.hash_dos_layouts(r) == edicao.hash_dos_layouts(sem)
