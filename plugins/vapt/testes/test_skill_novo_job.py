# -*- coding: utf-8 -*-
"""M7c, K1: o texto da skill novo-job e das referencias dela (revisao do K1).

1. O o_que_fazer do motor fala com quem roda o motor e cita comandos (job proxima, spec confirmar, render, aprovar,
   entregar, parametros-entrega). A skill nunca manda repetir esse texto ao DA ao pe da letra: o Claude traduz para o
   clique na tela e nunca passa comando ao DA (no 159).
2. A biblioteca da agencia saiu na 0.19.0 (nº213): a SKILL.md e as referencias nao citam o marcador
   ${user_config.biblioteca_agencia} nem --biblioteca.
3. O modo de dados e o teto sairam na 0.23.0 (nº229): a sinopse de job criar no README nao tem --modo-dados, e a
   skill e as referencias nao citam o modo, o teto nem os lembretes de transcricao e de /feedback, /bug e /share.
4. 0.24.0 (C12): a skill le os passos comuns, as referencias citam os passos pelo titulo, e a recusa da pasta cita o
   o_que_fazer que o motor manda de verdade.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from apoio_skills import (ATOS_DO_DA, chamadas_do_motor, passos_por_nome, subcomando, texto_com_comuns)

RAIZ_PLUGIN = Path(__file__).resolve().parents[1]
RAIZ_REPO = RAIZ_PLUGIN.parents[1]
SKILL = RAIZ_PLUGIN / 'skills' / 'novo-job'
# o que a skill pode rodar do motor: so o que nao e ato do DA
SUBCOMANDOS_PERMITIDOS = ('doctor', 'job criar', 'job proxima', 'job trocar-entrada', 'job remover-entrada',
                          'tela abrir')


def _textos():
    arquivos = [SKILL / 'SKILL.md'] + sorted((SKILL / 'references').glob('*.md'))
    return {a.name: a.read_text(encoding='utf-8') for a in arquivos}


def test_skill_nunca_manda_repetir_o_o_que_fazer_ao_da():
    proibidos = [re.compile(r'repit\w*[^.\n]{0,40}o_que_fazer', re.I),
                 re.compile(r'repita-o', re.I),
                 re.compile(r'diga ao DA o `o_que_fazer`', re.I)]
    achados = [(nome, m.group(0)) for nome, texto in _textos().items() for p in proibidos for m in p.finditer(texto)]
    assert achados == []


def test_skill_diz_que_o_comando_do_o_que_fazer_nunca_vai_ao_da():
    textos = _textos()
    regras = textos['regras-do-modelo.md']
    # a regra: o o_que_fazer fala com quem roda o motor; comando dele nunca chega ao DA; ato do DA vira clique na tela
    assert re.search(r'o_que_fazer[^\n]*nunca[^\n]*comando|comando[^\n]*o_que_fazer[^\n]*nunca', regras)
    assert 'clique' in regras
    # no concluido, o texto final do motor cita render, aprovacao e entrega: a skill manda abrir a tela, sem repetir
    fluxo = textos['fluxo.md']
    assert re.search(r'concluido[^\n]*', fluxo)
    assert 'entrega' in fluxo and 'próximo marco' in fluxo


def test_skill_e_referencias_sem_biblioteca_da_agencia():
    """0.19.0 (nº213): a biblioteca da agencia saiu. Nenhum texto cita o marcador nem --biblioteca, e o comando da
    tela segue sem a opcao."""
    for nome, texto in _textos().items():
        assert '${user_config.biblioteca_agencia}' not in texto, nome
        assert '--biblioteca' not in texto, nome
        assert 'BIBLIOTECA' not in texto, nome
    texto = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
    linhas_tela = [l for l in texto.splitlines() if 'tela abrir' in l and '-m vapt' in l]
    assert linhas_tela


def test_sinopse_de_job_criar_sem_modo_dados():
    readme = (RAIZ_REPO / 'README.md').read_text(encoding='utf-8')
    linhas = [l for l in readme.splitlines() if 'job criar' in l]
    assert linhas and not any('--modo-dados' in l for l in linhas)
    assert '--teto-modo-dados' not in readme and 'modo de dados' not in readme


def test_skill_e_referencias_sem_modo_teto_nem_lembretes():
    """0.23.0 (nº229, itens 1 e 7): sem o passo do teto, sem o modo escolhido na tela e sem os lembretes do fim."""
    for nome, texto in _textos().items():
        for proibido in ('modo_dados', 'modo de dados', '--teto-modo-dados', 'TETO', 'user_config', '/feedback', '/bug',
                         '/share', 'transcri'):
            assert proibido not in texto, (nome, proibido)
        assert not re.search(r'\bmodos? \(?[abc]\b', texto), nome
    texto = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
    assert all('"PY" -I -B -m vapt --envelope ' in l for l in texto.splitlines() if '-m vapt' in l)
    # o fim segue com o proximo marco; a tela continua apontando para as sugestoes de funcao
    assert 'próximo marco' in texto and 'quero sugestões' in texto


def test_referencias_citam_os_passos_da_skill_pelo_titulo():
    """As referencias citam os passos da skill pelo titulo ('o passo "Abrir a tela"'), nunca pelo numero, e os
    titulos citados existem aqui e na continuar, que le as mesmas referencias."""
    textos = _textos()
    refs = textos['fluxo.md'] + textos['regras-do-modelo.md']
    assert not re.search(r'passos? \d+ da skill', refs)
    citados = set(re.findall(r'\bpasso "([^"]+)"', refs))
    assert {'Trocar uma fonte ou uma folha', 'Abrir a tela'} <= citados
    for skill in ('novo-job', 'continuar'):
        passos = passos_por_nome((RAIZ_PLUGIN / 'skills' / skill / 'SKILL.md').read_text(encoding='utf-8'))
        assert citados <= set(passos), (skill, citados - set(passos))
    passos = passos_por_nome(textos['SKILL.md'])
    trocar = passos['Trocar uma fonte ou uma folha']
    assert 'trocar-entrada' in trocar and 'remover-entrada' in trocar
    assert 'tela abrir' in passos['Abrir a tela']


def test_so_roda_o_que_nao_e_ato_do_da():
    linhas = chamadas_do_motor(texto_com_comuns('novo-job'))
    assert linhas
    for l in linhas:
        resto = subcomando(l)
        assert resto.startswith(SUBCOMANDOS_PERMITIDOS), l
        for ato in ATOS_DO_DA:
            assert not re.search(r'\b%s\b' % re.escape(ato), resto), l


def test_recusa_da_tela_explica_e_para():
    """A novo-job acabou de rodar as fases: na recusa da tela ela explica e para, com ou sem pede (0.24.0)."""
    tela = passos_por_nome(_textos()['SKILL.md'])['Abrir a tela']
    assert '`codigo`' in tela and re.search(r'\bpare\b', tela), tela
    assert '/vapt:continuar' not in tela and 'seguir_job' not in tela


def test_recusa_da_pasta_cita_o_o_que_fazer_do_motor(tmp_path, kv_psd):
    """A frase "A pasta do job já existe e não está vazia" fica nas linhas humanas e nunca chega ao envelope. A skill
    reconhece a recusa pelo o_que_fazer, que pede uma pasta nova ou vazia."""
    texto = _textos()['SKILL.md']
    assert 'já existe e não está vazia' not in texto
    caminhos = passos_por_nome(texto)['Caminhos']
    assert all(termo in caminhos for termo in ('`job criar`', '`o_que_fazer`', 'pasta nova ou vazia')), caminhos
    job = tmp_path / 'job'
    job.mkdir()
    (job / 'qualquer.txt').write_text('x', encoding='utf-8')
    proc = subprocess.run([sys.executable, '-I', '-B', '-m', 'vapt', '--envelope', 'job', 'criar', str(job),
                           '--kv', str(kv_psd)], capture_output=True)
    env = json.loads(proc.stdout.decode('utf-8').strip().splitlines()[-1])
    assert env['codigo'] != 0 and 'pasta nova ou vazia' in env['o_que_fazer'], env
    assert 'já existe e não está vazia' not in json.dumps(env, ensure_ascii=False)


def test_sem_folha_a_skill_diz_que_o_da_escreve_os_formatos_na_tela():
    """0.9.2: o job sem folha de spec fica sem formato ate o DA escrever a largura e a altura de cada formato na tela,
    no passo 1. A skill diz isso na criacao e na explicacao da tela, sem mandar o DA ao terminal."""
    texto = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
    linha = next(l for l in texto.splitlines() if re.search(r'[Ss]em folhas?\b', l) and 'Valores de spec' in l)
    assert 'na tela' in linha and 'formatos' in linha
    passo_1 = next(l for l in texto.splitlines() if 'O que eu li no arquivo' in l)
    assert 'sem folha' in passo_1 and 'largura e a altura de cada formato' in passo_1
