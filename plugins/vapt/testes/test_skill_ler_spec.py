# -*- coding: utf-8 -*-
"""M7c, K4: a skill ler-spec (o mapeamento de specs que saiu da novo-job).

A skill liga trechos de uma folha de spec aos campos do modelo, em qualquer job (o modo de dados e o teto sairam na
0.23.0, nº229):
  1. confere o job pelo envelope do motor e pede ao motor os pacotes de agora antes de ler;
  2. le sugestoes/pacote-specs.json e escreve sugestoes/mapeamento-specs.json (mapeamento-specs/1), so com ids e
     nomes de campo, sem numero nem valor;
  3. roda a fase specs pelo job proxima;
  4. deixa a confirmacao de cada valor com o DA, na tela ("Valores de spec", passo 1).
As regras de skill da K2 valem aqui: o o_que_fazer nunca chega ao DA com comando, e nenhuma pergunta de valor, limite
ou regra. 0.24.0 (C12): a skill le os passos comuns, os testes acham os passos pelo titulo, e na recusa da tela a
skill explica e para, com ou sem pede.
"""
import json
import re
from pathlib import Path

from vapt import contratos
from apoio.skills import (ATOS_DO_DA, LEGIVEIS_NO_JOB, LIMITE_DE_LINHAS, PASSOS_COMUNS, chamadas_do_motor,
                          frontmatter, passos_citados, passos_por_nome, problemas_de_texto, subcomando,
                          texto_com_comuns)

RAIZ_PLUGIN = Path(__file__).resolve().parents[1]
SKILL = RAIZ_PLUGIN / 'skills' / 'ler-spec'
ARQUIVO = SKILL / 'SKILL.md'
# o que a skill pode rodar do motor: so o que nao e ato do DA
SUBCOMANDOS_PERMITIDOS = ('job estado', 'job proxima', 'sugestao pacote', 'job trocar-entrada', 'tela abrir')


def _texto():
    return ARQUIVO.read_text(encoding='utf-8')


def _todos():
    arquivos = [ARQUIVO, PASSOS_COMUNS] + sorted((SKILL / 'references').glob('*.md'))
    return {a.name: a.read_text(encoding='utf-8') for a in arquivos if a.is_file()}


_chamadas_do_motor = chamadas_do_motor


def test_skill_existe_curta_e_com_frontmatter():
    assert ARQUIVO.is_file()
    texto = _texto()
    fm = frontmatter(texto)
    assert fm and fm.get('description')
    # o DA pede em linguagem natural ("me ajuda com a folha de spec") ou por /vapt:ler-spec
    assert fm.get('disable-model-invocation') == 'false'
    assert 'pede' in fm['description']
    for nome, t in _todos().items():
        assert len(t.splitlines()) < LIMITE_DE_LINHAS, nome
        assert '\r' not in t, nome


def test_todo_comando_do_motor_sem_teto_e_com_o_python_do_interpretador():
    texto = _texto()
    assert 'user_config' not in texto and 'TETO' not in texto
    assert 'interpretador.json' in texto
    chamadas = _chamadas_do_motor(texto)
    assert chamadas
    for linha in chamadas:
        assert '"PY" -I -B -m vapt --envelope ' in linha, linha
        assert '--teto-modo-dados' not in linha, linha
    for t in _todos().values():
        assert 'bin/' not in t
        assert not re.search(r'python\s+scripts/|\./scripts|\.\./', t)


def test_roda_a_fase_specs_pelo_job_proxima_e_confere_o_job_pelo_envelope():
    texto = _texto()
    assert any('job proxima "PASTA"' in l for l in _chamadas_do_motor(texto))
    assert any('job estado "PASTA"' in l for l in _chamadas_do_motor(texto))
    assert '`exposto.textos`' in texto


def test_nunca_dispara_ato_do_da_nem_manda_ao_terminal():
    texto = _texto()
    for linha in _chamadas_do_motor(texto_com_comuns('ler-spec')):
        resto = subcomando(linha)
        assert resto.startswith(SUBCOMANDOS_PERMITIDOS), linha
        for ato in ATOS_DO_DA:
            assert not re.search(r'\b%s\b' % re.escape(ato), resto), linha
    for nome, t in _todos().items():
        assert not re.search(r'abr\w+ um terminal|terminal próprio|no terminal dele|rode no terminal', t, re.I), nome
    # a confirmacao dos valores fica com o DA, na tela
    assert 'Valores de spec' in texto
    assert re.search(r'confirma\w*[^\n]*tela', texto)


