# -*- coding: utf-8 -*-
"""Oraculo de compatibilidade do item 7 (achatar e esticar, decisao 222; spec do item 7, secao 6).

medir() mede, so com material sintetico gerado na hora, o que o job, o rascunho e o briefing sem esticar dao hoje:
  1. a derivacao em memoria da familia confirmada do packshot (test_tela_grupo._derivar) com quatro listas de edicoes
     (nenhuma; escalar do grupo 0,8 com fx 0,5 e fy 1; mover de um elemento; escalar de um elemento 1,55): de cada
     formato, a impressao_formato e o sha256 do JSON canonico;
  2. a previa da tela no job sintetico do packshot (job_grupo) com as mesmas listas: edicao.hash_dos_layouts;
  3. o palco do estado da tela (tela.estado.montar) do mesmo job: o sha de cada previa e do palco do KV;
  4. os limites do tamanho: escala_fora e escalas em todos os casos de test_tela_escala e de test_tela_revisao_d2,
     com o par forjado 1e308 e 1e-308;
  5. a copia entre familias (fixtures de test_copia_entre_familias): edicoes_da_copia (a lista exata) e
     conferir_copia;
  6. o render do formato h1 do job sintetico: o sha das entradas e do formato do contrato (render.derivado.montar) e
     o sha256 do master PNG, pelo caminho dos testes de render (o console do DA simulado no job sintetico).
Devolve um dict plano {chave: valor} que passa por JSON sem perda (test_item7_compat compara chave a chave com
sinteticos/oraculo-item7.json, gravado no HEAD 44ecb2d, 0.19.7).

O que fica fixo ou fora da medida (sem isso, hashes mudam sem regressao):
  - a versao do motor: '0.19.7' em vapt.__version__ e em todo modulo vapt ja importado que tem __version__, durante a
    medida (a derivacao a grava em motor_versao e, por ela, na impressao do formato); no fim, a versao de verdade
    volta;
  - o job_id do job sintetico: vapt.job.nucleo.uuid trocado por um que da sempre o mesmo hex, so na criacao;
  - da derivacao, antes do sha: o carimbo (render.derivado._sem_carimbo), motor_versao, job_id, laudo_sha256 e
    impressao_formato (a impressao e medida a parte, com a versao e o id fixos);
  - do contrato do render: so entradas e formato (a origem leva hora, versao e impressao).

Uso fora do pytest:
  python oraculo_item7.py                 imprime medir() em JSON
  python oraculo_item7.py --gravar        regrava sinteticos/oraculo-item7.json (PROIBIDO depois do passo 0: so a
                                          partir de um git worktree do 44ecb2d; veja test_item7_compat.py)
  python oraculo_item7.py --job <pasta>   so hashes (nunca conteudo) de um job real, para o Duda comparar antes e
                                          depois de atualizar o Vapt. Usa as mesmas leituras da tela ao abrir o job
                                          (tela.estado.montar) e a derivacao em memoria; nao deriva em arquivo, nao
                                          renderiza e nao grava rascunho. O Claude nao roda isso em pasta de job.
"""
import contextlib
import hashlib
import json
import sys
import tempfile
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ARQUIVO = PASTA / 'sinteticos' / 'oraculo-item7.json'
VERSAO_FIXA = '0.19.7'
JOB_ID_FIXO = '7e57' * 8  # numero-neutro: hex de 32 digitos do job sintetico do oraculo
CAMPOS_FORA_DA_DERIVACAO = ('motor_versao', 'job_id', 'laudo_sha256', 'impressao_formato')
CAMPOS_DO_CONTRATO = ('entradas', 'formato')


# ------------------------------------------------------------------ o que fica fixo
def _sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(',', ':'))
                          .encode('utf-8')).hexdigest()


def _sha_bytes(dados):
    return hashlib.sha256(dados).hexdigest()


def _modulos_vapt():
    return [m for n, m in list(sys.modules.items()) if m is not None and (n == 'vapt' or n.startswith('vapt.'))
            and hasattr(m, '__version__')]


