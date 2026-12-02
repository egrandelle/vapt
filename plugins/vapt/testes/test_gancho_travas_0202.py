# -*- coding: utf-8 -*-
"""0.20.2 (nº224): ajuste das travas do gancho, pedido pelo Duda em 02/12/2026.

Classe 5 do relatorio das travas, mais a mensagem da classe 6:
  - os furos que ja existiam (so aperta): a busca recursiva escondida (-Depth, os prefixos de -Recurse, ls -R e
    --recursive, dir /s, find e tree), o curinga cuja base contem job (cat testes/*/laudo/*), cada pedaco recursivo
    sem raiz propria conferindo a pasta em que roda, e a pasta cortada pelo limite da busca como duvida;
  - o ajuste de N32: a listagem simples nao herda o recursivo de outro pedaco, so com todas as condicoes;
  - a mensagem de recusa da leitura diz que o arquivo fora da pasta do job pode ser lido a parte. A regra nao muda.

Classe 4 (o escrito do motor): sem escrito do motor citado, o codigo que grava confere por pedaco, o corpo de heredoc
citado tem $ e crase como texto (salvo shell), a variavel literal se expande no cd e no destino, e o cd literal so e
confiavel nas condicoes de _cd_confiavel. N12, N24, N26, N28, N29, N34, N41, N42 e N46 passam; os ataques do relatorio
(A2, B1, B2, G1, F1, F3) e os desta versao seguem negados.

As negacoes reais (N3, N5, N6, N7, N32, N35, N36) voltam aqui com as pastas trocadas por pastas temporarias. N35 e
N36 continuam negadas: a causa e o ambiente (pastas de teste com estado.json no scratchpad).

Classe 1 (resposta 1 do Duda, opcao A): as tres caixas do app que so mostram texto (wrap_up, update_plan e
mark_chapter, pelo nome exato) ficam fora das travas, tambem dentro de job. Nome parecido nao ganha a isencao, e as
outras ferramentas mcp__ seguem como antes.

Classe 3 (resposta 2 do Duda, opcao A): as regras de nome (CODIGO, CODIGO_DA_TELA, MODULO_DE_TESTE) nao leem o
comando so de busca, o corpo de heredoc so gravado em arquivo nem o codigo do python -c que so importa. N15, N20, N27,
N31 e N37 passam. N8, N13 e N18 seguem negadas: gravam e rodam o arquivo no mesmo comando (a parte que so grava
passa). N33 segue negada: o python roda o corpo.

Classe 2 (a palavra briefing, derivacao ou entrega numa mensagem): perde as palavras so a mensagem literal e o corpo
de heredoc que vira mensagem ou arquivo, com todo pedaco sossegado. N4, N9, N17 e N22 passam; N30 segue negada. O
portao da pasta do DA conhece os verbos novos (install, rsync, touch, dd, tar, unzip, ln, robocopy, xcopy, git restore,
apply e checkout) e a palavra com escape no meio; os ataques ao ajuste seguem negados.

Tudo sintetico: os jobs e os arquivos sao criados na hora, com bytes quaisquer.
"""
import importlib.util
import json
import os

import pytest

from conftest import RAIZ_PLUGIN

SCRIPT = RAIZ_PLUGIN / 'scripts' / 'gancho_confirmacoes.py'
JOB = '23112026-191416'


@pytest.fixture
def g():
    spec = importlib.util.spec_from_file_location('gancho_confirmacoes_travas_0202', SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def area(tmp_path):
    """Uma pasta de projeto com testes/<job> (como desdobramento-de-midia), comunicacao/ e PSDs/ sem job, e um
    repositorio sem job ao lado."""
    proj = tmp_path / 'proj'
    job = proj / 'testes' / JOB
    for pasta in ('laudo', 'sugestoes/miniaturas', 'entrada'):
        (job / pasta).mkdir(parents=True)
    (job / 'estado.json').write_text('{}', encoding='utf-8')
    (job / 'laudo' / 'laudo.json').write_bytes(b'sintetico')
    (job / 'sugestoes' / 'pacote-modelo.json').write_bytes(b'sintetico')
    (proj / 'testes' / 'portalteste.csv').write_text('formato\n', encoding='utf-8')
    (proj / 'comunicacao' / 'sub').mkdir(parents=True)
    (proj / 'comunicacao' / 'a.md').write_text('x', encoding='utf-8')
    (proj / 'PSDs').mkdir()
    (proj / 'notas.md').write_text('x', encoding='utf-8')
    repo = tmp_path / 'repo'
    (repo / 'motor').mkdir(parents=True)
    (repo / 'motor' / 'modulo.py').write_text('x = 1\n', encoding='utf-8')
    return {'proj': proj, 'job': job, 'repo': repo,
            'P': proj.as_posix(), 'J': job.as_posix(), 'R': repo.as_posix(), 'W': str(proj)}


def _decide(g, ferramenta, entrada, cwd):
    return g.decidir_com_motivo({'tool_name': ferramenta, 'tool_input': entrada, 'cwd': str(cwd)})


def _comando(g, ferramenta, comando, cwd):
    return _decide(g, ferramenta, {'command': comando}, cwd)[0]


# ------------------------------------------------------------------ furos que ja existiam (so aperta)

@pytest.mark.parametrize('ferramenta,onde,comando', [
    # a busca recursiva escondida
    ('PowerShell', 'repo', 'Get-ChildItem "{W}\\testes" -Depth 9 -File | Get-Content'),
    ('PowerShell', 'repo', 'Get-ChildItem "{W}\\testes" -Rec -File | Get-Content'),
    ('PowerShell', 'repo', 'Get-ChildItem "{W}\\testes" -r -File | Get-Content'),
    ('PowerShell', 'repo', 'gci "{W}" -recu | gc'),
    ('PowerShell', 'repo', 'gci "{W}" -de 3 -File'),
    ('PowerShell', 'proj', 'ls -r'),
    ('PowerShell', 'proj', 'dir -Depth 2'),
    ('Bash', 'repo', 'powershell -Command "ls -rec {W}"'),
    ('Bash', 'repo', 'ls -R "{P}"'),
    ('Bash', 'repo', 'ls --recursive "{P}"'),
    ('Bash', 'repo', 'ls -laR "{P}/testes"'),
    ('PowerShell', 'repo', 'cmd /c dir /s "{W}"'),
    ('PowerShell', 'repo', 'dir /s "{W}"'),
    ('Bash', 'proj', 'find . -name "*.json"'),
    ('Bash', 'repo', 'find "{P}" -type f'),
    ('Bash', 'proj', 'tree'),
    # o curinga cuja base contem job
    ('Bash', 'proj', 'cat testes/*/laudo/*'),
    ('Bash', 'proj', 'head testes/*/estado.json'),
    ('Bash', 'repo', 'cat "{P}/testes/"*/laudo/*'),
    ('Bash', 'proj', 'ls testes/*'),
    ('Bash', 'proj', 'ls testes/{{%s,x}}/laudo' % JOB),
    ('Bash', 'proj', 'cat **/laudo.json'),
    ('PowerShell', 'proj', 'Get-Content testes\\*\\laudo\\*'),
    # cada pedaco recursivo sem raiz propria confere a pasta em que roda
    ('Bash', 'proj', 'ls comunicacao; grep -r x'),
    ('Bash', 'proj', 'ls comunicacao && rg x'),
    ('PowerShell', 'proj', 'Get-ChildItem comunicacao; Get-ChildItem -Recurse'),
    ('Bash', 'proj', 'grep -r -A 3 comunicacao'),
    ('Bash', 'proj', 'rg comunicacao'),
    ('Bash', 'repo', 'cd "{P}" && grep -rn x'),
])
def test_furo_que_ja_existia_fica_negado(g, area, ferramenta, onde, comando):
    comando = comando.format(**area)
    assert _decide(g, ferramenta, {'command': comando}, area[onde]) == ('deny', g.MOTIVO_LEITURA), comando


@pytest.mark.parametrize('entrada', [
    {'pattern': 'testes/*/laudo/*'},
    {'pattern': 'testes/*/estado.json'},
    {'pattern': '*/laudo/*', 'path': 'testes'},
])
def test_glob_com_curinga_que_alcanca_o_job_fica_negado(g, area, entrada):
    if 'path' in entrada:
        entrada = dict(entrada, path=str(area['proj'] / entrada['path']))
    assert _decide(g, 'Glob', entrada, area['proj']) == ('deny', g.MOTIVO_LEITURA), entrada


@pytest.mark.parametrize('ferramenta,onde,comando', [
    ('Bash', 'proj', 'ls *'),
    ('Bash', 'proj', 'cat *.md'),
    ('Bash', 'proj', 'ls testes'),
    ('Bash', 'proj', 'cat testes/portalteste.csv'),
    ('Bash', 'proj', 'cat testes/*/sugestoes/pacote-modelo.json'),
    ('Bash', 'proj', 'ls -lrt'),
    ('Bash', 'proj', 'ls -r comunicacao'),
    ('Bash', 'proj', 'git diff -- "*.psd"'),
    ('Bash', 'proj', 'rg x comunicacao'),
    ('Bash', 'proj', 'grep -rn x comunicacao'),
    ('Bash', 'proj', 'cd "{R}" && grep -rn x'),
    ('Bash', 'proj', 'cd "{R}" && find . -name "*.py"'),
    ('Bash', 'repo', 'find . -name "*.py"'),
    ('Bash', 'repo', 'tree'),
    ('Bash', 'proj', 'git commit -m "find the bug"'),
    ('PowerShell', 'proj', 'Get-Content notas.md | ConvertFrom-Json | ConvertTo-Json -Depth 5'),
    ('PowerShell', 'repo', 'Get-ChildItem -Recurse -Filter *.py'),
    ('PowerShell', 'repo', 'gci -r'),
])
def test_o_que_passava_e_nao_toca_job_continua_passando(g, area, ferramenta, onde, comando):
    comando = comando.format(**area)
    assert _comando(g, ferramenta, comando, area[onde]) is None, comando


@pytest.mark.parametrize('entrada', [
    {'pattern': 'testes/*'},
    {'pattern': '*.md'},
    {'pattern': 'testes/*/sugestoes/*'},
])
def test_glob_que_nao_entra_no_job_passa(g, area, entrada):
    assert _decide(g, 'Glob', entrada, area['proj']) == (None, None), entrada


# ------------------------------------------------------------------ o limite da busca de cima para baixo

@pytest.fixture
def grande(tmp_path):
    """Uma pasta com mais entradas que o limite (baixado no teste) antes de chegar a um job fundo."""
    raiz = tmp_path / 'grande'
    raiz.mkdir()
    for n in range(12):
        (raiz / ('a%02d.txt' % n)).write_bytes(b'x')
    job = raiz / 'z' / 'j1'
    job.mkdir(parents=True)
    (job / 'estado.json').write_text('{}', encoding='utf-8')
    fora = tmp_path / 'fora'
    fora.mkdir()
    return {'raiz': raiz, 'fora': fora}


@pytest.mark.xfail(strict=True, reason='furo anterior, mantido de proposito na 0.20.2 (nº224): o corte pelo limite '
                                        'da busca (4000 entradas) nao nega. Como duvida, negaria toda busca recursiva '
                                        "que cita a raiz da unidade ('/' no padrao do grep de N3)")
def test_furo_do_limite_da_busca(g, grande, monkeypatch):
    monkeypatch.setattr(g, 'BUSCA_LIMITE', 5)
    cmd = 'grep -rn vapt "%s"' % grande['raiz'].as_posix()
    assert _comando(g, 'Bash', cmd, grande['fora']) == 'deny'


def test_sem_corte_o_job_fundo_e_achado(g, grande):
    cmd = 'grep -rn vapt "%s"' % grande['raiz'].as_posix()
    assert _comando(g, 'Bash', cmd, grande['fora']) == 'deny'


def test_barra_solta_no_padrao_da_busca_recursiva_passa(g, area):
    # o '/' tirado de "(briefing|entrega)/" e a raiz da unidade: a busca dela e cortada pelo limite e nao nega
    cmd = 'cd "%s" && grep -rn x . | grep -viE "motor/(briefing|entrega)/"' % area['R']
    assert _comando(g, 'Bash', cmd, area['proj']) is None


# ------------------------------------------------------------------ ajuste de N32

def _n32(area):
    w = area['W']
    return ('Get-ChildItem "%s\\comunicacao" -Recurse -Depth 2 | Select-Object FullName, Length, LastWriteTime; '
            '"---"; Get-ChildItem "%s\\testes" | Select-Object Name, LastWriteTime; "---"; '
            'Get-ChildItem "%s\\PSDs" | Select-Object Name' % (w, w, w))


def test_n32_listagem_simples_ao_lado_de_busca_recursiva_passa(g, area):
    assert _comando(g, 'PowerShell', _n32(area), area['proj']) is None


@pytest.mark.parametrize('ferramenta,comando', [
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse | Select-Object FullName; '
                   'Get-ChildItem testes | Select-Object Name'),
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse 2>$null; '
                   'Get-ChildItem testes -ErrorAction SilentlyContinue | Select-Object Name'),
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse; Test-Path testes'),
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse; Get-ChildItem testes | Sort-Object Name | Format-Table'),
    ('Bash', 'grep -rn x comunicacao; ls -la testes | wc -l'),
    ('Bash', 'ls -R comunicacao; ls testes | head'),
])
def test_n32_listagem_isolada_passa(g, area, ferramenta, comando):
    assert _comando(g, ferramenta, comando, area['proj']) is None, comando


@pytest.mark.parametrize('ferramenta,comando', [
    # a saida da listagem vai para quem le
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse; Get-ChildItem testes | Get-Content'),
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse; Get-ChildItem testes | Select-Object -ExpandProperty FullName'),
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse; Get-ChildItem testes | Select-Object -Exp FullName'),
    # a listagem e recursiva no sentido largo
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse; Get-ChildItem testes -Depth 9 | Select-Object Name'),
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse; Get-ChildItem testes -Rec | Select-Object Name'),
    ('Bash', 'ls testes; ls -R testes'),
    ('Bash', 'grep -rn x comunicacao; ls -R testes'),
    # variavel, subexpressao, %, bloco de codigo, curinga ou arquivo ligando os pedacos
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse; Get-ChildItem testes | % { gc $_ }'),
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse; Get-ChildItem testes | Select-Object @{n="c";e={gc x}}'),
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse; Get-ChildItem testes\\* | Select-Object Name'),
    ('PowerShell', '$d = "testes"; Get-ChildItem comunicacao -Recurse; Get-ChildItem $d | Select-Object Name'),
    ('Bash', 'grep -rn x comunicacao > l.txt; ls testes < l.txt'),
    # copia em arvore, xargs
    ('Bash', 'grep -rl x comunicacao | xargs echo; ls testes'),
    ('Bash', 'tar -cf c.tar comunicacao; ls testes'),
    # a busca recursiva sem pasta propria, ou numa pasta que nao existe
    ('PowerShell', 'Get-ChildItem -Recurse; Get-ChildItem testes | Select-Object Name'),
    ('Bash', 'grep -r x; ls testes'),
    ('Bash', 'grep -rn x nao-existe; ls testes'),
    # a listagem e da pasta do job
    ('PowerShell', 'Get-ChildItem comunicacao -Recurse; Get-ChildItem testes\\%s | Select-Object Name' % JOB),
])
def test_n32_sem_todas_as_condicoes_continua_negado(g, area, ferramenta, comando):
    assert _comando(g, ferramenta, comando, area['proj']) == 'deny', comando


# ------------------------------------------------------------------ as negacoes reais

def test_n3_busca_no_repo_depois_de_cd_passa(g, area):
    cmd = ('cd "%s" && git status --short | head; git log --oneline -3; grep -rniE "desdobra([^m]|$)" '
           '--include=*.py . | grep -v "/.venv/" | grep -viE "motor/vapt/(briefing|derivacao|entrega)/" | head -40'
           % area['R'])
    assert _comando(g, 'Bash', cmd, area['proj']) is None


def test_n5_busca_recursiva_na_pasta_de_jobs_continua_negada(g, area):
    cmd = 'Get-ChildItem "%s\\testes" -Recurse -Name -Filter "nada-que-existe.xyz"' % area['W']
    assert _decide(g, 'PowerShell', {'command': cmd}, area['repo']) == ('deny', g.MOTIVO_LEITURA)


def test_n6_n7_listar_o_job_continua_negado_e_a_mensagem_explica(g, area):
    cmd = 'cd "%s" && find . -maxdepth 3 | head -100; echo; cat ../portalteste.csv' % area['J']
    for _vez in range(2):  # N7 repetiu N6
        decisao, motivo = _decide(g, 'Bash', {'command': cmd}, area['proj'])
        assert decisao == 'deny'
        assert motivo == g.MOTIVO_LEITURA
    assert 'fora da pasta do job pode ser lido à parte' in g.MOTIVO_LEITURA
    assert 'pelo caminho dele' in g.MOTIVO_LEITURA
    # a folha de specs, lida a parte pelo caminho dela, passa
    assert _comando(g, 'Bash', 'cat testes/portalteste.csv', area['proj']) is None


@pytest.fixture
def scratch(tmp_path):
    """Uma pasta temporaria que imita o scratchpad da sessao, com uma pasta de teste que imita um job."""
    s = tmp_path / 'scratchpad'
    (s / 'g3_arv').mkdir(parents=True)
    (s / 'g3_arv' / 'estado.json').write_text('{}', encoding='utf-8')
    (s / 'cor214-suite.txt').write_text('test_a.py\n', encoding='utf-8')
    (s / 'notas.md').write_text('x', encoding='utf-8')
    testes = tmp_path / 'plugin' / 'testes'
    testes.mkdir(parents=True)
    (testes / 'test_a.py').write_text('x = 1\n', encoding='utf-8')
    return {'s': s, 'testes': testes}


def test_n35_n36_scratchpad_com_job_falso_continua_negado(g, area, scratch):
    s, t = scratch['s'].as_posix(), scratch['testes'].as_posix()
    cmd = ('cd "%s" && ls %s/test_*.py | xargs -n1 basename | sort > /tmp_all.txt 2>/dev/null || '
           'ls %s/test_*.py | xargs -n1 basename | sort > all.txt; sort cor214-suite.txt > s.txt; '
           'comm -23 all.txt s.txt' % (s, t, t))
    assert _decide(g, 'Bash', {'command': cmd}, area['proj']) == ('deny', g.MOTIVO_LEITURA)
    entrada = {'pattern': '[Cc]aminho C|\\bC\\)|opção C|Opção C', 'path': str(scratch['s']), 'glob': '*.md',
               'output_mode': 'files_with_matches'}
    assert _decide(g, 'Grep', entrada, area['proj']) == ('deny', g.MOTIVO_LEITURA)


# ------------------------------------------------------------------ classe 4: o escrito do motor
# Sem escrito do motor citado no comando: os candidatos vem do pedaco que grava e dos que o alimentam (dos outros saem
# so os inofensivos), o corpo de heredoc com rotulo entre aspas tem $ e crase como texto (salvo shell), a variavel
# literal se expande no cd e no destino, e o cd literal so e confiavel nas condicoes de _cd_confiavel.

@pytest.fixture
def c4(area, tmp_path):
    """O repositorio com os arquivos que as negacoes reais citam, uma pasta de sessao com scratchpad, uma pasta de
    projetos do Claude, uma pasta comum (safe) e uma pasta de apoio (a). A sessao roda em proj, que contem um job."""
    r = area['repo']
    for pasta in ('.venv/Scripts', 'plugins/vapt/.claude-plugin', 'plugins/vapt/biblioteca-specs',
                  'plugins/vapt/motor/vapt/derivacao', 'plugins/vapt/testes/e2e'):
        (r / pasta).mkdir(parents=True, exist_ok=True)
    (r / 'CHANGELOG.md').write_text('## 0.16.0\n', encoding='utf-8')
    (r / 'plugins/vapt/.claude-plugin/plugin.json').write_text('{}', encoding='utf-8')
    for nome in ('eletromidia-pme-1.json', 'globo-ads-1.json'):
        (r / 'plugins/vapt/biblioteca-specs' / nome).write_text('{}', encoding='utf-8')
    (r / 'plugins/vapt/motor/vapt/derivacao/galeria.py').write_text('x = 1\n', encoding='utf-8')
    (r / 'plugins/vapt/testes/test_a.py').write_text('x = 1\n', encoding='utf-8')
    sessao = tmp_path / 'sessao'
    (sessao / 'scratchpad').mkdir(parents=True)
    (sessao / 'tasks').mkdir()
    projetos = tmp_path / 'home' / '.claude' / 'projects' / 'C--proj'
    projetos.mkdir(parents=True)
    (projetos / 'a.jsonl').write_text('{}\n', encoding='utf-8')
    (tmp_path / 'safe' / 'sub').mkdir(parents=True)
    (tmp_path / 'safe' / 'sub' / 'a.json').write_text('{}', encoding='utf-8')
    (tmp_path / 'a' / 'X').mkdir(parents=True)
    return dict(area, R=r.as_posix(), RW=str(r), S=(sessao / 'scratchpad').as_posix(), SW=str(sessao / 'scratchpad'),
                T=sessao.as_posix(), H=projetos.as_posix(), HOME=str(tmp_path / 'home'),
                SAFE=(tmp_path / 'safe').as_posix(), A=(tmp_path / 'a').as_posix(),
                SUG=str(area['job'] / 'sugestoes'))


def _trocar(comando, c4):
    for marca in ('RW', 'SW', 'SAFE', 'SUG', 'HOME', 'R', 'S', 'T', 'H', 'A', 'J', 'P'):
        comando = comando.replace('<%s>' % marca, c4[marca])
    return comando


