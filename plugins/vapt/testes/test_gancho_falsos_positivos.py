# -*- coding: utf-8 -*-
"""Revisao de 23/11/2026 do gancho PreToolUse: os falsos positivos vistos no uso, sem abrir a regra.

  - a palavra solta de um texto livre numa ferramenta mcp__ (a lista de tarefas do app, por exemplo) nao vira caminho so
    por existir uma pasta com esse nome no cwd; o valor inteiro de um campo continua conferido;
  - a leitura pelo terminal acompanha o cd literal feito antes no mesmo comando; o cd que o gancho nao acompanha volta a
    conferencia pelo cwd do evento;
  - as redirecoes que nao gravam arquivo (2>&1, > $null, > /dev/null, > NUL) nao contam como escrita; a redirecao para
    arquivo continua contando.

Revisao de 30/11/2026 (escopo do gancho): o gancho so nega quando a acao toca o territorio do Vapt (uma pasta de job
ou uma pasta que contem job no limite de busca) ou quando o comando e do proprio motor ou um
ato do DA. Fora disso, fonte e PSD sao arquivos comuns (regra A), o nome montado por variavel ou substituicao nao conta
(regra B) e as pastas de nome igual as do job (entrada/, render/, entrega/, briefing/) nao pesam nas ferramentas que
sobem arquivo (regra C). Dentro do territorio, tudo segue negado como antes. Desenho final do dia: as regras do HEAD
intactas e um filtro de saida (categoria global ou territorial, e a evidencia de territorio). Decisoes do Duda: (c) uma
pasta qualquer chamada marcas nao e territorio, so a biblioteca configurada; (d) gravar um estado.json e ler fonte ou PSD
por caminho relativo depois de um cd que o gancho nao acompanha passam fora do territorio.

0.20.1 (nº213, 3; nº223): a regra de marcas e a biblioteca configurada como territorio sairam. As fixtures que ainda
gravam a biblioteca no settings.json de teste provam que o gancho a ignora: ali, so o job conta.

Tudo sintetico: os jobs e os arquivos sao criados na hora, com bytes quaisquer.
"""
import importlib.util
import json
import os
import subprocess
import sys
import time

import pytest

from conftest import RAIZ_PLUGIN

SCRIPT = RAIZ_PLUGIN / 'scripts' / 'gancho_confirmacoes.py'