@contextlib.contextmanager
def versao_fixa(versao=VERSAO_FIXA):
    """vapt.__version__ e o __version__ de todo modulo vapt ja importado ficam em versao; o modulo importado durante o
    bloco le a do pacote (ja fixa). No fim, todos voltam a versao de verdade."""
    import vapt
    real = vapt.__version__

    def fixar(v):
        vapt.__version__ = v
        for m in _modulos_vapt():
            m.__version__ = v
    fixar(versao)
    try:
        yield
    finally:
        fixar(real)


class _UuidFixo(object):
    class _U(object):
        hex = JOB_ID_FIXO

    @classmethod
    def uuid4(cls):
        return cls._U()


@contextlib.contextmanager
def job_id_fixo():
    from vapt.job import nucleo
    real = nucleo.uuid
    nucleo.uuid = _UuidFixo
    try:
        yield
    finally:
        nucleo.uuid = real


def _derivacao_estavel(d):
    from vapt.render import derivado
    d = derivado._sem_carimbo(d)
    return {k: v for k, v in d.items() if k not in CAMPOS_FORA_DA_DERIVACAO}


def _contrato_estavel(contrato):
    return {k: contrato.get(k) for k in CAMPOS_DO_CONTRATO}


# ------------------------------------------------------------------ as listas de edicoes
def _listas(grupo, um, outro):
    """As quatro listas da secao 6 (1 e 2). grupo: [garrafa, copo, circulo]; um: o elemento que anda; outro: o que
    escala a 1,55."""
    return {
        'vazia': [],
        'escalar_grupo': [{'elemento': grupo[0], 'elementos': list(grupo), 'acao': 'escalar', 'fator': 0.8,
                           'fx': 0.5, 'fy': 1.0}],
        'mover_um': [{'elemento': um, 'acao': 'mover', 'dx': -0.05, 'dy': 0.02}],
        'escalar_um': [{'elemento': outro, 'acao': 'escalar', 'fator': 1.55}],
    }


# ------------------------------------------------------------------ 1. a derivacao em memoria
def _medir_derivacao(saida):
    import test_tela_grupo as tg
    listas = _listas(tg.GRUPO, 'el%d' % tg.GARRAFA, 'el%d' % tg.CIRCULO)
    for nome, eds in sorted(listas.items()):
        fs = tg._derivar(eds)
        for fid in sorted(fs):
            d = fs[fid]
            chave = 'derivacao/%s/%s' % (nome, fid)
            saida[chave + '/situacao'] = d['situacao']
            saida[chave + '/impressao'] = d.get('impressao_formato')
            saida[chave + '/sha'] = _sha(_derivacao_estavel(d))


# ------------------------------------------------------------------ 2, 3 e 6: o job sintetico do packshot
def _criar_job(base):
    """O job_grupo de test_tela_grupo, numa pasta temporaria, com o job_id fixo."""
    import test_derivacao_apoio as ap
    import test_fontes_apoio as fap
    import test_tela_grupo as tg
    from vapt import contratos
    from vapt.briefing import modelo as mb
    from vapt.job import nucleo
    from vapt.render import autoteste
    fontes = base / 'origem-fontes'
    fap.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    with job_id_fixo():
        nucleo.criar(job, tg._psd_packshot(base / 'origem' / 'kv.psd', autoteste.NOME_PS), 'c', fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    n = tg.NOMES
    funcoes = {ids[n['fundo']]: 'fundo', ids[n['titulo']]: 'titulo', ids[n['circulo']]: 'grafismo',
               ids[n['garrafa']]: 'sujeito', ids[n['copo']]: 'sujeito'}
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h) for i, w, h in tg.HORIZONTAIS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    grupo = ['el%d' % ids[n[k]] for k in ('garrafa', 'copo', 'circulo')]
    return job, grupo