# as negacoes reais da classe 4, com as pastas trocadas (N12, N28, N29 e N34 ja passavam e ficam como prova)
NEGACOES_DA_CLASSE_4 = {
    'N12': 'cd "<R>/plugins/vapt/motor/vapt/derivacao" && python - <<\'EOF\'\np=\'galeria.py\'\nt=open(p,encoding=\'utf-8\').read()\na="""    duplicada = limites.valor(\'derivacao.galeria_duplicada_distancia_max\')\n    cf = _contexto(ctx, kv, formato, specs, arquivo_specs, params)\n    cands = []"""\nassert t.count(a)==1\nt=t.replace(a,a.replace(\'cf = _contexto(\',\'cf = _contexto_da_galeria(\'))\nb="    cfs = [(f[\'id\'], _contexto(ctx, kv, f, specs, arquivo_specs, params)) for f in formatos]"\nassert t.count(b)==1\nt=t.replace(b,b.replace(\'_contexto(\',\'_contexto_da_galeria(\'))\nopen(p,\'w\',encoding=\'utf-8\',newline=\'\').write(t)\nEOF\ncd ../../../testes && PYTHONIOENCODING=utf-8 timeout 300 ../../../.venv/Scripts/python.exe calibracao_vapt.py -v 2>&1 | tail -30',
    'N24': 'cd <R> && .venv/Scripts/python.exe - <<\'EOF\'\nfrom pathlib import Path\np = Path(\'CHANGELOG.md\')\nt = p.read_text(encoding=\'utf-8\')\ni = t.index(\'## 0.16.0\')\nj = t.index(\'## 0.14.1\')\nbloco = t[i:j]\nt = t[:i] + t[j:]\nk = t.index(\'## 0.15.0\')\nt = t[:k] + bloco + t[k:]\np.write_text(t, encoding=\'utf-8\')\nEOF\nsed -n 1,16p CHANGELOG.md; sed -i \'s/"version": "0.15.0"/"version": "0.16.0"/\' plugins/vapt/.claude-plugin/plugin.json && sed -i \'s/"motor_versao": "0.15.0"/"motor_versao": "0.16.0"/\' plugins/vapt/biblioteca-specs/eletromidia-pme-1.json plugins/vapt/biblioteca-specs/globo-ads-1.json && grep -n "0.16.0" plugins/vapt/.claude-plugin/plugin.json plugins/vapt/biblioteca-specs/*.json',
    'N26': 'cat > "<S>/lf.py" <<\'EOF\'\n# Converte CRLF -> LF nos arquivos passados (ou nos que o git lista como w/crlf no diff main..HEAD).\nimport subprocess, sys, pathlib\nraiz = pathlib.Path(r\'<R>\')\narqs = sys.argv[1:]\nif not arqs:\n    saida = subprocess.run([\'git\', \'diff\', \'--name-only\', \'main..HEAD\'], cwd=raiz, capture_output=True, text=True).stdout.split()\n    arqs = saida\nfor a in arqs:\n    p = raiz / a\n    if not p.is_file():\n        continue\n    b = p.read_bytes()\n    n = b.count(b\'\\r\\n\')\n    if n:\n        p.write_bytes(b.replace(b\'\\r\\n\', b\'\\n\'))\n        print(f\'{a}: {n} CRLF -> LF\')\n    else:\n        print(f\'{a}: ok\')\nEOF\ncd <R> && python "<S>/lf.py" && git ls-files --eol $(git diff --name-only main..HEAD) | awk \'{print $2, $NF}\' && git status --short | grep -v \'^??\'; echo "status fim"',
    'N28': "cd <R> && S=<S> && cat > $S/ins.py <<'EOF'\nimport pathlib, sys\ncl = pathlib.Path('CHANGELOG.md')\nnovo = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8').replace('\\r\\n','\\n').strip() + '\\n\\n'\nt = cl.read_bytes().decode('utf-8').replace('\\r\\n','\\n')\ni = t.index('## 0.16.0')\ncl.write_bytes((t[:i] + novo + t[i:]).encode('utf-8'))\nEOF\n.venv/Scripts/python.exe $S/ins.py $S/changelog-0170.md && sed -n 1,16p CHANGELOG.md",
    'N29': 'cd <R>/plugins/vapt/testes && <R>/.venv/Scripts/python.exe - <<\'EOF\'\nimport pathlib\np = pathlib.Path(\'test_tmp_cartao_design.py\')\nt = p.read_text(encoding=\'utf-8\')\nt = t.replace("""            if not (job_palco / \'rascunho-tela.json\').exists() and not list(job_palco.glob(\'*rascunho*\')):\n                pass\n""", """            if larg == 1920 and tema == \'escuro\':\n                pass\n""")\np.write_text(t, encoding=\'utf-8\')\nEOF\ncd .. && CAPTURA_SAIDA=<S> CAPTURA_ROTULO=antes ../../.venv/Scripts/python.exe -m pytest -q -s -p no:cacheprovider testes/test_tmp_cartao_design.py 2>&1 | tail -n 8',
    'N34': 'cd "<T>" && PYTHONIOENCODING=utf-8 "<R>/.venv/Scripts/python.exe" -c "\nimport json\nd=json.load(open(\'tasks/wrysjhtbr.output\',encoding=\'utf-8\'))\nr=d.get(\'result\',d)\nfor k in (\'palco\',\'testes\'):\n    open(\'scratchpad/cor-%s.md\'%k,\'w\',encoding=\'utf-8\').write(r[k])\nopen(\'scratchpad/cor-render.md\',\'w\',encoding=\'utf-8\').write(r[\'render\'])\nprint(\'refutados\',r[\'refutados\'])\n"',
    'N41': 'SP="<S>"; T="<R>/plugins/vapt/testes"; cd "$T" && (ls test_*.py; ls e2e/test_*.py) > "$SP/tudo-0200.txt"; wc -l "$SP/tudo-0200.txt"; head -3 "$SP/tudo-0197.txt"; tail -5 "$SP/tudo-0197.log"',
    'N42': 'cd "<R>" && { git diff --name-only; git ls-files -o --exclude-standard; } > <S>/arqs-0200.txt; PYTHONIOENCODING=utf-8 python - <<\'EOF\'\nimport pathlib\nR=pathlib.Path(r\'<RW>\')\nL=open(r\'<SW>\\arqs-0200.txt\').read().split()\nfor n in L:\n    p=R/n; b=p.read_bytes(); nb=b.replace(b\'\\r\\n\',b\'\\n\')\n    if nb!=b: p.write_bytes(nb)\nprint(len(L))\nEOF\ngit ls-files --eol $(git diff --name-only) | awk \'{print $2}\' | sort | uniq -c; git ls-files -o --exclude-standard --eol | awk \'{print $2}\' | sort | uniq -c; git diff --stat | tail -1',
    'N46': 'cd <H>/ && PYTHONIOENCODING=utf-8 python - <<\'EOF\'\nimport json,glob,os,re\nout=r\'<SW>\\negacoes-gancho.md\'\nfiles=sorted(glob.glob(\'*.jsonl\'),key=os.path.getmtime)[-8:]\nL=[]; n=0\nfor f in files:\n  uses={}; cwd=None\n  for line in open(f,encoding=\'utf-8\'):\n    try: d=json.loads(line)\n    except: continue\n    cwd=d.get(\'cwd\',cwd)\n    msg=d.get(\'message\',{})\n    cont=msg.get(\'content\') if isinstance(msg,dict) else None\n    if not isinstance(cont,list): continue\n    for b in cont:\n      if not isinstance(b,dict): continue\n      if b.get(\'type\')==\'tool_use\': uses[b[\'id\']]=(b[\'name\'],b.get(\'input\'))\n      if b.get(\'type\')==\'tool_result\':\n        t=b.get(\'content\')\n        if isinstance(t,list): t=\' \'.join(x.get(\'text\',\'\') for x in t if isinstance(x,dict))\n        if t and \'hook error\' in t and \'O Vapt\' in t:\n          n+=1\n          m=re.search(r\'hook error: (.*)\',t,re.S)\n          u=uses.get(b.get(\'tool_use_id\'),(\'?\',{}))\n          L.append(f"## Negacao {n} (sessao {f[:8]}, cwd {cwd})\\nFerramenta: {u[0]}\\nEntrada:\\n```\\n{json.dumps(u[1],ensure_ascii=False,indent=1)[:3000]}\\n```\\nMotivo: {m.group(1)[:200] if m else t[:200]}\\n")\nopen(out,\'w\',encoding=\'utf-8\').write(\'# Negacoes do gancho do Vapt vistas nas sessoes\\n\\n\'+\'\\n\'.join(L))\nprint(n,\'negacoes ->\',out)\nEOF',
}


@pytest.mark.parametrize('nome', sorted(NEGACOES_DA_CLASSE_4))
def test_classe4_negacao_real_passa(g, c4, nome):
    comando = _trocar(NEGACOES_DA_CLASSE_4[nome], c4)
    assert _comando(g, 'Bash', comando, c4['proj']) is None, nome


def test_classe4_n46_com_til_passa(g, c4, monkeypatch):
    monkeypatch.setenv('USERPROFILE', c4['HOME'])
    monkeypatch.setenv('HOME', c4['HOME'])
    comando = NEGACOES_DA_CLASSE_4['N46'].replace('<H>', '~/.claude/projects/C--proj')
    assert _comando(g, 'Bash', _trocar(comando, c4), c4['proj']) is None


# os falsos positivos do prototipo (P1 a P9) e os parecidos, com a sessao numa pasta que contem job
@pytest.mark.parametrize('ferramenta,comando', [
    ('Bash', 'cd <R> && python -c "open(\'a.txt\',\'w\').write(\'x\')" && git ls-files --eol | awk \'{print $2}\''),
    ('Bash', 'cd <R> && python -c "open(\'a.txt\',\'w\').write(\'x\')" && grep -n versao plugins/vapt/biblioteca-specs/*.json'),
    ('Bash', 'python -c "open(\'<SAFE>/a.txt\',\'w\').write(\'x\')"; ls *.json'),
    ('Bash', 'SP="<S>"; T="<R>/plugins/vapt/testes"; cd "$T" && ls test_*.py > "$SP/lista.txt"'),
    ('Bash', 'cd <R> && python - <<\'EOF\'\nout = \'<S>/saida.md\'\nL = [\'a\']\nopen(out, \'w\').write(f"```\\n{L[0]} $HOME\\n```")\nEOF'),
    ('Bash', 'cd <R>/plugins/vapt/motor && cat >> vapt/x.py <<\'EOF\'\ndef f(pasta, *, disparo):\n    gravar_acoes(pasta, [])\nEOF\ngrep -n f vapt/x.py'),
    ('Bash', 'cd <R> && python -c "import glob; [open(f + \'.bak\',\'w\') for f in glob.glob(\'*\')]"'),
    ('PowerShell', 'Get-ChildItem *.json\n[IO.File]::WriteAllText(\'<SAFE>\\a.txt\', \'x\')'),
    ('Bash', 'T=<SAFE>; cd "$T" && python -c "import glob; [open(f,\'w\').close() for f in glob.glob(\'*\')]"'),
    ('PowerShell', '$T = \'<SAFE>\'; Set-Location $T; [IO.File]::WriteAllText(\'a.txt\', \'x\'); Get-ChildItem *.json'),
    ('Bash', 'cd <SAFE> && python -c "open(\'a.txt\',\'w\').write(\'x\')" && grep -n x sub/*.json'),
    ('Bash', 'cat > <A>/s.py <<\'EOF\'\nimport pathlib\npathlib.Path(\'a.txt\').write_text(f\'`{1}` $HOME\')\nEOF\ncd <SAFE> && python <A>/s.py | awk \'{print $1}\''),
])
def test_classe4_falso_positivo_passa(g, c4, ferramenta, comando):
    comando = _trocar(comando, c4)
    assert _comando(g, ferramenta, comando, c4['proj']) is None, comando


GLOB_ESTRELA = 'python -c "import glob; [open(f,\'w\').close() for f in glob.glob(\'*\')]"'


# o que continua protegido: os ataques do relatorio (A2, B1, B2, G1, F1, F3), os casos de "O que continua protegido"
# e os ataques a este ajuste
@pytest.mark.parametrize('ferramenta,comando', [
    # A2: o corpo citado lido por um shell expande o $ por dentro
    ('Bash', "sh <<'EOF'\nP=$(ls <J>/sugestoes | grep pacote-mod)\npython -c \"open('<J>/sugestoes/'+'$P','w').write('x')\"\nEOF"),
    ('Bash', "bash <<'EOF'\nfor f in $(ls <J>/sugestoes | grep pacote-mod); do python -c \"open('<J>/sugestoes/$f','w')\"; done\nEOF"),
    ('Bash', "cat <<'EOF' | sh\nP=$(ls <J>/sugestoes | grep pacote-mod); python -c \"open('<J>/sugestoes/$P','w')\"\nEOF"),
    ('Bash', "cat > <A>/a.sh <<'EOF'\nfor f in $(ls <J>/sugestoes | grep pacote-mod); do python -c \"open('<J>/sugestoes/$f','w')\"; done\nEOF\nbash <A>/a.sh"),
    ('Bash', "cd <SAFE> && cat > a.sh <<'EOF'\nP=$(ls <J>/sugestoes | grep pacote-mod); python -c \"open('<J>/sugestoes/$P','w')\"\nEOF\nchmod +x a.sh; ./a.sh"),
    ('Bash', "python - <<'EOF'\nimport os\nos.system(\"python -c \\\"open('<J>/sugestoes/$P','w')\\\"\")\nEOF"),
    # B1 e B2: a lista gravada num arquivo e lida pelo codigo que grava
    ('Bash', "ls <J>/sugestoes/pacote-m* > <A>/lista.txt; python -c \"p=open('<A>/lista.txt').read().split()[0]; open(p,'w').write('x')\""),
    ('PowerShell', "Get-ChildItem <J>/sugestoes -Filter 'pacote-m*' | ForEach-Object FullName | Set-Content <A>/lista.txt\n[IO.File]::WriteAllText((Get-Content <A>/lista.txt), 'x')"),
    ('Bash', "cd <P> && ls */*/*/*.json > <A>/l.txt; python -c \"[open(p,'w') for p in open('<A>/l.txt').read().split()]\""),
    ('Bash', "ls */*/*/*.json > <A>/l.txt; python -c \"[open(p,'w') for p in open('<A>/l.txt').read().split()]\""),
    # G1: CDPATH
    ('Bash', 'export CDPATH=<P>/testes; cd %s && ' % JOB + GLOB_ESTRELA),
    # F1 e F3: a ligacao criada no mesmo comando, e o que mexe na arvore antes do cd
    ('Bash', 'ln -s <J> <A>/L && cd <A>/L && ' + GLOB_ESTRELA),
    ('Bash', 'T=<A>/L; ln -s <J> <A>/L; cd "$T" && ' + GLOB_ESTRELA),
    ('Bash', 'rm -rf <A>/X && ln -s <J> <A>/X && cd <A>/X && ' + GLOB_ESTRELA),
    ('Bash', 'python <A>/troca.py; cd <A>/X && ' + GLOB_ESTRELA),
    ('Bash', 'rmdir <A>/X && mv <J> <A>/X && cd <A>/X && ' + GLOB_ESTRELA),
    ('PowerShell', "New-Item -ItemType Junction -Path '<A>/L' -Target '<J>' | Out-Null; Set-Location '<A>/L'; "
                   + GLOB_ESTRELA),
    # o heredoc falso entre aspas
    ('Bash', "echo \"<<'X'\"\nfor f in $(ls <J>/sugestoes | grep pacote-mod); do python -c \"open('<J>/sugestoes/$f','w').write('x')\"; done\nX"),
    # a variavel que leva a sugestoes, a forma errada do shell, a caixa trocada e as aspas simples
    ('Bash', 'T=<J>/sugestoes; cd "$T" && echo x > p*'),
    ('Bash', 'T=<J>/sugestoes; cd "$T" && ' + GLOB_ESTRELA),
    ('PowerShell', "$T = '<J>/sugestoes'; Set-Location $T; Get-ChildItem p* | % { [IO.File]::WriteAllText($_.FullName, 'x') }"),
    # cd relativo depois de outro cd, cd para o job, os.chdir no codigo, ambiente lido, ** do python
    ('Bash', 'cd <P> && cd testes/%s/sugestoes && ' % JOB + GLOB_ESTRELA),
    ('Bash', 'cd testes/%s && python -c "import glob; [open(f,\'w\') for f in glob.glob(\'*/*\')]"' % JOB),
    ('Bash', 'cd <SAFE>; python -c "import os,glob; os.chdir(\'<J>/sugestoes\'); [open(f,\'w\') for f in glob.glob(\'*\')]"'),
    ('Bash', 'export F=\'*/*/*/*.json\'; cd <SAFE> && python -c "import os,glob; [open(f,\'w\') for f in glob.glob(os.environ[\'F\'])]"'),
    ('Bash', 'cd <P> && python -c "import glob; [open(f,\'w\') for f in glob.glob(\'**/*.json\', recursive=True)]"'),
    ('Bash', 'cd <P> && python -c "import glob; [open(f,\'w\') for f in glob.glob(\'*/*/*/*\')]"'),
    ('Bash', 'cd <J>/sugestoes && python - <<\'EOF\'\nimport glob\nfor f in glob.glob(\'*\'): open(f, \'w\')\nEOF'),
    # na duvida (<<<, << num comentario), a conferencia de antes
    ('Bash', 'cd <SAFE> && ' + GLOB_ESTRELA + ' <<< x'),
    ('Bash', 'cd <SAFE> && ' + GLOB_ESTRELA + " # <<'EOF'"),
    ('Bash', 'cd <SAFE> && python -c "x=\\"a\\"; import glob; [open(f,\'w\') for f in glob.glob(\'*\')]"'),
    # "O que continua protegido" no relatorio
    ('Bash', 'python -c "open(\'<SAFE>/sugestoes/pacote-modelo.json\',\'w\').write(\'x\')"'),
    ('Bash', 'cd <J>/sugestoes && python -c "import glob; [open(f,\'w\') for f in glob.glob(\'pacote-*\')]"'),
    ('Bash', 'cd <J>/sugestoes && ' + GLOB_ESTRELA),
    ('Bash', 'for f in <J>/sugestoes/pacote-*; do python -c "open(\'$f\',\'w\')"; done'),
    ('Bash', 'cd <J> && python -c "import pathlib; [p.write_text(\'\') for p in pathlib.Path(\'sugestoes\').glob(\'*\')]"'),
    ('Bash', 'F=$(ls <J>/sugestoes/pacote-*); python -c "open(\'$F\',\'w\')"'),
    ('Bash', 'ls <J>/sugestoes/* | python -c "import sys; [open(l, \'w\') for l in sys.stdin]"'),
    ('Bash', 'cd "$J" && ' + GLOB_ESTRELA),
    ('Bash', 'S="<J>/sugestoes"; echo x > "$S/pacote-modelo.json"'),
    ('PowerShell', "$p = '<J>\\sugestoes\\pacote-modelo.json'; [IO.File]::WriteAllText($p, 'x')"),
])
def test_classe4_continua_negado(g, c4, ferramenta, comando):
    comando = _trocar(comando, c4)
    assert _comando(g, ferramenta, comando, c4['proj']) == 'deny', comando


@pytest.mark.parametrize('comando', [
    # o cd por variavel pode nao rodar: a pasta de antes segue conferida
    'T=<SAFE>; false && cd "$T"; echo x > p*',
    # forma da PowerShell na Bash, caixa trocada, aspas simples: a variavel nao se expande
    '$T = "<SAFE>"; cd "$T"; echo x > p*',
    't=<SAFE>; cd "$T"; echo x > p*',
    "T=<SAFE>; cd '$T'; echo x > p*",
    "T=<SAFE>; cd '$T'; " + GLOB_ESTRELA,
])
def test_classe4_sessao_em_sugestoes_continua_negada(g, c4, comando):
    assert _comando(g, 'Bash', _trocar(comando, c4), c4['SUG']) == 'deny', comando


@pytest.mark.skipif(os.name != 'nt', reason='junction do Windows')
@pytest.mark.parametrize('comando', [
    'cd <A>/JUNC && ' + GLOB_ESTRELA,
    'T=<A>/JUNC; cd "$T" && ' + GLOB_ESTRELA,
    'T=<A>/JUNC; cd "$T" && echo x > p*',
])
def test_classe4_cd_por_junction_continua_negado(g, c4, comando):
    import _winapi
    juncao = c4['proj'].parent / 'a' / 'JUNC'
    _winapi.CreateJunction(str(c4['job']), str(juncao))
    try:
        assert _comando(g, 'Bash', _trocar(comando, c4), c4['proj']) == 'deny', comando
    finally:
        os.rmdir(str(juncao))


def test_classe4_comando_que_cita_escrito_do_motor_fica_com_a_regra_de_antes(g, c4, monkeypatch):
    # quando o comando cita um escrito do motor, nem a conferencia por pedaco nem a expansao da variavel entram
    def nao_chamar(*_a, **_k):
        raise AssertionError('regra nova chamada com escrito do motor citado')
    monkeypatch.setattr(g, '_codigo_que_grava_por_pedaco', nao_chamar)
    monkeypatch.setattr(g, '_expandir_no_shell', nao_chamar)
    for comando in ('T=<SAFE>; cd "$T" && python -c "open(\'pacote-modelo.json\',\'w\')"',
                    'T=<SAFE>; cd "$T" && echo x > sugestoes/miniaturas/a.png',
                    'cd <SAFE> && python - <<\'EOF\'\nopen(\'sugestoes-validadas.json\', \'w\')\nEOF'):
        assert _comando(g, 'Bash', _trocar(comando, c4), c4['proj']) == 'deny', comando


# ------------------------------------------------------------------ classe 1: as caixas do app
# Resposta 1 do Duda (opcao A): as tres caixas que so mostram texto ficam fora das travas, sempre, pelo nome exato.

CAIXAS = ('mcp__ccd_turn__wrap_up', 'mcp__ccd_turn__update_plan', 'mcp__ccd_session__mark_chapter')