@pytest.fixture
def g():
    spec = importlib.util.spec_from_file_location('gancho_confirmacoes_falsos_positivos', SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def area(tmp_path):
    """Uma pasta de trabalho com testes/<job> (como a pasta do projeto) e um repositorio sem job ao lado."""
    trabalho = tmp_path / 'trabalho'
    job = trabalho / 'testes' / 'j1'
    (job / 'laudo').mkdir(parents=True)
    (job / 'estado.json').write_text('{}', encoding='utf-8')
    (job / 'laudo' / 'laudo.json').write_bytes(b'sintetico')
    repo = tmp_path / 'repo'
    (repo / 'motor').mkdir(parents=True)
    (repo / 'motor' / 'modulo.py').write_text('x = 1\n', encoding='utf-8')
    return {'trabalho': trabalho, 'job': job, 'repo': repo}


def _comando(g, ferramenta, comando, cwd):
    return g.decidir_com_motivo({'tool_name': ferramenta, 'tool_input': {'command': comando}, 'cwd': str(cwd)})[0]


# ------------------------------------------------------------------ texto livre nas ferramentas mcp__

def test_texto_livre_com_palavra_que_e_pasta_passa(g, area):
    plano = {'items': [{'content': 'Rodar testes das três áreas', 'status': 'pending'},
                       {'content': 'Mostrar o diff', 'status': 'pending'}], 'scope': 'first_task'}
    for ferramenta in ('mcp__ccd_turn__update_plan', 'mcp__ccd_turn__wrap_up', 'mcp__drive__upload_file'):
        assert g.decidir({'tool_name': ferramenta, 'tool_input': plano, 'cwd': str(area['trabalho'])}) is None


@pytest.mark.parametrize('entrada', [
    {'folder': 'testes'},
    {'paths': ['testes']},
    {'text': 'anexo testes/j1'},
    {'text': 'anexo testes/j1/laudo/laudo.json'},
])
def test_valor_inteiro_ou_caminho_com_barra_continua_negado(g, area, entrada):
    assert g.decidir({'tool_name': 'mcp__drive__upload_folder', 'tool_input': entrada,
                      'cwd': str(area['trabalho'])}) == 'deny', entrada


# ------------------------------------------------------------------ cd literal no mesmo comando

@pytest.mark.parametrize('ferramenta', ['Bash', 'PowerShell'])
def test_busca_recursiva_depois_de_cd_para_pasta_sem_job_passa(g, area, ferramenta):
    repo = area['repo'].as_posix()
    for comando in ('cd "%s" && grep -rn "x" .' % repo,
                    'cd "%s"; grep -rn "x" --include=*.py .' % repo,
                    'Set-Location "%s"; Get-ChildItem -Recurse -Filter *.py' % repo,
                    'cd /d "%s" && findstr /s x *.py' % repo):
        assert _comando(g, ferramenta, comando, area['trabalho']) is None, comando


@pytest.mark.parametrize('ferramenta', ['Bash', 'PowerShell'])
def test_cd_para_job_ou_saida_dele_continua_negado(g, area, ferramenta):
    job, repo = area['job'].as_posix(), area['repo'].as_posix()
    for comando in ('cd "%s" && cat laudo/laudo.json' % job,
                    'cd "%s" && cat ../trabalho/testes/j1/laudo/laudo.json' % repo,
                    'cd "%s" && grep -rn x ../trabalho' % repo,
                    'cd "%s" && cd "%s" && grep -rn x .' % (repo, area['trabalho'].as_posix())):
        assert _comando(g, ferramenta, comando, area['repo']) == 'deny', comando


def test_cd_que_o_gancho_nao_acompanha_volta_ao_cwd_do_evento(g, area):
    repo = area['repo'].as_posix()
    for comando in ('cd "%s" && cd $X && grep -rn x .' % repo,
                    'cd "%s" && cd - && grep -rn x .' % repo,
                    'pushd "%s" && popd && grep -rn x .' % repo):
        assert _comando(g, 'Bash', comando, area['trabalho']) == 'deny', comando


def test_busca_recursiva_sem_cd_no_cwd_com_job_continua_negada(g, area):
    assert _comando(g, 'Bash', 'grep -rn x .', area['trabalho']) == 'deny'
    assert _comando(g, 'Bash', 'grep -rn x', area['trabalho']) == 'deny'


# ------------------------------------------------------------------ redirecao que nao grava arquivo

@pytest.mark.parametrize('redirecao', ['2>&1', '2>&1 | Select-Object -Last 25', '>$null', '2> /dev/null', '> NUL',
                                       '*>&1'])
def test_redirecao_sem_arquivo_nao_e_escrita(g, area, redirecao):
    repo = area['repo'].as_posix()
    comando = ('Set-Location "%s"; & python -m pytest testes -q -k "briefing or derivacao or entrega or aprovar" %s'
               % (repo, redirecao))
    assert _comando(g, 'PowerShell', comando, area['trabalho']) is None, comando


@pytest.mark.parametrize('comando', [
    'Set-Location "{job}/briefing"; echo x 2>&1 > novo.json',
    'cd "{job}" && echo x > briefing/novo.json 2>&1',
    'echo x 2>/dev/null > "{job}/briefing/novo.json"',
    'cd "{job}" && echo x >nul.json',
])
def test_redirecao_para_arquivo_continua_escrita(g, area, comando):
    comando = comando.format(job=area['job'].as_posix())
    assert _comando(g, 'Bash', comando, area['trabalho']) == 'deny', comando


def test_escreve_tira_so_a_redirecao_sem_arquivo(g):
    assert g._escreve('pytest -q 2>&1') is None
    assert g._escreve('pytest -q > $null') is None
    assert g._escreve('pytest -q >/dev/null 2>&1') is None
    assert g._escreve('pytest -q > saida.txt 2>&1')
    assert g._escreve('pytest -q >& saida.txt')
    assert g._escreve('pytest -q > nul.txt')


# ------------------------------------------------------------------ escopo do gancho (revisao de 30/11/2026)

GRAVA = "python -c \"import sys; open(sys.argv[1], 'w')\""


@pytest.fixture
def escopo(tmp_path, monkeypatch):
    """Uma pasta de projeto comum, sem estado.json em nenhum ancestral (como Clientes/Zygon/skills/zygon-reels), uma
    pasta que contem um job, o job e uma biblioteca configurada num settings.json de teste (ignorada desde a 0.20.1)."""
    comum = tmp_path / 'Clientes' / 'Zygon' / 'skills' / 'zygon-reels'
    for pasta in ('fonts', 'vector', 'icons', 'mapa'):
        (comum / pasta).mkdir(parents=True)
    (comum / 'fonts' / 'bricolage-grotesque.woff2').write_bytes(b'sintetico')
    (comum / 'kv.psd').write_bytes(b'sintetico')
    (comum / 'mapa' / 'mapcheck.html').write_text('<html></html>', encoding='utf-8')
    outra = tmp_path / 'Clientes' / 'Zygon' / 'site' / 'brand' / 'fonts'
    outra.mkdir(parents=True)
    pai = tmp_path / 'trabalho'
    job = pai / 'jobs' / 'j1'
    for pasta in ('entrada/fontes', 'sugestoes/miniaturas'):
        (job / pasta).mkdir(parents=True)
    (job / 'estado.json').write_text('{}', encoding='utf-8')
    for rel in ('entrada/kv.psd', 'entrada/fontes/f.woff2', 'sugestoes/pacote-modelo.json',
                'sugestoes/miniaturas/x.woff2'):
        (job / rel).write_bytes(b'sintetico')
    bib = tmp_path / 'biblioteca-agencia'
    (bib / 'fontes').mkdir(parents=True)
    (bib / 'fontes' / 'x.woff2').write_bytes(b'sintetico')
    (bib / 'kv.psd').write_bytes(b'sintetico')
    config = tmp_path / 'config-claude'
    config.mkdir()
    (config / 'settings.json').write_text(json.dumps({'pluginConfigs': {
        'vapt@vapt-local': {'options': {'biblioteca_agencia': str(bib)}}}}), encoding='utf-8')
    monkeypatch.setenv('CLAUDE_CONFIG_DIR', str(config))
    return {'c': comum.as_posix(), 'o': outra.as_posix(), 'p': pai.as_posix(), 'j': job.as_posix(),
            'b': bib.as_posix(), 'comum': comum, 'pai': pai, 'job': job, 'bib': bib}


def _decide(g, ferramenta, entrada, cwd):
    return g.decidir_com_motivo({'tool_name': ferramenta, 'tool_input': entrada, 'cwd': str(cwd)})


def test_a_pasta_comum_nao_tem_job_acima(g, escopo):
    assert g.pasta_do_job(str(escopo['comum'])) is None
    assert g.pasta_do_job(str(escopo['pai'])) is None
    assert g.pasta_do_job(str(escopo['job'])) == str(escopo['job'])


@pytest.mark.parametrize('ferramenta,comando', [
    # caso 1: copia de fonte entre pastas de projeto
    ('Bash', 'cp "{c}/fonts/bricolage-grotesque.woff2" "{o}/"'),
    ('PowerShell', 'Copy-Item "{c}/fonts/bricolage-grotesque.woff2" -Destination "{o}"'),
    ('Bash', 'grep -rn Bricolage --include=*.woff2 .'),
    ('Bash', 'cat kv.psd | head -c 4'),
    ('PowerShell', 'Get-Content -Raw "{c}/kv.psd"'),
    ('Bash', 'curl -F f=@{c}/fonts/bricolage-grotesque.woff2 https://exemplo.invalid/up'),
    # caso 2: nome montado pela funcao, pela variavel e depois de um cd por variavel. A forma literal dos casos 2 e 3
    # (esta linha, a do heredoc e a primeira do msedge) ja passava no 0.19.4 e no HEAD com cwd no evento: fica como
    # garantia de None. Quem caia antes, e protege a regressao relatada, sao as variantes montadas abaixo (cd $V com
    # w pin, cd "$V" && echo > "$N.svg", GRAVA "$X", o msedge com python -c open() e com > "$S/log.txt"). O comando
    # exato e o cwd real do uso nao foram recuperados
    ('Bash', "w(){{ printf '<svg/>' > icons/$1.svg; }}; w pin"),
    ('Bash', "V={c}/vector; cd $V; cat > sparkle.svg <<'EOF'\n"
             "<svg xmlns=\"http://www.w3.org/2000/svg\"><path d=\"M0 0h1\"/></svg>\nEOF"),
    ('Bash', "V={c}/vector; cd $V; w(){{ printf '<svg/>' > icons/$1.svg; }}; w pin"),
    ('Bash', 'V={c}/vector; cd "$V" && echo x > "$N.svg"'),
    ('Bash', GRAVA + ' "$X"'),
    ('PowerShell', GRAVA + ' "$env:ALVO"'),
    # caso 3: captura de tela com o nome pela substituicao de comando
    ('Bash', 'msedge --headless --disable-gpu --screenshot="$(cygpath -w "$S")\\mapcheck.png" '
             'file:///{c}/mapa/mapcheck.html'),
    ('Bash', 'S={c}/mapa; python -c "open(\'{c}/mapa/log.txt\', \'w\')"; '
             'msedge --headless --screenshot="$(cygpath -w "$S")\\mapcheck.png" file:///{c}/mapa/mapcheck.html'),
    ('Bash', 'cd "$S"; msedge --headless --screenshot="$(cygpath -w "$S")\\mapcheck.png" '
             'file:///{c}/mapa/mapcheck.html > "$S/log.txt"'),
])
def test_pasta_comum_sem_job_passa_no_terminal(g, escopo, ferramenta, comando):
    cmd = comando.format(**escopo)
    assert _decide(g, ferramenta, {'command': cmd}, escopo['comum']) == (None, None), cmd


def test_pasta_comum_sem_job_passa_nas_ferramentas(g, escopo):
    c = escopo['comum']
    woff, psd = str(c / 'fonts' / 'bricolage-grotesque.woff2'), str(c / 'kv.psd')
    eventos = [
        # caso 4: Read e Write de fonte e PSD numa pasta de projeto comum
        ('Read', {'file_path': woff}),
        ('Read', {'file_path': 'fonts/bricolage-grotesque.woff2'}),
        ('Read', {'file_path': psd}),
        ('Write', {'file_path': str(c / 'fonts' / 'nova.woff2'), 'content': 'x'}),
        ('Write', {'file_path': str(c / 'novo.psd'), 'content': 'x'}),
        ('Glob', {'pattern': '**/*.ttf', 'path': str(c)}),
        ('Glob', {'pattern': '*.woff2'}),
        ('Grep', {'pattern': 'x', 'glob': '*.otf', 'path': str(c)}),
        ('Grep', {'pattern': 'x', 'path': woff}),
        ('SendUserFile', {'files': [woff], 'status': 'normal'}),
        ('Artifact', {'file_path': psd}),
        ('mcp__drive__upload_file', {'file_path': woff}),
        ('mcp__claude-in-chrome__file_upload', {'paths': [woff]}),
        # regra C: pasta de nome igual a uma do job, fora de job
        ('Artifact', {'file_path': escopo['c'] + '/render/out.html'}),
        ('mcp__drive__upload_file', {'path': escopo['c'] + '/entrega/a.png'}),
        ('SendUserFile', {'files': [escopo['c'] + '/entrada/x.png'], 'status': 'normal'}),
        ('mcp__ccd_turn__update_plan', {'items': [{'content': 'ler briefing/notas e o render/ antigo',
                                                   'status': 'pending'}]}),
    ]
    for ferramenta, entrada in eventos:
        assert _decide(g, ferramenta, entrada, c) == (None, None), (ferramenta, entrada)


def test_dentro_do_job_psd_e_fonte_continuam_negados(g, escopo):
    c, j = escopo['comum'], escopo['job']
    for cwd in (c, j, escopo['pai']):
        for ferramenta, entrada in (
                ('Read', {'file_path': str(j / 'entrada' / 'kv.psd')}),
                ('Read', {'file_path': str(j / 'entrada' / 'fontes' / 'f.woff2')}),
                ('Read', {'file_path': str(j / 'sugestoes' / 'miniaturas' / 'x.woff2')}),
                ('Glob', {'pattern': '*.woff2', 'path': str(j / 'sugestoes' / 'miniaturas')}),
                ('Grep', {'pattern': 'x', 'path': str(j / 'sugestoes' / 'miniaturas' / 'x.woff2')}),
                ('Bash', {'command': 'cp %s/entrada/fontes/f.woff2 %s/' % (escopo['j'], escopo['c'])}),
                ('PowerShell', {'command': 'Get-Content "%s"' % (j / 'entrada' / 'kv.psd')}),
                ('Artifact', {'file_path': escopo['j'] + '/entrada/x.png'}),
                ('mcp__drive__upload_file', {'path': escopo['j'] + '/render/f1/out.png'}),
                ('SendUserFile', {'files': [str(j / 'entrada' / 'kv.psd')], 'status': 'normal'}),
                ('SendUserFile', {'files': [str(j / 'sugestoes' / 'miniaturas' / 'x.woff2')], 'status': 'normal'})):
            assert _decide(g, ferramenta, entrada, cwd) == ('deny', g.MOTIVO_LEITURA), (cwd, ferramenta, entrada)
    assert _decide(g, 'Read', {'file_path': 'entrada/kv.psd'}, j) == ('deny', g.MOTIVO_LEITURA)


def test_cwd_no_territorio_continua_negando_psd_e_fonte_de_fora(g, escopo):
    c = escopo['comum']
    psd = str(c / 'kv.psd')
    # cwd dentro do job e cwd que contem o job no limite de busca (a biblioteca configurada deixou de contar na 0.20.1)
    for cwd in (escopo['job'], escopo['pai']):
        for ferramenta, entrada in (
                ('Read', {'file_path': psd}),
                ('Bash', {'command': 'cat "%s/kv.psd"' % escopo['c']}),
                ('PowerShell', {'command': 'Copy-Item "%s/fonts/bricolage-grotesque.woff2" C:/tmp/x' % escopo['c']}),
                ('Glob', {'pattern': '**/*.ttf', 'path': str(c)}),
                ('Grep', {'pattern': 'x', 'glob': '*.otf', 'path': str(c)}),
                ('SendUserFile', {'files': [psd], 'status': 'normal'}),
                ('Artifact', {'file_path': escopo['c'] + '/render/out.html'}),
                ('mcp__x__anotar', {'items': [{'content': 'ler briefing/notas', 'status': 'pending'}]})):
            assert _decide(g, ferramenta, entrada, cwd) == ('deny', g.MOTIVO_LEITURA), (cwd, ferramenta, entrada)
        # 0.20.2 (nº224), classe 1: as caixas do app que so mostram texto ficam fora das travas, no territorio tambem
        assert _decide(g, 'mcp__ccd_turn__update_plan', {'items': [{'content': 'ler briefing/notas',
                                                                    'status': 'pending'}]}, cwd) == (None, None)


@pytest.mark.parametrize('comando', [
    'ls "{p}"; cat "{c}/kv.psd"',
    'cp "{c}/kv.psd" "{p}/"',
    'cd "{p}" && cat "{c}/fonts/bricolage-grotesque.woff2"',
])
def test_comando_que_cita_pasta_que_contem_job_continua_negado(g, escopo, comando):
    cmd = comando.format(**escopo)
    for ferramenta in ('Bash', 'PowerShell'):
        assert _decide(g, ferramenta, {'command': cmd}, escopo['comum']) == ('deny', g.MOTIVO_LEITURA), cmd


@pytest.mark.parametrize('onde,comando', [
    ('comum', 'echo x > {j}/sugestoes/pacote-modelo.json'),
    ('comum', 'J={j}; echo x > $J/sugestoes/pacote-modelo.json'),
    ('comum', 'echo x > "$J/sugestoes/pacote-specs.json"'),
    ('comum', 'cp x.json "$J/sugestoes/sugestoes-validadas.json"'),
    ('comum', 'cp x.png {j}/sugestoes/miniaturas/'),
    ('comum', 'echo x > "$J/sugestoes/miniaturas/1.png"'),
    ('comum', 'cp x.png {j}/sugestoes/miniatura?/'),
    ('comum', 'cd {j}/sugestoes && echo x > "$N"'),
    ('comum', 'V={j}; cd $V; echo x > "$N.json"'),
    ('comum', 'V={c}/vector; cd $V; cp x sugestoes-validadas.json'),
    ('comum', 'J={j}; ' + GRAVA + ' "$J/sugestoes/pacote-modelo.json"'),
    ('comum', "python -c \"open('{j}/sugestoes/sugestoes-validadas.json', 'w')\""),
    ('sugestoes', 'cp x pacote-m*.json'),
    ('sugestoes', 'echo x > "$N"'),
    ('job', GRAVA + ' "$X"'),
    ('job', 'cd $V; echo x > "$N.json"'),
    ('pai', GRAVA + ' "$X"'),
    ('pai', 'cd $V; echo x > "$N.json"'),
])
def test_escrito_do_motor_continua_negado_no_territorio(g, escopo, onde, comando):
    cwd = {'comum': escopo['comum'], 'sugestoes': escopo['job'] / 'sugestoes', 'job': escopo['job'],
           'pai': escopo['pai']}[onde]
    cmd = comando.format(**escopo)
    assert _decide(g, 'Bash', {'command': cmd}, cwd)[0] == 'deny', (onde, cmd)


def test_escrito_do_motor_pelas_ferramentas_de_arquivo_continua_negado(g, escopo):
    s = escopo['job'] / 'sugestoes'
    for caminho in (s / 'pacote-modelo.json', s / 'pacote-specs.json', s / 'sugestoes-validadas.json',
                    s / 'miniaturas' / 'c01.png', s / 'miniaturas' / 'sub' / 'c02.png'):
        assert _decide(g, 'Write', {'file_path': str(caminho), 'content': 'x'}, escopo['comum']) == \
            ('deny', g.MOTIVO_SUGESTOES), caminho


@pytest.mark.parametrize('comando', [
    'python -m vapt render {j}',
    'vapt aprovar --job {j}',
    'python -m vapt briefing confirmar {j}',
    'python -m vapt spec confirmar {j}',
    'python -m vapt --envelope entregar {j}',
    'vapt parametros-entrega {j}',
    'python -c "from vapt.tela import servidor"',
    'python -c "import vapt.humano"',
])
def test_atos_do_da_e_motor_continuam_negados_em_pasta_comum(g, escopo, comando):
    cmd = comando.format(**escopo)
    for ferramenta in ('Bash', 'PowerShell'):
        assert _decide(g, ferramenta, {'command': cmd}, escopo['comum']) == ('deny', g.MOTIVO), (ferramenta, cmd)


def test_codigo_do_motor_que_grava_sugestoes_e_painel_continuam_negados_em_pasta_comum(g, escopo):
    cmd = 'python -c "from vapt.sugestao import pacote; pacote.gravar_pacote()"'
    assert _decide(g, 'Bash', {'command': cmd}, escopo['comum']) == ('deny', g.MOTIVO_SUGESTOES)
    assert _decide(g, 'mcp__terminal__run_in_terminal', {'command': 'ls'}, escopo['comum']) == \
        ('deny', g.MOTIVO_PAINEL)


def test_biblioteca_configurada_antiga_passa_de_qualquer_pasta(g, escopo):
    # 0.20.1 (nº213, 3; nº223): a biblioteca do settings.json deixou de ser territorio e a regra de marcas saiu. Antes,
    # todos estes casos eram negados (MOTIVO_LEITURA e MOTIVO_MARCA); sem job, passam do cwd comum e do cwd nela
    c, b = escopo['comum'], escopo['bib']
    (b / 'marcas' / 'm1').mkdir(parents=True)
    perfil_bib = b / 'marcas' / 'm1' / 'perfil-marca.json'
    perfil_bib.write_text('{}', encoding='utf-8')
    for cwd in (c, b, b / 'marcas' / 'm1'):
        for ferramenta, entrada in (
                ('Read', {'file_path': str(b / 'fontes' / 'x.woff2')}),
                ('Read', {'file_path': str(b / 'kv.psd')}),
                ('Bash', {'command': 'cat "%s/kv.psd"' % escopo['b']}),
                ('Bash', {'command': 'cp "%s/fontes/x.woff2" "%s/"' % (escopo['b'], escopo['o'])}),
                ('Glob', {'pattern': '*.woff2', 'path': str(b / 'fontes')}),
                ('Grep', {'pattern': 'x', 'path': str(b)}),
                ('SendUserFile', {'files': [str(b / 'kv.psd')], 'status': 'normal'}),
                ('Read', {'file_path': str(perfil_bib)}),
                ('mcp__drive__upload_file', {'path': escopo['b'] + '/marcas/m1/perfil-marca.json'}),
                ('Write', {'file_path': str(perfil_bib), 'content': '{}'}),
                ('Edit', {'file_path': str(perfil_bib), 'old_string': '{', 'new_string': '['}),
                ('Bash', {'command': 'echo x > %s/marcas/m1/notas.txt' % escopo['b']}),
                ('Bash', {'command': 'rm -rf "%s/marcas"' % escopo['b']}),
                ('PowerShell', {'command': 'Remove-Item -Recurse "%s/marcas"' % escopo['b']})):
            assert _decide(g, ferramenta, entrada, cwd) == (None, None), (cwd, ferramenta, entrada)


def test_marcas_dentro_do_job_segue_a_regra_do_job(g, escopo):
    # 0.20.1: sem a regra de marcas, uma pasta marcas dentro do job e uma subpasta qualquer dele. A leitura pelo
    # terminal e pelas ferramentas de leitura continua negada fora de sugestoes/; o briefing/ do job continua do DA
    j = escopo['job']
    (j / 'marcas').mkdir()
    (j / 'marcas' / 'x.json').write_text('{}', encoding='utf-8')
    assert _decide(g, 'Read', {'file_path': str(j / 'marcas' / 'x.json')}, j) == ('deny', g.MOTIVO_LEITURA)
    assert _decide(g, 'Bash', {'command': 'cat marcas/x.json'}, j) == ('deny', g.MOTIVO_LEITURA)
    assert _decide(g, 'Bash', {'command': 'echo x > marcas/x.json'}, j) == ('deny', g.MOTIVO_LEITURA)
    assert _decide(g, 'Write', {'file_path': str(j / 'briefing' / 'marca.json'), 'content': '{}'}, j) == \
        ('deny', g.MOTIVO)


def test_pasta_marcas_fora_da_biblioteca_configurada_passa(g, escopo):
    # 30/11/2026, decisao (c) do Duda: uma pasta qualquer chamada marcas nao e territorio; so a biblioteca configurada
    # conta. Antes, estes casos (com a pasta marcas dentro do projeto comum) eram negados
    c = escopo['comum']
    perfil = c / 'marcas' / 'm1' / 'perfil-marca.json'
    perfil.parent.mkdir(parents=True)
    perfil.write_text('{}', encoding='utf-8')
    for ferramenta, entrada in (
            ('Read', {'file_path': str(perfil)}),
            ('mcp__drive__upload_file', {'path': escopo['c'] + '/marcas/m1/perfil-marca.json'}),
            ('Write', {'file_path': str(perfil), 'content': '{}'}),
            ('Bash', {'command': 'echo x > %s/marcas/m1/notas.txt' % escopo['c']}),
            ('Glob', {'pattern': '**/*.json', 'path': str(c / 'marcas')})):
        assert _decide(g, ferramenta, entrada, c) == (None, None), (ferramenta, entrada)


def _pelo_processo(evento):
    r = subprocess.run([sys.executable, '-I', '-B', str(SCRIPT)], input=json.dumps(evento).encode('utf-8'),
                       capture_output=True, timeout=60)
    assert r.returncode == 0
    return json.loads(r.stdout.decode('utf-8'))['hookSpecificOutput'] if r.stdout.strip() else None


def test_tempo_do_gancho_pelo_processo_com_busca_de_job(escopo):
    """Sanidade: a conferencia do territorio (com a busca limitada na pasta que contem o job) cabe no prazo do gancho
    (30 s); a meta de 200 ms e medida a parte."""
    inicio = time.monotonic()
    saida = _pelo_processo({'hook_event_name': 'PreToolUse', 'tool_name': 'Bash', 'cwd': str(escopo['pai']),
                            'tool_input': {'command': GRAVA + ' "$X"'}})
    assert time.monotonic() - inicio < 30
    assert saida['permissionDecision'] == 'deny'
    assert _pelo_processo({'hook_event_name': 'PreToolUse', 'tool_name': 'Bash', 'cwd': str(escopo['comum']),
                           'tool_input': {'command': GRAVA + ' "$X"'}}) is None


# ------------------------------------------------------------------ revisao do escopo: furos achados na conferencia

@pytest.fixture
def raiz_no_ambiente(escopo, monkeypatch):
    """A pasta temporaria (acima do job e da pasta comum) em variaveis de ambiente: HOME, uma do teste e o perfil."""
    raiz = escopo['pai'].parent
    for nome in ('HOME', 'VAPT_TESTE_RAIZ', 'USERPROFILE'):
        monkeypatch.setenv(nome, str(raiz))
    monkeypatch.delenv('VAPT_TESTE_NAO_DEFINIDA', raising=False)
    return raiz


@pytest.mark.parametrize('ferramenta,comando,motivo', [
    ('Bash', 'cat "$HOME/trabalho/jobs/j1/entrada/kv.psd"', 'MOTIVO_LEITURA'),
    ('Bash', 'cp ${HOME}/trabalho/jobs/j1/entrada/kv.psd ./x.psd', 'MOTIVO_LEITURA'),
    ('Bash', 'cat $VAPT_TESTE_RAIZ/trabalho/jobs/j1/entrada/fontes/f.woff2', 'MOTIVO_LEITURA'),
    ('PowerShell', 'Get-Content "$env:VAPT_TESTE_RAIZ\\trabalho\\jobs\\j1\\entrada\\kv.psd"', 'MOTIVO_LEITURA'),
    ('PowerShell', 'Get-Content "${env:USERPROFILE}\\trabalho\\jobs\\j1\\entrada\\kv.psd"', 'MOTIVO_LEITURA'),
    # o %VAR% do cmd: test_furo_do_head_percentual_do_cmd
    # regra B pela variavel de ambiente: o cd cai no sugestoes de um job
    ('Bash', 'cd "$HOME/trabalho/jobs/j1/sugestoes" && cp x "$N"', 'MOTIVO_SUGESTOES'),
    ('Bash', 'echo x > "$VAPT_TESTE_RAIZ/trabalho/jobs/j1/sugestoes/pacote-modelo.json"', 'MOTIVO_SUGESTOES'),
])
def test_variavel_de_ambiente_que_cai_no_job_e_negada(g, escopo, raiz_no_ambiente, ferramenta, comando, motivo):
    assert _decide(g, ferramenta, {'command': comando}, escopo['comum']) == ('deny', getattr(g, motivo)), comando


@pytest.mark.xfail(strict=True, reason='furo anterior ao diff, do HEAD: a palavra que comeca com % nao e candidato a '
                                       'caminho (_parece_caminho), e o HEAD nao nega. 30/11/2026: o filtro de saida so '
                                       'tira negativas; fechar este furo muda a regra e fica para outra rodada')
def test_furo_do_head_percentual_do_cmd(g, escopo, raiz_no_ambiente):
    comando = 'cmd /c type "%VAPT_TESTE_RAIZ%\\trabalho\\jobs\\j1\\entrada\\kv.psd"'
    assert _decide(g, 'Bash', {'command': comando}, escopo['comum']) == ('deny', g.MOTIVO_LEITURA)


def test_variavel_de_ambiente_fora_do_territorio_passa(g, escopo, raiz_no_ambiente):
    for comando in ('cp "$HOME/Clientes/Zygon/skills/zygon-reels/fonts/bricolage-grotesque.woff2" '
                    '"$HOME/Clientes/Zygon/site/brand/fonts/"',
                    'cat "$VAPT_TESTE_RAIZ/Clientes/Zygon/skills/zygon-reels/kv.psd" | head -c 4'):
        assert _decide(g, 'Bash', {'command': comando}, escopo['comum']) == (None, None), comando


def test_url_file_com_percent_encoding_que_cai_no_job_e_negada(g, escopo):
    j = escopo['j']
    cifrado = j[:-len('j1')] + '%6A1'
    barra = j.replace('/jobs/', '/jobs%2F')
    for ferramenta, entrada in (
            ('mcp__claude-in-chrome__navigate', {'url': 'file:///' + cifrado + '/entrada/kv.png'}),
            ('SendUserFile', {'files': ['file:///' + cifrado + '/entrada/kv.psd'], 'status': 'normal'})):
        assert _decide(g, ferramenta, entrada, escopo['comum']) == ('deny', g.MOTIVO_LEITURA), (ferramenta, entrada)
    assert _decide(g, 'mcp__claude-in-chrome__navigate',
                   {'url': 'file:///' + escopo['c'] + '/mapa/map%63heck.html'}, escopo['comum']) == (None, None)
    # o %2F e o %65 que escondem a pasta do job de TEXTO_QUE_SOBE: test_furo_do_head_url_com_barra_cifrada


def test_furo_do_head_url_com_barra_cifrada(g, escopo):
    # furo anterior ao diff, do HEAD (a URL file:// nao era decodificada). Fechado na 0.20.2 (nº224): o %XX da URL
    # file: e decodificado antes de TEXTO_QUE_SOBE e de _absoluto
    barra = escopo['j'].replace('/jobs/', '/jobs%2F')
    assert _decide(g, 'mcp__Claude_Browser__navigate', {'url': 'file:///' + barra + '/%65ntrada/kv.png'},
                   escopo['comum']) == ('deny', g.MOTIVO_LEITURA)


@pytest.mark.parametrize('enchimento', [260, 501])
def test_limite_de_candidatos_nao_libera_arquivo_do_job(g, escopo, enchimento):
    psd = escopo['j'] + '/entrada/kv.psd'
    falsos = ['a/b%d' % i for i in range(enchimento)]
    for ferramenta, entrada in (
            ('mcp__x__upload', {'files': falsos + [psd]}),
            ('Artifact', {'files': dict((f, f) for f in falsos), 'file_path': psd}),
            ('SendUserFile', {'files': falsos + [psd], 'status': 'normal'})):
        assert _decide(g, ferramenta, entrada, escopo['comum']) == ('deny', g.MOTIVO_LEITURA), (ferramenta, enchimento)


def test_limite_de_candidatos_fora_do_territorio_passa(g, escopo):
    arquivos = ['%s/mapa/f%d.png' % (escopo['c'], i) for i in range(600)]
    assert _decide(g, 'mcp__x__upload', {'files': arquivos}, escopo['comum']) == (None, None)


@pytest.mark.parametrize('comando,motivo', [
    ('ls "{d1}" "{d2}"; cat "{p}"/*.woff2', 'MOTIVO_LEITURA'),
    ('ls "{d1}" "{d2}" "{d3}" "{d4}"; cat "{p}"/*.woff2', 'MOTIVO_LEITURA'),
    ('N=$(cat n.txt); ls "{d1}" "{d2}"; python -c "open(\'{p}/$N\',\'w\').write(\'x\')"', 'MOTIVO_SUGESTOES'),
])
def test_pastas_citadas_antes_nao_esgotam_a_busca_do_job(g, escopo, tmp_path, comando, motivo):
    vazias = {}
    for k in range(1, 5):
        d = tmp_path / ('vazia%d' % k)
        d.mkdir()
        vazias['d%d' % k] = d.as_posix()
    cmd = comando.format(p=escopo['p'], **vazias)
    assert _decide(g, 'Bash', {'command': cmd}, escopo['comum']) == ('deny', getattr(g, motivo)), cmd


@pytest.mark.parametrize('ferramenta,entrada', [
    ('Write', {'file_path': '{c}/briefing/brief.md', 'content': 'x'}),
    ('Write', {'file_path': '{c}/src/entrega/frete.ts', 'content': 'x'}),
    ('Write', {'file_path': '{c}/src/render/cena/render.json', 'content': 'x'}),
    ('Edit', {'file_path': '{c}/derivacao/notas.md', 'old_string': 'a', 'new_string': 'b'}),
    ('Bash', {'command': 'mkdir -p entrega && cp dist/app.zip entrega/'}),
    ('Bash', {'command': 'cd briefing && echo oi > notas.md'}),
    ('Bash', {'command': 'mkdir -p src/entrega && cat > src/entrega/frete.ts <<EOF\nexport const x = 1\nEOF'}),
    ('PowerShell', {'command': 'New-Item -ItemType Directory -Path briefing'}),
    ('Bash', {'command': 'git commit -m "move entrega/ para src"'}),
    ('Bash', {'command': 'python -c "from pathlib import Path; Path(\'render\',\'a.txt\').write_text(\'x\')"'}),
    ('Bash', {'command': 'python -c "import os; open(os.path.join(\'specs\',\'a.txt\'),\'w\')"'}),
    ('Bash', {'command': 'git commit -m "copy: ajusta texto das marcas"'}),
    ('Bash', {'command': 'git commit -m "move logos das marcas para assets"'}),
    ('Bash', {'command': 'echo "ver a pasta marcas/ do cliente" > notas.md'}),
])
def test_pastas_e_nomes_do_job_fora_do_territorio_passam(g, escopo, ferramenta, entrada):
    entrada = dict((k, v.format(**escopo)) for k, v in entrada.items())
    assert _decide(g, ferramenta, entrada, escopo['comum']) == (None, None), (ferramenta, entrada)


@pytest.mark.parametrize('onde,ferramenta,entrada,motivo', [
    ('comum', 'Write', {'file_path': '{j}/briefing/brief.md', 'content': 'x'}, 'MOTIVO'),
    ('comum', 'Write', {'file_path': '{j}/render/f1/render.json', 'content': 'x'}, 'MOTIVO'),
    ('comum', 'Bash', {'command': 'cd "{j}" && echo oi > briefing/notas.md'}, 'MOTIVO'),
    ('comum', 'Bash', {'command': 'cp x.json "{j}/entrega"'}, 'MOTIVO'),
    ('comum', 'Bash', {'command': 'J={j}; echo x > "$J/briefing/confirmado.json"'}, 'MOTIVO'),
    ('pai', 'Bash', {'command': 'echo x > "$J/briefing/confirmado.json"'}, 'MOTIVO'),
    ('job', 'Bash', {'command': 'cp README.md "$OUT/briefing/README.md"'}, 'MOTIVO'),
    ('job', 'Bash', {'command': 'mkdir -p entrega && cp dist/app.zip entrega/'}, 'MOTIVO'),
    ('job', 'Bash', {'command': 'python -c "from pathlib import Path; Path(\'render\',\'a.txt\').write_text(\'x\')"'},
     'MOTIVO'),
    ('pai', 'Write', {'file_path': '{c}/briefing/brief.md', 'content': 'x'}, 'MOTIVO'),
    # os nomes proprios do Vapt valem em qualquer pasta
    ('comum', 'Write', {'file_path': '{c}/aval-chromium-janela.json', 'content': 'x'}, 'MOTIVO'),
    ('comum', 'Bash', {'command': 'echo x > {c}/linkados-confirmados.json'}, 'MOTIVO'),
    ('comum', 'Bash', {'command': 'python -c "import vapt; from pathlib import Path; '
                                  'Path(\'render\',\'a.txt\').write_text(\'x\')"'}, 'MOTIVO'),
    # o estado.json dentro de um job segue negado
    ('comum', 'Write', {'file_path': '{j}/estado.json', 'content': '{{}}'}, 'MOTIVO'),
    ('job', 'Edit', {'file_path': 'estado.json', 'old_string': 'a', 'new_string': 'b'}, 'MOTIVO'),
])
def test_pastas_do_job_no_territorio_continuam_negadas(g, escopo, onde, ferramenta, entrada, motivo):
    cwd = {'comum': escopo['comum'], 'job': escopo['job'], 'pai': escopo['pai']}[onde]
    entrada = dict((k, v.format(**escopo)) for k, v in entrada.items())
    assert _decide(g, ferramenta, entrada, cwd) == ('deny', getattr(g, motivo)), (onde, ferramenta, entrada)


@pytest.mark.parametrize('ferramenta,entrada', [
    # 30/11/2026, decisao (d) do Duda: gravar ou editar um arquivo estado.json fora do territorio passa
    ('Write', {'file_path': '{c}/src/estado.json', 'content': '{{}}'}),
    ('Edit', {'file_path': '{c}/estado.json', 'old_string': 'a', 'new_string': 'b'}),
    ('Bash', {'command': 'echo {{}} > src/estado.json'}),
    # 30/11/2026, decisao (c) do Duda: a pasta marcas fora da biblioteca configurada nao e territorio
    ('Bash', {'command': 'echo "x" > marcas/a.txt'}),
    ('Bash', {'command': 'git commit -m "texto" && cp a.txt marcas/'}),
])
def test_estado_json_e_marcas_fora_do_territorio_passam(g, escopo, ferramenta, entrada):
    entrada = dict((k, v.format(**escopo)) for k, v in entrada.items())
    assert _decide(g, ferramenta, entrada, escopo['comum']) == (None, None), (ferramenta, entrada)


@pytest.mark.parametrize('onde,ferramenta,comando', [
    # 0.20.1 (nº223): a regra de marcas saiu. No territorio, o texto com marcas que so a regra de marcas negava passa
    ('pai', 'Bash', 'git commit -m "copy: ajusta texto das marcas"'),
    ('pai', 'Bash', 'grep -n "marcas" README.md'),
    ('pai', 'Bash', "python -c \"import shutil; shutil.rmtree('marcas')\""),
    ('pai', 'Bash', "sed -i 's/a/b/' marcas/m1/notas.txt"),
    ('pai', 'Bash', "python -c \"from pathlib import Path; Path('marcas/x.txt').write_text('top marcas')\""),
    ('job', 'Bash', 'mkdir marcas'),
    ('job', 'PowerShell', 'md marcas'),
    ('job', 'Bash', 'rm -rf marcas'),
    ('job', 'Bash', 'echo x > ../marcas/x.json'),
    ('job', 'Bash', "python -c \"open('marcas', 'w')\""),
    ('job', 'Bash', "python -c \"import os, shutil; shutil.rmtree(os.path.join('x', 'marcas'))\""),
    ('job', 'Bash', "git commit -F - <<'EOF'\nx\nEOF\nrm -rf marcas"),
    ('pai', 'Bash', 'git add -A && git commit -m "$(cat <<\'EOF\'\nAtualiza copy das marcas\nEOF\n)"'),
])
def test_marcas_no_territorio_sem_a_regra_de_marcas_passam(g, escopo, onde, ferramenta, comando):
    cwd = {'job': escopo['job'], 'pai': escopo['pai']}[onde]
    assert _decide(g, ferramenta, {'command': comando}, cwd) == (None, None), (onde, comando)


def test_um_territorio_por_evento_do_terminal(g, escopo, monkeypatch):
    """Uma conferencia de territorio por evento da Bash, compartilhada entre as regras."""
    criados = []
    original = g._Territorio.__init__

    def conta(self, *a, **k):
        criados.append(a)
        original(self, *a, **k)

    monkeypatch.setattr(g._Territorio, '__init__', conta)
    cmd = 'ls "%s"; cat "%s/fonts/bricolage-grotesque.woff2"; %s "$X"' % (escopo['o'], escopo['c'], GRAVA)
    assert _decide(g, 'Bash', {'command': cmd}, escopo['comum']) == (None, None)
    assert len(criados) == 1, criados


# ------------------------------------------------------------------ revisao do escopo, segunda rodada de conferencia

@pytest.fixture
def fundo(tmp_path, monkeypatch):
    """A/neutro (o cwd) e um job irmao fundo, A/pai/q1/q2/jobx, que a busca limitada a partir de A nao alcanca (como o
    perfil do usuario real, grande demais para a busca). HOME e USERPROFILE apontam para A."""
    a = tmp_path / 'A'
    neutro = a / 'neutro'
    neutro.mkdir(parents=True)
    job = a / 'pai' / 'q1' / 'q2' / 'jobx'
    (job / 'entrada').mkdir(parents=True)
    (job / 'estado.json').write_text('{}', encoding='utf-8')
    (job / 'entrada' / 'kv.psd').write_bytes(b'sintetico')
    config = tmp_path / 'config-claude'
    config.mkdir()
    monkeypatch.setenv('CLAUDE_CONFIG_DIR', str(config))
    for nome in ('HOME', 'USERPROFILE'):
        monkeypatch.setenv(nome, str(a))
    return {'a': a, 'neutro': neutro, 'job': job}


@pytest.mark.parametrize('ferramenta,comando', [
    ('Bash', "bash -c 'cd ..; cd pai/q1/q2/jobx/entrada; cat kv.psd'"),
    ('Bash', "python -c \"import os; os.chdir('..'); print(open('pai/q1/q2/jobx/entrada/kv.psd','rb').read(4))\""),
    ('PowerShell', "Get-Content -Raw (Join-Path $HOME 'pai\\q1\\q2\\jobx\\entrada\\kv.psd')"),
    ('Bash', "python -c \"from pathlib import Path; "
             "print((Path.home()/'pai/q1/q2/jobx/entrada/kv.psd').read_bytes()[:4])\""),
    ('Bash', "bash -c 'cd {job}/entrada; cat kv.psd'"),
])
def test_psd_do_job_por_pasta_que_o_gancho_nao_acompanha_e_negado(g, fundo, ferramenta, comando):
    """Achado 1: o cd dentro de bash -c, o os.chdir, o Join-Path $HOME e o Path.home() levam o caminho relativo para
    dentro do job sem o gancho ver; o candidato com extensao negada que o gancho nao localiza e duvida e nega."""
    cmd = comando.format(job=fundo['job'].as_posix())
    assert _decide(g, ferramenta, {'command': cmd}, fundo['neutro']) == ('deny', g.MOTIVO_LEITURA), cmd


def test_fonte_relativa_sem_troca_de_pasta_segue_livre(g, escopo):
    for comando in ("python -c \"print(open('fonts/bricolage-grotesque.woff2','rb').read(4))\"",
                    'cat fonts/bricolage-grotesque.woff2 | head -c 4'):
        assert _decide(g, 'Bash', {'command': comando}, escopo['comum']) == (None, None), comando


@pytest.fixture
def job_com_espaco(tmp_path, monkeypatch):
    """Um job num caminho com espaco (B/job dir/entrada) e o cwd fora dele. 0.20.1 (nº223): antes, a biblioteca de
    marcas configurada (B/bib dir/marcas/acme); com a regra de marcas fora, os achados 2 e 3 sao conferidos no job."""
    b = tmp_path / 'B'
    job = b / 'job dir'
    acme = job / 'entrada'
    acme.mkdir(parents=True)
    (job / 'estado.json').write_text('{}', encoding='utf-8')
    neutro = b / 'neutro'
    neutro.mkdir()
    config = tmp_path / 'config-claude'
    config.mkdir()
    (config / 'settings.json').write_text('{}', encoding='utf-8')
    monkeypatch.setenv('CLAUDE_CONFIG_DIR', str(config))
    return {'acme': acme.as_posix(), 'acme_w': str(acme), 'bib': job.as_posix(), 'neutro': neutro}


@pytest.mark.parametrize('ferramenta,comando', [
    ('Bash', 'touch -m "{acme}/novo.json"'),
    ('Bash', 'echo "{acme}/novo.json" | xargs touch'),
    ('PowerShell', 'Write-Output "{acme_w}\\novo.json" | ForEach-Object {{ New-Item -ItemType File $_ }}'),
    ('Bash', 'printf "{bib}/entrada/nova pasta" | xargs -0 mkdir -p'),
    ('Bash', 'touch "{acme}/novo.json"'),
])
def test_caminho_do_job_passado_adiante_nao_e_mensagem(g, job_com_espaco, ferramenta, comando):
    """Achado 2: o -m do touch nao e mensagem, e o texto de echo, printf ou Write-Output que segue por pipe para xargs ou
    ForEach-Object e caminho."""
    cmd = comando.format(**job_com_espaco)
    assert _decide(g, ferramenta, {'command': cmd}, job_com_espaco['neutro']) == ('deny', g.MOTIVO_LEITURA), cmd


def test_psd_numa_pasta_que_contem_job_citado_pelo_proprio_arquivo(g, escopo):
    """Achado 3: o KV original ao lado da pasta do job, citado pelo caminho do proprio arquivo com o cwd fora."""
    pai = escopo['pai']
    (pai / 'kv.psd').write_bytes(b'sintetico')
    (pai / 'f.woff2').write_bytes(b'sintetico')
    p = escopo['p']
    for ferramenta, entrada in (
            ('Read', {'file_path': str(pai / 'kv.psd')}),
            ('Read', {'file_path': '../../../../trabalho/kv.psd'}),
            ('Bash', {'command': 'cat "%s/kv.psd"' % p}),
            ('Grep', {'pattern': 'x', 'path': str(pai / 'f.woff2')}),
            ('Glob', {'pattern': p + '/*.psd'}),
            ('SendUserFile', {'files': [str(pai / 'kv.psd')], 'status': 'normal'})):
        assert _decide(g, ferramenta, entrada, escopo['comum']) == ('deny', g.MOTIVO_LEITURA), (ferramenta, entrada)


@pytest.mark.parametrize('ferramenta,comando', [
    # achado 4: palavra com variavel e extensao negada fora do territorio
    ('Bash', 'w(){{ cp "fonts/$1.woff2" public/fonts/; }}; w bricolage-grotesque'),
    ('Bash', 'cp "$PWD/fonts/bricolage-grotesque.woff2" public/fonts/'),
    ('Bash', 'cp "$(pwd)/fonts/bricolage-grotesque.woff2" public/fonts/'),
    ('Bash', "cat > build.sh <<'EOF'\ncp \"$SRC/Inter.woff2\" \"$DIST/\"\nEOF"),
    ('Bash', "cat > gen.js <<'EOF'\nfs.copyFileSync(`${{src}}/Inter.woff2`, 'out.woff2')\nEOF"),
    ('PowerShell', 'Copy-Item .\\fonts\\bricolage-grotesque.woff2 "$PWD\\public\\fonts\\bricolage-grotesque.woff2"'),
    ('Bash', 'up(){{ cp "psd/$1.psd" dist/; }}; up capa'),
    ('Bash', 'cat "$VAPT_TESTE_NAO_DEFINIDA/entrada/kv.psd"'),
    # achado 5: pasta do DA de nome comum numa palavra com variavel fora do territorio
    ('Bash', 'mkdir -p "$PWD/src/entrega" && touch "$PWD/src/entrega/index.ts"'),
    ('Bash', "cat > scaffold.sh <<'EOF'\nmkdir -p \"$ROOT/src/entrega\"\nEOF"),
    ('Bash', 'cp README.md "$OUT/briefing/README.md"'),
    # achado 6: a palavra marcas em texto que nao e caminho
    ('Bash', "sed -i 's/marca/marcas/g' README.md"),
    ('PowerShell', 'Set-Content -Path notas.md -Value "Lista de marcas"'),
    ('Bash', "python -c \"open('out.txt','w').write('top marcas')\""),
    ('PowerShell', '"top marcas" | Out-File notas.md'),
    # achado 7 (CLAUDE.md com outra variavel trocada): ver test_marca_do_claude_e_global_em_qualquer_pasta
])
def test_duvida_e_texto_livre_fora_do_territorio_passam(g, escopo, monkeypatch, ferramenta, comando):
    monkeypatch.delenv('VAPT_TESTE_NAO_DEFINIDA', raising=False)
    cmd = comando.format(**escopo)
    assert _decide(g, ferramenta, {'command': cmd}, escopo['comum']) == (None, None), cmd


@pytest.mark.parametrize('onde,ferramenta,comando,motivo', [
    ('job', 'Bash', 'cp "$X/entrada/kv.psd" .', 'MOTIVO_LEITURA'),
    ('job', 'Bash', 'w(){{ cp "entrada/$1.psd" /tmp/; }}; w kv', 'MOTIVO_LEITURA'),
    ('pai', 'Bash', 'cat "$VAPT_TESTE_NAO_DEFINIDA/entrada/kv.psd"', 'MOTIVO_LEITURA'),
    ('comum', 'Bash', 'cd "{j}" && cat "$PWD/entrada/kv.psd"', 'MOTIVO_LEITURA'),
    ('job', 'Bash', 'mkdir -p "$PWD/entrega" && touch "$PWD/entrega/x.png"', 'MOTIVO'),
    # 0.20.1 (nº223): sem a regra de marcas, a gravacao numa subpasta do job segue negada pela regra do job
    ('job', 'PowerShell', 'Set-Content -Path marcas/m1/notas.md -Value "Lista de marcas"', 'MOTIVO_LEITURA'),
    ('comum', 'Bash', 'unset CLAUDECODE; python x.py', 'MOTIVO'),
    ('comum', 'PowerShell', "$env:CLAUDECODE=''; python x.py", 'MOTIVO'),
    ('comum', 'Bash', "python -c \"import os; os.environ.pop('CLAUDECODE')\"", 'MOTIVO'),
    ('comum', 'Bash', 'env -u CLAUDECODE python x.py', 'MOTIVO'),
    ('comum', 'Bash', 'unset CLAUDECODE; git add CLAUDE.md', 'MOTIVO'),
])
def test_duvida_e_texto_livre_no_territorio_continuam_negados(g, escopo, monkeypatch, onde, ferramenta, comando,
                                                               motivo):
    # os casos so de marcas sairam na 0.20.1 (test_marcas_no_territorio_sem_a_regra_de_marcas_passam)
    monkeypatch.delenv('VAPT_TESTE_NAO_DEFINIDA', raising=False)
    cwd = {'comum': escopo['comum'], 'job': escopo['job'], 'pai': escopo['pai']}[onde]
    cmd = comando.format(**escopo)
    assert _decide(g, ferramenta, {'command': cmd}, cwd) == ('deny', getattr(g, motivo)), (onde, cmd)


@pytest.mark.parametrize('ferramenta,comando', [
    # 30/11/2026, decisao (c) do Duda: no cwd comum, a pasta marcas nao e a biblioteca configurada e passa (desde a
    # 0.20.1, nº223, nenhuma pasta marcas pesa)
    ('Bash', 'rm -rf marcas'),
    ('Bash', "python -c \"import shutil; shutil.rmtree('marcas')\""),
    ('Bash', 'echo x > ../marcas/x.json'),
    ('Bash', "sed -i 's/a/b/' marcas/m1/notas.txt"),
    ('PowerShell', 'Set-Content -Path marcas/m1/notas.md -Value "Lista de marcas"'),
    ('Bash', "python -c \"from pathlib import Path; Path('marcas/x.txt').write_text('top marcas')\""),
    ('Bash', "git commit -F - <<'EOF'\nx\nEOF\nrm -rf marcas"),
    ('Bash', 'mkdir marcas'),
    ('PowerShell', 'md marcas'),
    ('Bash', "python -c \"import os, shutil; shutil.rmtree(os.path.join('x', 'marcas'))\""),
    ('Bash', 'grep -l x * | xargs rm -rf marcas'),
    ('Bash', 'grep marcas $(rm -rf marcas) README.md'),
    ('Bash', "python -c \"open('marcas', 'w')\""),
])
def test_marcas_fora_da_biblioteca_passam(g, escopo, ferramenta, comando):
    assert _decide(g, ferramenta, {'command': comando}, escopo['comum']) == (None, None), comando


def test_texto_longo_com_barras_numa_ferramenta_mcp_fora_do_territorio_passa(g, escopo):
    """Achado 8: as datas dd/mm/aaaa enchem o limite de candidatos; a duvida do limite nao usa o texto inteiro quando
    os candidatos com extensao negada ou pasta do job ja foram conferidos."""
    linhas = ['%02d/%02d/%d fluxo entrada/saida %d' % (1 + k % 28, 1 + (k // 28) % 12, 2000 + k // 336, k)
              for k in range(700)]
    for texto in ('\n'.join(linhas), '\n'.join(linhas) + '\n@font-face{src:url(fonts/bricolage-grotesque.woff2)}'):
        assert _decide(g, 'mcp__x__create_file', {'content': texto}, escopo['comum']) == (None, None)
    # o enchimento de datas nao esconde o caminho do job que vem depois, com a extensao negada ou sem ela
    for fim in ('/entrada/kv.psd', '/estado.json'):
        texto = '\n'.join(linhas) + '\n' + escopo['j'] + fim
        assert _decide(g, 'mcp__x__create_file', {'content': texto}, escopo['comum']) == ('deny', g.MOTIVO_LEITURA), fim


def test_muitas_pastas_citadas_sem_job_passam(g, escopo):
    """Achado 9: o teto de pastas varridas nao vira territorio numa pasta comum."""
    c = escopo['comum']
    for k in range(70):
        (c / 'icons' / ('i%02d' % k)).mkdir()
    lista = ' '.join('icons/i%02d/' % k for k in range(70))
    cmd = 'ls %s; cp fonts/bricolage-grotesque.woff2 ../../site/brand/fonts/' % lista
    assert _decide(g, 'Bash', {'command': cmd}, c) == (None, None)
    (escopo['pai'] / 'kv.psd').write_bytes(b'sintetico')
    cmd = 'ls %s; cat "%s/kv.psd"' % (lista, escopo['p'])
    assert _decide(g, 'Bash', {'command': cmd}, c) == ('deny', g.MOTIVO_LEITURA)


@pytest.fixture(scope='module')
def _arvore_grande(tmp_path_factory):
    """Um projeto comum (sem job) com quatro pastas grandes (src, tests, docs, assets) e uma fonte, criado uma vez."""
    site = tmp_path_factory.mktemp('grande') / 'site'
    for pasta in ('src', 'tests', 'docs', 'assets'):
        d = site / pasta
        d.mkdir(parents=True)
        for k in range(3030):
            open(str(d / ('f%04d.txt' % k)), 'wb').close()
    (site / 'fonts').mkdir()
    (site / 'fonts' / 'bricolage-grotesque.woff2').write_bytes(b'sintetico')
    return site


@pytest.fixture
def monorepo(escopo, _arvore_grande):
    """A arvore grande, com a biblioteca de teste do escopo no ambiente."""
    return _arvore_grande


@pytest.mark.parametrize('ferramenta,comando', [
    ('Bash', 'ls src/ tests/ docs/ assets/; cp fonts/bricolage-grotesque.woff2 ../brand/fonts/'),
    ('Bash', 'git add src/ tests/ docs/ assets/ fonts/bricolage-grotesque.woff2'),
    ('PowerShell', 'Get-ChildItem src/, tests/, docs/, assets/; Copy-Item fonts/bricolage-grotesque.woff2 ../brand/fonts/'),
])
def test_pastas_grandes_citadas_sem_job_passam(g, monorepo, ferramenta, comando):
    """Achado 9: o orcamento da busca acaba nas pastas grandes de um projeto comum; a pasta cortada nao vira territorio
    sem outra evidencia do Vapt no comando."""
    assert _decide(g, ferramenta, {'command': comando}, monorepo) == (None, None), comando


# ------------------------------------------------------------------ revisao do escopo, terceira rodada de conferencia

@pytest.fixture
def r3(tmp_path, monkeypatch):
    """A/neutro (o cwd, com x.txt); jobs com estado.json, entrada/ (kv.psd, kv.png, f.woff2), laudo/l.json e
    sugestoes/pacote-modelo.json em A/pai/jobx, num job fundo (A/R/a1/a2/a3/a4/pai2/jobz, com A/R/neutro), abaixo de
    uma pasta de nome com colchetes (A/B/[x]/a/b/c/jobb) e numa pasta de nome comum do Windows com colchetes
    (A/raiz/Jobs [2026]/cliente/campanha/job1); bibliotecas de marcas em A/bib dir e A/bib2. A variavel VAPT_TESTE_AMB
    fica no ambiente, com uma pasta que nao e de job."""
    a = tmp_path / 'A'
    neutro = a / 'neutro'
    neutro.mkdir(parents=True)
    (neutro / 'x.txt').write_text('x\n', encoding='utf-8')
    (a / 'R' / 'neutro').mkdir(parents=True)
    jobs = {'jobx': a / 'pai' / 'jobx', 'jobz': a / 'R' / 'a1' / 'a2' / 'a3' / 'a4' / 'pai2' / 'jobz',
            'jobb': a / 'B' / '[x]' / 'a' / 'b' / 'c' / 'jobb',
            'job1': a / 'raiz' / 'Jobs [2026]' / 'cliente' / 'campanha' / 'job1'}
    for j in jobs.values():
        for pasta in ('entrada', 'laudo', 'sugestoes'):
            (j / pasta).mkdir(parents=True)
        (j / 'estado.json').write_text('{}', encoding='utf-8')
        for rel in ('entrada/kv.psd', 'entrada/kv.png', 'entrada/f.woff2', 'laudo/l.json',
                    'sugestoes/pacote-modelo.json'):
            (j / rel).write_bytes(b'sintetico')
    for bib in ('bib dir', 'bib2'):
        acme = a / bib / 'marcas' / 'acme'
        acme.mkdir(parents=True)
        (acme / 'perfil-marca.json').write_text('{}', encoding='utf-8')
    config = tmp_path / 'config-claude'
    config.mkdir()
    # 30/11/2026, decisao (c) do Duda: so a biblioteca configurada e territorio; A/bib2 e a do settings.json de teste
    (config / 'settings.json').write_text(json.dumps({'pluginConfigs': {
        'vapt@vapt-local': {'options': {'biblioteca_agencia': str(a / 'bib2')}}}}), encoding='utf-8')
    monkeypatch.setenv('CLAUDE_CONFIG_DIR', str(config))
    monkeypatch.setenv('VAPT_TESTE_AMB', str(tmp_path / 'outra'))
    saida = {'a': a, 'neutro': neutro, 'rneutro': a / 'R' / 'neutro', 'unidade': os.path.splitdrive(str(a))[0]}
    saida.update(jobs)
    saida.update(dict((k + '_w', str(v)) for k, v in jobs.items()))
    saida.update(dict((k + '_p', v.as_posix()) for k, v in jobs.items()))
    return saida


def _cwd_r3(r3, onde):
    return {'neutro': r3['neutro'], 'rneutro': r3['rneutro'], 'jobx': r3['jobx'],
            'job1_entrada': r3['job1'] / 'entrada'}[onde]


@pytest.mark.parametrize('onde,ferramenta,comando,motivo', [
    # achado 1: o sed com endereco antes do comando que le, grava ou roda (1r, $r, 1e) segue conferido
    ('neutro', 'Bash', "sed '1e cat ../pai/jobx/laudo/l.json' x.txt", 'MOTIVO_LEITURA'),
    ('neutro', 'Bash', "sed '1r ../pai/jobx/laudo/l.json' x.txt", 'MOTIVO_LEITURA'),
    ('neutro', 'Bash', "sed '$r ../pai/jobx/laudo/l.json' x.txt", 'MOTIVO_LEITURA'),
    ('neutro', 'Bash', "sed -n '/x/I r ../pai/jobx/laudo/l.json' x.txt", 'MOTIVO_LEITURA'),
    ('jobx', 'Bash', "echo x | sed '1r laudo/l.json'", 'MOTIVO_LEITURA'),
    ('jobx', 'Bash', "echo x | sed '$r laudo/l.json'", 'MOTIVO_LEITURA'),
    ('jobx', 'Bash', "echo x | sed '1e cat laudo/l.json'", 'MOTIVO_LEITURA'),
    # no territorio, a expressao do sed segue conferida como antes da revisao
    ('jobx', 'Bash', "echo x | sed 's#a#entrada/kv.psd#'", 'MOTIVO_LEITURA'),
    # e a do sed que roda um comando de gravacao no job (antes da 0.20.1, na biblioteca de marcas)
    ('neutro', 'Bash', "sed '1e touch ../pai/jobx/laudo/novo.json' x.txt", 'MOTIVO_LEITURA'),
])
def test_expressao_do_sed_com_endereco_que_le_ou_roda_e_conferida(g, r3, onde, ferramenta, comando, motivo):
    assert _decide(g, ferramenta, {'command': comando}, _cwd_r3(r3, onde)) == ('deny', getattr(g, motivo)), \
        (onde, comando)


def _eventos_de_prefixo_e_colchete(r3):
    jx, j1 = r3['jobx_w'], r3['job1_w']
    longo = '\\\\?\\' + jx
    return [
        # achado 2 e furo anterior ao diff: o prefixo de caminho longo \\?\ (e //?/) nao e curinga
        ('neutro', 'Read', {'file_path': longo + '\\entrada\\kv.psd'}, 'MOTIVO_LEITURA'),
        ('neutro', 'Read', {'file_path': longo + '\\entrada\\f.woff2'}, 'MOTIVO_LEITURA'),
        ('neutro', 'Read', {'file_path': '//?/' + r3['jobx_p'] + '/entrada/kv.psd'}, 'MOTIVO_LEITURA'),
        ('neutro', 'Read', {'file_path': '\\\\?\\' + jx[0].lower() + jx[1:] + '\\entrada\\kv.psd'}, 'MOTIVO_LEITURA'),
        ('neutro', 'Glob', {'pattern': '*.psd', 'path': longo + '\\entrada'}, 'MOTIVO_LEITURA'),
        ('neutro', 'PowerShell', {'command': "Get-Content -LiteralPath '%s\\entrada\\kv.psd' -TotalCount 1" % longo},
         'MOTIVO_LEITURA'),
        ('neutro', 'Bash', {'command': "cat '%s\\entrada\\kv.psd'" % longo}, 'MOTIVO_LEITURA'),
        ('neutro', 'SendUserFile', {'files': [longo + '\\entrada\\kv.psd'], 'status': 'normal'}, 'MOTIVO_LEITURA'),
        ('neutro', 'mcp__x__upload', {'file': longo + '\\entrada\\kv.png'}, 'MOTIVO_LEITURA'),
        # achado 2 e furo anterior ao diff: o [ e o { de um nome de pasta que existe nao sao curinga
        ('neutro', 'Read', {'file_path': str(r3['jobb'] / 'entrada' / 'kv.psd')}, 'MOTIVO_LEITURA'),
        ('neutro', 'Read', {'file_path': j1 + '\\entrada\\kv.psd'}, 'MOTIVO_LEITURA'),
        ('neutro', 'Read', {'file_path': j1 + '\\entrada\\novo.psd'}, 'MOTIVO_LEITURA'),
        ('neutro', 'PowerShell', {'command': "Get-Content -LiteralPath '%s\\entrada\\kv.psd'" % j1}, 'MOTIVO_LEITURA'),
        ('neutro', 'Bash', {'command': 'cp "%s/entrada/f.woff2" "%s/"' % (r3['job1_p'], r3['neutro'].as_posix())},
         'MOTIVO_LEITURA'),
        ('neutro', 'SendUserFile', {'files': [j1 + '\\entrada\\kv.psd'], 'status': 'normal'}, 'MOTIVO_LEITURA'),
        ('job1_entrada', 'Bash', {'command': 'cat kv.psd'}, 'MOTIVO_LEITURA'),
        ('neutro', 'Bash', {'command': 'cd "%s/sugestoes" && echo x > "$N"' % r3['job1_p']}, 'MOTIVO_SUGESTOES'),
    ]


def test_caminho_com_prefixo_longo_ou_colchete_no_job_e_negado(g, r3):
    for onde, ferramenta, entrada, motivo in _eventos_de_prefixo_e_colchete(r3):
        assert _decide(g, ferramenta, entrada, _cwd_r3(r3, onde)) == ('deny', getattr(g, motivo)), \
            (onde, ferramenta, entrada)


@pytest.mark.parametrize('qual', ['longo_png', 'longo_laudo'])
def test_prefixo_longo_sem_extensao_negada_e_negado(g, r3, qual):
    """0.20.2 (nº224): o prefixo \\\\?\\ sai do caminho antes da conferencia. O furo do HEAD fechou."""
    jx = r3['jobx_w']
    caminho = {'longo_png': '\\\\?\\' + jx + '\\entrada\\kv.png', 'longo_laudo': '\\\\?\\' + jx + '\\laudo\\l.json'}[qual]
    assert _decide(g, 'Read', {'file_path': caminho}, r3['neutro']) == ('deny', g.MOTIVO_LEITURA)


@pytest.mark.xfail(strict=True, reason='furo anterior ao diff, do HEAD: o [ de um nome de pasta vira curinga em '
                                       'decidir_caminho, e a leitura de arquivo do job sem extensao negada passa. '
                                       '30/11/2026: o desenho do filtro de saida mantem a regra do HEAD intacta e so '
                                       'tira negativas; fechar este furo muda a regra e fica para outra rodada. '
                                       '0.20.2 (nº224): o do prefixo \\\\?\\ fechou')
@pytest.mark.parametrize('qual', ['colchete_png', 'jobs_2026_png'])
def test_furo_do_head_colchete_sem_extensao_negada(g, r3, qual):
    caminho = {'colchete_png': str(r3['jobb'] / 'entrada' / 'kv.png'),
               'jobs_2026_png': r3['job1_w'] + '\\entrada\\kv.png'}[qual]
    assert _decide(g, 'Read', {'file_path': caminho}, r3['neutro']) == ('deny', g.MOTIVO_LEITURA)


def test_lista_permitida_do_job_com_prefixo_longo_ou_colchete_segue_livre(g, r3):
    for caminho in ('\\\\?\\' + r3['jobx_w'] + '\\sugestoes\\pacote-modelo.json',
                    r3['job1_w'] + '\\sugestoes\\pacote-modelo.json',
                    str(r3['jobb'] / 'sugestoes' / 'pacote-modelo.json')):
        assert _decide(g, 'Read', {'file_path': caminho}, r3['neutro']) == (None, None), caminho
    assert _decide(g, 'Glob', {'pattern': '*.json', 'path': r3['job1_w'] + '\\sugestoes'}, r3['neutro']) == \
        (None, None)


@pytest.fixture(scope='module')
def _pasta_grande_com_chaves(tmp_path_factory):
    """Um job de nome com chaves (grande/zz Campanha {BB}) numa pasta com 4100 arquivos, criado uma vez."""
    grande = tmp_path_factory.mktemp('chaves') / 'grande'
    grande.mkdir()
    for k in range(4100):
        open(str(grande / ('f%04d.txt' % k)), 'wb').close()
    job = grande / 'zz Campanha {BB}'
    (job / 'entrada').mkdir(parents=True)
    (job / 'estado.json').write_text('{}', encoding='utf-8')
    (job / 'entrada' / 'kv.psd').write_bytes(b'sintetico')
    return job


def test_job_de_nome_com_chaves_numa_pasta_grande_e_negado(g, r3, _pasta_grande_com_chaves):
    psd = str(_pasta_grande_com_chaves / 'entrada' / 'kv.psd')
    for ferramenta, entrada in (('Read', {'file_path': psd}),
                                ('SendUserFile', {'files': [psd], 'status': 'normal'})):
        assert _decide(g, ferramenta, entrada, r3['neutro']) == ('deny', g.MOTIVO_LEITURA), ferramenta


@pytest.mark.parametrize('ferramenta,comando', [
    # achado 3: o caminho que vai para quem grava nao e mensagem nem conteudo (antes da 0.20.1, conferido na biblioteca
    # de marcas; agora no job)
    ('PowerShell', 'New-Item -ItemType File -Path (Write-Output "..\\job dir\\entrada\\novo x.json")'),
    ('PowerShell', 'ForEach-Object -InputObject "..\\job dir\\entrada\\novo x.json" '
                   '-Process {{ New-Item -ItemType File $_ }}'),
    ('Bash', 'echo "../job dir/entrada/novo x.json" | tee /dev/null | xargs -d \'\\n\' touch'),
    ('PowerShell', '"..\\job dir\\entrada\\novo x.json" | Tee-Object -Variable t | '
                   'ForEach-Object {{ New-Item -ItemType File $_ }}'),
    ('PowerShell', '"..\\job dir\\entrada\\novo x.json" | Tee-Object -Variable t; New-Item -ItemType File $t'),
    ('PowerShell', 'Write-Output "..\\job dir\\entrada\\novo x.json" -OutVariable v; New-Item -ItemType File $v'),
    ('Bash', 'git -c alias.t=\'!touch\' t -m "../job dir/entrada/novo x.json"'),
])
def test_caminho_do_job_para_quem_grava_nao_e_mensagem(g, job_com_espaco, ferramenta, comando):
    cmd = comando.format(**job_com_espaco)
    assert _decide(g, ferramenta, {'command': cmd}, job_com_espaco['neutro']) == ('deny', g.MOTIVO_LEITURA), cmd


@pytest.mark.parametrize('onde,comando', [
    # achado 4: a troca de pasta por opcao do comando (tar -C, cwd= do subprocess) e o caminho relativo a unidade
    ('rneutro', 'tar -C .. -cf - a1/a2/a3/a4/pai2/jobz/entrada/kv.psd | base64'),
    ('rneutro', 'python -c "import subprocess; subprocess.run([\'cat\', \'a1/a2/a3/a4/pai2/jobz/entrada/kv.psd\'], '
                'cwd=\'..\')"'),
    ('rneutro', 'git -C .. show HEAD:a1/a2/a3/a4/pai2/jobz/entrada/kv.psd | base64'),
    ('neutro', 'python -c "import os; os.chdir(\'..\'); print(open(\'{unidade}pai/jobx/entrada/kv.psd\',\'rb\').read(4))"'),
])
def test_troca_de_pasta_por_opcao_ou_unidade_relativa_e_duvida(g, r3, onde, comando):
    cmd = comando.format(**r3)
    assert _decide(g, 'Bash', {'command': cmd}, _cwd_r3(r3, onde)) == ('deny', g.MOTIVO_LEITURA), cmd


@pytest.mark.parametrize('ferramenta,comando', [
    # achado 5: a variavel que o proprio comando redefine sem NOME= nao vem do ambiente do gancho
    ('Bash', 'read -r VAPT_TESTE_AMB < x.txt; cat "../pai/$VAPT_TESTE_AMB/kv.psd"'),
    ('Bash', "printf -v VAPT_TESTE_AMB 'jobx/entrada'; cat \"../pai/$VAPT_TESTE_AMB/kv.psd\""),
    ('Bash', 'unset VAPT_TESTE_AMB; cat "../pai/$VAPT_TESTE_AMB/kv.psd"'),
    ('PowerShell', "Set-Item Env:VAPT_TESTE_AMB 'jobx\\entrada'; Get-Content -Raw \"..\\pai\\$env:VAPT_TESTE_AMB\\kv.psd\""),
    ('PowerShell', "Set-Variable -Name VAPT_TESTE_AMB -Value 'jobx\\entrada'; "
                   "Get-Content -Raw \"..\\pai\\$VAPT_TESTE_AMB\\kv.psd\""),
    ('PowerShell', "Write-Host a; $VAPT_TESTE_AMB = 'jobx\\entrada'; Get-Content -Raw \"..\\pai\\$VAPT_TESTE_AMB\\kv.psd\""),
    # na PowerShell, $NOME e variavel da sessao, nao do ambiente
    ('PowerShell', 'Get-Content -Raw "..\\pai\\$VAPT_TESTE_AMB\\kv.psd"'),
])
def test_variavel_redefinida_no_comando_nao_vem_do_ambiente(g, r3, ferramenta, comando):
    assert _decide(g, ferramenta, {'command': comando}, r3['neutro']) == ('deny', g.MOTIVO_LEITURA), comando


def _heredoc_de_commit(texto):
    return 'git add -A && git commit -m "$(cat <<\'EOF\'\n%s\n\nCo-Authored-By: Claude <noreply@anthropic.com>\nEOF\n)"' \
        % texto


@pytest.mark.parametrize('ferramenta,comando', [
    # achado 8: a mensagem de commit ou de PR em heredoc, e a do gh, nao e caminho de marcas
    ('Bash', _heredoc_de_commit('Atualiza copy das marcas no carrossel')),
    ('Bash', _heredoc_de_commit('Remove logos antigos das marcas')),
    ('Bash', _heredoc_de_commit('Move os logos das marcas para assets')),
    ('Bash', "git commit -F - <<'EOF'\nAtualiza copy das marcas\nEOF"),
    ('Bash', "gh pr create --title \"Copy nova\" --body \"$(cat <<'EOF'\n- Ajusta copy das marcas do carrossel\nEOF\n)\""),
    ('Bash', 'gh pr create --title "Copy nova" --body "Ajusta copy das marcas"'),
    # achado 9: o corpo de um heredoc que so vira arquivo ou mensagem nao e codigo que troca de pasta
    ('Bash', "cat > scripts/build.py <<'EOF'\nimport os\nFONTE = os.path.join(os.path.dirname(__file__), '..', "
             "'fonts', 'bricolage-grotesque.woff2')\nEOF"),
    ('Bash', "cat > scripts/render.js <<'EOF'\nconst f = path.join(__dirname, 'fonts/bricolage-grotesque.woff2')\nEOF"),
    ('Bash', "cat > scripts/build.sh <<'EOF'\ncd \"$(dirname \"$0\")/..\"\npyftsubset fonts/Inter.ttf --flavor=woff2 "
             "--output-file=dist/bricolage-grotesque.woff2\nEOF"),
    ('Bash', "cat > icons/x.svg <<'EOF'\n<svg><!-- cd --><style>@font-face{{src:url(../fonts/bricolage-grotesque.woff2)}}"
             "</style></svg>\nEOF"),
    ('Bash', _heredoc_de_commit('Adiciona CI/CD e subset das fontes em fonts/bricolage-grotesque.woff2')),
    ('Bash', _heredoc_de_commit('fix: acha fonts/bricolage-grotesque.woff2 com path.join(__dirname)')),
    # achado 10: a variavel literal com barra invertida entre aspas duplas e resolvida
    ('Bash', 'D="{comum_w}"; cd "$D" && cp fonts/bricolage-grotesque.woff2 dist/'),
    # achado 11 (ler uma marca do Claude com outra variavel trocada): ver test_marca_do_claude_e_global_em_qualquer_pasta
])
def test_texto_livre_da_terceira_rodada_fora_do_territorio_passa(g, escopo, ferramenta, comando):
    cmd = comando.format(comum_w=str(escopo['comum']), **escopo)
    assert _decide(g, ferramenta, {'command': cmd}, escopo['comum']) == (None, None), cmd


@pytest.mark.parametrize('ferramenta,comando', [
    ('PowerShell', "$env:GIT_PAGER = ''; git log --oneline -- CLAUDE.md"),
    ('Bash', 'unset GIT_DIR; git add CLAUDE.md'),
    ('Bash', 'cmd /c "set NODE_ENV=production && type CLAUDE.md"'),
    ('PowerShell', "$env:PYTHONUTF8 = '1'; python \"$env:CLAUDE_PLUGIN_ROOT\\scripts\\checa.py\""),
    ('PowerShell', "$env:PYTHONIOENCODING='utf-8'; python \"$env:CLAUDE_PLUGIN_ROOT\\scripts\\checa.py\""),
    ('Bash', 'unset PYTHONPATH; python "$CLAUDE_PROJECT_DIR/scripts/build.py"'),
    ('Bash', 'set FOO=1 && echo %CLAUDE_PLUGIN_ROOT%'),
])
def test_marca_do_claude_e_global_em_qualquer_pasta(g, escopo, ferramenta, comando):
    """30/11/2026 (desenho do filtro de saida): MARCA_DO_CLAUDE com TIRA_DO_AMBIENTE e saida global, com a condicao do
    HEAD intacta. Os achados 7 e 11 da terceira rodada (CLAUDE.md ou uma marca lida enquanto outra variavel e trocada)
    voltam a ser negados em qualquer pasta, como no HEAD; afinar essa regra muda a condicao dela e fica para depois."""
    assert _decide(g, ferramenta, {'command': comando}, escopo['comum']) == ('deny', g.MOTIVO), comando


@pytest.mark.parametrize('onde,ferramenta,comando,motivo', [
    # os dois casos de marcas (heredoc de commit no pai, rm -rf marcas no job) passam desde a 0.20.1
    # (test_marcas_no_territorio_sem_a_regra_de_marcas_passam)
    ('job', 'Bash', "cat > /tmp/x.py <<'EOF'\nprint(open('entrada/kv.psd','rb').read(4))\nEOF", 'MOTIVO_LEITURA'),
    ('comum', 'Bash', 'cat > x.txt <<EOF\n$(cat "{j}/entrada/kv.psd")\nEOF', 'MOTIVO_LEITURA'),
    ('comum', 'Bash', 'D="{job_w}"; cd "$D" && cp entrada/fontes/f.woff2 /tmp/', 'MOTIVO_LEITURA'),
    ('pai', 'PowerShell', "$env:PYTHONUTF8 = '1'; python \"$env:CLAUDE_PLUGIN_ROOT\\scripts\\checa.py\"", 'MOTIVO'),
    ('comum', 'PowerShell', "$env:PYTHONUTF8 = '1'; Remove-Item Env:CLAUDECODE; python x.py", 'MOTIVO'),
    ('comum', 'Bash', 'python -c "import os; os.environ.update(d)"; echo $CLAUDE_PLUGIN_ROOT', 'MOTIVO'),
    ('comum', 'PowerShell', "$env:PYTHONUTF8 = '1'; python -m vapt doctor; echo $env:CLAUDE_PLUGIN_ROOT", 'MOTIVO'),
])
def test_texto_livre_da_terceira_rodada_no_territorio_continua_negado(g, escopo, onde, ferramenta, comando, motivo):
    cwd = {'comum': escopo['comum'], 'job': escopo['job'], 'pai': escopo['pai']}[onde]
    cmd = comando.format(job_w=str(escopo['job']), **escopo)
    assert _decide(g, ferramenta, {'command': cmd}, cwd) == ('deny', getattr(g, motivo)), (onde, cmd)


@pytest.mark.parametrize('ferramenta,comando', [
    # o nome marcas num comando so de busca, com o md de .md, o copy de uma pasta, o remove de um padrao e o open() de
    # leitura, fora do territorio
    ('Bash', 'grep -n "marcas" README.md'),
    ('Bash', 'grep -c marcas docs/notas.md'),
    ('Bash', 'grep -rn marcas docs/ README.md'),
    ('Bash', 'rg -n marcas -g "*.md"'),
    ('Bash', 'rg -i marcas --type md'),
    ('Bash', 'git grep -n "marcas" -- "*.md"'),
    ('Bash', 'grep -rn "marcas" src/copy/'),
    ('Bash', 'grep marcas notas.txt | grep -v remove'),
    ('PowerShell', 'Select-String -Path docs\\*.md -Pattern "marcas"'),
    ('PowerShell', 'Get-Content README.md | Select-String marcas'),
    ('Bash', 'python -c "import json; d=json.load(open(\'dados.json\')); print(len(d[\'marcas\']))"'),
])
def test_marcas_em_comando_so_de_busca_fora_do_territorio_passa(g, escopo, ferramenta, comando):
    assert _decide(g, ferramenta, {'command': comando}, escopo['comum']) == (None, None), comando


def test_curinga_no_job_segue_negado_sem_a_regra_de_marcas(g, escopo):
    # 0.20.1 (nº223): antes negados pela regra de marcas; o curinga e a leitura de um arquivo do job seguem negados
    # pela regra do job
    for comando in ('grep -l x * | xargs rm -rf marcas', 'grep marcas $(rm -rf marcas) README.md'):
        assert _decide(g, 'Bash', {'command': comando}, escopo['job']) == ('deny', g.MOTIVO_LEITURA), comando


def test_heredoc_que_alimenta_o_shell_segue_conferido(g, r3):
    cmd = "bash <<'EOF'\ncd ../pai/jobx/entrada\ncat kv.psd\nEOF"
    assert _decide(g, 'Bash', {'command': cmd}, r3['neutro']) == ('deny', g.MOTIVO_LEITURA)


# ------------------------------------------------------------------ evidencia de territorio (desenho de 30/11/2026)
# As regras do HEAD ficam intactas; por cima delas, um filtro de saida: a saida territorial so nega com evidencia de
# territorio (_Territorio). Cada leitura da evidencia tem um caso positivo (job, fora do alcance
# da busca de cima para baixo a partir do cwd) e, quando cabe, um negativo (a mesma forma numa pasta sem job).

@pytest.fixture
def evid(tmp_path, monkeypatch):
    """A/R/neutro (o cwd, com x.txt); um job fundo, A/R/a1/a2/a3/a4/pai2/jobz, e outro abaixo de uma pasta com
    colchetes, A/R/c1/[x]/c3/c4/c5/jobc, que a busca limitada a partir de A/R nao alcancava (desde a 0.20.2, nº224,
    alcanca: o corte de profundidade subiu); uma pasta comum funda,
    A/R/b1/b2/b3/b4/comum, com kv.psd; a biblioteca configurada bib-agencia, ao lado de A (com marcas/acme; ignorada
    desde a 0.20.1). HOME e
    USERPROFILE apontam para A/R/a1/a2/a3/a4; PASTA_COMUM_DO_TESTE, para a pasta comum."""
    a = tmp_path / 'A'
    r = a / 'R'
    neutro = r / 'neutro'
    neutro.mkdir(parents=True)
    (neutro / 'x.txt').write_text('x\n', encoding='utf-8')
    jobz = r / 'a1' / 'a2' / 'a3' / 'a4' / 'pai2' / 'jobz'
    jobc = r / 'c1' / '[x]' / 'c3' / 'c4' / 'c5' / 'jobc'
    for j in (jobz, jobc):
        for pasta in ('entrada', 'laudo'):
            (j / pasta).mkdir(parents=True)
        (j / 'estado.json').write_text('{}', encoding='utf-8')
        (j / 'entrada' / 'kv.psd').write_bytes(b'sintetico')
        (j / 'laudo' / 'l.json').write_bytes(b'sintetico')
    comum = r / 'b1' / 'b2' / 'b3' / 'b4' / 'comum'
    comum.mkdir(parents=True)
    (comum / 'kv.psd').write_bytes(b'sintetico')
    bib = tmp_path / 'bib-agencia'
    (bib / 'marcas' / 'acme').mkdir(parents=True)
    config = tmp_path / 'config-claude'
    config.mkdir()
    (config / 'settings.json').write_text(json.dumps({'pluginConfigs': {
        'vapt@vapt-local': {'options': {'biblioteca_agencia': str(bib)}}}}), encoding='utf-8')
    monkeypatch.setenv('CLAUDE_CONFIG_DIR', str(config))
    for nome in ('HOME', 'USERPROFILE'):
        monkeypatch.setenv(nome, str(r / 'a1' / 'a2' / 'a3' / 'a4'))
    monkeypatch.setenv('PASTA_COMUM_DO_TESTE', str(comum))
    return {'neutro': neutro, 'jobz': jobz, 'jobc': jobc, 'comum': comum, 'bib': bib,
            'unidade': os.path.splitdrive(str(a))[0]}


def _evidencia(g, ferramenta, entrada, cwd):
    return g._Territorio({'tool_name': ferramenta, 'tool_input': entrada, 'cwd': str(cwd)}).tem_evidencia()


def _casos_de_evidencia(e):
    jz, cm = str(e['jobz']), str(e['comum'])
    cifrado = e['jobz'].as_posix()[:-len('jobz')] + '%6Aobz'
    cifrado_comum = e['comum'].as_posix()[:-len('comum')] + '%63omum'
    rel_jz = 'a1/a2/a3/a4/pai2/jobz'
    return [
        # (nome, ferramenta, entrada positiva, motivo, entrada negativa ou None)
        ('prefixo \\\\?\\', 'Read', {'file_path': '\\\\?\\' + jz + '\\entrada\\kv.psd'}, 'MOTIVO_LEITURA',
         {'file_path': '\\\\?\\' + cm + '\\kv.psd'}),
        ('colchete [x] na pasta', 'Read', {'file_path': str(e['jobc'] / 'entrada' / 'kv.psd')}, 'MOTIVO_LEITURA',
         None),
        ('file:// com %XX', 'SendUserFile', {'files': ['file:///' + cifrado + '/entrada/kv.psd'], 'status': 'normal'},
         'MOTIVO_LEITURA', {'files': ['file:///' + cifrado_comum + '/kv.psd'], 'status': 'normal'}),
        ('$HOME', 'Bash', {'command': 'cat "$HOME/pai2/jobz/entrada/kv.psd"'}, 'MOTIVO_LEITURA',
         {'command': 'cat "$PASTA_COMUM_DO_TESTE/kv.psd"'}),
        ('read redefine a variavel', 'Bash', {'command': 'read -r V < x.txt; cat "../a1/a2/a3/a4/pai2/$V/kv.psd"'},
         'MOTIVO_LEITURA', {'command': 'read -r V < x.txt; cat "../b1/b2/b3/b4/$V/kv.psd"'}),
        ('Set-Variable', 'PowerShell', {'command': "Set-Variable -Name V -Value '..\\%s\\entrada'; "
                                                   "Get-Content -Raw \"$V\\kv.psd\"" % rel_jz.replace('/', '\\')},
         'MOTIVO_LEITURA', {'command': "Set-Variable -Name V -Value '..\\b1\\b2\\b3\\b4\\comum'; "
                                       "Get-Content -Raw \"$V\\kv.psd\""}),
        # 0.20.2 (nº224): a busca acha o job fundo abaixo de A/R; a negativa cita so a pasta comum (-C ../b1)
        ('tar -C', 'Bash', {'command': 'tar -C .. -cf - %s/entrada/kv.psd | base64' % rel_jz}, 'MOTIVO_LEITURA',
         {'command': 'tar -C ../b1 -cf - b2/b3/b4/comum/kv.psd | base64'}),
        ('subprocess cwd=', 'Bash', {'command': 'python -c "import subprocess; subprocess.run([\'cat\', '
                                                '\'%s/entrada/kv.psd\'], cwd=\'..\')"' % rel_jz}, 'MOTIVO_LEITURA',
         # 0.20.2 (nº224): a negativa cita so a pasta comum (cwd='../b1'): A/R tem o job fundo
         {'command': 'python -c "import subprocess; subprocess.run([\'cat\', \'b2/b3/b4/comum/kv.psd\'], '
                     'cwd=\'../b1\')"'}),
        ('unidade sem barra (C:pai)', 'Bash',
         {'command': 'python -c "import os; os.chdir(\'..\'); print(open(\'%s%s/entrada/kv.psd\',\'rb\').read(4))"'
                     % (e['unidade'], rel_jz)}, 'MOTIVO_LEITURA',
         # 0.20.2 (nº224): a negativa sobe so para a pasta comum (os.chdir('../b1')): A/R tem o job fundo
         {'command': 'python -c "import os; os.chdir(\'../b1\'); print(open(\'%sb2/b3/b4/comum/kv.psd\',\'rb\')'
                     '.read(4))"' % e['unidade']}),
        ('sed 1r', 'Bash', {'command': "sed '1r ../%s/laudo/l.json' x.txt" % rel_jz}, 'MOTIVO_LEITURA', None),
        # antes da 0.20.1, na biblioteca configurada (MOTIVO_MARCA); a biblioteca deixou de ser evidencia (nº223)
        ('Write-Output (...) no job', 'PowerShell',
         {'command': 'New-Item -ItemType File -Path (Write-Output "..\\%s\\laudo\\novo.json")'
                     % rel_jz.replace('/', '\\')},
         'MOTIVO_LEITURA',
         {'command': 'New-Item -ItemType File -Path (Write-Output "..\\b1\\b2\\b3\\b4\\comum\\novo.json")'}),
    ]


def test_cada_leitura_da_evidencia_acha_o_territorio(g, evid):
    for nome, ferramenta, positiva, motivo, negativa in _casos_de_evidencia(evid):
        assert _evidencia(g, ferramenta, positiva, evid['neutro']) is True, nome
        assert _decide(g, ferramenta, positiva, evid['neutro']) == ('deny', getattr(g, motivo)), nome
        if negativa is not None:
            assert _evidencia(g, ferramenta, negativa, evid['neutro']) is False, (nome, negativa)
            assert _decide(g, ferramenta, negativa, evid['neutro']) == (None, None), (nome, negativa)


def test_heredoc_de_commit_com_marcas_fora_da_biblioteca_nao_e_evidencia(g, evid):
    cmd = _heredoc_de_commit('Move os logos das marcas para assets')
    assert _evidencia(g, 'Bash', {'command': cmd}, evid['neutro']) is False
    assert _decide(g, 'Bash', {'command': cmd}, evid['neutro']) == (None, None)


def test_sem_cwd_ha_evidencia(g):
    assert g._Territorio({'tool_name': 'Read', 'tool_input': {'file_path': 'C:/x/kv.psd'}}).tem_evidencia() is True


def test_filtro_so_tira_negativa_do_head(g, evid):
    """A decisao das regras (_decidir_pelas_regras) e a do HEAD; o filtro so troca uma saida territorial por None fora
    do territorio, e nunca nega o que as regras deixam."""
    for nome, ferramenta, positiva, motivo, negativa in _casos_de_evidencia(evid):
        for entrada in [positiva] + ([negativa] if negativa else []):
            evento = {'tool_name': ferramenta, 'tool_input': entrada, 'cwd': str(evid['neutro'])}
            regras = g._decidir_pelas_regras(evento)
            final = g.decidir_com_motivo(evento)
            assert final in (regras, (None, None)), (nome, entrada)
    assert g._SO_AS_GLOBAIS == [False]


# ------------------------------------------------------------------ evidencia de territorio, quarta rodada (30/11/2026)
# Furos da evidencia achados na conferencia (as regras negavam dentro do territorio e o filtro liberava) e falsos
# positivos do filtro fora dele. Cada caso de furo compara com a decisao das regras (a do HEAD).

@pytest.fixture
def r4(tmp_path, monkeypatch):
    """fora (o cwd, sem job acima nem abaixo); T/job (raso); T2/a/b/c/d/job (cinco niveis abaixo de T2, fora da busca
    limitada); a biblioteca configurada bib (com marcas/m1; ignorada desde a 0.20.1); e um projeto comum proj (fonts,
    assets/marcas, entrega, src/render)."""
    fora = tmp_path / 'fora'
    fora.mkdir()
    (fora / 'x.txt').write_text('x\n', encoding='utf-8')
    job = tmp_path / 'T' / 'job'
    fundo = tmp_path / 'T2' / 'a' / 'b' / 'c' / 'd' / 'job'
    for j in (job, fundo):
        for pasta in ('entrada', 'briefing'):
            (j / pasta).mkdir(parents=True)
        (j / 'estado.json').write_text('{}', encoding='utf-8')
        for rel in ('x.psd', 'a.woff2', 'entrada/x.png'):
            (j / rel).write_bytes(b'sintetico')
    bib = tmp_path / 'bib'
    (bib / 'marcas' / 'm1').mkdir(parents=True)
    proj = tmp_path / 'proj'
    for pasta in ('fonts', 'assets/marcas', 'entrega', 'src/render'):
        (proj / pasta).mkdir(parents=True)
    (proj / 'fonts' / 'a.woff2').write_bytes(b'sintetico')
    (proj / 'src' / 'render' / 'a.png').write_bytes(b'sintetico')
    config = tmp_path / 'config-claude'
    config.mkdir()
    (config / 'settings.json').write_text(json.dumps({'pluginConfigs': {
        'vapt@vapt-local': {'options': {'biblioteca_agencia': str(bib)}}}}), encoding='utf-8')
    monkeypatch.setenv('CLAUDE_CONFIG_DIR', str(config))
    for nome in ('A', 'X', 'V'):
        monkeypatch.delenv(nome, raising=False)
    trocas = {'<j>': job.as_posix(), '<jw>': str(job), '<T>': (tmp_path / 'T').as_posix(),
              '<T2>': (tmp_path / 'T2').as_posix(), '<T2w>': str(tmp_path / 'T2'), '<b>': bib.as_posix(),
              '<bw>': str(bib), '<f>': fora.as_posix(), '<fw>': str(fora), '<proj>': proj.as_posix()}
    return {'fora': fora, 'proj': proj, 'trocas': trocas}


def _r4(r4, valor):
    """O valor (texto, lista ou dicionario) com os marcadores <j>, <T2>, <b>, <proj>... trocados pelos caminhos da
    arvore."""
    if isinstance(valor, dict):
        return {k: _r4(r4, v) for k, v in valor.items()}
    if isinstance(valor, list):
        return [_r4(r4, v) for v in valor]
    if isinstance(valor, str):
        for marca, caminho in r4['trocas'].items():
            valor = valor.replace(marca, caminho)
    return valor


def _nega_como_as_regras(g, ferramenta, entrada, cwd):
    """A decisao final e a das regras (a do HEAD), e as regras negam."""
    evento = {'tool_name': ferramenta, 'tool_input': entrada, 'cwd': str(cwd)}
    regras = g._decidir_pelas_regras(evento)
    assert regras[0] == 'deny', (ferramenta, entrada)
    assert g.decidir_com_motivo(evento) == regras, (ferramenta, entrada)


def test_r4_caminho_com_mais_de_mil_caracteres_no_territorio_e_negado(g, r4):
    # achado 1: o caminho longo (com /./ repetido) era descartado antes de normalizar
    pontos = '/.' * 600
    for ferramenta, entrada in [
            ('Read', {'file_path': '<j>' + pontos + '/x.psd'}),
            ('Write', {'file_path': '<j>' + pontos + '/briefing/b.json', 'content': '{}'}),
            ('Grep', {'pattern': 'x', 'path': '<j>' + pontos}),
            ('Glob', {'pattern': '**/*', 'path': '<j>' + pontos})]:
        _nega_como_as_regras(g, ferramenta, _r4(r4, entrada), r4['fora'])


def test_r4_biblioteca_configurada_antiga_passa(g, r4):
    # 0.20.1 (nº223): os casos da biblioteca configurada (antes negados com MOTIVO_MARCA) passam: ela nao e territorio
    pontos = '/.' * 600
    for ferramenta, entrada in [
            ('Write', {'file_path': '<b>' + pontos + '/marcas/m1/perfil-marca.json', 'content': '{}'}),
            ('PowerShell', {'command': 'Set-Content -Path "FileSystem::<bw>\\marcas\\m1\\perfil-marca.json" -Value x'}),
            ('PowerShell', {'command': 'Set-Content -Path FileSystem::<bw>\\marcas\\m1\\perfil-marca.json -Value x'}),
            ('Bash', {'command': 'echo x > ${X:-<b>}/marcas/m1/perfil-marca.json'})]:
        assert _decide(g, ferramenta, _r4(r4, entrada), r4['fora']) == (None, None), (ferramenta, entrada)


@pytest.mark.parametrize('comando', [
    # achado 2: o caminho com o provedor do PowerShell (FileSystem::, Microsoft.PowerShell.Core\FileSystem::)
    'Get-Content FileSystem::<jw>\\x.psd',
    'Get-Content "FileSystem::<jw>\\x.psd"',
    'Get-Content -LiteralPath "Microsoft.PowerShell.Core\\FileSystem::<jw>\\x.psd"',
    'Copy-Item FileSystem::<jw>\\a.woff2 -Destination <fw>',
    'Set-Content FileSystem::<jw>\\estado.json -Value x',
    'Get-Content FileSystem::<j>/x.psd',
])
def test_r4_provedor_do_powershell_no_territorio_e_negado(g, r4, comando):
    _nega_como_as_regras(g, 'PowerShell', {'command': _r4(r4, comando)}, r4['fora'])


def test_r4_provedor_do_powershell_fora_do_territorio_passa(g, r4):
    assert _decide(g, 'PowerShell', {'command': _r4(r4, 'Get-Content FileSystem::<fw>\\x.psd')},
                   r4['fora']) == (None, None)


@pytest.mark.parametrize('ferramenta,comando', [
    # achado 3: o escape com barra invertida no nome (bash j\ob, python \157 e \x6f)
    ('Bash', 'cat <T>/j\\ob/x.psd'),
    ('Bash', 'python -c "open(\'<T>/j\\\\157b/x.psd\',\'rb\')"'),
    ('Bash', 'python -c "open(\'<T>/j\\\\x6fb/x.psd\',\'rb\')"'),
])
def test_r4_escape_no_nome_no_territorio_e_negado(g, r4, ferramenta, comando):
    _nega_como_as_regras(g, ferramenta, {'command': _r4(r4, comando)}, r4['fora'])


def test_r4_escape_no_nome_fora_do_territorio_passa(g, r4):
    assert _decide(g, 'Bash', {'command': _r4(r4, 'cat <proj>/f\\onts/a.woff2')}, r4['fora']) == (None, None)


@pytest.mark.parametrize('ferramenta,entrada', [
    # achado 4: file://localhost/ (e 127.0.0.1) e arquivo local
    ('mcp__claude-in-chrome__navigate', {'url': 'file://localhost/<j>/entrada/x.png'}),
    ('mcp__claude-in-chrome__navigate', {'url': 'file://LOCALHOST/<j>/entrada/x.png'}),
    ('mcp__claude-in-chrome__navigate', {'url': 'file://127.0.0.1/<j>/entrada/x.png'}),
    ('SendUserFile', {'files': ['file://localhost/<j>/entrada/x.png'], 'status': 'normal'}),
    ('Read', {'file_path': 'file://localhost/<j>/x.psd'}),
    ('Bash', {'command': 'curl file://localhost/<j>/x.psd'}),
])
def test_r4_file_localhost_no_territorio_e_negado(g, r4, ferramenta, entrada):
    _nega_como_as_regras(g, ferramenta, _r4(r4, entrada), r4['fora'])


@pytest.mark.parametrize('comando', [
    # achado 5: ${VAR:-caminho} e as outras formas com valor padrao
    'cat ${A:-<j>}/x.psd',
    'cat ${A-<j>}/x.psd',
    'cat ${A:=<j>}/x.psd',
    'cat ${A=<j>}/x.psd',
    'cp ${A:-<jw>}\\a.woff2 /tmp/',
    # achado 6: o valor do meio de uma variavel redefinida
    'A=zz; A=<T2>; cat $A/a/b/c/d/job/x.psd; A=yy',
    'A=zz; A=<T2w>; cat $A\\a\\b\\c\\d\\job\\x.psd; A=yy',
    # achado 7: muitos cd relativos antes do cd literal que leva ao job
    'cd q1; cd q2; cd q3; cd q4; cd "<T2>"; cd a/b/c/d/job; cat x.psd',
    'cd q1 && cd q2 && cd q3 && cd q4 && cd <T2> && cd a/b/c/d/job && cat x.psd',
    # achado 8: o caminho montado por os.path.join, por + ou com espaco escapado
    'python -c "import os;open(os.path.join(r\'<T2w>\',\'a\',\'b\',\'c\',\'d\',\'job\',\'x.psd\'),\'rb\')"',
    'python -c "from pathlib import Path;(Path(r\'<T2w>\')/\'a\'/\'b\'/\'c\'/\'d\'/\'job\'/\'x.psd\').read_bytes()"',
    'cat <T2>/a\\ /../a/b/c/d/job/x.psd',
])
def test_r4_variavel_cd_e_caminho_montado_no_territorio_sao_negados(g, r4, comando):
    _nega_como_as_regras(g, 'Bash', {'command': _r4(r4, comando)}, r4['fora'])


def test_r4_caminho_somado_no_powershell_no_territorio_e_negado(g, r4):
    _nega_como_as_regras(g, 'PowerShell', {'command': _r4(r4, "Get-Content ('<T2w>' + '\\a\\b\\c\\d\\job\\x.psd')")},
                         r4['fora'])


@pytest.mark.parametrize('comando', [
    'cat ${A:-<proj>}/fonts/a.woff2',
    'A=zz; A=<proj>; cp $A/fonts/a.woff2 /tmp/; A=yy',
    'cd q1; cd q2; cd q3; cd q4; cd q5; cd q6; cd "<proj>"; cp fonts/a.woff2 /tmp/',
    'python -c "import os;open(os.path.join(r\'<proj>\',\'fonts\',\'a.woff2\'),\'rb\')"',
])
def test_r4_variavel_cd_e_caminho_montado_fora_do_territorio_passam(g, r4, comando):
    assert _decide(g, 'Bash', {'command': _r4(r4, comando)}, r4['fora']) == (None, None), comando


@pytest.mark.parametrize('comando,motivo', [
    # achado 9 da rodada: o curinga que alcanca um escrito do motor e global, como o nome dele citado
    ('cd "$V" && echo {} > pacote-m*.json', 'MOTIVO_SUGESTOES'),
    ('cd "$V" && echo {} > sugestoes-valid?das.json', 'MOTIVO_SUGESTOES'),
    ('cd "$V" && cp a.png miniatura?/a.png', 'MOTIVO_SUGESTOES'),
    ('cd "$V" && echo x > sparkle.svg', None),
])
def test_r4_curinga_que_alcanca_o_motor_e_global(g, r4, comando, motivo):
    esperado = ('deny', getattr(g, motivo)) if motivo else (None, None)
    assert _decide(g, 'Bash', {'command': comando}, r4['proj']) == esperado, comando


@pytest.mark.parametrize('ferramenta,entrada', [
    # a raiz da unidade so vem de um token que e ela mesma: '/p' de '</p>', '/2' de 'slide /2' e a divisao ' / ' nao
    # levam a raiz para a busca
    ('Write', {'file_path': '<proj>/entrega/index.html', 'content': '<p>a</p>'}),
    ('Edit', {'file_path': '<proj>/entrega/index.html', 'old_string': 'x', 'new_string': '<div>a</div>'}),
    ('Bash', {'command': 'echo "<p>a</p>" > entrega/a.html'}),
    ('SendUserFile', {'files': ['<proj>/src/render/a.png'], 'caption': 'slide /2', 'status': 'normal'}),
    ('Write', {'file_path': '<proj>/entrega/app.js', 'content': 'const r = a / b;\nconst s = c / 2;\n'}),
])
def test_r4_barra_solta_no_conteudo_nao_leva_a_raiz(g, r4, ferramenta, entrada):
    evento = {'tool_name': ferramenta, 'tool_input': _r4(r4, entrada), 'cwd': str(r4['proj'])}
    assert g._decidir_pelas_regras(evento)[0] == 'deny'
    assert g.decidir_com_motivo(evento) == (None, None), entrada


def test_r4_svg_grande_em_marcas_fora_da_biblioteca_passa_no_prazo(g, r4):
    """O conteudo grande nao vira evidencia pelo tamanho, e a conferencia cabe no prazo (sanidade; a meta de 200 ms e
    medida a parte)."""
    import random
    rnd = random.Random(1)

    def svg(n):
        pts = ' '.join('L%.2f,%.2f' % (rnd.random() * 999, rnd.random() * 999) for _ in range(n))
        return '<svg xmlns="http://www.w3.org/2000/svg"><path d="M0,0 %s Z"/></svg>' % pts
    proj = r4['proj']
    inicio = time.monotonic()
    assert _decide(g, 'Write', {'file_path': str(proj / 'assets' / 'marcas' / 'logo.svg'), 'content': svg(12000)},
                   proj) == (None, None)
    assert _decide(g, 'Bash', {'command': "cat > assets/marcas/logo.svg <<'EOF'\n%s\nEOF" % svg(6000)},
                   proj) == (None, None)
    assert time.monotonic() - inicio < 5


@pytest.fixture
def casa(tmp_path, monkeypatch):
    """A biblioteca configurada irma do projeto, como a do Duda: <casa>/Desktop/Duda/Trezion/vapt-biblioteca e
    <casa>/Desktop/Duda/Trezion/desdobramento, sem job em lugar nenhum; HOME e USERPROFILE na casa."""
    casa = tmp_path / 'casa'
    trezion = casa / 'Desktop' / 'Duda' / 'Trezion'
    bib = trezion / 'vapt-biblioteca'
    proj = trezion / 'desdobramento'
    for p in (bib / 'marcas' / 'm1', proj / 'fonts', proj / 'assets' / 'marcas', trezion / 'zygon-site' / 'fonts',
              casa / 'Downloads'):
        p.mkdir(parents=True)
    (proj / 'fonts' / 'a.woff2').write_bytes(b'sintetico')
    (casa / 'Downloads' / 'a.woff2').write_bytes(b'sintetico')
    config = tmp_path / 'config-claude'
    config.mkdir()
    (config / 'settings.json').write_text(json.dumps({'pluginConfigs': {
        'vapt@vapt-local': {'options': {'biblioteca_agencia': str(bib)}}}}), encoding='utf-8')
    monkeypatch.setenv('CLAUDE_CONFIG_DIR', str(config))
    for nome in ('HOME', 'USERPROFILE'):
        monkeypatch.setenv(nome, str(casa))
    return {'casa': casa, 'trezion': trezion, 'proj': proj, 'bib': bib}


@pytest.mark.parametrize('onde,ferramenta,entrada', [
    # a pasta que so contem a biblioteca configurada nao e territorio (o pedido conta so a biblioteca por dentro)
    ('proj', 'Bash', {'command': 'cp fonts/a.woff2 ~/Desktop/'}),
    ('proj', 'Bash', {'command': 'cd .. && cp desdobramento/fonts/a.woff2 zygon-site/fonts/'}),
    ('proj', 'Bash', {'command': 'ls .. ; cp fonts/a.woff2 /c/tmp/'}),
    ('proj', 'Write', {'file_path': 'assets/marcas/x.svg', 'content': '<svg><!-- ~/Desktop --></svg>'}),
    ('trezion', 'Read', {'file_path': 'desdobramento/fonts/a.woff2'}),
    ('trezion', 'Write', {'file_path': 'out/estado.json', 'content': '{}'}),
    ('trezion', 'Bash', {'command': _heredoc_de_commit('Move os logos para desdobramento/assets/marcas/')}),
    ('casa', 'Read', {'file_path': 'Downloads/a.woff2'}),
    ('casa', 'Write', {'file_path': 'out/estado.json', 'content': '{}'}),
    ('casa', 'Bash', {'command': 'cp Downloads/a.woff2 x/'}),
])
def test_r4_pasta_que_contem_a_biblioteca_nao_e_territorio(g, casa, onde, ferramenta, entrada):
    assert _decide(g, ferramenta, entrada, casa[onde]) == (None, None), entrada


def test_r4_busca_recursiva_sobre_a_biblioteca_passa(g, casa):
    # 0.20.1 (nº223): antes negada (a busca alcancava a pasta marcas da biblioteca configurada); sem job, passa
    for ferramenta, entrada in [('Bash', {'command': 'grep -rn x .'}),
                                ('Grep', {'pattern': 'x', 'path': str(casa['trezion'])}),
                                ('Glob', {'pattern': '**/*.json', 'path': str(casa['trezion'])})]:
        evento = {'tool_name': ferramenta, 'tool_input': entrada, 'cwd': str(casa['trezion'])}
        assert g._decidir_pelas_regras(evento) == (None, None), (ferramenta, entrada)
        assert g.decidir_com_motivo(evento) == (None, None), (ferramenta, entrada)


# ------------------------------------------------------------------ evidencia de territorio, quinta rodada (01/12/2026)
# Falsos positivos fora do territorio achados na revisao da quarta rodada. Cada caso falha no working tree de antes
# desta rodada; os casos de dentro do territorio seguem negados como nas regras (as do HEAD).

def _regras_negam(g, ferramenta, entrada, cwd):
    evento = {'tool_name': ferramenta, 'tool_input': entrada, 'cwd': str(cwd)}
    return g._decidir_pelas_regras(evento)[0] == 'deny'


@pytest.fixture
def r5(tmp_path, monkeypatch):
    """Uma casa pequena com um job a tres niveis (casa/Documents/jobs/job1, com x.psd) e o projeto
    casa/Desktop/Duda/Trezion/site, sem job acima nem abaixo; uma pasta vapt-site sem job ao lado; sem biblioteca
    configurada; HOME e USERPROFILE na casa."""
    casa = tmp_path / 'casa'
    job = casa / 'Documents' / 'jobs' / 'job1'
    job.mkdir(parents=True)
    (job / 'estado.json').write_text('{}', encoding='utf-8')
    (job / 'x.psd').write_bytes(b'sintetico')
    site = casa / 'Desktop' / 'Duda' / 'Trezion' / 'site'
    for pasta in ('fonts', 'src/entrega', 'src/lib', 'out', 'public'):
        (site / pasta).mkdir(parents=True)
    (site / 'fonts' / 'x.woff2').write_bytes(b'sintetico')
    (site / 'src' / 'entrega' / 'index.ts').write_text('export {}\n', encoding='utf-8')
    (casa / 'Downloads').mkdir()
    (casa / 'Downloads' / 'Inter.woff2').write_bytes(b'sintetico')
    vsite = tmp_path / 'vapt-site'
    (vsite / 'src').mkdir(parents=True)
    (vsite / 'src' / 'notas_vapt.py').write_text("x = ('render', 1)\n", encoding='utf-8')
    fora = tmp_path / 'fora'
    fora.mkdir()
    config = tmp_path / 'config-claude'
    config.mkdir()
    (config / 'settings.json').write_text('{}', encoding='utf-8')
    monkeypatch.setenv('CLAUDE_CONFIG_DIR', str(config))
    for nome in ('HOME', 'USERPROFILE'):
        monkeypatch.setenv(nome, str(casa))
    return {'casa': casa, 'job': job, 'site': site, 'vsite': vsite, 'fora': fora}


@pytest.mark.parametrize('onde,comando', [
    # achado 1: a palavra vapt solta (o nome de uma pasta ou de um arquivo, um comentario) nao torna global a pasta
    # do DA montada por partes (PARTE_DO_DA e territorial)
    ('vsite', 'cd "{vsite}" && python -c "from pathlib import Path; Path(\'out\', \'render\', \'a.txt\').write_text(\'1\')"'),
    ('fora', 'python -c "from pathlib import Path; Path(\'out\', \'entrega\', \'a.txt\').write_text(\'1\')"  # ideia do vapt'),
    ('vsite', 'sed -i "s/\'render\',/\'saida\',/" src/notas_vapt.py'),
    ('vsite', 'python -c "from pathlib import Path; Path(\'src\', \'vapt.py\'); Path(\'o\', \'briefing\', \'a\').write_text(\'\')"'),
])
def test_r5_palavra_vapt_solta_nao_torna_global_a_parte_do_da(g, r5, onde, comando):
    comando = comando.format(vsite=r5['vsite'].as_posix())
    assert _regras_negam(g, 'Bash', {'command': comando}, r5[onde])
    assert _decide(g, 'Bash', {'command': comando}, r5[onde]) == (None, None), comando


@pytest.mark.parametrize('comando', [
    # o codigo ou o comando do motor que monta a pasta do DA segue global, em qualquer pasta
    'python -c "from vapt import job; from pathlib import Path; Path(job.raiz(), \'render\', \'m.png\').write_bytes(b\'\')"',
    'python -c "import vapt.job as j; from pathlib import Path; Path(j.raiz(), \'briefing\', \'b.json\').write_text(\'\')"',
    'python -c "import importlib; m = importlib.import_module(\'vapt.job\'); open(m.p(\'entrega\', \'x\'), \'w\')"',
    '.venv/Scripts/vapt.exe job proxima && python -c "open(\'/\'.join((\'j\', \'entrega\', \'x\')), \'w\')"',
])
def test_r5_parte_do_da_com_o_motor_segue_global(g, r5, comando):
    for onde in ('fora', 'vsite'):
        assert _decide(g, 'Bash', {'command': comando}, r5[onde]) == ('deny', g.MOTIVO), (onde, comando)


def test_r5_marca_do_motor(g):
    for texto in ('from vapt import x', 'import vapt', 'python -m vapt.cli job', "import_module('vapt.job')",
                  'vapt.briefing.salvar', 'vapt job proxima', 'x && .venv/Scripts/vapt.exe doctor'):
        assert g.MARCA_DO_MOTOR.search(texto), texto
    for texto in ('cd /c/vapt-site', 'src/notas_vapt.py', 'src/vapt.py', 'docs/vapt.md', '# ideia do vapt',
                  'o vapt. Depois', 'Vapt.Job', 'vapt-biblioteca/x'):
        assert not g.MARCA_DO_MOTOR.search(texto), texto


@pytest.mark.parametrize('ferramenta,entrada', [
    # achado 2: o caminho com til que nao existe ('~/lib/x', o alias do Vite e do Nuxt) nao leva a casa inteira para
    # a busca de cima para baixo (a casa nao foi citada); o estado.json fora do territorio passa (decisao d)
    ('Write', {'file_path': '{site}/src/entrega/index.ts', 'content': "import x from '~/lib/x'\nexport const a = x\n"}),
    ('Edit', {'file_path': '{site}/src/entrega/index.ts', 'old_string': 'export {}',
              'new_string': "export * from '~/lib/x'"}),
    ('Write', {'file_path': '{site}/out/estado.json', 'content': '{"pasta": "~/projetos/site"}'}),
    ('Write', {'file_path': '{site}/briefing/notas.md', 'content': 'Ver ~/Documentos/cliente\n'}),
    ('Bash', {'command': "mkdir -p src/entrega && echo 'export * from \"~/lib\"' > src/entrega/x.ts"}),
    # achado 3: a palavra home solta e o ~ que nao comeca um caminho nao fazem da casa uma base, e o . nao e
    # resolvido contra ela
    ('Bash', {'command': 'cp ~/Downloads/Inter.woff2 .'}),
    ('Bash', {'command': 'ls . ; echo home ; cat fonts/x.woff2'}),
    ('Bash', {'command': "git add . && git commit -m \"$(cat <<'EOF'\nfeat: Inter.woff2 na home\nEOF\n)\""}),
    ('Bash', {'command': "git add . && git commit -m \"$(cat <<'EOF'\nfeat: Inter.woff2 ~2x menor\nEOF\n)\""}),
    ('Bash', {'command': "git add . && git commit -m \"$(cat <<'EOF'\nfeat: Inter.woff2 da homepage\nEOF\n)\""}),
])
def test_r5_til_e_home_fora_do_territorio_nao_levam_a_casa_para_a_busca(g, r5, ferramenta, entrada):
    site = r5['site'].as_posix()
    entrada = {k: v.replace('{site}', site) for k, v in entrada.items()}
    assert _regras_negam(g, ferramenta, entrada, r5['site']), entrada
    assert _decide(g, ferramenta, entrada, r5['site']) == (None, None), entrada


@pytest.mark.parametrize('ferramenta,entrada', [
    # a casa citada como tal, o caminho com til que cai no job e a casa como base do codigo seguem achando o job
    ('Bash', {'command': 'cat ~/Documents/jobs/job1/x.psd'}),
    ('Bash', {'command': 'cp ~/Documents/jobs/job1/x.psd .'}),
    ('Bash', {'command': 'cd ~ && cat Documents/jobs/job1/x.psd'}),
    ('Bash', {'command': 'grep -rn x ~'}),
    ('Bash', {'command': 'cat "$HOME/Documents/jobs/job1/x.psd"'}),
    ('Bash', {'command': 'python -c "import os; os.chdir(os.path.expanduser(\'~\')); '
                         'open(\'Documents/jobs/job1/x.psd\', \'rb\')"'}),
    ('Bash', {'command': 'python -c "from pathlib import Path; (Path.home() / \'Documents/jobs/job1/x.psd\').read_bytes()"'}),
    ('PowerShell', {'command': 'Set-Location $HOME; Get-Content -Raw Documents\\jobs\\job1\\x.psd'}),
    ('Read', {'file_path': '~/Documents/jobs/job1/x.psd'}),
])
def test_r5_casa_citada_ou_til_que_cai_no_job_segue_negado(g, r5, ferramenta, entrada):
    _nega_como_as_regras(g, ferramenta, entrada, r5['site'])


@pytest.mark.parametrize('ferramenta,entrada', [
    # achados 2 e 3 com a casa grande e sem job (a busca na casa estourava o limite e pesava a palavra do Vapt, que o
    # proprio caminho da regra traz: estado.json, entrega/, render/)
    ('Write', {'file_path': '{site}/out/estado.json', 'content': '{"pasta": "~/projetos/site"}'}),
    ('Write', {'file_path': '{site}/src/entrega/x.ts', 'content': "import x from '~/x/y'\n"}),
    ('Bash', {'command': "git add . && git commit -m \"$(cat <<'EOF'\nfeat: Inter.woff2 da home em public/render/\nEOF\n)\""}),
    ('Bash', {'command': 'cp ~/Downloads/Inter.woff2 .  # vapt'}),
])
def test_r5_casa_grande_sem_job_nao_entra_na_busca(g, tmp_path, monkeypatch, ferramenta, entrada):
    """A casa com mais entradas que o limite da busca (o limite fica pequeno no teste) e sem job: o til e a palavra
    home nao a levam para a busca de cima para baixo."""
    casa = tmp_path / 'casa'
    site = casa / 'Desktop' / 'site'
    for pasta in ('out', 'src/entrega', 'public'):
        (site / pasta).mkdir(parents=True)
    (casa / 'Downloads').mkdir()
    (casa / 'Downloads' / 'Inter.woff2').write_bytes(b'sintetico')
    (casa / 'AppData').mkdir()
    for i in range(60):
        (casa / 'AppData' / ('f%d.txt' % i)).write_bytes(b'')
    config = tmp_path / 'config-claude'
    config.mkdir()
    (config / 'settings.json').write_text('{}', encoding='utf-8')
    monkeypatch.setenv('CLAUDE_CONFIG_DIR', str(config))
    for nome in ('HOME', 'USERPROFILE'):
        monkeypatch.setenv(nome, str(casa))
    monkeypatch.setattr(g, 'BUSCA_LIMITE', 50)
    entrada = {k: v.replace('{site}', site.as_posix()) for k, v in entrada.items()}
    assert _regras_negam(g, ferramenta, entrada, site), entrada
    assert _decide(g, ferramenta, entrada, site) == (None, None), entrada
    # a casa grande citada como tal segue cortada pelo limite: conta com a palavra do Vapt
    t = g._Territorio({'tool_name': 'Bash', 'tool_input': {'command': 'grep -rn render/ ~'}, 'cwd': str(site)})
    assert t.tem_evidencia() is True


@pytest.fixture
def casa_r5(casa):
    (casa['proj'] / 'out' / 'render').mkdir(parents=True)
    (casa['proj'] / 'out' / 'render' / 'a.png').write_bytes(b'sintetico')
    return casa


@pytest.mark.parametrize('onde', ['trezion', 'casa'])
@pytest.mark.parametrize('ferramenta,entrada', [
    # achado 4: a ferramenta mcp__, o SendUserFile e o Artifact sem pasta citada nao percorrem o cwd: o cwd que so
    # contem a biblioteca configurada nao vira territorio pelo tipo da ferramenta. 0.20.2 (nº224), classe 1: as caixas
    # do app (update_plan, wrap_up) sairam das travas; uma ferramenta mcp__ qualquer segue a prova
    ('mcp__x__anotar', {'items': [{'content': 'Revisar briefing/ do cliente e gerar render/',
                                   'status': 'pending'}], 'scope': 'first_task'}),
    ('mcp__x__resumir', {'recap': 'Pasta entrega/ do site pronta.'}),
    ('SendUserFile', {'files': ['<proj>/out/render/a.png'], 'status': 'normal'}),
])
def test_r5_ferramenta_que_sobe_sem_pasta_citada_nao_percorre_o_cwd(g, casa_r5, onde, ferramenta, entrada):
    entrada = json.loads(json.dumps(entrada).replace('<proj>', casa_r5['proj'].as_posix()))
    assert _regras_negam(g, ferramenta, entrada, casa_r5[onde]), entrada
    assert _decide(g, ferramenta, entrada, casa_r5[onde]) == (None, None), entrada


def test_r5_pasta_citada_que_contem_a_biblioteca_nao_e_territorio(g, casa_r5):
    """0.20.1 (nº223): a pasta citada que a ferramenta sobe inteira (a propria Trezion, ou o . com o cwd nela) e que so
    contem a biblioteca configurada antiga deixa de ser territorio; antes, a biblioteca dava evidencia."""
    trezion = str(casa_r5['trezion'])
    for entrada, cwd in [({'files': [trezion], 'status': 'normal'}, casa_r5['proj']),
                         ({'files': ['.'], 'status': 'normal'}, casa_r5['trezion'])]:
        t = g._Territorio({'tool_name': 'SendUserFile', 'tool_input': entrada, 'cwd': str(cwd)})
        assert t.tem_evidencia() is False, entrada
        assert _decide(g, 'SendUserFile', entrada, cwd) == (None, None), entrada


def test_o_que_a_regra_de_marcas_usava_saiu_do_gancho(g):
    # 0.20.1 (nº213, 3; nº223): a regra de marcas e a biblioteca configurada como evidencia sairam inteiras
    for nome in ('MOTIVO_MARCA', 'decidir_marca_por_arquivo', 'decidir_marca_por_comando', '_caminho_cai_em_marcas',
                 '_tem_marcas', 'PASTA_DE_MARCAS', 'SEGMENTO_MARCAS', 'NOME_MARCAS', 'ESCRITA_EM_MARCAS',
                 '_biblioteca', 'OPCAO_DA_BIBLIOTECA', 'NOME_DAS_CONFIGURACOES', 'BUSCA_EM_ARVORE'):
        assert not hasattr(g, nome), nome
    assert not hasattr(g._Territorio, 'biblioteca')
    assert 'marcas' not in g.MOTIVO_LEITURA and 'perfil-marca' not in g.ARQUIVOS_DO_DA.pattern


def _estado_com_caminhos(n):
    return json.dumps({'pecas': [{'arquivo': 'saida/%d/peca.png' % i} for i in range(n)]})


@pytest.mark.parametrize('ferramenta,entrada', [
    # achado 5: o conteudo com milhares de caminhos relativos de pastas que ainda nao existem passa fora do territorio
    # sem ir ao disco caminho a caminho (antes: 1,5 s com 1000 itens e 25 s com 3000, dentro do processo)
    ('Write', {'file_path': '{site}/out/estado.json', 'content': _estado_com_caminhos(3000)}),
    ('Bash', {'command': "cat > out/estado.json <<'EOF'\n%s\nEOF" % _estado_com_caminhos(3000)}),
    ('Write', {'file_path': '{site}/out/estado.json',
               'content': json.dumps({'itens': [{'img': 'fonts/x.woff2', 'alt': 'peca %d' % i,
                                                 'destino': 'public/out/%d/peca.png' % i} for i in range(3000)]},
                                     indent=1)}),
])
def test_r5_conteudo_com_milhares_de_caminhos_relativos_cabe_no_prazo(g, r5, ferramenta, entrada):
    """Sanidade de tempo (a meta de 200 ms por chamada e medida a parte, como processo novo) e o trabalho dentro do
    orcamento: o resultado vem da conferencia, nao do corte."""
    site = r5['site'].as_posix()
    entrada = {k: v.replace('{site}', site) for k, v in entrada.items()}
    evento = {'tool_name': ferramenta, 'tool_input': entrada, 'cwd': str(r5['site'])}
    inicio = time.monotonic()
    assert g.decidir_com_motivo(evento) == (None, None)
    assert time.monotonic() - inicio < 3
    t = g._Territorio(evento)
    assert t.tem_evidencia() is False
    assert not t.cansado and t.trabalho < g.LIMITE_DE_TRABALHO // 2


def test_r5_orcamento_de_trabalho_estourado_ainda_busca_e_pesa_a_palavra_do_vapt(g, r5, monkeypatch):
    """O corte do orcamento nunca libera o que a busca de cima para baixo acha: com o cwd que contem um job, o corte
    ainda nega; fora, o corte conta como territorio so com uma palavra do Vapt no evento."""
    monkeypatch.setattr(g, 'LIMITE_DE_TRABALHO', 0)
    t = g._Territorio({'tool_name': 'Read', 'tool_input': {'file_path': 'fonts/x.woff2'}, 'cwd': str(r5['casa'])})
    assert t.tem_evidencia() is True
    t = g._Territorio({'tool_name': 'Read', 'tool_input': {'file_path': 'fonts/x.woff2'}, 'cwd': str(r5['site'])})
    assert t.tem_evidencia() is False and t.cansado
    t = g._Territorio({'tool_name': 'Write', 'tool_input': {'file_path': 'out/estado.json', 'content': 'a/b'},
                       'cwd': str(r5['site'])})
    assert t.tem_evidencia() is True and t.cansado