def _medir_tela(saida, job, grupo):
    from vapt.tela import edicao
    from vapt.tela import estado as te
    conteudo = te.montar(job)
    for fid in sorted(conteudo['previas']):
        saida['palco/previa/%s' % fid] = _sha(conteudo['previas'][fid])
    saida['palco/kv'] = _sha(conteudo['estado']['funcoes']['palco_kv'])
    gid = next(g for g, f in conteudo['familias'].items() if 'h1' in f['formatos'])
    listas = _listas(grupo, grupo[0], grupo[2])
    for nome, eds in sorted(listas.items()):
        previa = conteudo['editar']({'familia': gid, 'versao': None, 'edicoes': eds})
        if previa is None:
            saida['previa/%s' % nome] = None
            continue
        for fid, h in sorted(edicao.hash_dos_layouts(previa).items()):
            saida['previa/%s/%s' % (nome, fid)] = h


def _medir_render(saida, job, formato='h1'):
    from vapt import contratos
    from vapt import humano
    from vapt.derivacao import nucleo as nd
    from vapt.render import derivado
    from vapt.render import execucao
    nd.derivar(job)
    d = contratos.ler(job / nd.PASTA / ('%s.json' % formato), nd.ESQUEMA)
    saida['render/%s/derivacao/sha' % formato] = _sha(_derivacao_estavel(d))
    contrato, bloqueios, confirmar = derivado.montar(job, formato)
    saida['render/%s/bloqueios' % formato] = sorted(b['codigo'] for b in bloqueios)
    saida['render/%s/confirmar' % formato] = sorted(c['codigo'] for c in confirmar)
    if contrato is None:
        return
    saida['render/%s/contrato/sha' % formato] = _sha(_contrato_estavel(contrato))
    # o caminho dos testes de render (conftest.pessoa): so a conferencia do console do DA fica simulada, no job
    # sintetico desta medida
    original = humano.console_interativo
    humano.console_interativo = lambda: (True, None)
    try:
        disparo = humano.exigir('render')
    finally:
        humano.console_interativo = original
    execucao.renderizar(job, disparo=disparo, formato=formato, aceites=tuple(c['codigo'] for c in confirmar))
    saida['render/%s/master/sha' % formato] = _sha_bytes((job / 'render' / formato / 'master.png').read_bytes())


# ------------------------------------------------------------------ 4. os limites do tamanho
def _escalar(fator, *ids, **kw):
    e = {'elemento': ids[0], 'acao': 'escalar', 'fator': fator}
    if len(ids) > 1:
        e['elementos'] = list(ids)
    e.update(kw)
    return e


def _casos_da_escala():
    """[(nome, edicoes, antes)]: os casos de test_tela_escala (o parametrizado, as velhas e o teste das escalas) e de
    test_tela_revisao_d2 (os pares forjados e o caminho da tela)."""
    alvo = 1.55  # numero-neutro: os 155% do criterio de pronto (test_tela_escala.ALVO)
    param = [
        [_escalar(alvo, 'a')], [_escalar(10.0, 'a')], [_escalar(4.5, 'a')], [_escalar(0.25, 'a')],
        [_escalar(10.01, 'a')], [_escalar(0.2, 'a')], [_escalar(5.0, 'a'), _escalar(2.0, 'a')],
        [_escalar(5.0, 'a'), _escalar(2.1, 'a', 'b')], [_escalar(0.5, 'a', 'b'), _escalar(0.5, 'a')],
        [_escalar(0.5, 'a', 'b'), _escalar(0.4, 'b', 'a')], [_escalar(0.3, 'a'), _escalar(0.833333, 'a')],
        [_escalar(10.0, 'a'), _escalar(1.000001, 'a')],
    ]
    casos = [('param/%02d' % i, eds, None) for i, eds in enumerate(param)]
    casos.append(('escalas', [_escalar(1.5, 'a'), {'elemento': 'a', 'acao': 'mover', 'dx': 0.1, 'dy': 0.0},
                              _escalar(0.5, 'b', 'a', 'c'), {'elemento': 'c', 'acao': 'texto', 'texto': 'X'},
                              {'elemento': 'b', 'acao': 'alinhar', 'alvo': 'topo', 'referencia': 'margem'},
                              {'elemento': 'c', 'acao': 'apagar'}], None))
    velhas = [_escalar(0.45, 'a', fx=0, fy=1), _escalar(0.45, 'a', fx=0, fy=1)]
    casos += [('velhas/so', velhas, None), ('velhas/antes', velhas, velhas),
              ('velhas/mover', velhas + [{'elemento': 'a', 'acao': 'mover', 'dx': 0.01, 'dy': 0}], velhas),
              ('velhas/conserto', velhas + [_escalar(0.3 / 0.2025, 'a')], velhas),
              ('velhas/1.1', velhas + [_escalar(1.1, 'a')], velhas),
              ('velhas/0.9a', velhas + [_escalar(0.9, 'a')], velhas),
              ('velhas/0.9b', velhas + [_escalar(0.9, 'b')], velhas),
              ('velhas/0.2b', velhas + [_escalar(0.2, 'b')], velhas),
              ('caminho', [_escalar(0.2, 'a'), _escalar(2.0, 'a')], None)]
    for nome, par in (('infinito', (1e308, 1e-308)), ('some', (1e-200, 1e200)), ('some_primeiro', (1e-308, 1e308))):
        eds = [_escalar(par[0], 'a'), _escalar(par[1], 'a')]
        casos += [('forjado/%s' % nome, eds, None), ('forjado/%s/antes' % nome, eds, eds)]
    sem_fx = [_escalar(0.45, 'a'), _escalar(0.45, 'a')]
    casos += [('d2/velhas', sem_fx, sem_fx), ('d2/conserto', sem_fx + [_escalar(2.0, 'a')], sem_fx)]
    return casos