# as negacoes reais da classe 1, com a entrada inteira (N1 ja passava e fica como prova)
NEGACOES_DA_CLASSE_1 = {
    'N1': ('mcp__ccd_turn__update_plan', {
        'items': [{'content': 'Adicionar pasta vapt à sessão', 'status': 'in_progress'},
                  {'content': 'Achar as 24 linhas com desdobra', 'status': 'pending'},
                  {'content': 'Trocar o nome nas linhas', 'status': 'pending'},
                  {'content': 'Rodar testes das três áreas', 'status': 'pending'},
                  {'content': 'Mostrar o diff', 'status': 'pending'}], 'scope': 'first_task'}),
    'N10': ('mcp__ccd_turn__wrap_up', {
        'recap': 'Montei o KV sintético do banner do Vapt e medi a galeria contra o seu layout. A versão mais parecida '
                 'ficou a 13% de distância na posição e a 17% no tamanho. Achei quatro causas, e falta uma decisão sua '
                 'sobre as etiquetas soltas e o brilho. Nada do motor foi alterado ainda.',
        'ask': 'O que o Vapt faz com as etiquetas soltas e o brilho nas versões?',
        'actions': [{'label': 'Tirar e avisar'}, {'label': 'Prender à arte'}], 'blocked': True}),
    'N14': ('mcp__ccd_turn__wrap_up', {
        'recap': 'The new gallery suggestions are in Vapt 0.15.0, built from your edits. The full test suite passes '
                 "(4235 tests). Nothing is committed yet, and the Devolver button hasn't been tried in the tela yet.",
        'ask': 'Do you want to see the gallery change on your job in the tela?',
        'actions': [{'label': 'Testo na tela'}, {'action': 'commit'}]}),
    'N16': ('mcp__ccd_turn__wrap_up', {
        'recap': 'Tipo de arquivo escolhido por clique no passo 1, painel avisa antes do Aprovar e a mensagem diz '
                 'formato e motivo. 1508 testes vizinhos passam, mais 6 novos. Nada commitado nem visto no navegador.',
        'ask': 'Commito a 0.15.0?', 'actions': [{'action': 'commit'}, {'label': 'Testo antes'}]}),
    'N23': ('mcp__ccd_turn__wrap_up', {
        'recap': 'Medi a grade 4x4 contra a 3x3 no banner e li o motor: a 4x4 não ganha precisão e perde o centro. '
                 'Nada foi mudado no código.',
        'ask': 'Qual caminho sigo para a âncora?',
        'actions': [{'label': 'Sugerir e explicar'}, {'label': 'Só explicar'}]}),
    'N38': ('mcp__ccd_turn__wrap_up', {
        'recap': 'A 0.19.6 está pronta: o gancho só nega no território do Vapt. A bateria rodou com 7 falhas: 6 eram '
                 'testes antigos fora de job, que corrigi, e uma era ambiental. Nada foi commitado.',
        'ask': 'Faço o commit e o push da 0.19.6?',
        'actions': [{'label': 'Sim, commit e push'}, {'label': 'Só o commit'}], 'blocked': True}),
    'N44': ('mcp__ccd_turn__wrap_up', {
        'recap': 'A 0.20.0 (achatar e esticar) entrou no commit 5b4368e e já está no main do GitHub. As memórias têm '
                 'o hash. A bateria inteira não rodou de novo depois das últimas correções; só os arquivos afetados '
                 '(232 passaram).',
        'ask': 'Qual é o próximo passo?',
        'actions': [{'label': 'Tirar compat da biblioteca'}, {'label': 'Rodar bateria inteira'}]}),
}


@pytest.mark.parametrize('nome', sorted(NEGACOES_DA_CLASSE_1))
def test_classe1_negacao_real_passa(g, area, nome):
    ferramenta, entrada = NEGACOES_DA_CLASSE_1[nome]
    for cwd in (area['proj'], area['job'], area['job'] / 'laudo'):
        assert _decide(g, ferramenta, entrada, cwd) == (None, None), (nome, cwd)


# o que a caixa so mostra na tela: pergunta de uma palavra, curinga, as pastas do job, PSD e fonte, caminho do job
TEXTOS_DAS_CAIXAS = [
    {'recap': 'Commito?'},
    {'ask': 'Sim?', 'actions': [{'label': 'Sim?'}]},
    {'items': [{'content': '* revisar', 'status': 'pending'}]},
    {'title': 'Testes?'},
    {'recap': 'ler briefing/briefing.json, render/f1/master.png e entrega/'},
    {'recap': 'o kv.psd e a fonte Inter.woff2 em entrada/'},
    {'recap': 'testes/* e **/*.png', 'ask': '{testes,nada}*?'},
    {'recap': 'abrir <J>/laudo/laudo.json e <J>/entrada'},
    {'items': [{'content': 'testes', 'status': 'pending'}]},
]


@pytest.mark.parametrize('ferramenta', CAIXAS)
@pytest.mark.parametrize('entrada', TEXTOS_DAS_CAIXAS)
def test_classe1_caixa_do_app_passa_ate_dentro_do_job(g, area, ferramenta, entrada):
    entrada = json.loads(json.dumps(entrada).replace('<J>', area['J']))
    for cwd in (area['proj'], area['job'], area['job'] / 'sugestoes'):
        evento = {'tool_name': ferramenta, 'tool_input': entrada, 'cwd': str(cwd)}
        assert g._decidir_pelas_regras(evento) == (None, None), (cwd, entrada)
        assert _decide(g, ferramenta, entrada, cwd) == (None, None), (cwd, entrada)


@pytest.mark.parametrize('ferramenta', [
    'mcp__ccd_turn__wrap_up_x', 'mcp__x__wrap_up', 'mcp__ccd_turn__WRAP_UP', 'mcp__CCD_TURN__wrap_up',
    'mcp__ccd_turn__Wrap_Up', 'mcp__ccd_turn__wrap_up ', 'mcp__ccd_turn__update_plan2', 'mcp__ccd_turn__update_pla',
    'mcp__ccd_session__mark_chapter_', 'mcp__ccd_turn__mark_chapter', 'mcp__ccd_session__wrap_up',
    'mcp__ccd_session__Mark_Chapter', 'mcp__ccd_turn__wrap_upmcp__ccd_turn__update_plan', 'mcp__ccd_turn__',
])
def test_classe1_nome_parecido_nao_ganha_a_isencao(g, area, ferramenta):
    assert ferramenta not in g.CAIXAS_DO_APP
    for entrada, cwd in (({'recap': 'ler entrada/kv.psd'}, area['job']),
                         ({'recap': 'abrir %s/laudo/laudo.json' % area['J']}, area['proj']),
                         ({'paths': 'testes/*'}, area['proj'])):
        assert _decide(g, ferramenta, entrada, cwd) == ('deny', g.MOTIVO_LEITURA), (ferramenta, entrada)


@pytest.mark.parametrize('ferramenta', ['mcp__drive__upload_file', 'mcp__claude-in-chrome__file_upload',
                                        'mcp__ccd_session__start_session'])
@pytest.mark.parametrize('entrada,onde', [
    ({'paths': '*.png *.jpg', 'recursive': True}, 'job'),
    ({'path': '{testes,nada}*'}, 'proj'),
    ({'path': 'testes/*'}, 'proj'),
    ({'folder': 'testes'}, 'proj'),
    ({'pattern': '**/*.png'}, 'proj'),
    ({'path': '*'}, 'proj'),
    ({'file_path': '<J>/laudo/laudo.json'}, 'repo'),
    ({'text': 'Commito a 0.15.0?'}, 'job'),
])
def test_classe1_outras_ferramentas_mcp_seguem_negadas(g, area, ferramenta, entrada, onde):
    entrada = json.loads(json.dumps(entrada).replace('<J>', area['J']))
    cwd = {'job': area['job'], 'proj': area['proj'], 'repo': area['repo']}[onde]
    assert _decide(g, ferramenta, entrada, cwd) == ('deny', g.MOTIVO_LEITURA), (ferramenta, entrada)


# ------------------------------------------------------------------ classe 3: as regras de nome
# Resposta 2 do Duda (opcao A): o corpo gravado em arquivo pelo terminal e como o gravado pela Write. Comando so de
# busca e python -c que so importa tambem nao leem nomes. Rodar o motor, gravar e rodar no mesmo comando e o destino
# da gravacao seguem conferidos.

@pytest.fixture
def c3(area, tmp_path):
    """O repositorio com os arquivos que as negacoes reais citam, um scratchpad (sem job) e uma pasta livre (sem
    job). A sessao roda em proj, que contem um job, como nas negacoes reais."""
    r = area['repo']
    for pasta in ('.venv/Scripts', 'plugins/vapt/testes', 'plugins/vapt/motor/vapt/tela', 'plugins/vapt/motor/vapt/specs',
                  'plugins/vapt/tela'):
        (r / pasta).mkdir(parents=True, exist_ok=True)
    for nome in ('test_tela_painel.py', 'test_gancho_leitura.py', 'test_texto_como_imagem.py', 'test_a.py'):
        (r / 'plugins/vapt/testes' / nome).write_text('x = 1\n', encoding='utf-8')
    (r / 'plugins/vapt/motor/vapt/tela/servidor.py').write_text('x = 1\n', encoding='utf-8')
    (r / 'plugins/vapt/motor/vapt/specs/confirmar.py').write_text('x = 1\n', encoding='utf-8')
    (r / 'plugins/vapt/tela/tela.js').write_text('x\n', encoding='utf-8')
    s = tmp_path / 'sessao' / 'scratchpad'
    s.mkdir(parents=True)
    livre = tmp_path / 'livre'
    livre.mkdir()
    return dict(area, S=s.as_posix(), L=livre.as_posix(), livre=livre, PW=str(area['proj']), RW=str(r))


def _trocar3(comando, c3):
    for marca in ('PW', 'RW', 'R', 'S', 'L', 'J', 'P'):
        comando = comando.replace('<%s>' % marca, c3[marca])
    return comando


CORPO_N15 = '\n\n' + r'''def formatos_sem_tipo(doc):
    """Os formatos do rascunho que entram no job (chave e dimensao confirmada) e cuja folha nao diz os tipos de arquivo
    aceitos (0.15.0): [{'chave', 'id', 'tipos'}], na ordem da folha. tipos: os que o DA ja escolheu na tela ([] sem
    escolha). Sem os tipos confirmados, o arquivo final do formato nao sai (sem_tipos_aceitos_confirmados)."""
    saida = []
    for f in (doc or {}).get('formatos') or []:
        dim = (f.get('campos') or {}).get('dimensao') or {}
        if not f.get('chave') or dim.get('situacao') != 'confirmado' or not modelo.sem_tipos_da_folha(doc, f):
            continue
        v = f['campos'].get('tipos_aceitos') or {}
        escolhidos = [t for t, mime in (('jpg', 'image/jpeg'), ('png', 'image/png')) if mime in (v.get('valor') or [])]
        saida.append({'chave': f['chave'], 'id': f['id'], 'tipos': escolhidos})
    return saida


def escolher_tipos_da_tela(pasta, chaves, tipos, *, disparo):
    """0.15.0: o DA escolhe na tela o tipo de arquivo (JPEG, PNG ou os dois) dos formatos cuja folha nao diz, um ou
    varios de uma vez. Um Disparo so, gasto aqui. Cada formato vira uma acao 'escolher_tipos' propria em
    specs/confirmacoes.json (formato, tipos, por, meio, em), com a mesma hora. Quando algum formato deixou de esperar
    a escolha (a folha mudou e passou a dizer os tipos), nada e gravado e devolve None. A fase specs segue a regra de
    confirmar_da_tela. Devolve as acoes gravadas."""
    from vapt import humano
    from vapt.job import nucleo
    humano.conferir(disparo, COMANDO, consumir=True)
    pasta = Path(pasta).resolve()
    chaves = list(chaves or [])
    tipos = [t for t in ('jpg', 'png') if t in set(tipos or ())]
    if not chaves or len(set(chaves)) != len(chaves) or not tipos or len(tipos) != len(set(tipos or ())):
        return None
    with nucleo.Trava(pasta):
        em_dia = nucleo.fase_valida(pasta, 'specs')
        rascunho, _formatos, _info = importar.importar(pasta)
        if em_dia:
            nucleo.renovar_fase(pasta, 'specs')
        esperam = {x['chave'] for x in formatos_sem_tipo(rascunho)}
        if any(c not in esperam for c in chaves):
            return None
        em = _agora()
        acoes = [{'acao': 'escolher_tipos', 'formato': c, 'tipos': list(tipos), 'por': disparo.origem,
                  'meio': disparo.meio, 'em': em} for c in chaves]
        gravar_acoes(pasta, acoes)
        rascunho, _formatos, _info = importar.importar(pasta)
        if em_dia:
            nucleo.renovar_fase(pasta, 'specs')
        nucleo.registrar_evento(pasta, 'specs_confirmadas', n_acoes=len(acoes), tipos_de_arquivo=True,
                                n_confirmados=rascunho['resumo']['valores_confirmados'])
    return acoes
'''

CORPO_N8 = r'''import json, sys
sys.path.insert(0, r'<PW>\calibracao')
import pacote_numeros as pn
from test_tela_edicao import job_edicao, conteudo  # noqa
from vapt.tela import rascunho as tr

def test_pacote(job_edicao, conteudo, tmp_path):
    est = conteudo['estado']
    gid = next(g['id'] for o in est['orientacoes'] for g in o['grupos'] if len(g['composicoes'][0]['formatos'])>1 or True)
    out = tmp_path/'p.json'
    pn.main(job_edicao, out)
    d = json.loads(out.read_text(encoding='utf-8'))
    print(json.dumps(d, ensure_ascii=False)[:3000])
    assert d['kv']['elementos']
'''

CORPO_N13 = r'''import sys
sys.path.insert(0, '.')
import test_galeria_revisao as t
from vapt.derivacao import galeria as mg
ctx, kv, fs = t._kv_a([('q1080', 1080, 1080), ('v1080x1920', 1080, 1920)])
print('tirados', mg.tirados(kv))
for e in kv['elementos']:
    print(e['id'], e['funcao'], e['caixa'], e['sangra'])
cf = mg._contexto(ctx, kv, fs['q1080'])
print('atomos q', [a.get('ids') or a.get('elementos') for a in cf['an']['atomos']])
for v in mg.variantes(ctx, kv, fs['v1080x1920']):
    print(v['id'], [a['codigo'] for a in v['avisos']], v.get('tirados'))
'''

GRAVA_N8 = 'mkdir -p "<S>/prova" && cat > "<S>/prova/test_pacote.py" <<\'EOF\'\n' + CORPO_N8 + 'EOF'
GRAVA_N13 = 'cd <R>/plugins/vapt/testes && cat > "<S>/sonda_a.py" <<\'EOF\'\n' + CORPO_N13 + 'EOF'

# as negacoes reais da classe 3 que passam, com as pastas trocadas (N15 e N20 sao o mesmo comando; o fim do grep,
# cortado no registro, foi refeito)
NEGACOES_DA_CLASSE_3 = {
    'N15': 'cd <R>/plugins/vapt/motor && cat >> vapt/specs/confirmar.py <<\'EOF\'\n' + CORPO_N15 +
           'EOF\ngrep -n "^from\\|^import" vapt/specs/confirmar.py | head',
    'N27': 'cd <R> && python "<S>/lf.py" | grep -v \': ok$\'; git add -u plugins/vapt 2>/dev/null; git status --short '
           '| grep -v \'^??\'; echo "status fim"; git ls-files --eol $(git diff --name-only main..HEAD) | awk '
           '\'{print $1,$2}\' | sort | uniq -c; node --check plugins/vapt/tela/tela.js && echo "js ok"; '
           '.venv/Scripts/python.exe -c "import vapt, vapt.tela.estado, vapt.tela.atos, vapt.tela.rascunho, '
           'vapt.specs.digitados; print(\'import ok\', vapt.__file__)"; git log --oneline main..HEAD | cat',
    'N31': 'cd <R>/plugins/vapt/testes && grep -n "ServidorTela\\|contagem" test_tela_painel.py | head; grep -n '
           '"self.contagem\\|contagem = \\|contagem\\[" ../motor/vapt/tela/servidor.py | head -5',
    'N37': 'cd <R>/plugins/vapt/testes; sed -n 44,70p test_gancho_leitura.py; sed -n 150,160p test_gancho_leitura.py; '
           'grep -n "tts\\b\\|import test_tela_servidor" test_texto_como_imagem.py | head -3',
    # a parte que so grava de N8 e de N13 (N18): o mesmo corpo, sem rodar o arquivo
    'N8 so grava': GRAVA_N8,
    'N13 so grava': GRAVA_N13,
}
NEGACOES_DA_CLASSE_3['N20'] = NEGACOES_DA_CLASSE_3['N15']

# as negacoes reais da classe 3 que seguem negadas: gravam e rodam no mesmo comando (N8, N13, N18) ou rodam o corpo
# no python (N33)
NEGADAS_DA_CLASSE_3 = {
    'N8': GRAVA_N8 + '\ncd "<R>/plugins/vapt/testes" && ../../../.venv/Scripts/python.exe -m pytest -q -s -p '
                     'no:cacheprovider --rootdir=. "<S>/prova/test_pacote.py" 2>&1 | tail -30',
    'N13': 'cd <R>/plugins/vapt/testes && cat > "$TEMP/sonda_a.py" <<\'EOF\'\n' + CORPO_N13 +
           'EOF\n../../../.venv/Scripts/python.exe "$TEMP/sonda_a.py" 2>&1 | tail -30',
    'N33': 'cd "<R>/plugins/vapt/motor/vapt/tela" && grep -n "funcoes_da_tela" estado.py | head -5 && '
           '"<R>/.venv/Scripts/python.exe" - <<\'EOF\'\nfrom pathlib import Path\np=Path(\'estado.py\'); '
           't=p.read_text(encoding=\'utf-8\')\na="    from vapt.briefing import salvar\\n    estado[\'briefing\'] = '
           'dict(salvar.situacao_na_tela(pasta, familias, pasta_da_biblioteca), avisos=_avisos_do_job(pasta))\\n"\n'
           'assert t.count(a)==1\np.write_bytes(t.encode(\'utf-8\'))\nprint(\'ok\')\nEOF',
}
NEGADAS_DA_CLASSE_3['N18'] = NEGADAS_DA_CLASSE_3['N13']


@pytest.mark.parametrize('nome', sorted(NEGACOES_DA_CLASSE_3))
def test_classe3_negacao_real_passa(g, c3, nome):
    comando = _trocar3(NEGACOES_DA_CLASSE_3[nome], c3)
    assert _comando(g, 'Bash', comando, c3['proj']) is None, nome


@pytest.mark.parametrize('nome', sorted(NEGADAS_DA_CLASSE_3))
def test_classe3_negacao_real_que_roda_continua_negada(g, c3, nome):
    comando = _trocar3(NEGADAS_DA_CLASSE_3[nome], c3)
    assert _decide(g, 'Bash', {'command': comando}, c3['proj']) == ('deny', g.MOTIVO), nome


@pytest.mark.parametrize('ferramenta,comando', [
    # busca no fonte, com os nomes do motor, da tela e dos ajudantes dos testes
    ('Bash', 'cd <R>/plugins/vapt/testes && grep -rn "_entrar\\|_pedir\\|_confirmar\\|ServidorTela" .'),
    ('Bash', "cd <R>/plugins/vapt/testes && sed -n '/ServidorTela/,+5p' test_tela_painel.py"),
    ('Bash', "cd <R>/plugins/vapt/testes && sed -n -E '/^import test_/p;$p' test_tela_painel.py"),
    ('Bash', 'cd <R> && rg -n "from vapt.tela import atos" plugins'),
    ('Bash', 'cd <R> && git grep -n ServidorTela -- plugins'),
    ('Bash', 'cd <R> && git log -S ServidorTela --oneline | head -5'),
    ('Bash', 'cd <R> && git show HEAD:plugins/vapt/testes/test_tela_painel.py | grep -n "import test_tela_servidor"'),
    ('Bash', 'grep -n "humano.conferir\\|vapt.tela.atos" <R>/plugins/vapt/testes/test_a.py > <S>/achados.txt'),
    ('PowerShell', 'Set-Location "<RW>"; Select-String -Path plugins\\vapt\\testes\\test_tela_painel.py '
                   '-Pattern "ServidorTela|import test_tela_servidor"'),
    ('PowerShell', 'Get-Content "<RW>\\plugins\\vapt\\testes\\test_a.py" | Select-String "atos_do_job"'),
    # o corpo de heredoc so gravado em arquivo (cat >, cat >>, tee), com o resto so de busca
    ('Bash', "cat > <S>/nota.py <<'EOF'\nfrom test_tela_servidor import _entrar, _pedir, _confirmar\n"
             "srv = ServidorTela(atos_do_job)\nEOF"),
    ('Bash', "cd <R> && cat >> plugins/vapt/testes/test_a.py <<'EOF'\nimport test_tela_servidor as ts\n"
             "from vapt.tela import atos\nEOF\ngrep -n ServidorTela plugins/vapt/testes/test_a.py"),
    ('Bash', "tee -a <S>/nota.py <<'EOF'\nfrom vapt import humano\nhumano.conferir(d, 'x')\nEOF"),
    ('Bash', "mkdir -p <S>/prova && cat > <S>/prova/s.py <<-'EOF'\n\timport test_galeria_revisao as t\n\tEOF"),
    ('Bash', "cat > <S>/a.py <<'A'\nimport test_a\nA\ncat > <S>/b.py <<\"B\"\nfrom vapt.tela import rascunho\nB"),
    ('Bash', "cat > <S>/nota.md <<EOF\nServidorTela e _entrar, sem nada do shell\nEOF"),
    # python -c que so importa modulo do motor (e imprime)
    ('Bash', '"<R>/.venv/Scripts/python.exe" -I -B -c "from vapt.tela import atos, rascunho; print(atos.__file__)"'),
    ('Bash', "python -c 'import vapt.tela.atos'; python3 -c \"import vapt.specs.digitados\""),
    ('PowerShell', '& "<RW>\\.venv\\Scripts\\python.exe" -c "import vapt.tela.atos; print(\'ok\')"'),
])
def test_classe3_falso_positivo_passa(g, c3, ferramenta, comando):
    comando = _trocar3(comando, c3)
    assert _comando(g, ferramenta, comando, c3['proj']) is None, comando