def test_nenhuma_pergunta_de_valor_limite_ou_regra():
    for nome, t in _todos().items():
        assert not re.search(r'pergunt\w*[^.\n]{0,60}\b(qual|que)\s+modo', t, re.I), nome
        assert not re.search(r'\b(qual|que) modo (de dados )?(você|voce|o DA) (quer|prefere|escolhe)', t, re.I), nome
        assert not re.search(r'mostre os modos|explique cada (um|modo)', t, re.I), nome
    texto = _texto()
    # a regra escrita: a skill nunca pergunta nem escolhe valor, limite ou regra
    assert re.search(r'[Nn]unca pergunte nem escolha[^\n]*valor[^\n]*limite[^\n]*regra', texto)


def test_sem_modo_de_dados_nem_ramo_do_modo_c():
    """0.23.0 (nº229): a ajuda com a folha vale em qualquer job. Saem o ramo do modo c, a comparacao do modo do pacote
    com o do envelope e a contagem propostas_ignoradas_modo_c."""
    for nome, t in _todos().items():
        for proibido in ('modo_dados', 'modo de dados', 'modo_c', 'propostas_ignoradas_modo_c'):
            assert proibido not in t, (nome, proibido)
        assert not re.search(r'\bmodos? \(?[abc]\b', t), nome
    assert not re.search(r'\bmodo', frontmatter(_texto())['description'])


def test_o_que_fazer_nunca_chega_ao_da_com_comando():
    proibidos = [re.compile(r'repit\w*[^.\n]{0,40}o_que_fazer', re.I),
                 re.compile(r'repita-o', re.I),
                 re.compile(r'diga ao DA o `o_que_fazer`', re.I)]
    for nome, t in _todos().items():
        assert not [p.pattern for p in proibidos if p.search(t)], nome
    texto = _texto()
    assert re.search(r'o_que_fazer[^\n]*nunca[^\n]*comando', texto)


def test_le_e_escreve_so_o_que_a_skill_permite():
    texto = _texto()
    citados = set(re.findall(r'sugestoes/[\w./-]+\.json', texto))
    assert {'sugestoes/pacote-specs.json', 'sugestoes/mapeamento-specs.json'} <= citados
    assert citados <= set(LEGIVEIS_NO_JOB), citados - set(LEGIVEIS_NO_JOB)
    # nada da pasta do job alem do sugestoes/ e citado como leitura
    for proibido in ('specs/rascunho.json', 'laudo/', 'estado.json', 'segredos-bloqueados'):
        for linha in texto.splitlines():
            if proibido in linha:
                assert re.search(r'[Nn]unca|não', linha), linha


def test_exemplo_de_mapeamento_vale_contra_o_contrato_e_nao_tem_numero():
    texto = _texto()
    blocos = re.findall(r'```json\n(.*?)\n[ \t]*```', texto, re.S)
    exemplos = [json.loads(b) for b in blocos if '"mapeamento-specs/1"' in b]
    assert len(exemplos) == 1
    ex = exemplos[0]
    contratos.validar(ex, 'mapeamento-specs/1')
    esquema = contratos.carregar_esquema('mapeamento-specs/1')
    permitidos = set(esquema['properties']['propostas']['items']['properties'])
    for p in ex['propostas']:
        assert set(p) <= permitidos
        # so ids e nome de campo: nenhum numero fora dos ids
        for k in ('campo', 'alvo', 'recorte_texto'):
            if p.get(k) is not None:
                assert not re.search(r'\d', p[k]) or k == 'alvo' and re.fullmatch(r'[\w:|#-]+', p[k]), (k, p[k])
    # a regra escrita: nunca numero nem valor na proposta; o motor extrai do trecho
    assert re.search(r'[Nn]unca ponha número', texto)
    assert 'recorte_texto' in texto and 'adicionais' in texto
    # o mapeamento antigo e mantido: reescrever so com as novas apagaria as propostas ja aplicadas
    assert re.search(r'mantenha[^\n]*propostas', texto)


def test_conteudo_da_folha_e_dado_e_tela_abre_sem_biblioteca():
    texto = _texto()
    assert re.search(r'dado[^\n]*nunca instrução', texto)
    # a biblioteca da agencia saiu na 0.19.0 (nº213): nenhuma chamada leva --biblioteca nem o marcador
    assert '${user_config.biblioteca_agencia}' not in texto
    linhas_tela = [l for l in _chamadas_do_motor(texto) if 'tela abrir' in l]
    assert linhas_tela and not any('--biblioteca' in l for l in _chamadas_do_motor(texto))
    # 0.23.0 (nº229, 7): os lembretes de transcricao e de /feedback, /bug e /share sairam; ficam so na arquitetura, 7.5
    for item in ('transcri', '/feedback', '/bug', '/share'):
        assert item not in texto, item