def _medir_escala(saida):
    from vapt.tela import edicao
    for nome, eds, antes in _casos_da_escala():
        saida['escala/%s/fora' % nome] = edicao.escala_fora(eds, antes)
        saida['escala/%s/escalas' % nome] = {k: v for k, v in sorted(edicao.escalas(eds).items())}


# ------------------------------------------------------------------ 5. a copia entre familias
def _medir_copia(saida):
    import test_copia_entre_familias as tcf
    import test_galeria_generalidade as tgg
    from vapt.tela import edicao
    em_pe = tcf._kv(tgg.kv_b(), tcf.VERTICAIS)
    for de, para in (('v1080x1350', 'v1080x1920'), ('v1080x1920', 'v1080x1350'), ('v1080x1350', 'v2160x3840'),
                     ('v2160x3840', 'v1080x1350')):
        _o, lay_t, eds, lay_d = tcf._copiar(em_pe, de, para, tcf.EDICOES_O)
        chave = 'copia/em_pe/%s/%s' % (de, para)
        saida[chave + '/edicoes'] = eds
        saida[chave + '/conferir'] = edicao.conferir_copia(lay_t, lay_d)
    deitado = tcf._kv(tgg.kv_a(), tcf.VERTICAIS)
    for de, para in (('v1080x1350', 'v1080x1920'), ('v1080x1920', 'v1080x1350')):
        for fundo_o, fundo_d, eds_o in ((True, False, tcf.EDICOES_O[:1]), (False, True, [])):
            _o, lay_t, eds, lay_d = tcf._copiar(deitado, de, para, eds_o, fundo_o=fundo_o, fundo_d=fundo_d)
            chave = 'copia/deitado/%s/%s/%s' % (de, para, 'fundo' if fundo_o else 'banda')
            saida[chave + '/edicoes'] = eds
            saida[chave + '/conferir'] = edicao.conferir_copia(lay_t, lay_d)


# ------------------------------------------------------------------ a medida
def medir():
    """O dict plano {chave: valor} da secao 6 da spec do item 7, ja passado por JSON (o que se grava e o que se
    compara sao a mesma coisa)."""
    saida = {}
    # os modulos que a medida usa entram antes de fixar a versao: o __version__ de cada um fica fixo
    import test_tela_grupo  # noqa: F401
    from vapt.derivacao import nucleo, proposta  # noqa: F401
    from vapt.render import derivado, execucao  # noqa: F401
    from vapt.tela import edicao, estado  # noqa: F401
    with versao_fixa():
        _medir_derivacao(saida)
        _medir_escala(saida)
        _medir_copia(saida)
        with tempfile.TemporaryDirectory(prefix='oraculo-item7-') as tmp:
            job, grupo = _criar_job(Path(tmp))
            _medir_tela(saida, job, grupo)
            _medir_render(saida, job)
    return json.loads(json.dumps(saida, sort_keys=True))