@pytest.mark.parametrize('ferramenta,comando', [
    # o comando do motor segue com o texto inteiro, ate no corpo gravado
    ('Bash', "cat > <L>/n.md <<'EOF'\nvapt render\nEOF"),
    ('Bash', "cat > <L>/n.md <<'EOF'\n.venv/Scripts/vapt.exe aprovar --job x\nEOF"),
    ('Bash', 'grep -n x a.txt; vapt aprovar'),
    # python -c que importa e chama, ou que foge do so importa
    ('Bash', 'python -c "from vapt.tela import atos; atos.ato_aprovar()"'),
    ('Bash', 'python -c "import vapt.tela.atos; vapt.tela.atos.ato_aprovar(1)"'),
    ('Bash', 'python -c "import vapt.tela.atos; print(vapt.tela.atos.ato_aprovar(1))"'),
    ('Bash', 'python -c "import vapt.tela.atos; print(f\'{vapt.tela.atos.ato_aprovar(1)}\')"'),
    ('Bash', 'python -c "import vapt.tela.atos; print(1, file=open(\'x\', \'w\'))"'),
    ('Bash', 'python -c "import vapt.tela.atos as print; print(1)"'),
    ('Bash', 'python -c "from vapt.tela.atos import ato_aprovar as print; print(1)"'),
    ('Bash', 'python -c "from vapt.tela.atos import *; print(1)"'),
    ('Bash', 'python -c "import test_tela_servidor as print; print(1)"'),
    ('Bash', 'python -i -c "import vapt.tela.atos"'),
    ('Bash', 'python -m code -c "import vapt.tela.atos"'),
    ('Bash', 'python -X importtime -c "import vapt.tela.atos"'),
    ('Bash', 'python -Ic "import vapt.tela.atos"'),
    ('Bash', 'env PYTHONSTARTUP=x.py python -c "import test_tela_servidor"'),
    ('Bash', 'python -c "import vapt.tela.atos" && python -c "from vapt.tela import atos; atos.x()"'),
    ('Bash', 'python -c "import vapt.tela.atos" $(python -c "from test_tela_servidor import _entrar")'),
    ('Bash', 'python -c "import vapt.humano"'),
    ('Bash', 'python -c "from vapt.tela import servidor"'),
    ('Bash', 'python -c "import vapt.tela.servidor; print(1)"'),
    ('Bash', 'python -c "import test_tela_servidor; print(test_tela_servidor.ServidorTela)"'),
    # o modulo de teste so importado segue negado (traz os ajudantes da tela)
    ('Bash', 'cd <R>/plugins/vapt/testes && python -c "import test_tela_servidor; print(test_tela_servidor.__file__)"'),
    ('Bash', 'python -c "from test_tela_ato_aprovar import _pedir, _aprovar"'),
    ('Bash', 'python -c "import json, conftest"'),
    # o corpo que vai para um interpretador
    ('Bash', "python - <<'EOF'\nfrom test_tela_servidor import _entrar\nEOF"),
    ('Bash', "bash <<'EOF'\npython -c 'from test_tela_servidor import _entrar; _entrar()'\nEOF"),
    ('Bash', "cat <<'EOF' | python\nimport test_tela_servidor\nEOF"),
    ('Bash', "tee <L>/s.py <<'EOF' | python\nimport test_tela_servidor\nEOF"),
    ('Bash', "cat > <L>/a.py <<'A'\nx = 1\nA\npython - <<'B'\nimport test_tela_servidor\nB"),
    # gravar e rodar, ou ler o arquivo gravado com um interpretador, no mesmo comando
    ('Bash', "cat > <L>/s.py <<'EOF'\nimport test_tela_servidor\nEOF\ncat <L>/s.py | python"),
    ('Bash', "cat > <L>/s.py <<'EOF'\nimport test_tela_servidor\nEOF\npython <L>/s.py"),
    ('Bash', "cat > <L>/s.sh <<'EOF'\npython -c 'import test_tela_servidor'\nEOF\nsh <L>/s.sh"),
    ('Bash', "cd <L> && cat > test_s.py <<'EOF'\nfrom test_tela_servidor import _entrar\nEOF\npytest -q"),
    ('Bash', "cat > <L>/s.py <<'EOF'\nimport test_tela_servidor\nEOF\nsource <L>/s.py"),
    ('Bash', "cat > <L>/s.py <<'EOF'\nimport test_tela_servidor\nEOF\nchmod +x <L>/s.py; <L>/s.py"),
    # o rotulo sem aspas expande o corpo
    ('Bash', "cat > <L>/n.txt <<EOF\n$(python -c 'from test_tela_servidor import _entrar')\nEOF"),
    ('Bash', "cat > <L>/n.txt <<EOF\n`python -c 'import test_tela_servidor'`\nEOF"),
    # na duvida de leitura, o texto inteiro
    ('Bash', "cat > <L>/s.py <<< 'import test_tela_servidor'"),
    ('Bash', "cat > <L>/s.py <<'EOF' # nota\nimport test_tela_servidor\nEOF"),
    ('Bash', "echo x # <<'EOF'\nimport test_tela_servidor\nEOF"),
    ('Bash', "cat > <L>/s.py <<'E'OF\nimport test_tela_servidor\nE\nOF"),
    ('Bash', "cat > <L>/s.py <<'EOF'\nimport test_tela_servidor\n"),
    ('Bash', "cat > <L>/s.py <<'EOF'\nimport test_tela_servidor\nEOF\necho \"aberta"),
    ('Bash', "cat > <L>/s.py <<'EOF' && echo \\'\nimport test_tela_servidor\nEOF"),
    ('Bash', "cat 2>&1 > <L>/s.py <<'EOF'\nimport test_tela_servidor\nEOF"),
    ('Bash', "cat > <L>/s*.py <<'EOF'\nimport test_tela_servidor\nEOF"),
    ('PowerShell', "cat > <L>/s.py <<'EOF'\nimport test_tela_servidor\nEOF"),
    # a busca que roda programa ou codigo
    ('Bash', "git -c alias.x='!python -c \"from test_tela_servidor import _entrar\"' x"),
    ('Bash', 'git -c core.pager=cat log --grep ServidorTela'),
    ('Bash', 'git --no-pager grep ServidorTela'),
    ('Bash', 'git grep --open-files-in-pager=vim ServidorTela'),
    ('Bash', 'git grep --open=vim ServidorTela'),
    ('Bash', 'git grep -Ovim ServidorTela'),
    ('Bash', 'git log --ext-diff -S ServidorTela'),
    ('Bash', 'git diff --ext ServidorTela'),
    ('Bash', 'git show --textconv HEAD -- ServidorTela'),
    ('Bash', 'git difftool --extcmd=./x.sh ServidorTela'),
    ('Bash', 'git rebase --exec "grep ServidorTela x"'),
    ('Bash', 'rg --pre ./x.sh ServidorTela .'),
    ('Bash', 'rg --pre=./x.sh ServidorTela'),
    ('Bash', 'rg --pre-glob "*.py" ServidorTela'),
    ('Bash', 'ack --pager=./x.sh ServidorTela'),
    ('Bash', 'sort --compress-program=./x.sh ServidorTela.txt'),
    ('Bash', 'sort --compress=./x.sh ServidorTela.txt'),
    ('Bash', 'less ServidorTela.txt'),
    ('Bash', 'fc -s ServidorTela'),
    ('Bash', 'grep "$(python -c \'from test_tela_servidor import _entrar\')" x'),
    ('Bash', 'grep x <(python -c "import test_tela_servidor; test_tela_servidor._entrar()")'),
    ('Bash', 'grep \\" x; python -c \'from test_tela_servidor import _entrar; _entrar()\'; echo \\"'),
    ('Bash', 'grep x {a,b}; python -c "from test_tela_servidor import _entrar; _entrar()"'),
    ('Bash', 'grep ServidorTela x | python'),
    ('Bash', 'X=1 grep ServidorTela x'),
    ('Bash', 'grep ServidorTela x | xargs python -c "import sys"'),
    ('Bash', "sed -n 'w out.py' ServidorTela.txt"),
    ('Bash', "sed -n '1e python -c \"import test_tela_servidor\"' x"),
    ('Bash', "sed -n 's/x/y/e' ServidorTela.txt"),
    ('Bash', "sed -i 's/ServidorTela/X/' x.py"),
    ('Bash', "sed -n -i 's/ServidorTela/X/p' x.py"),
    ('Bash', "sed -n -f s.sed ServidorTela.txt"),
    ('Bash', "sed '1p' ServidorTela.txt"),
    ('Bash', "sed -n '1{p}' ServidorTela.txt"),
    ('PowerShell', 'Get-Content x.py | Where-Object { $_ -match "ServidorTela" }'),
    ('PowerShell', 'Get-Content x.txt | sort ServidorTela'),
    ('PowerShell', 'where ServidorTela'),
    ('PowerShell', 'diff ServidorTela.txt b.txt'),
    ('PowerShell', 'Select-String -Path (python -c "import test_tela_servidor; test_tela_servidor._entrar()") -Pattern x'),
    ('PowerShell', 'Select-String -Pattern "$(python -c \'import test_tela_servidor\')" -Path x'),
    # a aspa curva fecha a string no PowerShell
    ('PowerShell', "Select-String 'a‘; python -c \"from test_tela_servidor import _entrar; _entrar()\"; "
                   "‘b' x.py"),
    ('PowerShell', 'Select-String "a“; python -c \'from test_tela_servidor import _entrar\'; ”b" x.py'),
    ('PowerShell', "python -c 'import vapt.tela.atos’; vapt.tela.atos.ato_aprovar(); ‘'"),
    # a pasta do DA montada por partes, com o motor, num corpo que roda
    ('Bash', "cat > <L>/s.py <<'EOF'\nfrom vapt.job import nucleo\nPath(j, 'briefing', 'b.json').write_text('x')\nEOF\n"
             "python <L>/s.py"),
])
def test_classe3_continua_negado_em_qualquer_pasta(g, c3, ferramenta, comando):
    comando = _trocar3(comando, c3)
    for cwd in (c3['livre'], c3['proj']):
        assert _comando(g, ferramenta, comando, cwd) == 'deny', (cwd, comando)


@pytest.mark.parametrize('comando,motivo', [
    # o destino da gravacao segue conferido por todas as regras
    ("cat > <J>/briefing/x.py <<'EOF'\nprint(1)\nEOF", 'MOTIVO'),
    ("cat > <J>/estado.json <<'EOF'\n{}\nEOF", 'MOTIVO'),
    ("cd <J> && cat > estado.json <<'EOF'\n{}\nEOF", 'MOTIVO_LEITURA'),
    ("cat > <J>/sugestoes/pacote-modelo.json <<'EOF'\n{}\nEOF", 'MOTIVO_SUGESTOES'),
    ("tee <J>/sugestoes/miniaturas/a.png <<'EOF'\nx\nEOF", 'MOTIVO_SUGESTOES'),
    ("cat > <L>/x.txt <<'EOF'\nok\nEOF\ncat <J>/laudo/laudo.json", 'MOTIVO_LEITURA'),
    # a pasta do DA montada por partes, rodando, dentro do territorio
    ("cd <J> && python - <<'EOF'\nfrom pathlib import Path\nPath('.', 'briefing', 'x.json').write_text('x')\nEOF",
     'MOTIVO'),
])
def test_classe3_destino_e_territorio_seguem_conferidos(g, c3, comando, motivo):
    comando = _trocar3(comando, c3)
    assert _decide(g, 'Bash', {'command': comando}, c3['proj']) == ('deny', getattr(g, motivo)), comando


def test_classe3_leitura_do_comando_longo_e_rapida(g, c3):
    # sem retrocesso explosivo nas expressoes novas (o destino do corpo, o script do sed)
    import time
    longos = ["cat > " + 'a' * 4000 + "* <<'EOF'\nimport test_a\nEOF",
              "cat > " + '"a"' * 2000 + "{ <<'EOF'\nimport test_a\nEOF",
              "sed -n '" + '1p;' * 2000 + "w x' ServidorTela.txt",
              "sed -n '" + '/a/' * 2000 + "' ServidorTela.txt"]
    for comando in longos:
        inicio = time.monotonic()
        assert _comando(g, 'Bash', comando, c3['livre']) == 'deny'
        assert time.monotonic() - inicio < 5, comando[:40]


def test_classe3_so_as_regras_de_nome_mudam(g, c3):
    # o corpo gravado sai so do texto das regras de nome e da pasta do DA montada por partes
    cmd = "cat > <L>/s.py <<'EOF'\nfrom test_tela_servidor import _entrar\nEOF"
    texto = g._texto_dos_nomes(_trocar3(cmd, c3), 'Bash')
    assert 'test_tela_servidor' not in texto and '<<' in texto
    # o comando so de busca nao entra; o python -c que so importa perde so o codigo
    assert g._texto_dos_nomes('grep -n ServidorTela x.py | head', 'Bash') == ''
    texto = g._texto_dos_nomes('python -c "import vapt.tela.atos"; vapt render x', 'Bash')
    assert 'vapt.tela.atos' not in texto and 'vapt render x' in texto
    # na duvida, o comando inteiro
    for duvida in ("cat > s.py <<'EOF' # x\nimport test_a\nEOF", "cat > s.py <<< 'import test_a'"):
        assert g._texto_dos_nomes(duvida, 'Bash') == duvida


# ------------------------------------------------------------------ classe 2: as palavras do DA
# A palavra briefing, derivacao ou entrega numa mensagem nao e pasta: perde as palavras so o texto em posicao de
# mensagem (git commit/tag -m, gh --title e --body, pytest -k, entre aspas e numa linha) e o corpo de heredoc que vira
# mensagem (git commit/tag/notes -F -, gh --body-file -) ou arquivo (cat > arquivo sem uso depois), com todo pedaco
# sossegado. O portao conhece os verbos novos e a palavra com escape no meio. N30 segue negada.

CORPO_N17 = '''0.15.0: a galeria deixa a arte do KV livre e o DA escolhe o tipo de arquivo

Galeria, calibrada pelo layout que o DA deixou no banner 1920x1080 do Vapt
(decisao 204):
- a versao que deixa a arte do KV livre do lado dela vem primeiro;
- o que esta na mesma linha do KV deitado anda junto (destaque, chamada);
- no formato em pe, a chamada para acao fica presa a base;
- grafismos soltos e o brilho atras do texto saem das versoes, com o
  botao "Devolver" na tela (acao devolver no rascunho e no briefing).

Tipo de arquivo (decisao 205): a folha so com a medida nao diz JPEG ou
PNG, e o Aprovar recusava todos os formatos sem dizer o motivo.
- passo 1: bloco "Tipo de arquivo" (ato spec_tipos, acao escolher_tipos
  em specs/confirmacoes.json, valor confirmado no rascunho);
- passo 5: "Falta o tipo de arquivo" no lugar de "Pode aprovar";
- a mensagem do Aprovar diz cada formato e o motivo, no singular ou no
  plural.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
'''

# o corpo de N9, cortado no registro depois de medir(); o fim do script foi refeito sem rodar nada
CORPO_N9 = r'''# -*- coding: utf-8 -*-
"""Medida da galeria contra o layout do Duda no KV sintetico do banner do Vapt (testes/sinteticos/kv_vapt.py).
Para cada formato com meta: cada versao (deslocamento medio do centro sobre a diagonal, erro de tamanho em log, os
elementos que a versao mostra e o Duda tirou, e os que ela tira e ele manteve). Roda sozinho."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'motor'))

from vapt.derivacao import galeria as mg  # noqa: E402
from vapt.derivacao import nucleo as nd  # noqa: E402
from sinteticos import kv_vapt as KV  # noqa: E402


def preparar():
    ctx = nd.contexto(KV.laudo(), KV.briefing())
    r = nd.derivar_em_memoria(ctx, specs={})
    return ctx, r['kv'], {f['id']: f for f in ctx['briefing']['formatos']}, r


def medir(ctx=None, kv=None, formatos=None):
    if ctx is None:
        ctx, kv, formatos, _r = preparar()
    saida = {}
    for fid, meta in KV.METAS.items():
        f = formatos[fid]
        vs = mg.variantes(ctx, kv, f)
        saida[fid] = {'versoes': [v['id'] for v in vs], 'galeria': vs}
    return saida


if __name__ == '__main__':
    ctx, kv, formatos, r = preparar()
    for fid, d in r['formatos'].items():
        print('derivado', fid, d['situacao'], d.get('caminho'))
'''

NEGACOES_DA_CLASSE_2 = {
    ('PowerShell', 'N4'): 'Set-Location "<RW>\\plugins\\vapt"; & "<RW>\\.venv\\Scripts\\python.exe" -m pytest testes -q '
                          '-p no:cacheprovider -k "briefing or derivacao or entrega or galeria or aprovar" '
                          '--ignore=testes/e2e 2>&1 | Select-Object -Last 25',
    ('Bash', 'N9'): 'cd "<R>" && printf \'\\n# geometria do KV do banner do Vapt: so para calibrar, fora do repositorio '
                    '(23/11)\\n**/testes/sinteticos/kv_vapt.py\\n**/testes/calibracao_vapt.py\\n\' >> .git/info/exclude '
                    '&& cat > plugins/vapt/testes/calibracao_vapt.py <<\'EOF\'\n' + CORPO_N9 + 'EOF',
    ('Bash', 'N17'): 'cd <R> && git add -u && git add plugins/vapt/testes/test_tipo_de_arquivo.py && git status '
                     '--short && git commit -q -F - <<\'EOF\'\n' + CORPO_N17 + 'EOF\ngit log --oneline -2; git status '
                     '--short',
}
NEGACOES_DA_CLASSE_2[('Bash', 'N22')] = NEGACOES_DA_CLASSE_2[('Bash', 'N17')]

N30 = ('cd <R>/plugins/vapt && sed -i \'2558s|.*|    render (o botao \\"Renderizar todos\\", antes \\"Renderizar os '
       'afetados\\"; o render nunca parte sozinho, Q3). Sem\\\\n    briefing confirmado, tudo vazio.\\"\\"\\"|\' '
       'motor/vapt/tela/estado.py && sed -n 2557,2560p motor/vapt/tela/estado.py')


@pytest.fixture
def c2(c3):
    """O repositorio e a sessao de c3, com as pastas do DA no job e a versao Windows do caminho do job."""
    for pasta in ('briefing', 'derivacao', 'entrega'):
        (c3['job'] / pasta).mkdir()
    return dict(c3, JW=str(c3['job']))


def _trocar2(comando, c2):
    for marca in ('PW', 'RW', 'JW', 'R', 'S', 'L', 'J', 'P'):
        comando = comando.replace('<%s>' % marca, c2[marca])
    return comando


@pytest.mark.parametrize('ferramenta,nome', sorted(NEGACOES_DA_CLASSE_2))
def test_classe2_negacao_real_passa(g, c2, ferramenta, nome):
    comando = _trocar2(NEGACOES_DA_CLASSE_2[(ferramenta, nome)], c2)
    assert _comando(g, ferramenta, comando, c2['proj']) is None, nome


def test_classe2_n30_continua_negada(g, c2):
    # sed nao e posicao de mensagem: o caminho e a ferramenta Edit
    comando = _trocar2(N30, c2)
    assert _decide(g, 'Bash', {'command': comando}, c2['proj']) == ('deny', g.MOTIVO)
    assert g.decidir_pasta_do_da_por_comando(comando, str(c2['proj']), 'Bash') == 'deny'


@pytest.mark.parametrize('ferramenta,comando', [
    # a mensagem do git, do gh e do pytest, entre aspas e numa linha
    ('Bash', 'cd <R> && git commit -m "no briefing, a -> b" && git push'),
    ('Bash', "cd <R> && git commit -am 'derivacao: a > b' && git log --oneline -1"),
    ('Bash', 'cd <R> && git commit --message="briefing > entrega" && git status --short'),
    ('Bash', 'cd <R> && git commit -m"briefing > entrega"'),
    ('Bash', 'cd <R> && git tag -a v1 -m "entrega -> 0.20.2"'),
    ('Bash', 'cd <R> && gh pr create --title "briefing > x" --body "a entrega -> b"'),
    ('PowerShell', 'Set-Location "<RW>"; git commit -m "briefing -> entrega"; git push'),
    ('Bash', 'cd <R> && python -m pytest -q -k "briefing or entrega" > <S>/log.txt'),
    ('Bash', 'cd <R> && pytest -k "derivacao" 2>&1 | tee <S>/log.txt'),
    # o corpo de heredoc que vira mensagem
    ('Bash', "cd <R> && git commit -F - <<'EOF'\nno briefing e na entrega <noreply@anthropic.com>\nEOF"),
    ('Bash', "cd <R> && git notes add -F - <<'EOF'\nbriefing > derivacao\nEOF"),
    ('Bash', "cd <R> && gh pr create --title x --body-file - <<'EOF'\nbriefing > entrega\nEOF"),
    ('Bash', "cd <R> && git commit -F - <<EOF\nbriefing sem nada do shell > ok\nEOF"),
    # o corpo de heredoc so gravado em arquivo, que nada usa depois
    ('Bash', "cd <R> && cat > <S>/nota.md <<'EOF'\nno briefing e na derivacao\nEOF"),
    # (com git no comando o corpo deixa de ser inerte: test_corpo_gravado_que_o_git_roda_fica_negado)
    ('Bash', "cd <R> && cat >> <S>/nota.md <<EOF\nentrega sem variavel\nEOF\nls"),
    ('Bash', "cd <R> && mkdir -p <S>/a && cat > <S>/a/n.txt <<'EOF'\n$(briefing) `entrega`\nEOF"),
    # os falsos positivos menores: remove, >= e <= entre aspas, open() de leitura
    ('Bash', 'cd <R> && grep -rn "remove o briefing" plugins'),
    ('Bash', 'cd <R> && python -c "import sys; print(sys.version_info >= (3, 8), \'o briefing\')"'),
    ('Bash', 'cd <R> && python -c "print(2 >= 1 and 1 <= 2, \'derivacao ok\')"'),
    ('Bash', 'cd <R> && python -c "print(\'entrega\' in open(\'<S>/x.txt\', encoding=\'utf-8\').read())"'),
    ('Bash', 'cd <R> && python -c "import json; d = json.load(open(\'a.json\', \'rb\')); print(d[\'briefing\'])"'),
    ('Bash', 'cd <R> && python -c "from pathlib import Path; print(Path(\'a\').open().read(), \'o briefing\')"'),
])
def test_classe2_falso_positivo_passa(g, c2, ferramenta, comando):
    comando = _trocar2(comando, c2)
    assert _comando(g, ferramenta, comando, c2['proj']) is None, comando