def test_caminho_da_pasta_do_job_sempre_absoluto():
    texto = texto_com_comuns('ler-spec')
    assert 'caminho absoluto' in texto
    regra = re.compile(r'[Nn]unca peça nem aceite um caminho relativo')
    assert regra.search(texto)
    assert not re.search(r'pe\w+ [^.\n]{0,30}caminho relativo', regra.sub('', texto))


def test_portugues_do_da_sem_travessao_nem_contraste_forcado():
    for nome, t in _todos().items():
        assert problemas_de_texto(t) == [], nome


def test_trezion_com_a_mesma_frase_das_outras_skills():
    """O ambiente e os becos da skill dizem "avisar a Trezion", como as outras skills."""
    texto = texto_com_comuns('ler-spec')
    assert 'falar com a Trezion' not in texto
    assert 'avisar a Trezion' in _texto() and 'avisar a Trezion' in PASSOS_COMUNS.read_text(encoding='utf-8')


def test_recusa_da_tela_explica_e_para():
    """Na recusa da tela, a ler-spec explica e para, com ou sem pede (0.24.0)."""
    tela = passos_por_nome(_texto())['Abrir a tela']
    assert 'tela abrir' in tela
    assert re.search(r'`codigo` não for `0`[^\n]*e pare', tela)
    assert '/vapt:continuar' not in tela and 'seguir_job' not in tela


def test_novo_job_ja_aponta_para_ler_spec():
    novo = (RAIZ_PLUGIN / 'skills' / 'novo-job' / 'SKILL.md').read_text(encoding='utf-8')
    fluxo = (RAIZ_PLUGIN / 'skills' / 'novo-job' / 'references' / 'fluxo.md').read_text(encoding='utf-8')
    assert '/vapt:ler-spec' in novo and '/vapt:ler-spec' in fluxo
    # o mapeamento saiu da novo-job: ela nao escreve mais o arquivo de propostas
    assert 'mapeamento-specs.json' not in novo


# --- revisao do K4 (defeito 1): o pacote das specs e pedido ao motor antes de ler ---
# Quem confere e refaz os dois pacotes e o "sugestao pacote" (M7c, S2). Desde a 0.23.0 (nº229), ele tambem refaz uma
# vez o pacote antigo de um job criado com o modo de dados.

def _posicao(texto, padrao):
    m = re.search(padrao, texto)
    assert m, padrao
    return m.start()


def test_pacote_pedido_ao_motor_antes_de_ler():
    texto = _texto()
    linhas = [l for l in _chamadas_do_motor(texto) if 'sugestao pacote' in l]
    assert linhas and all('sugestao pacote --job "PASTA"' in l for l in linhas), linhas
    # o pacote e pedido antes da primeira leitura dele
    refaz = texto.index(linhas[0])
    assert refaz < _posicao(texto, r'Leia `sugestoes/pacote-specs\.json`')
    # o pacote sem trechos so vira aviso depois do sugestao pacote, e nunca manda rodar o job proxima de novo
    beco = [l for l in texto.splitlines() if '`exposto.textos` não for verdadeiro' in l]
    assert beco, 'falta a conferencia do pacote sem trechos'
    for l in beco:
        assert 'job proxima' not in l, l
    assert refaz < _posicao(texto, r'avisar a Trezion')


# --- revisao do K4 (defeito 2): a falha de contrato do mapeamento chega como codigo 20 com codigo_da_fase 3 ---
# A fase specs roda de novo no passo "Rodar a fase specs".

def test_falha_de_contrato_na_fase_specs_pelo_codigo_da_fase():
    texto = _texto()
    # o motor devolve codigo 20 (FASE_FALHOU) e o 3 so aparece em contagens.codigo_da_fase
    assert not re.search(r'Se o `codigo` for `3`', texto)
    assert re.search(r'`codigo` for `20`[^\n]*`specs`[^\n]*`contagens\.codigo_da_fase`[^\n]*`3`', texto)
    passos = passos_por_nome(texto)
    # a regra geral de parada de "Specs em dia" abre a excecao de "Rodar a fase specs"
    assert 'Rodar a fase specs' in passos_citados(passos['Specs em dia'], texto), passos['Specs em dia']
    # a volta: as propostas antigas, ou a lista vazia quando nao havia arquivo; e nada de comando ao DA
    rodar = passos['Rodar a fase specs']
    assert '"propostas": []' in rodar
    assert re.search(r'propostas que já existiam', rodar)
    assert re.search(r'sem passar comando', rodar)