# ------------------------------------------------------------------ o job real (so hashes)
def medir_job(pasta):
    """So hashes de um job real (nunca conteudo): a derivacao em memoria (impressao e sha de cada formato), a
    derivacao gravada (impressao), o palco de cada previa da tela, a previa de cada familia com as edicoes do rascunho
    (hash_dos_layouts), o contrato do render (sha das entradas e do formato) e o master PNG gravado de cada formato.
    O que falha sai como o nome do erro."""
    from vapt import contratos
    from vapt.derivacao import formatos as mf
    from vapt.derivacao import nucleo as nd
    from vapt.render import derivado
    from vapt.tela import edicao
    from vapt.tela import estado as te
    from vapt.tela import rascunho as tr
    pasta = Path(pasta).resolve()
    saida = {}

    def erro(chave, e):
        saida[chave] = 'erro:%s' % type(e).__name__

    with versao_fixa():
        try:
            ctx = nd.preparar(pasta)
            specs, arq = mf.specs_do_job(pasta)
            r = nd.derivar_em_memoria(ctx, specs=specs, arquivo_specs=arq, params=mf.parametros(pasta, ctx['briefing']))
            for fid, d in sorted(r['formatos'].items()):
                saida['derivacao/%s/situacao' % fid] = d['situacao']
                saida['derivacao/%s/impressao' % fid] = d.get('impressao_formato')
                saida['derivacao/%s/sha' % fid] = _sha(_derivacao_estavel(d))
        except Exception as e:  # noqa: BLE001 - so o nome do erro sai
            erro('derivacao', e)
        for arq_d in sorted((pasta / nd.PASTA).glob('*.json')) if (pasta / nd.PASTA).is_dir() else []:
            fid = arq_d.stem
            try:
                d = contratos.ler(arq_d, nd.ESQUEMA)
            except Exception as e:  # noqa: BLE001
                erro('gravada/%s' % fid, e)
                continue
            saida['gravada/%s/impressao' % fid] = d.get('impressao_formato')
            try:
                contrato, bloqueios, _c = derivado.montar(pasta, fid)
                saida['render/%s/bloqueios' % fid] = sorted(b['codigo'] for b in bloqueios)
                if contrato is not None:
                    saida['render/%s/contrato/sha' % fid] = _sha(_contrato_estavel(contrato))
            except Exception as e:  # noqa: BLE001
                erro('render/%s' % fid, e)
            master = pasta / 'render' / fid / 'master.png'
            if master.is_file():
                saida['render/%s/master/sha' % fid] = _sha_bytes(master.read_bytes())
        try:
            conteudo = te.montar(pasta)
            for fid in sorted(conteudo['previas']):
                saida['palco/previa/%s' % fid] = _sha(conteudo['previas'][fid])
            dados, _outro = tr.ler(pasta, tr.laudo_sha256(pasta))
            for gid, fam in sorted(((dados or {}).get('familias') or {}).items()):
                if gid not in conteudo['familias']:
                    continue
                previa = conteudo['editar']({'familia': gid, 'versao': fam.get('versao'),
                                             'edicoes': fam.get('edicoes') or []})
                if previa is None:
                    saida['previa/%s' % gid] = None
                    continue
                for fid, h in sorted(edicao.hash_dos_layouts(previa).items()):
                    saida['previa/%s/%s' % (gid, fid)] = h
        except Exception as e:  # noqa: BLE001
            erro('tela', e)
    return saida


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ['--job'] and len(argv) == 2:
        print(json.dumps(medir_job(argv[1]), sort_keys=True, indent=1, ensure_ascii=True))
        return 0
    if argv == ['--gravar']:
        ARQUIVO.write_text(json.dumps(medir(), sort_keys=True, indent=1, ensure_ascii=True) + '\n', encoding='utf-8')
        print(str(ARQUIVO))
        return 0
    if argv:
        print('uso: oraculo_item7.py [--gravar | --job <pasta>]', file=sys.stderr)
        return 2
    print(json.dumps(medir(), sort_keys=True, indent=1, ensure_ascii=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())