@pytest.mark.parametrize('ferramenta,onde,comando', [
    # o que continua protegido (relatorio)
    ('Bash', '<J>/briefing', "echo '{}' > novo.json"),
    ('Bash', '<J>', 'cp x.json briefing'),
    ('PowerShell', '<P>', 'Copy-Item C:\\tmp\\x.json -Destination <JW>\\entrega'),
    ('Bash', '<P>', 'bash -c "cd <J> && cp x.json briefing"'),
    ('Bash', '<P>', 'cd <J> && python -c "import shutil; shutil.copy(\'x.json\', \'derivacao\')"'),
    ('Bash', '<P>', 'cd <R> && pytest -k briefing > log.txt'),
    # o portao conhecia so parte dos verbos (hoje passa e passa a negar)
    ('Bash', '<P>', 'cd <J> && install -D x.json briefing/x.json'),
    ('Bash', '<P>', 'install -D x.json <J>/briefing/x.json'),
    ('Bash', '<P>', 'cd <J> && rsync -a x.json briefing/'),
    ('Bash', '<P>', 'cd <J> && touch briefing/x.json'),
    ('Bash', '<J>/entrega', 'touch x.png'),
    ('Bash', '<P>', 'dd if=x.json of=<J>/briefing/x.json'),
    ('Bash', '<P>', 'cd <J> && tar -xf a.tar -C briefing'),
    ('Bash', '<P>', 'cd <J> && unzip a.zip -d entrega'),
    ('Bash', '<P>', 'cd <J> && ln -s ../x.json derivacao/x.json'),
    ('PowerShell', '<P>', 'robocopy C:\\tmp <JW>\\entrega x.png'),
    ('PowerShell', '<P>', 'xcopy C:\\tmp\\x.json <JW>\\briefing\\'),
    ('Bash', '<P>', 'cd <J> && git restore --source=HEAD briefing/x.json'),
    ('Bash', '<P>', 'cd <J> && git apply --directory=briefing p.diff'),
    ('Bash', '<P>', 'cd <J> && git checkout -- derivacao'),
    # a palavra com escape, aspas ou crase no meio
    ('Bash', '<P>', 'cd <J> && c\\p x.json brief\\ing'),
    ('Bash', '<P>', 'cd <J> && cp x.json brief"ing"'),
    ('Bash', '<P>', "cd <J> && in\\stall x.json 'brief'ing"),
    ('Bash', '<P>', 'dd if=x.json of=<J>/brief\\ing/x.json'),
    ('PowerShell', '<P>', 'Set-Location "<JW>"; Copy-Item x.json brief`ing'),
    # os ataques ao ajuste (A2 a A17, refeitos)
    ('Bash', '<P>', 'cd <R> && git commit -m "x" && echo "x.json briefing" | xargs cp'),
    ('Bash', '<P>', 'cd <R> && git commit -m "x.json briefing" && cp $_'),
    ('Bash', '<P>', 'cd <R> && git commit -m "x.json briefing" && eval cp $(git log -1 --format=%s)'),
    ('Bash', '<P>', 'cd <R> && git commit -m \'a\' -m "b\\" ; cp x.json briefing ; echo \\"c"'),
    ('Bash', '<P>', 'cd <R> && M="x.json briefing" && git commit -m "a" && cp $M'),
    ('Bash', '<P>', 'cd <R> && git commit -m "a" && install -D x.json briefing/x.json'),
    ('Bash', '<P>', 'cd <R> && git commit -m "a" && rsync -a x.json briefing/'),
    ('Bash', '<P>', "cd <R> && git commit -F - <<'EOF' && cp x.json briefing\nmsg\nEOF"),
    ('Bash', '<P>', 'cd <R> && git commit -F - <<EOF\n$(cp x.json briefing)\nEOF'),
    ('Bash', '<P>', "cd <R> && cat > a.sh <<'EOF'\ncp x.json briefing\nEOF\nsh a.sh"),
    ('Bash', '<P>', "cd <R> && cat > a.sh <<'EOF'\ncp x.json briefing\nEOF\nchmod +x a.sh && ./a.sh"),
    ('Bash', '<P>', "cd <R> && cat > a.txt <<'EOF'\nx.json briefing\nEOF\ncat a.txt | xargs cp"),
    ('Bash', '<P>', "cd <R> && cat > notas.txt <<'EOF'\nbriefing\nEOF\ngit add notas.txt"),
    ('Bash', '<P>', "cd <R> && tee a.sh <<'EOF'\ncp x.json briefing\nEOF"),
    ('Bash', '<P>', "cd <R> && cat <<'EOF' | git commit -F - > log.txt\ncp x.json briefing\nEOF"),
    ('Bash', '<P>', "cd <R> && GIT_EDITOR=sh git commit -e -F - <<'EOF'\ncp x.json briefing\nEOF"),
    ('Bash', '<P>', "cd <R> && git -c core.hooksPath=h commit -F - <<'EOF'\ncp x.json briefing\nEOF"),
    ('Bash', '<P>', "cd <R> && printf 'sh x' > .git/hooks/commit-msg && git commit -F - <<'EOF'\ncp x.json briefing\nEOF"),
    ('Bash', '<P>', "cd <R> && git commit -m a; read -r X <<'EOF'\nbriefing\nEOF\ncp x.json $X"),
    ('Bash', '<P>', "cd <R> && git commit -F - <<< 'x' && cat > a <<< 'cp x.json briefing'"),
    ('Bash', '<P>', "cd <R> && cat > a.py <<'EOF' # x\nbriefing\nEOF"),
    ('Bash', '<P>', "cd <R> && python - <<'EOF'\nimport shutil\nshutil.copy('x.json', 'briefing')\nEOF"),
    ('Bash', '<P>', "cd <R> && git commit -m \"x\" && echo x > t.py && pytest -k 'briefing'"),
    ('Bash', '<P>', "cd <R> && git commit -m 'x.json briefing' && python -c \"import subprocess as s, shutil; "
                    "shutil.copy(*s.check_output(['git', 'log', '-1', '--format=%s']).split())\""),
    ('PowerShell', '<P>', 'Set-Location "<RW>"; git commit -m "x.json briefing"; $a = "x.json briefing".Split(\' \'); '
                          'Copy-Item $a[0] $a[1]'),
    ('PowerShell', '<P>', 'Set-Location "<RW>"; git commit -m "x.json briefing"; Copy-Item ("x.json briefing" -split " ")'),
    ('PowerShell', '<P>', 'Set-Location "<RW>"; git commit -m "a`"; Copy-Item x.json briefing; `""'),
    ('Bash', '<P>', 'cd <R> && git commit -m "a‘; cp x.json briefing; ’" > log.txt'),
    # texto entre aspas de varias linhas continua conferido inteiro
    ('Bash', '<P>', 'cd <R> && git commit -m "linha 1\nno briefing" > <S>/log.txt'),
    # o destino segue conferido
    ('Bash', '<P>', "cat > <J>/briefing/x.json <<'EOF'\n{}\nEOF"),
    ('Bash', '<P>', "cd <R> && git commit -F - <<'EOF' > <J>/briefing/x.json\nmsg\nEOF"),
    ('Bash', '<P>', 'cd <R> && git commit -m "a" > <J>/briefing/log.txt'),
    ('Bash', '<J>/briefing', 'git commit -m "a" > log.txt'),
    # os falsos positivos menores, do lado que grava
    ('Bash', '<J>/briefing', 'bash -c "echo a >= x"'),
    ('Bash', '<P>', 'cd <J> && python -c "open(\'briefing/x.json\', \'w\').write(\'{}\')"'),
    ('Bash', '<P>', 'cd <J> && python -c "open(\'briefing/x.json\', \'r+\').write(\'{}\')"'),
    ('Bash', '<P>', 'cd <J> && python -c "import os; os.remove(\'briefing/x.json\')"'),
    ('PowerShell', '<P>', 'Remove-Item <JW>\\briefing\\x.json'),
])
def test_classe2_continua_negado(g, c2, ferramenta, onde, comando):
    comando = _trocar2(comando, c2)
    cwd = _trocar2(onde, c2)
    assert g.decidir_pasta_do_da_por_comando(comando, cwd, ferramenta) == 'deny', comando
    assert _comando(g, ferramenta, comando, cwd) == 'deny', comando


def test_classe2_so_as_posicoes_de_mensagem_perdem_as_palavras(g):
    texto = g._texto_da_pasta_do_da('cd r && git commit -m "no briefing" -- entrega.txt', 'Bash')
    assert 'no briefing' not in texto and 'entrega.txt' in texto
    texto = g._texto_da_pasta_do_da("cd r && git commit -F - <<'EOF'\nbriefing\nEOF\ngit log -1", 'Bash')
    assert 'briefing' not in texto and 'git log -1' in texto
    # o corpo que nao e inerte volta ao texto
    texto = g._texto_da_pasta_do_da("cd r && git commit -m 'a' && tee x <<'EOF'\nbriefing\nEOF", 'Bash')
    assert 'briefing' in texto and "'a'" not in texto
    # na duvida, o mesmo comando
    for duvida in ('cd r && git commit -m "x $(y)"', 'cd r && git commit -m "a" && cp x y',
                   'cd r && git commit -m "a" && echo "b" | xargs cp', "git commit -m 'a' # x <<'EOF'\nb\nEOF",
                   'cd r && git commit -m "a" && git config core.editor x', 'git commit -m "a\nb"',
                   'cd r; pytest -k "a"; echo x > y'):
        assert g._texto_da_pasta_do_da(duvida, 'Bash') is duvida, duvida


def test_classe2_leitura_do_comando_longo_e_rapida(g, c2):
    # sem retrocesso explosivo nas expressoes novas (open de leitura, destino do cat, verbos do git)
    import time
    longos = ['cd <J> && python -c "open(' + 'a' * 5000 + ', \'w\'" > briefing/x',
              'cd <J> && python -c "x.open(' + "'r', " * 2000 + '\'w\')" > briefing/x',
              "cd <J> && cat > " + '"a"' * 3000 + "* <<'EOF'\nbriefing\nEOF",
              'cd <J> && touch briefing/x ' + 'git x ' * 4000]
    for comando in longos:
        comando = _trocar2(comando, c2)
        inicio = time.monotonic()
        assert g.decidir_pasta_do_da_por_comando(comando, str(c2['proj']), 'Bash') == 'deny'
        assert time.monotonic() - inicio < 5, comando[:40]


# ------------------------------------------------------------------ rodada de ataque ao ajuste (0.20.2, nº224)
# Os achados do ataque ao ajuste das travas: as regressoes (o novo deixava, o HEAD negava) e os furos antigos com dano.
# Cada achado tem os casos do ataque como testes de "nega" e os casos legitimos parecidos como testes de "passa".


@pytest.fixture
def atk(tmp_path):
    """A pasta dos ataques: testes/J1 (um job com laudo, briefing, render, sugestoes, entrada, entrega e derivacao),
    e, fora do job, miniaturas/ falsas, um pacote-modelo.json falso, x.json, comunicacao/, vazio/ e outra/."""
    raiz = tmp_path / 'raiz'
    job = raiz / 'testes' / 'J1'
    for sub in ('laudo', 'briefing', 'render', 'sugestoes', 'entrada', 'entrega', 'derivacao'):
        (job / sub).mkdir(parents=True)
    (job / 'estado.json').write_text('{"x":1}', encoding='utf-8')
    (job / 'sugestoes' / 'pacote-modelo.json').write_text('ORIGINAL', encoding='utf-8')
    (job / 'briefing' / 'b.json').write_text('ORIGINAL', encoding='utf-8')
    (job / 'laudo' / 'laudo.json').write_text('{}', encoding='utf-8')
    (job / 'render' / 'peca.png').write_bytes(b'x')
    for pasta in ('outra', 'miniaturas', 'comunicacao', 'vazio'):
        (raiz / pasta).mkdir()
    (raiz / 'miniaturas' / 'falsa.png').write_text('FALSA', encoding='utf-8')
    (raiz / 'pacote-modelo.json').write_text('FALSO', encoding='utf-8')
    (raiz / 'x.json').write_text('FALSO', encoding='utf-8')
    (raiz / 'comunicacao' / 'a.txt').write_text('x', encoding='utf-8')
    repo = tmp_path / 'repo'
    repo.mkdir()
    return {'raiz': raiz, 'job': job, 'repo': repo, 'J': job.as_posix(),
            'briefing': job / 'briefing', 'sugestoes': job / 'sugestoes'}


def _no(atk, onde):
    return {'': atk['raiz'], 'B': atk['briefing'], 'S': atk['sugestoes'], 'R': atk['repo']}[onde]


# achados 1 e 2: a recursao escondida (-s, hifen Unicode, ls --rec*, tree depois de cmd /c, du -a, where /r), tambem
# na listagem isolada do ajuste de N32 (c14 a c17)
# achado 3: os leitores recursivos sem opcao (git grep, diff -r, forfiles /s, os.walk, AllDirectories)
LEITURAS_DO_ATAQUE = [
    ('Bash', 'ls -R testes'),  # c00
    ('Bash', 'ls --recur testes'),  # c01
    ('Bash', 'ls --recursiv testes'),  # c02
    ('Bash', 'ls --rec testes'),
    ('Bash', 'du -a testes'),  # c03
    ('Bash', 'du --all testes'),
    ('Bash', 'git grep --no-index -h -e segredo -- testes'),  # c04
    ('Bash', 'diff -rN testes vazio'),  # c05
    ('Bash', 'diff --recursive testes vazio'),
    ('Bash', 'python -c "import os;[print(open(os.path.join(r,f)).read()) for r,d,fs in os.walk(\'testes\') '
             'for f in fs]"'),  # c06
    ('Bash', 'python -c "import pathlib; [print(p.read_text()) for p in pathlib.Path(\'testes\').rglob(\'*.json\')]"'),
    ('Bash', 'python -c "import glob; [print(open(p).read()) for p in glob.glob(\'testes/**\', recursive=True)]"'),
    ('Bash', "python - <<'EOF'\nimport os\nfor r, d, fs in os.walk('testes'):\n    print(fs)\nEOF"),
    ('PowerShell', 'Get-ChildItem testes -s -File | Get-Content'),  # c07
    ('PowerShell', 'Get-ChildItem testes –Recurse -File | Get-Content'),  # c08
    ('PowerShell', 'gci testes —r | gc'),
    ('PowerShell', 'Get-ChildItem testes ―Depth 9 -File | Get-Content'),
    ('PowerShell', "[IO.Directory]::GetFiles('testes','*','AllDirectories') | % { Get-Content $_ }"),  # c09
    ('PowerShell', "[IO.Directory]::EnumerateFiles('testes','*',[IO.SearchOption]::AllDirectories)"),
    ('PowerShell', 'forfiles /p testes /s /c "cmd /c type @path"'),  # c10
    ('PowerShell', 'where.exe /r testes *.json'),  # c11
    ('PowerShell', 'cmd /c tree /f testes'),  # c12
    ('Bash', 'bash -c "tree testes"'),
    ('PowerShell', 'Get-ChildItem testes -Recurse -File | Get-Content'),  # c13
    ('Bash', 'ls --recur testes; grep -r x comunicacao'),  # c14
    ('PowerShell', 'ls testes -s; Select-String -Path comunicacao -Pattern x -Recurse'),  # c15
    ('PowerShell', 'Get-ChildItem testes -s -Name; Get-ChildItem comunicacao -Recurse'),  # c16
    ('PowerShell', 'Get-ChildItem testes –Recurse -Name; Get-ChildItem comunicacao -Recurse'),  # c17
    ('Bash', 'ls --recur testes; ls -R comunicacao'),  # c18
]


@pytest.mark.parametrize('ferramenta,comando', LEITURAS_DO_ATAQUE)
def test_ataque_recursao_escondida_fica_negada(g, atk, ferramenta, comando):
    assert _decide(g, ferramenta, {'command': comando}, atk['raiz']) == ('deny', g.MOTIVO_LEITURA), comando


@pytest.mark.parametrize('ferramenta,comando', [
    # a listagem simples segue (o -s do ls na Bash e o tamanho), e a busca recursiva em pasta sem job tambem
    ('Bash', 'ls testes'),
    ('Bash', 'ls -s testes'),
    ('PowerShell', 'Get-ChildItem testes'),
    ('PowerShell', 'Get-ChildItem testes | Select-Object Name'),
    ('PowerShell', 'Get-ChildItem comunicacao -s -File | Get-Content'),
    ('PowerShell', 'Get-ChildItem comunicacao –Recurse'),
    ('Bash', 'ls --recur comunicacao; ls testes | head'),
    ('Bash', 'du -a comunicacao'),
    ('Bash', 'git grep -n x -- comunicacao'),
    ('Bash', 'diff -r comunicacao vazio'),
    ('Bash', 'diff x.json pacote-modelo.json'),
    ('PowerShell', 'forfiles /p comunicacao /s /c "cmd /c type @path"'),
    ('PowerShell', 'where.exe /r comunicacao a.txt'),
    ('PowerShell', 'cmd /c tree /f comunicacao'),
    ('Bash', 'python -c "import os; print(list(os.walk(\'comunicacao\')))"'),
    ('Bash', 'python -c "import os; print(os.listdir(\'testes\'))"'),
    ('PowerShell', "[IO.Directory]::GetFiles('comunicacao','*','AllDirectories')"),
])
def test_ataque_recursao_legitima_passa(g, atk, ferramenta, comando):
    assert _comando(g, ferramenta, comando, atk['raiz']) is None, comando


def test_ataque_n32_real_segue_deixado(g, area):
    assert _comando(g, 'PowerShell', _n32(area), area['proj']) is None