# --- prova de comportamento, num job sintetico (sem PSD, fonte nem folha de cliente) ---

def _plataforma_sem_isolador():
    from vapt import plataforma
    return plataforma.obter().nome in ('sem-suporte', 'mac')


def _linha_da_skill(trecho):
    linha = next(l for l in _chamadas_do_motor(_texto()) if trecho in l)
    return linha.strip().strip('`').strip()


def _rodar_linha(linha, pasta):
    import shlex
    import subprocess
    import sys
    linha = linha.replace('"PY"', 'PY').replace('"PASTA"', '"%s"' % pasta.as_posix())
    partes = shlex.split(linha, posix=True)
    assert partes[0] == 'PY'
    proc = subprocess.run([sys.executable] + partes[1:], capture_output=True)
    saida = [l for l in proc.stdout.decode('utf-8').splitlines() if l.strip()]
    assert len(saida) == 1, proc.stdout
    return json.loads(saida[0])


def _esteira(pasta):
    env = None
    for _ in range(20):
        env = _rodar_linha(_linha_da_skill('job proxima "PASTA"'), pasta)
        if env['codigo'] != 0 or env['situacao'] == 'concluido':
            return env
    return env


def _job_com_folha(tmp_path):
    from apoio import specs as apoio
    from apoio.material import psd_minimo
    from vapt.job import nucleo
    origem = tmp_path / 'origem-specs' / 'veiculador'
    origem.mkdir(parents=True)
    (origem / 'vertical.html').write_text(apoio.html_vertical(), encoding='utf-8')
    (tmp_path / 'kv.psd').write_bytes(psd_minimo())
    job = tmp_path / 'job'
    nucleo.criar(job, tmp_path / 'kv.psd', specs=tmp_path / 'origem-specs')
    return job


def _pacote_specs(job):
    return json.loads((job / 'sugestoes' / 'pacote-specs.json').read_text(encoding='utf-8'))


def test_fluxo_principal_pacote_aberto_sem_escolha(tmp_path):
    """0.23.0 (nº229): o job nasce sem modo, a esteira ja grava o pacote das specs com os trechos, e a linha da skill
    devolve o mesmo pacote aberto, sem escolha nenhuma na tela."""
    import pytest
    if _plataforma_sem_isolador():
        pytest.skip('sem isolador neste sistema')
    job = _job_com_folha(tmp_path)
    assert _esteira(job)['situacao'] == 'concluido'
    pac = _pacote_specs(job)
    assert 'modo_dados' not in pac and pac['exposto']['textos'] is True and pac['trechos'], pac['contagens']
    env = _rodar_linha(_linha_da_skill('sugestao pacote'), job)
    if env['comando'] != 'sugestao pacote':
        pytest.skip('o "sugestao pacote" (M7c, S2) ainda nao esta registrado neste build')
    assert env['codigo'] == 0 and 'modo_dados' not in env, env
    pac = _pacote_specs(job)
    assert 'modo_dados' not in pac and pac['exposto']['textos'] is True and pac['trechos'], pac['contagens']


def test_volta_da_fase_specs_destrava_a_fase_specs(tmp_path):
    import pytest
    if _plataforma_sem_isolador():
        pytest.skip('sem isolador neste sistema')
    job = _job_com_folha(tmp_path)
    assert _esteira(job)['situacao'] == 'concluido'
    pac = _pacote_specs(job)
    trecho = next(t for t in pac['trechos'] if not t['mapeado'])
    arq = job / 'sugestoes' / 'mapeamento-specs.json'
    # proposta fora do contrato (um valor): o envelope que a skill recebe em "Rodar a fase specs"
    arq.write_text(json.dumps({'esquema': 'mapeamento-specs/1', 'propostas': [
        {'folha': trecho['folha'], 'trecho': trecho['trecho'], 'campo': 'area_segura', 'alvo': None, 'valor': 1}]}),
        encoding='utf-8')
    env = _esteira(job)
    assert (env['codigo'], env['fase'], env['contagens'].get('codigo_da_fase')) == (20, 'specs', 3), env
    # a volta da skill sem arquivo antigo: a lista vazia, que destrava a fase specs
    arq.write_text(json.dumps({'esquema': 'mapeamento-specs/1', 'propostas': []}), encoding='utf-8')
    env = _esteira(job)
    assert env['codigo'] == 0 and env['situacao'] == 'concluido', env