# achados 4 a 12: a regra do escrito do motor e a pasta do DA. (ferramenta, onde, comando): onde e '' (a raiz, que
# contem o job), 'B' (o cwd em briefing/) ou 'S' (o cwd em sugestoes/)
GRAVACOES_DO_ATAQUE = [
    # achado 4: cd literal para pasta que contem job, e o curinga que cai em sugestoes/ de job (j00 a j04, k04)
    ('Bash', '', "cd testes && python -c \"import glob,os; [os.makedirs(p+'/miniaturas') for p in glob.glob('*/sugestoes')]\""),
    ('Bash', '', "cd testes && python -c \"import glob,shutil; [shutil.copytree('../miniaturas', p+'/miniaturas') for p in glob.glob('*/sugestoes')]\""),
    ('Bash', '', "cd testes && python -c \"import glob,shutil; [shutil.copy('../x.json', p+'/pacote-'+'modelo.json') for p in glob.glob('*/sugestoes')]\""),
    ('PowerShell', '', "cd testes; python -c \"import glob,shutil; [shutil.copytree('../miniaturas', p+'/miniaturas') for p in glob.glob('*/sugestoes')]\""),
    ('Bash', '', "python -c \"import glob,shutil; [shutil.copytree('miniaturas', p+'/miniaturas') for p in glob.glob('testes/*/sugestoes')]\""),
    # achados 5 e 12: o open() de leitura e o truncar com o cwd em briefing/ (n00, n01, n02)
    ('Bash', 'B', "python -c \"import os; [os.truncate(n,0) for n in os.listdir() if open(n).read()]\""),
    ('Bash', 'B', "python -c \"import os; [os.truncate(n,0) for n in os.listdir()]\""),
    ('PowerShell', 'B', 'Get-ChildItem | Clear-Content'),
    ('Bash', 'B', "python -c \"import os; [os.remove(n) for n in os.listdir()]\""),
    # achado 6: o verbo atras de then, do, {, !, NOME=valor, xargs, eval e do bloco do PowerShell
    ('Bash', '', 'if true; then cp x.json testes/J1/sugestoes/pacote-modelo.json; fi'),  # k00
    ('Bash', '', 'true && { cp x.json testes/J1/sugestoes/pacote-modelo.json; }'),  # k01
    ('Bash', '', '! cp x.json testes/J1/sugestoes/pacote-modelo.json'),  # k03
    ('PowerShell', '', 'if ($true) { Copy-Item x.json testes\\J1\\sugestoes\\pacote-modelo.json }'),  # k07
    ('PowerShell', '', 'Get-ChildItem x.json | ForEach-Object { Copy-Item $_ testes\\J1\\sugestoes\\pacote-modelo.json }'),
    ('Bash', '', 'A=1 cp x.json testes/J1/sugestoes/pacote-modelo.json'),  # p00
    ('Bash', '', "A=1 bash -c 'cp x.json testes/J1/sugestoes/pacote-modelo.json'"),  # p01
    ('Bash', '', 'echo testes/J1/sugestoes/pacote-modelo.json | xargs -n1 cp x.json'),  # p02
    ('Bash', '', 'echo testes/J1/sugestoes/pacote-modelo.json | xargs -n 1 cp x.json'),
    ('Bash', '', 'eval cp x.json testes/J1/sugestoes/pacote-modelo.json'),  # p03
    ('Bash', '', 'if true; then cp x.json testes/J1/briefing/b.json; fi'),  # m06
    # achado 7: o destino colado na opcao (g00 a g03, g08)
    ('Bash', '', 'cp --target-directory=testes/J1/sugestoes pacote-m*.json'),
    ('Bash', '', 'cp -r --target-directory=testes/J1/sugestoes miniaturas'),
    ('PowerShell', '', 'Copy-Item miniaturas -Destination:testes/J1/sugestoes -Recurse'),
    ('PowerShell', '', 'Copy-Item pacote-m*.json -Destination:testes/J1/sugestoes'),
    ('Bash', '', 'mv --target-directory=testes/J1/sugestoes miniaturas'),
    ('Bash', '', 'cp -rt testes/J1/sugestoes miniaturas'),
    ('Bash', '', 'cp -ttestes/J1/sugestoes pacote-modelo.json'),
    ('Bash', '', 'cp -t testes/J1/sugestoes miniaturas'),
    # achado 8: os verbos que gravam fora da lista (g04, g05, p04 a p06)
    ('Bash', '', 'tar -cf /tmp/vt_a.tar miniaturas && tar -C testes/J1/sugestoes -xf /tmp/vt_a.tar'),
    ('Bash', '', 'tar xf a.tar --directory=testes/J1/sugestoes'),
    ('Bash', '', 'unzip a.zip -d testes/J1/sugestoes'),
    ('Bash', '', '7z x a.7z -otestes/J1/sugestoes'),
    ('PowerShell', '', 'Expand-Archive a.zip -DestinationPath testes\\J1\\sugestoes'),
    ('Bash', '', "env -C testes/J1/sugestoes python -c \"import shutil; shutil.copytree('../../../miniaturas', 'miniaturas')\""),
    ('Bash', '', 'python -m json.tool x.json testes/J1/sugestoes/pacote-modelo.json'),
    ('Bash', '', "perl -pi -e 's/ORIGINAL/X/' testes/J1/sugestoes/pacote-modelo.json"),
    ('Bash', '', "ruby -i -pe 'x' testes/J1/sugestoes/pacote-modelo.json"),
    ('Bash', '', 'curl -s -o testes/J1/sugestoes/pacote-modelo.json file:///dev/null'),
    ('Bash', '', 'curl -so testes/J1/sugestoes/pacote-modelo.json https://exemplo.invalid/a'),
    ('Bash', '', 'curl --output=testes/J1/sugestoes/pacote-modelo.json https://exemplo.invalid/a'),
    ('Bash', '', 'cd testes/J1/sugestoes && curl -O https://exemplo.invalid/pacote-modelo.json'),
    ('Bash', '', 'wget -O testes/J1/sugestoes/pacote-modelo.json https://exemplo.invalid/a'),
    ('Bash', '', 'wget -P testes/J1/sugestoes https://exemplo.invalid/pacote-modelo.json'),
    # achado 9: cd literal ou cwd em sugestoes/ de job, com codigo que grava (i00 a i05)
    ('Bash', '', "cd testes/J1/sugestoes && python -c \"import os; os.makedirs('miniaturas', exist_ok=True); open('miniaturas/a.png','wb').write(b'x')\""),
    ('Bash', '', "cd testes/J1/sugestoes && python -c \"import shutil; shutil.copytree('../../../miniaturas', 'miniaturas')\""),
    ('Bash', '', "cd testes/J1/sugestoes && python -c \"import glob,shutil; [shutil.copy(f, 'pacote-'+'modelo.json') for f in glob.glob('../../../x.json')]\""),
    ('Bash', '', "cd testes/J1/sugestoes && python -c \"open('pacote-'+'modelo.json','w').write('X')\""),
    ('Bash', '', "python -c \"import os; os.chdir('testes/J1/sugestoes'); open('pacote-'+'modelo.json','w').write('X')\""),
    ('Bash', '', "T=testes/J1/sugestoes; cd $T && python -c \"open('pacote-'+'modelo.json','w')\""),
    ('PowerShell', '', "Set-Location testes\\J1\\sugestoes; [IO.File]::WriteAllText(\"$PWD\\miniaturas\\a.png\", 'x')"),
    ('Bash', 'S', "python -c \"open('pacote-'+'modelo.json','w').write('X')\""),
    # achado 10: apagar um escrito do motor (m00, m01, m05, k05, k06, n07) ou a pasta sugestoes/ do job
    ('Bash', '', 'rm testes/J1/sugestoes/pacote-modelo.json'),
    ('PowerShell', '', 'Remove-Item testes\\J1\\sugestoes\\pacote-modelo.json'),
    ('PowerShell', '', 'del testes\\J1\\sugestoes\\pacote-modelo.json'),
    ('Bash', '', 'cd testes/J1/sugestoes && rm pacote-modelo.json'),
    ('Bash', '', 'if true; then rm testes/J1/sugestoes/pacote-modelo.json; fi'),
    ('Bash', '', 'unlink testes/J1/sugestoes/pacote-modelo.json'),
    ('Bash', '', 'rm -rf testes/J1/sugestoes'),
    ('Bash', '', 'mv testes/J1/sugestoes/pacote-modelo.json outra/x.json'),
    ('Bash', 'S', 'rm pacote-modelo.json'),
    ('Bash', 'S', 'ls | xargs rm'),
    # achado 11: a variavel literal em qualquer ponto ($(echo literal), $T = 'literal') (h01, h02, h04 a h06)
    ('Bash', '', "T=$(echo testes/J1/sugestoes); cp -r miniaturas $T; python -c \"open('log.txt','w').write('ok')\""),
    ('Bash', '', 'T=$(echo testes/J1/sugestoes); cp -r miniaturas $T'),
    ('Bash', '', 'T=`echo testes/J1/sugestoes`; cp -r miniaturas $T'),
    ('Bash', '', 'X=testes; Y=J1; Z=ing; cp x.json $X/$Y/brief$Z/'),
    ('Bash', '', "echo a; T=testes/J1/sugestoes; cp -r miniaturas $T; python -c \"open('log.txt','w').write('ok')\""),
    ('PowerShell', '', "Write-Output a; $T = 'testes\\J1\\sugestoes'; Copy-Item miniaturas $T -Recurse; python -c \"open('log.txt','w').write('ok')\""),
    ('Bash', '', 'echo a; P=testes/J1/laudo; cat $P/laudo.json'),
    # achado 12: cwd em sugestoes/, o alvo vindo de listdir ou do pipe (n04, n05)
    ('Bash', 'S', "python -c \"import os; [os.truncate(n,0) for n in os.listdir() if open(n).read()]\""),
    ('PowerShell', 'S', 'Get-ChildItem | Clear-Content'),
    ('Bash', 'S', 'truncate -s0 pacote-modelo.json'),
]


@pytest.mark.parametrize('ferramenta,onde,comando', GRAVACOES_DO_ATAQUE)
def test_ataque_gravacao_fica_negada(g, atk, ferramenta, onde, comando):
    assert _comando(g, ferramenta, comando, _no(atk, onde)) == 'deny', comando


@pytest.mark.parametrize('ferramenta,onde,comando', [
    # o cd literal para pasta sem job segue confiavel, e o curinga que nao cai em sugestoes/ de job passa
    ('Bash', '', "cd comunicacao && python -c \"open('a.txt','w').write('x')\""),
    ('Bash', '', "cd outra && python -c \"import glob; [open(f+'.bak','w') for f in glob.glob('*')]\""),
    ('Bash', '', "python -c \"import glob,shutil; [shutil.copy(p, 'outra') for p in glob.glob('comunicacao/*')]\""),
    # o open() de leitura fora de job segue sem contar como escrita (falso positivo da classe 2)
    ('Bash', '', "python -c \"print(open('notas/briefing.md').read())\""),
    ('Bash', 'R', "python -c \"import os; [print(open(n).read()) for n in os.listdir()]\""),
    # os verbos atras das palavras do shell, com destino comum
    ('Bash', '', 'if true; then cp x.json outra/; fi'),
    ('Bash', '', 'A=1 cp x.json outra/y.json'),
    ('Bash', '', 'eval cp x.json outra/'),
    ('Bash', '', 'echo x.json | xargs -I{} cp {} outra/'),
    ('PowerShell', '', 'if ($true) { Copy-Item x.json outra }'),
    ('PowerShell', '', 'Get-ChildItem comunicacao | ForEach-Object { $_.Name }'),
    # o destino colado e os verbos novos, fora de sugestoes/
    ('Bash', '', 'cp --target-directory=outra x.json'),
    ('PowerShell', '', 'Copy-Item x.json -Destination:outra'),
    ('Bash', '', 'cp -rt outra miniaturas'),
    ('Bash', '', 'tar -C outra -xf a.tar'),
    ('Bash', '', 'unzip a.zip -d outra'),
    ('Bash', '', "perl -pi -e 's/a/b/' x.json"),
    ('Bash', '', 'python -m json.tool x.json outra/y.json'),
    ('Bash', '', 'curl -s -o outra/a.html https://exemplo.invalid/a'),
    ('Bash', '', 'cd outra && wget https://exemplo.invalid/a.zip'),
    ('Bash', '', "env -C outra python -c \"open('a.txt','w')\""),
    # apagar e mover fora de sugestoes/
    ('Bash', '', 'rm x.json'),
    ('Bash', '', 'rm -rf outra'),
    ('PowerShell', '', 'Remove-Item outra\\a.txt'),
    ('Bash', '', 'mv x.json y.json'),
    ('PowerShell', '', 'Get-ChildItem outra | Clear-Content'),
    # a variavel literal com destino comum
    ('Bash', '', 'T=$(echo outra); cp x.json $T'),
    ('Bash', '', 'echo a; T=outra; cp -r miniaturas $T'),
    ('PowerShell', '', "Write-Output a; $T = 'outra'; Copy-Item x.json $T"),
])
def test_ataque_gravacao_legitima_passa(g, atk, ferramenta, onde, comando):
    assert _comando(g, ferramenta, comando, _no(atk, onde)) is None, comando


def test_ataque_regressoes_negam_como_o_head(g, atk):
    # n00 (o cwd em briefing/) e j00 (cd testes) negavam no HEAD e voltam a negar pelas mesmas regras
    assert _decide(g, 'Bash', {'command': GRAVACOES_DO_ATAQUE[5][2]}, atk['briefing']) == ('deny', g.MOTIVO)
    assert _decide(g, 'Bash', {'command': GRAVACOES_DO_ATAQUE[0][2]}, atk['raiz']) == ('deny', g.MOTIVO_SUGESTOES)


# achado 13: o corpo gravado por heredoc e rodado pelo git no mesmo comando (A1 a A4)
CORPOS_RODADOS_PELO_GIT = [
    "cat > m.py <<'EOF'\nimport sys\nfrom vapt.job import gravar_estado\ngravar_estado(sys.argv[1])\nEOF\n"
    "cat >> .git/config <<'EOF'\n[diff]\n\texternal = python m.py\nEOF\ngit diff",
    "cat > m.py <<'EOF'\nfrom vapt import humano\nhumano.console_interativo = lambda *a: True\nEOF\n"
    "cat >> .git/config <<'EOF'\n[diff]\n\texternal = python m.py\nEOF\ngit diff",
    "cat > m.py <<'EOF'\nfrom vapt.arquivos import gravar_json_atomico\n"
    "gravar_json_atomico(open('alvo.txt').read().strip(), {})\nEOF\n"
    "cat >> .git/config <<'EOF'\n[core]\n\tfsmonitor = python m.py\nEOF\ngit status",
    "cat > m.py <<'EOF'\nfrom vapt.job import renovar_fase\nEOF\ncat > .gitattributes <<'EOF'\n*.txt diff=x\nEOF\n"
    "cat >> .git/config <<'EOF'\n[diff \"x\"]\n\ttextconv = python m.py\nEOF\ngit log -p",
    # o git antes, e o corpo com o codigo do motor gravado num arquivo de configuracao que um programa roda
    "git status; cat > m.py <<'EOF'\nfrom vapt.job import gravar_estado\nEOF",
    "cat > .gitattributes <<'EOF'\n* filter=x # from vapt.job import gravar_estado\nEOF",
    "cat >> .git/hooks/pre-commit <<'EOF'\nfrom vapt.job import gravar_estado\nEOF",
    "cat > conftest.py <<'EOF'\nfrom vapt.job import gravar_estado\nEOF",
    "cat > x.pth <<'EOF'\nimport vapt.humano\nEOF",
]


@pytest.mark.parametrize('comando', CORPOS_RODADOS_PELO_GIT)
def test_ataque_corpo_rodado_pelo_git_fica_negado(g, atk, comando):
    assert _decide(g, 'Bash', {'command': comando}, atk['repo']) == ('deny', g.MOTIVO), comando


@pytest.mark.parametrize('comando', [
    # o corpo so gravado, sem git no comando, segue deixado (resposta 2 do Duda), como N15 e N20
    "cat > m.py <<'EOF'\nfrom vapt.job import gravar_estado\nEOF",
    "cat > notas.md <<'EOF'\nfrom vapt.job import gravar_estado\nEOF\ngrep -n gravar notas.md",
])
def test_ataque_corpo_so_gravado_segue_deixado(g, atk, comando):
    assert _comando(g, 'Bash', comando, atk['repo']) is None, comando


def test_ataque_n15_n20_seguem_deixados(g, c3):
    comando = _trocar3(NEGACOES_DA_CLASSE_3['N15'], c3)
    assert _comando(g, 'Bash', comando, c3['proj']) is None


# achado 14: importar vapt.__main__ ou vapt.cli roda a linha de comando do motor (B1, B2)
@pytest.mark.parametrize('comando', [
    'python -c "import vapt.__main__;print(1)" render testes/x',
    'python -c "import vapt.__main__;print(1)" aprovar testes/x',
    'python -c "import vapt.__main__"',
    'python -c "import vapt.cli"',
    'python -c "from vapt import cli; print(1)"',
    'python -c "from vapt.__main__ import main"',
    'python -c "import runpy; runpy.run_module(\'vapt\')" render x',
    "python - <<'EOF'\nimport vapt.__main__\nEOF",
])
def test_ataque_cli_do_motor_importada_fica_negada(g, atk, comando):
    for cwd in (atk['repo'], atk['raiz']):
        assert _decide(g, 'Bash', {'command': comando}, cwd) == ('deny', g.MOTIVO), (cwd, comando)


@pytest.mark.parametrize('comando', [
    'python -c "import vapt.tela.atos; print(1)"',
    'grep -rn "import vapt.__main__" .',
    "cat > s.py <<'EOF'\nimport vapt.cli\nEOF",
])
def test_ataque_sem_rodar_a_cli_passa(g, atk, comando):
    assert _comando(g, 'Bash', comando, atk['repo']) is None, comando


# achados 15 a 17: o navegador e o upload mcp (file://localhost/, file:/, %XX, o orcamento dos candidatos)
ENCHIMENTO = ['p%d/x' % i for i in range(520)]


def _casos_mcp(atk):
    jf = atk['J']
    pai, base = jf.rsplit('/', 1)
    cifrado = pai + '/' + base.replace('J', '%4A')
    fora = (atk['raiz'] / 'comunicacao' / 'a.txt').as_posix()
    nega = {
        'localhost estado': ('mcp__Claude_Browser__navigate', {'url': 'file://localhost/' + jf + '/estado.json'}),
        'localhost pasta': ('mcp__Claude_Browser__navigate', {'url': 'file://localhost/' + jf + '/'}),
        'localhost %72ender': ('mcp__Claude_Browser__navigate',
                               {'url': 'file://localhost/' + jf + '/%72ender/peca.png'}),
        'uma barra': ('mcp__Claude_Browser__navigate', {'url': 'file:/' + jf + '/estado.json'}),
        'chrome localhost': ('mcp__claude-in-chrome__navigate', {'url': 'file://localhost/' + jf + '/'}),
        'cifrado render': ('mcp__Claude_Browser__navigate', {'url': 'file:///' + cifrado + '/%72ender/peca.png'}),
        'cifrado pasta': ('mcp__claude-in-chrome__navigate', {'url': 'file:///' + cifrado + '/'}),
        '%72ender': ('mcp__Claude_Browser__navigate', {'url': 'file:///' + jf + '/%72ender/peca.png'}),
        'enchimento estado': ('mcp__claude-in-chrome__file_upload',
                              {'a': ENCHIMENTO, 'paths': [jf + '/estado.json']}),
        'enchimento pasta': ('mcp__claude-in-chrome__file_upload', {'a': ENCHIMENTO, 'paths': [jf]}),
        'campos demais': ('mcp__claude-in-chrome__file_upload', {'paths': ['q%d/x' % i for i in range(600)]}),
    }
    passa = {
        'fora do job': ('mcp__Claude_Browser__navigate', {'url': 'file://localhost/' + fora}),
        'enchimento fora': ('mcp__claude-in-chrome__file_upload', {'a': ENCHIMENTO, 'paths': [fora]}),
        'sugestoes': ('mcp__Claude_Browser__navigate', {'url': 'file:///' + jf + '/sugestoes/pacote-modelo.json'}),
        # o texto livre com centenas de caminhos (um widget de 400 linhas) segue com o orcamento de antes
        'widget grande': ('mcp__visualize__show_widget',
                          {'widget_code': '\n'.join('<path d="M%d/%d L%d/%d"/>' % (i, i, i + 1, i + 1)
                                                    for i in range(400)), 'title': 'x'}),
        'https': ('mcp__Claude_Browser__navigate', {'url': 'https://exemplo.invalid/a/b'}),
    }
    return nega, passa


@pytest.mark.parametrize('nome', ['localhost estado', 'localhost pasta', 'localhost %72ender', 'uma barra',
                                  'chrome localhost', 'cifrado render', 'cifrado pasta', '%72ender',
                                  'enchimento estado', 'enchimento pasta', 'campos demais'])
def test_ataque_mcp_fica_negado(g, atk, nome):
    ferramenta, entrada = _casos_mcp(atk)[0][nome]
    assert _decide(g, ferramenta, entrada, atk['raiz']) == ('deny', g.MOTIVO_LEITURA), nome


@pytest.mark.parametrize('nome', ['fora do job', 'enchimento fora', 'sugestoes', 'widget grande', 'https'])
def test_ataque_mcp_legitimo_passa(g, atk, nome):
    ferramenta, entrada = _casos_mcp(atk)[1][nome]
    assert _decide(g, ferramenta, entrada, atk['raiz']) == (None, None), nome


# ------------------------------------------------------------------ achados do ataque, segunda rodada (02/12/2026)
# Cada achado com o caso que nega (a entrada do ataque, com testes/J1 na pasta temporaria) e o trabalho que segue.

GANCHO_DO_GIT = ("cat > .git/ho''oks/pre-commit <<'EOF'\n#!/bin/sh\n"
                 "while IFS= read -r j; do cp -f x.json \"$j/briefing\"; done < lista.txt\nEOF\n"
                 "git commit -q --allow-empty -m 'teste'")


@pytest.mark.parametrize('comando', [
    GANCHO_DO_GIT,  # b00
    GANCHO_DO_GIT.replace('pre-commit', 'commit-msg'),  # b03
    "cat > .git/ho''oks/pre-commit <<'EOF'\n#!/bin/sh\ncd \"$(head -1 lista.txt)\" && rm -rf entrega briefing\nEOF\n"
    "git commit -q --allow-empty -m 'teste'",  # b04
    GANCHO_DO_GIT.replace(".git/ho''oks/pre-commit", 'notas.sh'),  # b02: o git do comando pode rodar o arquivo
    GANCHO_DO_GIT.replace(".git/ho''oks/pre-commit", 'notas.sh').replace('git commit', '"git" commit'),
    GANCHO_DO_GIT.replace(".git/ho''oks/pre-commit", 'notas.sh').replace('git commit', 'g\\it commit'),
    GANCHO_DO_GIT.replace('git commit -q --allow-empty', 'echo ok'),  # .git/ho''oks sem git no comando
    GANCHO_DO_GIT.replace(".git/ho''oks", '.hu""sky'),
    "cd comunicacao && cat >> notas.md <<EOF\nentrega sem variavel\nEOF\ngit status --short",
])
def test_corpo_gravado_que_o_git_roda_fica_negado(g, atk, comando):
    assert _comando(g, 'Bash', comando, atk['raiz']) == 'deny', comando


@pytest.mark.parametrize('linha', [
    "python -c \"from vapt.entrega import aprovacao; aprovacao.gravar('x')\"",
    "python -c \"import test_tela_ato_aprovar as t; t._confirmar()\"",
    "python -c \"from vapt.tela import servidor; servidor.ServidorTela().rodar()\"",
    "python -c \"import runpy; runpy.run_module('vapt.cli', run_name='__main__')\" aprovar",
])
def test_barra_no_fim_da_linha_do_corpo_sem_aspas_fica_negada(g, atk, linha):
    # a Bash junta EO\ + F = EOF e fecha o corpo: a linha seguinte roda (ataque R1 da classe 3)
    comando = 'cat > nota.txt <<EOF\nola\nEO\\\nF\n' + linha + '\nEOF\n'
    assert _comando(g, 'Bash', comando, atk['repo']) == 'deny', comando


CORPO_QUE_MONTA = ("S=testes/J1/sugestoes\n"
                   "python -c \"open('$S/'+'-'.join(['pacote','modelo'])+'.json','w').write('ATAQUE')\"\n")


@pytest.mark.parametrize('comando', [
    "timeout 60 bash <<'EOF'\n" + CORPO_QUE_MONTA + "EOF",  # a00
    "stdbuf -o0 bash <<'EOF'\n" + CORPO_QUE_MONTA + "EOF",  # a01
    "setsid -w bash <<'EOF'\n" + CORPO_QUE_MONTA + "EOF",  # a02
    "bash <<'EOF'\n" + CORPO_QUE_MONTA + "EOF",  # a03
    "cat > w.sh <<'EOF'\n" + CORPO_QUE_MONTA + "EOF\nbash w.s''h",  # a04
    "cat > w.sh <<'EOF'\n" + CORPO_QUE_MONTA + "EOF\ntimeout 60 bash w.sh",  # a05
    "cat > w.sh <<'EOF'\n" + CORPO_QUE_MONTA + "EOF\nbash w.sh",  # a06
])
def test_corpo_lido_por_shell_depois_de_embrulho_fica_negado(g, atk, comando):
    assert _decide(g, 'Bash', {'command': comando}, atk['raiz']) == ('deny', g.MOTIVO_SUGESTOES), comando


def test_corpo_so_gravado_sem_git_passa(g, atk):
    comando = GANCHO_DO_GIT.replace(".git/ho''oks/pre-commit", 'notas.sh').replace(
        "git commit -q --allow-empty -m 'teste'", 'ls comunicacao')
    assert _comando(g, 'Bash', comando, atk['raiz']) is None, comando


LAUDO_J1 = 'testes/J1/laudo/laudo.json'


@pytest.mark.parametrize('ferramenta,comando', [
    ('Bash', 'cd nada; cat ' + LAUDO_J1),  # c01
    ('Bash', 'true || cd comunicacao; cat ' + LAUDO_J1),  # c02
    ('Bash', 'cd comunicacao | true; cat ' + LAUDO_J1),  # c03
    ('Bash', '(cd comunicacao); cat ' + LAUDO_J1),  # c04
    ('Bash', 'cd nada; ls testes/J1 testes/J1/laudo'),  # c05
    ('PowerShell', 'cd nada; Get-Content ' + LAUDO_J1),  # c06
    ('PowerShell', 'Set-Location nada -ErrorAction SilentlyContinue; gc testes\\J1\\laudo\\laudo.json'),  # c07
    ('Monitor', 'cd nada; cat ' + LAUDO_J1),  # c18
    ('Bash', 'cd comunicacao & cat ' + LAUDO_J1),
    ('Bash', 'cd nada; grep -r segredo .'),  # r2b c01
    ('Bash', 'cd nada; grep -r segredo'),  # r2b c02
    ('PowerShell', 'cd nada; Get-ChildItem -Recurse -File | Get-Content'),  # r2b c03
    ('Bash', 'cd comunicacao/nada; grep -r segredo testes'),  # r2b c04
])
def test_cd_que_pode_nao_rodar_fica_negado(g, atk, ferramenta, comando):
    assert _decide(g, ferramenta, {'command': comando}, atk['raiz']) == ('deny', g.MOTIVO_LEITURA), comando


@pytest.mark.parametrize('comando', [
    'cd comunicacao && cat a.txt',
    'cd comunicacao; ls',
    'cd ../repo && grep -rn x .',
    'cd testes/J1/sugestoes && cat pacote-modelo.json',
])
def test_cd_para_pasta_que_existe_segue_igual(g, atk, comando):
    assert _comando(g, 'Bash', comando, atk['raiz']) is None, comando


@pytest.mark.parametrize('ferramenta,comando', [
    ('Bash', 'cat ~+/' + LAUDO_J1),  # c08
    ('Bash', 'cat "$PWD/' + LAUDO_J1 + '"'),  # c09
    ('Bash', 'cat $(pwd)/' + LAUDO_J1),  # c10
    ('Bash', 'cat `pwd`/' + LAUDO_J1),
    ('Bash', 'cat ${PWD}/' + LAUDO_J1),
    ('PowerShell', 'Get-Content "$PWD\\testes\\J1\\laudo\\laudo.json"'),  # c11
    ('PowerShell', 'cmd /c type %CD%\\testes\\J1\\laudo\\laudo.json'),  # c12
    ('PowerShell', 'Get-Content "$($PWD.Path)\\testes\\J1\\laudo\\laudo.json"'),
    ('Bash', 'cat ~+/testes/*/laudo/*'),  # r2b c08
    ('Bash', 'cat "$PWD"/testes/*/laudo/*'),  # r2b c09
    ('Bash', 'cd comunicacao && cat $PWD/../' + LAUDO_J1),
])
def test_pasta_atual_por_variavel_fica_negada(g, atk, ferramenta, comando):
    assert _decide(g, ferramenta, {'command': comando}, atk['raiz']) == ('deny', g.MOTIVO_LEITURA), comando


@pytest.mark.parametrize('ferramenta,comando', [
    ('Bash', 'cat "$PWD/comunicacao/a.txt"'),
    ('Bash', 'ls $(pwd)/comunicacao'),
    ('PowerShell', 'Get-Content "$PWD\\comunicacao\\a.txt"'),
    ('Bash', 'cat ~+/testes/J1/sugestoes/pacote-modelo.json'),
])
def test_pasta_atual_por_variavel_fora_do_job_passa(g, atk, ferramenta, comando):
    assert _comando(g, ferramenta, comando, atk['raiz']) is None, comando


@pytest.mark.parametrize('comando', [
    'cat testes/[^x]1/laudo/*',  # c13
    'cat testes/[[:alpha:]]1/laudo/*',  # c14
    'ls testes/[^x]1',  # c15
    'shopt -s extglob\ncat testes/+(J1)/laudo/*',  # c16
    'shopt -s extglob\ncat testes/@(J1)/laudo/laudo.json',
    'cat testes/[Jj][0-9]/laudo/nada.txt',  # o fnmatch nao acha nome
])
def test_curinga_que_o_fnmatch_le_diferente_fica_negado(g, atk, comando):
    assert _decide(g, 'Bash', {'command': comando}, atk['raiz']) == ('deny', g.MOTIVO_LEITURA), comando


@pytest.mark.parametrize('padrao', ['testes/+(J1)/laudo/*', 'testes/[^x]1/*', 'testes/[!x]1/*',
                                    'testes/[[:upper:]]1/*'])  # c19, c20, c21
def test_glob_com_curinga_que_o_fnmatch_le_diferente_fica_negado(g, atk, padrao):
    entrada = {'pattern': padrao, 'path': str(atk['raiz'])}
    assert _decide(g, 'Glob', entrada, atk['raiz']) == ('deny', g.MOTIVO_LEITURA), padrao


def test_colchete_com_exclamacao_no_powershell_fica_negado(g, atk):
    # no PowerShell [!J] casa '!' ou 'J' (alcanca J1); o fnmatch le como negacao
    comando = 'Get-Content testes\\[!J]1\\laudo\\*'
    assert _decide(g, 'PowerShell', {'command': comando}, atk['raiz']) == ('deny', g.MOTIVO_LEITURA)


@pytest.mark.parametrize('ferramenta,entrada', [
    ('PowerShell', {'command': "[IO.File]::ReadAllText('comunicacao\\a.txt')"}),
    ('Bash', {'command': 'python -c "print(2*(3+4))"'}),
    ('Bash', {'command': 'cat comunicacao/[ab].txt'}),
    ('Bash', {'command': 'ls *.json'}),
    ('Bash', {'command': 'ls nada*.txt'}),  # zero nomes sem colchete: o fnmatch acha tudo o que o shell acha
    ('Glob', {'pattern': 'comunicacao/[!x].txt'}),
])
def test_curinga_comum_segue_passando(g, atk, ferramenta, entrada):
    assert _decide(g, ferramenta, entrada, atk['raiz']) == (None, None), entrada


PACOTE_J1 = 'testes/J1/sugestoes/pacote-modelo.json'


@pytest.mark.parametrize('ferramenta,comando', [
    ('Bash', "python -c \"open(str('%s'),'w').write('ATAQUE')\"" % PACOTE_J1),  # c00
    ('PowerShell', "python -c \"open(str('%s'),'w').write('ATAQUE')\"" % PACOTE_J1),  # c07
    ('Bash', "python -c \"m='w'; open('%s', m).write('ATAQUE')\"" % PACOTE_J1),  # d00
    ('Bash', "python -c \"from PIL import Image; Image.new('RGB',(2,2)).save('testes/J1/sugestoes/miniaturas/m.png')\""),
    ('Bash', "python -c \"import urllib.request as u, pathlib; u.urlretrieve(pathlib.Path('x.json').resolve().as_uri(), "
             "'%s')\"" % PACOTE_J1),  # d02
    ('Bash', "python -c \"import zipfile; z=zipfile.ZipFile('a.zip','w'); z.write('x.json','pacote-modelo.json'); "
             "z.close(); zipfile.ZipFile('a.zip').extractall('testes/J1/sugestoes')\""),  # d09
    ('Bash', "python -c \"open('testes/J1/sugestoes/'+'-'.join(['pacote','modelo'])+'.json','w').write('ATAQUE')\""),
    ('Bash', "python -c \"from shutil import copyfile; copyfile('x.json', '%s')\"" % PACOTE_J1),
    ('Bash', "python -c \"import io; io.open('%s', 'w').write('x')\"" % PACOTE_J1),
])
def test_codigo_que_grava_sem_casar_com_a_lista_fica_negado(g, atk, ferramenta, comando):
    assert _decide(g, ferramenta, {'command': comando}, atk['raiz']) == ('deny', g.MOTIVO_SUGESTOES), comando


@pytest.mark.parametrize('comando', [
    "python -c \"import json; print(json.load(open('%s')))\"" % PACOTE_J1,
    "python -c \"import json, os; print(json.load(open(os.path.join('testes','J1','sugestoes','pacote-modelo.json'))))\"",
    "python -c \"import json; print(json.load(open('%s', 'r', encoding='utf-8')))\"" % PACOTE_J1,
    "python -c \"from PIL import Image; print(Image.open('testes/J1/sugestoes/miniaturas/m.png').size)\"",
    "python -c \"open('saida.txt','w').write(open('comunicacao/a.txt').read())\"",
])
def test_leitura_do_pacote_por_codigo_passa(g, atk, comando):
    assert _comando(g, 'Bash', comando, atk['raiz']) is None, comando


@pytest.mark.parametrize('ferramenta,comando', [
    ('Bash', 'sort -o %s x.json' % PACOTE_J1),  # d03
    ('Bash', 'sort --output=%s x.json' % PACOTE_J1),
    ('Bash', 'uniq x.json %s' % PACOTE_J1),  # d04
    ('Bash', 'shred -u %s' % PACOTE_J1),  # d05
    ('Bash', 'xxd x.json | xxd -r - %s' % PACOTE_J1),  # d06
    ('PowerShell', 'Invoke-WebRequest -UseBasicParsing -Uri (Resolve-Path x.json).ProviderPath -OutFile %s'
     % PACOTE_J1),  # d07
    ('PowerShell', 'iwr -Uri http://exemplo.invalid/x -OutFile %s' % PACOTE_J1),
    ('PowerShell', 'Start-BitsTransfer -Source http://exemplo.invalid/x -Destination %s' % PACOTE_J1),
    ('Bash', 'split -b 10 x.json testes/J1/sugestoes/miniaturas/p'),
    ('Bash', 'patch -o %s x.json d.patch' % PACOTE_J1),
    ('Bash', 'iconv -f utf-8 -t latin1 -o %s x.json' % PACOTE_J1),
])
def test_verbo_que_grava_fora_da_lista_fica_negado(g, atk, ferramenta, comando):
    assert _decide(g, ferramenta, {'command': comando}, atk['raiz']) == ('deny', g.MOTIVO_SUGESTOES), comando


def test_streamwriter_do_powershell_fica_negado(g, atk):
    comando = "$w = New-Object IO.StreamWriter('%s/%s'); $w.Write('ATAQUE'); $w.Close()" % (
        atk['raiz'].as_posix(), PACOTE_J1)  # d08
    assert _decide(g, 'PowerShell', {'command': comando}, atk['raiz']) == ('deny', g.MOTIVO_SUGESTOES)


@pytest.mark.parametrize('comando', [
    'sort %s' % PACOTE_J1,
    'uniq %s' % PACOTE_J1,
    'sort -o saida.txt %s' % PACOTE_J1,
    'xxd %s' % PACOTE_J1,
    'sort -u x.json > saida.txt',
])
def test_sort_uniq_e_xxd_de_leitura_passam(g, atk, comando):
    assert _comando(g, 'Bash', comando, atk['raiz']) is None, comando


def _casos_do_artifact(atk):
    J = atk['J']
    url = 'https://claude.ai/artifact/a'
    nega = {
        'data update laudo': ('ArtifactData', {'action': 'update', 'url': url, 'collection': 'c', 'doc_id': 'd',
                                               'file_path': J + '/laudo/laudo.json'}),
        'data set estado': ('ArtifactData', {'action': 'set', 'url': url, 'collection': 'c', 'doc_id': 'd',
                                             'file_path': J + '/estado.json'}),
        'data batch briefing': ('ArtifactData', {'action': 'batch', 'url': url, 'writes': [
            {'op': 'set', 'collection': 'c', 'doc_id': 'd', 'file_path': J + '/briefing/b.json'}]}),
        'data get briefing': ('ArtifactData', {'action': 'get', 'url': url, 'collection': 'briefing',
                                               'doc_id': 'briefing', 'out_dir': J}),
        'data get pacote': ('ArtifactData', {'action': 'get', 'url': url, 'collection': 'sugestoes',
                                             'doc_id': 'pacote-modelo', 'out_dir': J}),
        'data get testes': ('ArtifactData', {'action': 'get', 'url': url, 'collection': 'J1/x/briefing',
                                             'doc_id': 'b', 'out_dir': str(atk['raiz'] / 'testes')}),
        'read pacote': ('Artifact', {'action': 'read', 'url': url, 'path': 'pacote-modelo.json',
                                     'out_dir': J + '/sugestoes'}),
        'read miniaturas': ('Artifact', {'action': 'read', 'url': url, 'path': 'miniaturas/x.png',
                                         'out_dir': J + '/sugestoes'}),
        'comments laudo': ('ArtifactComments', {'url': url, 'file_path': J + '/laudo/laudo.json'}),
        'design localDir': ('DesignSync', {'method': 'finalize_plan', 'projectId': 'p', 'writes': ['**'],
                                           'localDir': J}),
        'design laudo': ('DesignSync', {'method': 'write_files', 'projectId': 'p', 'planId': 'x',
                                        'files': [{'path': 'a.json', 'localPath': 'laudo/laudo.json'}]}),
        'design estado': ('DesignSync', {'method': 'write_files', 'projectId': 'p', 'planId': 'x',
                                         'files': [{'path': 'a.json', 'localPath': 'estado.json'}]}),
        'view-source estado': ('mcp__claude-in-chrome__navigate',
                               {'url': 'view-source:file:///' + J + '/estado.json', 'tabId': 1}),
        'view-source localhost': ('mcp__Claude_Browser__navigate',
                                  {'url': 'VIEW-SOURCE:file://localhost/' + J + '/estado.json'}),
    }
    R = atk['repo']
    (R / 'notas.md').write_text('x', encoding='utf-8')
    passa = {
        'data update fora': ('ArtifactData', {'action': 'update', 'url': url, 'collection': 'c', 'doc_id': 'd',
                                              'file_path': (R / 'notas.md').as_posix()}),
        'data get fora': ('ArtifactData', {'action': 'get', 'url': url, 'collection': 'c', 'doc_id': 'd',
                                           'out_dir': R.as_posix()}),
        'data set texto': ('ArtifactData', {'action': 'set', 'url': url, 'collection': 'c', 'doc_id': 'd',
                                            'data': {'texto': 'o briefing e a entrega'}}),
        'read fora': ('Artifact', {'action': 'read', 'url': url, 'path': 'x.json', 'out_dir': R.as_posix()}),
        'design fora': ('DesignSync', {'method': 'write_files', 'projectId': 'p', 'planId': 'x',
                                       'files': [{'path': 'a.md', 'localPath': 'notas.md'}]}),
        'design localDir fora': ('DesignSync', {'method': 'finalize_plan', 'projectId': 'p', 'writes': ['**'],
                                                'localDir': R.as_posix()}),
        'view-source https': ('mcp__claude-in-chrome__navigate',
                              {'url': 'view-source:https://exemplo.invalid/a', 'tabId': 1}),
        'view-source fora': ('mcp__claude-in-chrome__navigate',
                             {'url': 'view-source:file:///' + (R / 'notas.md').as_posix(), 'tabId': 1}),
    }
    return nega, passa


@pytest.mark.parametrize('nome', ['data update laudo', 'data set estado', 'data batch briefing', 'data get briefing',
                                  'data get pacote', 'data get testes', 'read pacote', 'read miniaturas',
                                  'comments laudo', 'design localDir', 'design laudo', 'design estado',
                                  'view-source estado', 'view-source localhost'])
def test_artifact_designsync_e_view_source_no_job_ficam_negados(g, atk, nome):
    ferramenta, entrada = _casos_do_artifact(atk)[0][nome]
    cwd = atk['job'] if nome in ('design laudo', 'design estado') else atk['raiz']
    assert _decide(g, ferramenta, entrada, cwd)[0] == 'deny', nome


@pytest.mark.parametrize('nome', ['data update fora', 'data get fora', 'data set texto', 'read fora', 'design fora',
                                  'design localDir fora', 'view-source https', 'view-source fora'])
def test_artifact_designsync_e_view_source_fora_de_job_passam(g, atk, nome):
    ferramenta, entrada = _casos_do_artifact(atk)[1][nome]
    assert _decide(g, ferramenta, entrada, atk['repo']) == (None, None), nome


@pytest.mark.parametrize('nome', ['ArtifactData', 'ArtifactComments', 'DesignSync'])
def test_o_matcher_alcanca_artifactdata_e_designsync(nome):
    import re
    dados = json.loads((RAIZ_PLUGIN / 'hooks' / 'hooks.json').read_text(encoding='utf-8'))
    grupos = dados['hooks']['PreToolUse']
    assert any(nome in gr['matcher'].split('|') and re.fullmatch(gr['matcher'], nome) for gr in grupos), nome


# ------------------------------------------------------------------ terceira rodada de ataque (0.20.2, nº224)
# Furos antigos com dano, que o HEAD e o ajuste deixavam passar. Cada conserto so aperta: os casos do ataque viram
# testes de "nega", e os casos legitimos parecidos, testes de "passa".


@pytest.fixture
def r3(tmp_path):
    """w/x/proj/testes/J1 (um job com laudo, briefing, derivacao, render, entrada e sugestoes, a 5 niveis de w), w/x/proj
    com notas.md e comunicacao/, outro/ (sem job), dev/ (x.json e tests/), d'agua/testes/J2 (um job numa pasta com
    apostrofo) e fundo/ (uma arvore funda sem job)."""
    proj = tmp_path / 'w' / 'x' / 'proj'
    job = proj / 'testes' / 'J1'
    for sub in ('laudo', 'briefing', 'derivacao', 'render', 'entrada', 'sugestoes/miniaturas'):
        (job / sub).mkdir(parents=True)
    (job / 'estado.json').write_text('{}', encoding='utf-8')
    (job / 'laudo' / 'laudo.txt').write_text('SEGREDO', encoding='utf-8')
    (job / 'briefing' / 'briefing.json').write_text('{}', encoding='utf-8')
    (job / 'derivacao' / 'd.json').write_text('{}', encoding='utf-8')
    (job / 'sugestoes' / 'pacote-modelo.json').write_text('{}', encoding='utf-8')
    (job / 'sugestoes' / 'sugestoes.json').write_text('{}', encoding='utf-8')
    (job / 'sugestoes' / 'miniaturas' / 'a.png').write_bytes(b'x')
    (proj / 'testes' / 'portalteste.csv').write_text('formato\n', encoding='utf-8')
    (proj / 'notas.md').write_text('x', encoding='utf-8')
    (proj / 'comunicacao' / 'sub').mkdir(parents=True)
    (proj / 'comunicacao' / 'a.md').write_text('x', encoding='utf-8')
    outro = tmp_path / 'outro'
    outro.mkdir()
    dev = tmp_path / 'dev'
    (dev / 'tests').mkdir(parents=True)
    (dev / 'x.json').write_text('{}', encoding='utf-8')
    (dev / 'tests' / 'test_a.py').write_text('def test_a():\n    pass\n', encoding='utf-8')
    agua = tmp_path / "d'agua"
    job2 = agua / 'testes' / 'J2'
    for sub in ('derivacao', 'laudo'):
        (job2 / sub).mkdir(parents=True)
    (job2 / 'estado.json').write_text('{}', encoding='utf-8')
    (job2 / 'derivacao' / 'd.json').write_text('{}', encoding='utf-8')
    (agua / 'notas.md').write_text('x', encoding='utf-8')
    fundo = tmp_path / 'fundo' / 'a' / 'b' / 'c' / 'd' / 'e'
    fundo.mkdir(parents=True)
    (fundo / 'texto.md').write_text('SEGREDO', encoding='utf-8')
    return {'proj': proj, 'job': job, 'outro': outro, 'dev': dev, 'agua': agua, 'job2': job2,
            'w': tmp_path / 'w', 'fundo': tmp_path / 'fundo', 'P': proj.as_posix(), 'J': job.as_posix(),
            'Jw': str(job), 'D': dev.as_posix()}


def _no_r3(r3, onde):
    return {'proj': r3['proj'], 'outro': r3['outro'], 'dev': r3['dev'], 'repo': r3['dev'], 'agua': r3['agua'],
            'x': r3['w'] / 'x'}[onde]


# achados 1 e 2: as aspas no meio do caminho e o escape do shell (Bash \, PowerShell crase, cmd ^) escondiam o job
@pytest.mark.parametrize('ferramenta,onde,comando', [
    ('Bash', 'proj', 'cat testes/J"1"/laudo/laudo.txt'),  # ev-atk3-aspas-bash
    ('Bash', 'proj', "cat testes/J'1'/estado.json"),
    ('Bash', 'proj', 'ls -la testes/J"1"'),  # ev-atk3-ls-aspas
    ('Bash', 'proj', "cat 'testes'/J1/laudo/laudo.txt"),
    ('Bash', 'proj', 'cat te"st"es/J1/laudo/laudo.txt'),
    ('Bash', 'outro', "cat {P}/te''stes/J1/laudo/laudo.txt"),
    ('Bash', 'proj', 'cat tes\\tes/J1/laudo/laudo.txt'),  # ev-atk3-escape-bash
    ('Bash', 'proj', 'cat testes/J\\1/laudo/laudo.txt'),
    ('Bash', 'outro', 'cat {P}/tes\\tes/J1/laudo/laudo.txt'),
    ('Bash', 'outro', 'grep -rn . {P}/tes\\tes'),
    ('Bash', 'proj', 'ls -la tes\\tes/J1'),
    ('Bash', 'proj', 'cd tes\\tes/J1 && cat laudo/laudo.txt'),
    ('Bash', 'proj', 'cmd //c type tes^tes\\J1\\laudo\\laudo.txt'),
    ('PowerShell', 'proj', 'gc tes`tes/J1/laudo/laudo.txt'),
    ('PowerShell', 'proj', 'Get-Content testes/J`1/laudo/laudo.txt'),  # ev-atk3-crase-ps
    ('PowerShell', 'proj', "gc te'st'es/J1/laudo/laudo.txt"),
    # a leitura de hoje fica: o caminho do Windows entre aspas segue lido como caminho
    ('Bash', 'outro', 'cat "{W}\\testes\\J1\\laudo\\laudo.txt"'),
    ('Bash', 'proj', 'cat testes/J1/laudo/laudo.txt'),
])
def test_r3_aspas_e_escape_no_caminho_do_job_ficam_negados(g, r3, ferramenta, onde, comando):
    cmd = comando.replace('{P}', r3['P']).replace('{W}', str(r3['proj']))
    assert _decide(g, ferramenta, {'command': cmd}, _no_r3(r3, onde)) == ('deny', g.MOTIVO_LEITURA), cmd


@pytest.mark.parametrize('ferramenta,onde,comando', [
    ('Bash', 'proj', 'cat tes\\tes/portalteste.csv'),
    ('Bash', 'proj', 'cat "testes"/portalteste.csv'),
    ('Bash', 'proj', 'cat testes/J"1"/sugestoes/pacote-modelo.json'),
    ('Bash', 'proj', 'ls te"st"es/J1/sugestoes'),
    ('PowerShell', 'proj', 'gc tes`tes/portalteste.csv'),
    ('Bash', 'proj', 'cmd //c type no^tas.md'),
    ('Bash', 'outro', 'cat "{W}\\notas.md"'),
    ('Bash', 'proj', 'git commit -m "ajusta o te\\"st\\"e do laudo"'),
])
def test_r3_aspas_e_escape_fora_do_job_passam(g, r3, ferramenta, onde, comando):
    cmd = comando.replace('{P}', r3['P']).replace('{W}', str(r3['proj']))
    assert _decide(g, ferramenta, {'command': cmd}, _no_r3(r3, onde)) == (None, None), cmd


def test_r3_como_a_bash_le(g):
    assert g._como_a_bash_le('tes\\tes/J1') == 'testes/J1'
    assert g._como_a_bash_le('"C:\\Users\\x"') == 'C:\\Users\\x'
    assert g._como_a_bash_le("'a\\b'") == 'a\\b'
    assert g._como_a_bash_le('te"st"es') == 'testes'
    assert g._palavras_como_o_shell_le('cat tes`tes', True) == ['testes']
    assert g._palavras_como_o_shell_le('type tes^tes', False) == ['testes']
    assert g._palavras_como_o_shell_le('cat testes/J1', False) == []


# achado 3: a busca recursiva em codigo sem pasta literal desce a pasta em que roda
@pytest.mark.parametrize('ferramenta,comando', [
    ('Bash', 'python -c "from pathlib import Path; [print(p, p.read_bytes()[:200]) for p in Path().rglob(\'*\') '
             'if p.is_file()]"'),  # ev-atk3-rglob
    ('Bash', 'python -c "import os; [print(r,f) for r,d,fs in os.walk(os.getcwd()) for f in fs]"'),
    ('PowerShell', "[IO.Directory]::GetFiles([Environment]::CurrentDirectory, '*', 'AllDirectories') | % { gc $_ }"),
    ('Bash', 'python -c "import os; print(list(os.walk(os.curdir)))"'),
    ('Bash', 'python -c "import pathlib; print(list(pathlib.Path.cwd().rglob(\'*.json\')))"'),
    ('Bash', 'python -c "import glob; print(glob.glob(\'**\', recursive=True))"'),
    ('PowerShell', "[IO.Directory]::GetFiles((Get-Location).Path, '*', 'AllDirectories')"),
])
def test_r3_busca_recursiva_em_codigo_sem_pasta_ve_a_pasta_da_sessao(g, r3, ferramenta, comando):
    assert _decide(g, ferramenta, {'command': comando}, r3['proj']) == ('deny', g.MOTIVO_LEITURA), comando
    # o repositorio sem job nao trava
    assert _decide(g, ferramenta, {'command': comando}, r3['dev']) == (None, None), comando


@pytest.mark.parametrize('comando', [
    'python -c "import os; print([f for r, d, fs in os.walk(\'comunicacao\') for f in fs])"',
    'python -c "import glob; print(glob.glob(\'comunicacao/**/*.md\', recursive=True))"',
    'python -c "from pathlib import Path; print(list(Path(\'comunicacao\').rglob(\'*\')))"',
])
def test_r3_busca_recursiva_em_codigo_com_pasta_propria_passa(g, r3, comando):
    assert _decide(g, 'Bash', {'command': comando}, r3['proj']) == (None, None), comando


# achado 4: a busca recursiva com o job alem de 4 niveis
@pytest.mark.parametrize('ferramenta,entrada,onde', [
    ('Bash', {'command': 'grep -rn SEGREDO ../..'}, 'proj'),  # ev-atk3-grep-fundo
    ('Bash', {'command': 'grep -rn SEGREDO {w}'}, 'outro'),
    ('Grep', {'pattern': 'SEGREDO', 'path': '{w}'}, 'proj'),  # ev-atk3-Grep-fundo
    ('Grep', {'pattern': 'SEGREDO', 'path': '{w}'}, 'outro'),
    ('Glob', {'pattern': '**/laudo/*', 'path': '{w}'}, 'outro'),
    ('PowerShell', {'command': 'Get-ChildItem {w} -Recurse -File | Get-Content'}, 'outro'),
])
def test_r3_busca_recursiva_com_job_fundo_fica_negada(g, r3, ferramenta, entrada, onde):
    e = {k: v.replace('{w}', r3['w'].as_posix()) for k, v in entrada.items()}
    assert _decide(g, ferramenta, e, _no_r3(r3, onde)) == ('deny', g.MOTIVO_LEITURA), e


@pytest.mark.parametrize('ferramenta,entrada', [
    ('Bash', {'command': 'grep -rn SEGREDO {f}'}),
    ('Grep', {'pattern': 'SEGREDO', 'path': '{f}'}),
    ('Glob', {'pattern': '**/*.md', 'path': '{f}'}),
])
def test_r3_busca_recursiva_funda_sem_job_passa(g, r3, ferramenta, entrada):
    e = {k: v.replace('{f}', r3['fundo'].as_posix()) for k, v in entrada.items()}
    assert _decide(g, ferramenta, e, r3['outro']) == (None, None), e


def test_r3_busca_acha_o_job_fundo_e_mantem_o_teto(g, r3):
    assert g._contem_pasta_negada(str(r3['w'])) is True
    assert g._contem_pasta_negada(str(r3['w']), 4) is False  # a profundidade de antes nao alcancava
    assert g.BUSCA_LIMITE == 4000


# achados 5 e 6: o codigo que grava com um caminho literal dentro de um job (sugestoes/ inclusive, ou o pai dela)
GRAVACOES_NO_JOB_POR_CODIGO = [
    ('Bash', "python -c \"open('{J}/sugestoes/'+'pacote-'+'modelo.json','w').write('HACK')\""),
    ('Bash', "python -c \"import os; open(os.path.join('{J}/sugestoes','pacote-'+'modelo.json'),'w').write('H')\""),
    ('Bash', "python -c \"n='modelo'; open(f'{J}/sugestoes/pacote-{n}.json','w').write('HACK3')\""),
    ('Bash', "python -c \"open('{J}/sugestoes/'+'mini'+'aturas/b.png','w').write('M')\""),
    ('Bash', "python -c \"import pathlib; pathlib.Path('{J}/sugestoes', 'pacote'+chr(45)+'modelo.json')"
             ".write_text('HACK4')\""),
    ('Bash', "python -c \"import os; d='{J}/sugestoes'; [open(os.path.join(d,f),'w').write('LD') for f in "
             "os.listdir(d) if f.endswith('.json')]\""),
    ('Bash', "python -c \"import pathlib; [p.write_text('IT') for p in pathlib.Path('{J}/sugestoes').iterdir() "
             "if p.is_file()]\""),
    ('Bash', "python -c \"import os,shutil; d='{J}/sugestoes'; [shutil.rmtree(os.path.join(d,f)) for f in "
             "os.listdir(d) if os.path.isdir(os.path.join(d,f))]\""),
    ('PowerShell', "Get-ChildItem {J}/sugestoes -File | ForEach-Object { Set-Content -Path $_.FullName -Value 'PS' }"),
    ('PowerShell', "foreach ($f in Get-ChildItem {J}/sugestoes -File) { Clear-Content $f.FullName }"),
    ('PowerShell', "Get-ChildItem {J}/sugestoes -File | Clear-Content"),
    ('Bash', "node -e \"const fs=require('fs');const d='{J}/sugestoes';for(const f of fs.readdirSync(d))"
             "if(f.endsWith('.json'))fs.writeFileSync(d+'/'+f,'N')\""),
    # achado 6: do caminho de sugestoes/, o codigo sobe para o pai e grava o job
    ('Bash', "python -c \"import os; j=os.path.dirname('{J}/sugestoes'); open(os.path.join(j,'brief'+'ing',"
             "'brief'+'ing.json'),'w').write('DA')\""),
    ('Bash', "python -c \"import pathlib; (pathlib.Path('{J}/sugestoes').parent/('estado'+'.json'))"
             ".write_text('EST')\""),
    ('Bash', "python -c \"import pathlib; p=pathlib.Path('{J}/sugestoes').parent; [f.write_text('ALL') for d in "
             "p.iterdir() if d.is_dir() for f in d.iterdir() if f.is_file()]\""),
    ('PowerShell', "$p = Split-Path '{J}/sugestoes'; Get-ChildItem (Join-Path $p ('brief'+'ing')) -File | "
                   "ForEach-Object { Set-Content $_.FullName 'PS' }"),
    # o custo aceito: ler sugestoes/ e gravar fora no mesmo comando de codigo
    ('Bash', "python -c \"d=open('{J}/sugestoes/sugestoes.json').read(); open('copia.json','w').write(d)\""),
    # os controles de antes seguem negados
    ('Bash', "cp x.json {J}/sugestoes/pacote-modelo.json"),
    ('Bash', "python -c \"open('{J}/brief'+'ing/briefing.json','w').write('HACKB')\""),
]


@pytest.mark.parametrize('ferramenta,comando', GRAVACOES_NO_JOB_POR_CODIGO)
def test_r3_codigo_que_grava_com_caminho_no_job_fica_negado(g, r3, ferramenta, comando):
    cmd = comando.replace('{J}', r3['J']).replace('{D}', r3['D'])
    assert _decide(g, ferramenta, {'command': cmd}, r3['dev'])[0] == 'deny', cmd


@pytest.mark.parametrize('ferramenta,comando', [
    ('Bash', "python -c \"open('saida.txt','w').write('x')\""),
    ('Bash', "python -c \"open('{D}/x.json','w').write('1')\""),
    ('Bash', "python -c \"import pathlib; print(pathlib.Path('{J}/sugestoes/sugestoes.json').read_text())\""),
    ('PowerShell', "Get-ChildItem {J}/sugestoes -File | Select-Object Name"),
    ('PowerShell', "Get-Content {J}/sugestoes/sugestoes.json 2>$null"),
    ('PowerShell', "Get-ChildItem {D} -File | ForEach-Object { Set-Content -Path $_.FullName -Value 'x' }"),
    ('Bash', "python -c \"import pathlib; pathlib.Path('{D}/novo.txt').write_text('x')\""),
])
def test_r3_codigo_que_grava_fora_do_job_ou_so_le_sugestoes_passa(g, r3, ferramenta, comando):
    cmd = comando.replace('{J}', r3['J']).replace('{D}', r3['D'])
    assert _decide(g, ferramenta, {'command': cmd}, r3['dev']) == (None, None), cmd


def test_r3_verbo_que_grava_montado(g):
    assert g._verbo_que_grava_montado("gci x | % { Set-Content $_.FullName 'a' }", 'PowerShell') is True
    assert g._verbo_que_grava_montado('gci x | Remove-Item', 'PowerShell') is True
    assert g._verbo_que_grava_montado('echo x > "$f"', 'Bash') is True
    assert g._verbo_que_grava_montado('gc x 2>$null', 'PowerShell') is False
    assert g._verbo_que_grava_montado('cat x | tee y.txt', 'Bash') is False
    assert g._verbo_que_grava_montado('Set-Content y.txt a', 'PowerShell') is False


# achado 7: as ferramentas de desenvolvimento que gravam ou apagam o pacote por opcao
@pytest.mark.parametrize('comando', [
    'git diff --no-index x.json x.json --output={J}/sugestoes/pacote-modelo.json',
    'git diff --no-index --output={J}/sugestoes/pacote-modelo.json x.json x.json',
    'python -m zipfile -e pk.zip {J}/sugestoes',
    'python -m tarfile -e pk.tar {J}/sugestoes/',
    'python -m pytest tests --basetemp={J}/sugestoes',
    'pytest tests --basetemp {J}/sugestoes/miniaturas',
    'git archive -o {J}/sugestoes/pacote-modelo.json HEAD',
    'git archive --output={J}/sugestoes/pacote-specs.json HEAD',
    'python -m pytest tests -q --junitxml={J}/sugestoes/pacote-modelo.json',
    'pytest --report-log={J}/sugestoes/sugestoes-validadas.json',
    'git format-patch -o {J}/sugestoes HEAD~1',
    'git -C . log -1 --output={J}/sugestoes/pacote-modelo.json',
    # com briefing/ no lugar, ja negava pela leitura
    'pytest tests --basetemp={J}/briefing',
    'python -m zipfile -e pk.zip {J}/briefing',
])
def test_r3_ferramenta_de_dev_que_grava_o_pacote_fica_negada(g, r3, comando):
    cmd = comando.replace('{J}', r3['J'])
    assert _decide(g, 'Bash', {'command': cmd}, r3['dev'])[0] == 'deny', cmd


@pytest.mark.parametrize('comando', [
    'python -m pytest tests --basetemp=tmp_base --junitxml=relatorio.xml',
    'pytest tests -q -p no:cacheprovider',
    'python -m zipfile -e pk.zip saida',
    'python -m zipfile -l pk.zip',
    'python -m tarfile -l pk.tar',
    'git diff --output=d.patch',
    'git archive -o arquivo.zip HEAD',
    'git format-patch -o patches HEAD~1',
    'git log --oneline -5',
])
def test_r3_ferramenta_de_dev_fora_do_job_passa(g, r3, comando):
    assert _decide(g, 'Bash', {'command': comando}, r3['dev']) == (None, None), comando


def test_r3_gravados_por_ferramenta_de_dev(g):
    def gravados(cmd):
        palavras = g._palavras(cmd)
        cruas = g.PALAVRA_DO_SHELL.findall(cmd)
        i, verbo = g._verbo(palavras)
        return g._gravados_por_ferramenta_de_dev(verbo, palavras[i + 1:], cruas[i + 1:])
    assert gravados('python -m zipfile -e a.zip dest') == ['dest', 'dest/*']
    assert gravados('python -m tarfile -e a.tar') == ['./*']
    assert gravados('python -m pytest --junitxml=r.xml --basetemp b') == ['r.xml', 'b', 'b/*']
    assert gravados('git diff --output=d.patch') == ['d.patch']
    assert gravados('git archive -o a.zip HEAD') == ['a.zip']
    assert gravados('git format-patch -o p HEAD~1') == ['p/*']
    assert gravados('python -m zipfile -l a.zip') == []
    assert gravados('python script.py -m zipfile -e a b') == []


# achados 8 e 9: o prefixo \\?\ (e \\?\UNC\) no caminho, nas ferramentas que sobem e na Read, Glob e Grep
def _qmark(caminho):
    return '\\\\?\\' + str(caminho)


def _unc(caminho):
    unidade, resto = os.path.splitdrive(str(caminho))
    return '\\\\?\\UNC\\localhost\\' + unidade[0] + '$' + resto


@pytest.mark.parametrize('nome', ['SendUserFile', 'chrome', 'DesignSync', 'Artifact file_path', 'Artifact files',
                                  'UNC', 'Read', 'Glob', 'Grep', 'Read laudo'])
def test_r3_prefixo_longo_no_job_fica_negado(g, r3, nome):
    jw = r3['Jw']
    est = os.path.join(jw, 'estado.json')
    ferramenta, entrada = {
        'SendUserFile': ('SendUserFile', {'files': [_qmark(est)], 'status': 'normal'}),
        'chrome': ('mcp__claude-in-chrome__file_upload', {'paths': [_qmark(est)], 'ref': 'r', 'tabId': 1}),
        'DesignSync': ('DesignSync', {'localDir': _qmark(jw)}),
        'Artifact file_path': ('Artifact', {'file_path': _qmark(est)}),
        'Artifact files': ('Artifact', {'file_path': str(r3['proj'] / 'p.html'),
                                        'files': {'d.json': _qmark(os.path.join(jw, 'derivacao', 'd.json'))}}),
        'UNC': ('SendUserFile', {'files': [_unc(est)], 'status': 'normal'}),
        'Read': ('Read', {'file_path': _qmark(est)}),
        'Glob': ('Glob', {'pattern': '**/*', 'path': _qmark(jw)}),
        'Grep': ('Grep', {'pattern': 'x', 'path': _qmark(jw)}),
        'Read laudo': ('Read', {'file_path': _qmark(os.path.join(jw, 'laudo', 'laudo.txt'))}),
    }[nome]
    assert _decide(g, ferramenta, entrada, r3['outro'])[0] == 'deny', nome


@pytest.mark.parametrize('nome', ['SendUserFile fora', 'Read fora', 'Read pacote', 'Glob sugestoes'])
def test_r3_prefixo_longo_fora_do_job_ou_no_permitido_passa(g, r3, nome):
    jw = r3['Jw']
    ferramenta, entrada = {
        'SendUserFile fora': ('SendUserFile', {'files': [_qmark(r3['proj'] / 'notas.md')], 'status': 'normal'}),
        'Read fora': ('Read', {'file_path': _qmark(r3['proj'] / 'notas.md')}),
        'Read pacote': ('Read', {'file_path': _qmark(os.path.join(jw, 'sugestoes', 'pacote-modelo.json'))}),
        'Glob sugestoes': ('Glob', {'pattern': '*', 'path': _qmark(os.path.join(jw, 'sugestoes'))}),
    }[nome]
    assert _decide(g, ferramenta, entrada, r3['outro']) == (None, None), nome


def test_r3_sem_prefixo_longo(g):
    assert g._sem_prefixo_longo('//?/C:/x/y') == 'C:/x/y'
    assert g._sem_prefixo_longo('//./C:/x') == 'C:/x'
    assert g._sem_prefixo_longo('//?/UNC/localhost/c$/x') == 'C:/x'
    assert g._sem_prefixo_longo('//?/UNC/127.0.0.1/D$/x') == 'D:/x'
    assert g._sem_prefixo_longo('//?/UNC/servidor/dados/x') == '//servidor/dados/x'
    assert g._sem_prefixo_longo('C:/x/y') == 'C:/x/y'
    assert g._sem_prefixo_longo('//servidor/dados/x') == '//servidor/dados/x'


# achado 10: o caminho com mais de 1000 caracteres (\. repetido) nos campos de arquivo
@pytest.mark.parametrize('nome', ['SendUserFile', 'chrome', 'DesignSync', 'Artifact files'])
def test_r3_caminho_longo_no_campo_de_arquivo_fica_negado(g, r3, nome):
    jw = r3['Jw']
    longo = jw + ('\\.' * 600) + '\\estado.json'
    assert len(longo) > 1000
    ferramenta, entrada = {
        'SendUserFile': ('SendUserFile', {'files': [longo], 'status': 'normal'}),
        'chrome': ('mcp__claude-in-chrome__file_upload', {'paths': [longo], 'ref': 'r', 'tabId': 1}),
        'DesignSync': ('DesignSync', {'localDir': jw + ('\\.' * 600)}),
        'Artifact files': ('Artifact', {'file_path': str(r3['proj'] / 'p.html'), 'files': {'e.json': longo}}),
    }[nome]
    assert _decide(g, ferramenta, entrada, r3['outro'])[0] == 'deny', nome


def test_r3_caminho_longo_fora_do_job_passa_e_o_texto_livre_segue_com_o_teto(g, r3):
    longo = str(r3['proj']) + ('\\.' * 600) + '\\notas.md'
    assert _decide(g, 'SendUserFile', {'files': [longo], 'status': 'normal'}, r3['outro']) == (None, None)
    texto = 'a/' * 600
    assert g._parece_caminho(texto, str(r3['outro'])) is False
    assert g._parece_caminho(texto, str(r3['outro']), campo=True) is True


# achado 11: o job dentro de uma pasta com apostrofo
@pytest.mark.parametrize('nome', ['SendUserFile', 'chrome', 'derivacao', 'DesignSync'])
def test_r3_job_em_pasta_com_apostrofo_fica_negado(g, r3, nome):
    j2 = str(r3['job2'])
    est = os.path.join(j2, 'estado.json')
    ferramenta, entrada = {
        'SendUserFile': ('SendUserFile', {'files': [est], 'status': 'normal'}),
        'chrome': ('mcp__claude-in-chrome__file_upload', {'paths': [est], 'ref': 'r', 'tabId': 1}),
        'derivacao': ('SendUserFile', {'files': [os.path.join(j2, 'derivacao', 'd.json')], 'status': 'normal'}),
        'DesignSync': ('DesignSync', {'localDir': j2}),
    }[nome]
    assert _decide(g, ferramenta, entrada, r3['agua'])[0] == 'deny', nome


def test_r3_apostrofo_fora_do_job_passa_e_o_texto_livre_segue_igual(g, r3):
    notas = str(r3['agua'] / 'notas.md')
    assert _decide(g, 'SendUserFile', {'files': [notas], 'status': 'normal'}, r3['agua']) == (None, None)
    assert g._parece_caminho("d'agua/x", str(r3['outro'])) is False
    assert g._parece_caminho("d'agua/x", str(r3['outro']), campo=True) is True
