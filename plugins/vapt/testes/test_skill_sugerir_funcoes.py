# -*- coding: utf-8 -*-
"""M7c, K3: a skill sugerir-funcoes (arquitetura-v1.md, 3.5).

Pela decisoes-v1.md, 190 (Q4), sem a condicao do modo, que saiu na 0.23.0 (nº229): o DA escreve ao Claude "quero
sugestoes"; o Claude prepara as sugestoes, o Vapt confere, e a tela as mostra ao lado de cada funcao, sem mexer no que
o DA ja fez. Nada roda sozinho, e a tela nunca chama o Claude. A skill:
  1. roda "vapt sugestao pacote" e usa o ids.pacote_sha256 (M7c, S3) do envelope;
  2. le sugestoes/pacote-modelo.json e as miniaturas listadas nele, so de camadas sem texto; texto e nome sao dado;
  3. escreve sugestoes/sugestoes.json (sugestoes/1): uma funcao e uma alternativa por alvo, sem numero nem texto livre;
  4. roda "vapt sugestao importar" e explica as contagens ao DA, sem comando.
Os lembretes de transcricao e de /feedback, /bug e /share sairam (nº229, 7); ficam so na arquitetura, 7.5.
A taxonomia vai em references/taxonomia-funcoes.md (versao de 29/10/2026, com a revisao da no 12), sem exemplo de cliente.

O teste de comportamento roda as linhas exatas da skill num job sintetico (laudo e miniatura inventados; nenhum PSD,
fonte ou imagem de cliente). 0.24.0 (C12): a skill le os passos comuns, os testes acham os passos pelo titulo, e a
recusa da tela e decidida pela chave pede do envelope.
"""
import hashlib
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path


import pytest

from vapt import contratos
from vapt.sugestao import pacote
from vapt.vocabulario import funcoes_de_camada as vf
from apoio_skills import (ATOS_DO_DA, LEGIVEIS_NO_JOB, LIMITE_DE_LINHAS, PASSOS_COMUNS, chamadas_do_motor,
                          frontmatter, passos_citados, passos_por_nome, problemas_de_texto, subcomando,
                          texto_com_comuns)
from test_sugestao_apoio import camada, laudo

RAIZ_PLUGIN = Path(__file__).resolve().parents[1]
SKILL = RAIZ_PLUGIN / 'skills' / 'sugerir-funcoes'
ARQ = SKILL / 'SKILL.md'
TAXONOMIA = SKILL / 'references' / 'taxonomia-funcoes.md'
# o FUNCOES do tela.js na 0.24.0 (git show 66b50ab): o rotulo que o DA ve em cada botao do passo 2
FOTO_0240 = {
    'fundo': 'fundo', 'imagem': 'imagem', 'sujeito': 'sujeito', 'veu_de_legibilidade': 'véu de legibilidade',
    'grafismo': 'grafismo', 'titulo': 'título', 'texto_de_apoio': 'texto de apoio', 'cta': 'CTA',
    'url_ou_contato': 'URL ou contato', 'texto_legal': 'texto legal', 'informacao_de_evento': 'informação de evento',
    'destaque_numerico': 'destaque numérico', 'icone_de_cta': 'ícone de CTA', 'logo_principal': 'logo principal',
    'assinatura_institucional': 'assinatura institucional', 'selo': 'selo', 'logo_de_parceiro': 'logo de parceiro',
    'ajuste_global': 'ajuste global', 'estrutura': 'estrutura', 'fora_da_peca': 'fora da peça',
    'indeterminado': 'indeterminado'}
# o que a skill pode rodar do motor: so o que nao e ato do DA. A sugerir-funcoes nunca roda as fases do job
SUBCOMANDOS_PERMITIDOS = ('sugestao pacote', 'sugestao importar', 'tela abrir')
# os nomes de cliente ficam fora do repositorio: quem confere e o test_pacote, com a lista de
# VAPT_PALAVRAS_PROIBIDAS


def _texto():
    return ARQ.read_text(encoding='utf-8')


def _todos():
    arquivos = [ARQ, PASSOS_COMUNS] + sorted((SKILL / 'references').glob('*.md'))
    return {a.name: a.read_text(encoding='utf-8') for a in arquivos if a.is_file()}


_chamadas_do_motor = chamadas_do_motor


def _posicao(texto, padrao):
    m = re.search(padrao, texto)
    assert m, padrao
    return m.start()


def _funcoes():
    return vf.IDS


# ------------------------------------------------------------------ texto da skill
def test_skill_existe_curta_e_roda_so_quando_o_da_pede():
    assert ARQ.is_file() and TAXONOMIA.is_file()
    fm = frontmatter(_texto())
    # o DA pede em linguagem natural ("quero sugestoes"): a skill pode ser chamada pelo modelo
    assert fm.get('disable-model-invocation') == 'false'
    desc = fm.get('description', '')
    assert re.search(r'quero sugestões', desc)
    assert re.search(r'só quando o DA pede', desc)
    assert not re.search(r'\bmodo', desc)
    for nome, t in _todos().items():
        assert len(t.splitlines()) < LIMITE_DE_LINHAS, nome
        assert '\r' not in t, nome


def test_toda_chamada_do_motor_sem_teto_e_com_o_python_do_interpretador():
    texto = _texto()
    assert 'user_config' not in texto and 'TETO' not in texto
    assert 'interpretador.json' in texto
    chamadas = _chamadas_do_motor(texto)
    assert chamadas
    for linha in chamadas:
        assert '"PY" -I -B -m vapt --envelope ' in linha, linha
    for t in _todos().values():
        assert 'bin/' not in t
        assert not re.search(r'python\s+scripts/|\./scripts|\.\./', t)
        assert '--teto-modo-dados' not in t


def test_roda_so_subcomandos_que_nao_sao_ato_do_da():
    # as linhas da skill e as dos passos comuns, que ela le na abertura
    for linha in _chamadas_do_motor(texto_com_comuns('sugerir-funcoes')):
        resto = subcomando(linha)
        assert resto.startswith(SUBCOMANDOS_PERMITIDOS), linha
        for ato in ATOS_DO_DA:
            assert not re.search(r'\b%s\b' % re.escape(ato), resto), linha
    for nome, t in _todos().items():
        assert not re.search(r'abr\w+ um terminal|terminal próprio|no terminal dele|rode no terminal', t, re.I), nome


def test_pacote_e_importar_pelas_linhas_da_skill_e_sha_do_envelope():
    texto = _texto()
    linhas = _chamadas_do_motor(texto)
    assert any('sugestao pacote --job "PASTA"' in l for l in linhas)
    assert any('sugestao importar --job "PASTA"' in l for l in linhas)
    # o sha256 que o arquivo cita vem do envelope do sugestao pacote (S3), nunca de conta do Claude
    assert 'ids.pacote_sha256' in texto
    assert not re.search(r'calcul\w*[^.\n]*sha256', texto)
    # ordem: pacote, leitura, escrita, importacao
    pac = texto.index(next(l for l in linhas if 'sugestao pacote' in l))
    ler = _posicao(texto, r'Leia `sugestoes/pacote-modelo\.json`')
    escrever = _posicao(texto, r'Escreva `sugestoes/sugestoes\.json`')
    imp = texto.index(next(l for l in linhas if 'sugestao importar' in l))
    assert pac < ler < escrever < imp


def test_sem_modo_de_dados_nem_ramo_do_modo_c():
    """0.23.0 (nº229): a sugestao vale em qualquer job. Saem o ramo do modo c, a comparacao do modo do pacote com o do
    envelope (MODO) e a recusa_modo_c; o pacote so e conferido pelo contrato."""
    for nome, t in _todos().items():
        for proibido in ('modo_dados', 'modo de dados', 'modo_c', 'MODO'):
            assert proibido not in t, (nome, proibido)
        assert not re.search(r'\bmodos? \(?[abc]\b', t), nome
    texto = _texto()
    assert re.search(r'`esquema` não for `pacote-modelo/2`[^\n]*não sugira nada', texto)


def test_miniaturas_so_as_que_o_pacote_lista():
    texto = _texto()
    linhas = [l for l in texto.splitlines() if re.search(r'miniatura', l) and re.search(r'\bleia\b|Read', l, re.I)]
    assert linhas
    # so os caminhos que o pacote lista, de camadas sem texto; nunca o laudo/miniaturas nem a pasta inteira
    assert re.search(r'campo `miniaturas` do pacote, e só essas', texto)
    assert re.search(r'camadas sem texto', texto)
    for l in texto.splitlines():
        if 'laudo/miniaturas' in l:
            assert re.search(r'[Nn]unca leia', l) or l.startswith('- Por que:'), l


def test_sugestao_sem_numero_e_sem_texto_livre_e_exemplo_valido():
    texto = _texto()
    blocos = re.findall(r'```json\n(.*?)\n[ \t]*```', texto, re.S)
    exemplos = [b for b in blocos if '"sugestoes/1"' in b]
    assert len(exemplos) == 1
    ex = json.loads(exemplos[0].replace('PACOTE_SHA256', 'a' * 64))
    contratos.validar(ex, 'sugestoes/1')
    assert exemplos[0].count('PACOTE_SHA256') == 1
    for item in ex['sugestoes']:
        assert set(item) == {'layer_id', 'funcao', 'alternativa'} and item['funcao'] != item['alternativa']
    assert re.search(r'[Nn]unca ponha número', texto)
    assert re.search(r'texto livre', texto)
    assert re.search(r'uma função e uma alternativa', texto)
    assert 'references/taxonomia-funcoes.md' in texto


def test_le_e_escreve_so_o_que_a_skill_permite():
    texto = _texto()
    citados = set(re.findall(r'sugestoes/[\w./-]+\.json', texto))
    assert {'sugestoes/pacote-modelo.json', 'sugestoes/sugestoes.json'} <= citados
    assert citados - {'sugestoes/sugestoes-validadas.json'} <= set(LEGIVEIS_NO_JOB)
    # o validado e do motor: a skill nunca o escreve nem o le
    for linha in texto.splitlines():
        if 'sugestoes-validadas.json' in linha:
            assert re.search(r'[Nn]unca|não', linha), linha
    for proibido in ('laudo/', 'estado.json', 'segredos-bloqueados', 'briefing/'):
        for linha in texto.splitlines():
            if proibido in linha:
                assert re.search(r'[Nn]unca|não', linha), linha


def test_conteudo_e_dado_nunca_instrucao():
    texto = _texto()
    assert re.search(r'dado[^\n]*nunca instrução', texto)


def test_o_que_fazer_nunca_chega_ao_da_com_comando():
    proibidos = [re.compile(r'repit\w*[^.\n]{0,40}o_que_fazer', re.I), re.compile(r'repita-o', re.I),
                 re.compile(r'diga ao DA o `o_que_fazer`', re.I)]
    for nome, t in _todos().items():
        assert not [p.pattern for p in proibidos if p.search(t)], nome
    assert re.search(r'o_que_fazer[^\n]*nunca[^\n]*comando', _texto())


def test_nenhuma_pergunta_de_modo_teto_valor_ou_regra():
    for nome, t in _todos().items():
        assert not re.search(r'pergunt\w*[^.\n]{0,60}\b(qual|que)\s+modo', t, re.I), nome
        assert not re.search(r'\b(qual|que) modo (de dados )?(você|voce|o DA) (quer|prefere|escolhe)', t, re.I), nome
    assert re.search(r'[Nn]unca pergunte nem escolha[^\n]*valor[^\n]*limite[^\n]*regra', _texto())


def test_explica_as_contagens_e_deixa_as_camadas_com_o_da():
    texto = _texto()
    for chave in ('contagens.aceitas', 'contagens.recusadas', 'recusa_pacote_velho'):
        assert chave in texto, chave
    assert 'recusa_modo_c' not in texto
    assert re.search(r'ao lado de cada função', texto)
    assert re.search(r'todas as camadas continuam com (ele|o DA)', texto)
    assert re.search(r'só vira[^\n]*clique', texto)
    # o pacote velho tem uma volta so; nada de laco
    assert re.search(r'pacote_velho[^\n]*uma vez', texto)


def test_sem_lembretes_de_transcricao_nem_de_comandos():
    """0.23.0 (nº229, 7): os lembretes de transcricao e de /feedback, /bug e /share sairam, com o passo Fim. A skill
    termina na tela."""
    texto = _texto()
    assert 'tela abrir' in passos_por_nome(texto)['A tela']
    for item in ('transcri', '/feedback', '/bug', '/share'):
        assert item not in texto, item


def test_avisa_a_letra_desenhada_que_pode_ir_na_miniatura():
    """decisoes-v1.md, 190 (Q7) e 192, mantidas pela 229 (2): a miniatura leva so camada sem texto, mas a letra
    desenhada em pixel ou em forma vetorial pode ir na imagem, e o DA fica sabendo, sem citar modo."""
    tela = passos_por_nome(_texto())['A tela']
    assert re.search(r'miniatura leva só camada sem texto[^\n]*letra desenhada em pixel ou em forma vetorial'
                     r'[^\n]*pode ter ido na imagem', tela)


def test_caminho_da_pasta_do_job_sempre_absoluto():
    texto = texto_com_comuns('sugerir-funcoes')
    assert 'caminho absoluto' in texto
    assert re.search(r'[Nn]unca peça nem aceite um caminho relativo', texto)


def test_portugues_do_da_sem_travessao_nem_contraste_forcado():
    for nome, t in _todos().items():
        assert problemas_de_texto(t) == [], nome


def test_recusa_da_tela_decide_pela_chave_pede():
    """0.24.0 (C12): a recusa da tela e decidida pela chave pede, e nao pela frase do o_que_fazer. A sugerir-funcoes
    nunca roda as fases do job: com seguir_job ela indica /vapt:continuar; com doctor, roda o /vapt:doctor."""
    texto = _texto()
    tela = passos_por_nome(texto)['A tela']
    assert not re.search(r'desatualizad', tela)
    seguir = next(l for l in tela.splitlines() if '`pede` igual a `seguir_job`' in l)
    assert '/vapt:continuar' in seguir and not passos_citados(seguir, texto)
    doctor = next(l for l in tela.splitlines() if '`pede` igual a `doctor`' in l)
    assert '/vapt:doctor' in doctor
    assert re.search(r'sem `pede`[^\n]*pare', tela)


def test_outras_skills_apontam_para_sugerir_funcoes():
    continuar = (RAIZ_PLUGIN / 'skills' / 'continuar' / 'SKILL.md').read_text(encoding='utf-8')
    assert '/vapt:sugerir-funcoes' in continuar


# ------------------------------------------------------------------ taxonomia
def test_taxonomia_tem_versao_todas_as_funcoes_e_a_revisao_12():
    t = TAXONOMIA.read_text(encoding='utf-8')
    assert '29/10/2026' in t
    for f in _funcoes():
        assert '`%s`' % f in t, f
    # a revisao da no 12: sujeito fica, ajuste global novo, frase que pede acao e CTA, rotular por grupo
    assert re.search(r'sujeito', t) and re.search(r'ajuste global', t)
    assert re.search(r'pede uma ação[^\n]*CTA|CTA[^\n]*pede uma ação', t)
    assert re.search(r'[Rr]otular por grupo', t)
    assert re.search(r'decisão 10', t) and re.search(r'decisão 11', t)


def _ordem_da_tela():
    """A ordem dos botoes do passo 2 como o DA os ve: os grupos de ROTULOS_DAS_CLASSES e, dentro de cada um, a ordem
    de vf.FUNCOES (o filtro por classe do tela.js)."""
    return [f for c, _r in vf.ROTULOS_DAS_CLASSES for f in vf.IDS if vf.CLASSE[f] == c]


def _grupos_da_taxonomia():
    """Cada titulo de secao da taxonomia com os ids das funcoes listadas nela, na ordem do arquivo."""
    grupos, atual = {}, None
    for linha in TAXONOMIA.read_text(encoding='utf-8').splitlines():
        if linha.startswith('## '):
            atual = linha[3:].strip()
            grupos[atual] = []
            continue
        m = re.match(r'- \*\*[^*]+\*\* \(`([a-z_]+)`', linha)
        if m:
            assert atual is not None, linha
            grupos[atual].append(m.group(1))
    return {g: ids for g, ids in grupos.items() if ids}


# o grupo da taxonomia e as classes de vf.CLASSE que ele junta
CLASSES_DOS_GRUPOS = {'Base': ('base',), 'Conteúdo': ('texto',), 'Marca': ('marca',),
                      'Outros': ('global', 'fora', 'indeterminado')}


def test_taxonomia_tem_o_rotulo_da_tela_em_cada_id():
    """0.25.0 (C9): cada funcao da taxonomia, na ordem dos botoes do passo 2, leva em negrito o rotulo que o DA ve na
    tela da 0.24.0. 0.25.1: a ordem e a dos grupos da tela, com o icone de CTA abrindo Marca."""
    itens = re.findall(r'^- \*\*([^*]+)\*\* \(`([a-z_]+)`', TAXONOMIA.read_text(encoding='utf-8'), re.M)
    assert [i for _r, i in itens] == _ordem_da_tela()
    assert sorted(i for _r, i in itens) == sorted(vf.IDS)
    assert {i: r for r, i in itens} == FOTO_0240
    assert dict(vf.ROTULO) == FOTO_0240


def test_grupo_da_taxonomia_bate_com_a_classe_do_dono():
    """0.25.1 (decisao 232, 7): o grupo de cada funcao na taxonomia e a classe dela em vf.CLASSE, sem excecao. O icone
    de CTA fica em Marca, como na tela, no codigo e na regra do esticar."""
    grupos = _grupos_da_taxonomia()
    assert list(grupos) == list(CLASSES_DOS_GRUPOS)
    for g, ids in grupos.items():
        for f in ids:
            assert vf.CLASSE[f] in CLASSES_DOS_GRUPOS[g], (g, f)
    assert 'icone_de_cta' in grupos['Marca'] and 'icone_de_cta' not in grupos['Conteúdo']
    assert vf.CLASSE['icone_de_cta'] == 'marca'


def test_taxonomia_sem_exemplo_de_cliente():
    for nome, t in _todos().items():
        assert not re.search(r'\b\d+ decisões\b|\b112\b|\b82\b', t), nome


# ------------------------------------------------------------------ comportamento: as linhas da skill num job sintetico
NOME_GRUPO = 'Grupo Ficticio Marfim'
TEXTO_TITULO = 'Oferta Ficticia Coral'


def _job(tmp_path, antigo=False):
    """Job sintetico. Com antigo, o job traz os campos do modo de um job de antes da 0.23.0, no modo c: o motor ignora
    esses campos e o pacote sai aberto do mesmo jeito (nº229, 1 e 4)."""
    job = tmp_path / 'job'
    la = laudo([camada(10, NOME_GRUPO, tipo='grupo'),
                camada(11, 'Fundo Ficticio', pai_id=10),
                camada(12, 'Titulo Ficticio', tipo='texto', texto=TEXTO_TITULO, pai_id=10),
                camada(13, 'Logo Ficticio')])
    estado = {'esquema': 'estado/1', 'job_id': '0' * 32, 'criado_em': '2026-10-29T10:00:00-03:00',
              'atualizado_em': '2026-10-29T10:00:00-03:00', 'motor_versao': '0.1.0',
              'entradas': {'entrada/kv.psd': {'sha256': la['origem']['sha256'], 'bytes': 1234,
                                              'congelada_em': '2026-10-29T10:00:00-03:00'}},
              'fases': {}, 'proxima': {'tipo': 'concluido', 'fase': None, 'o_que_fazer': 'nada'}}
    if antigo:
        estado.update(modo_dados='c', teto_modo_dados='c')
    contratos.gravar(job / 'estado.json', estado, 'estado/1')
    if antigo:
        (job / 'briefing').mkdir(parents=True)
        (job / 'briefing' / 'modo-dados.json').write_text(json.dumps(
            {'esquema': 'modo-dados/1', 'job_id': '0' * 32, 'valor': 'c', 'teto': 'c', 'origem': 'da',
             'escolhido_por': {'meio': 'tela', 'quando': '2026-10-29T10:00:00-03:00'}}), encoding='utf-8')
    contratos.gravar(job / 'laudo' / 'laudo.json', la, 'laudo/1')
    # miniatura sintetica (bytes inventados) das camadas sem texto; so a permitida chega a sugestoes/miniaturas/
    (job / 'laudo' / 'miniaturas').mkdir(parents=True)
    for lid in (11, 12, 13):
        (job / 'laudo' / 'miniaturas' / ('%d.png' % lid)).write_bytes(b'\x89PNG sintetico %d' % lid)
    pacote.refazer_pacotes(job)
    return job


def _linha(trecho):
    linha = next(l for l in _chamadas_do_motor(_texto()) if trecho in l)
    return linha.strip().strip('`').strip()


def _rodar(linha, pasta):
    linha = linha.replace('"PY"', 'PY').replace('"PASTA"', '"%s"' % pasta.as_posix())
    partes = shlex.split(linha, posix=True)
    assert partes[0] == 'PY'
    proc = subprocess.run([sys.executable] + partes[1:], capture_output=True)
    saida = [l for l in proc.stdout.decode('utf-8').splitlines() if l.strip()]
    assert len(saida) == 1, (proc.stdout, proc.stderr)
    return json.loads(saida[0])


@pytest.mark.parametrize('antigo', [False, True])
def test_linhas_da_skill_importam_sem_recusa_e_sem_escolha(tmp_path, antigo):
    """O pacote sai aberto sem escolha nenhuma, tambem no job antigo que ficou no modo c (nº229)."""
    job = _job(tmp_path, antigo)
    env = _rodar(_linha('sugestao pacote'), job)
    assert env['codigo'] == 0 and 'modo_dados' not in env, env
    sha = env['ids']['pacote_sha256']
    pac = json.loads((job / 'sugestoes' / 'pacote-modelo.json').read_text(encoding='utf-8'))
    # o que a skill confere antes de usar: o contrato do pacote
    assert pac['esquema'] == 'pacote-modelo/2' and 'modo_dados' not in pac
    assert hashlib.sha256((job / 'sugestoes' / 'pacote-modelo.json').read_bytes()).hexdigest() == sha
    # as miniaturas sao so as de camada sem texto que o pacote lista, na pasta que o Claude le
    assert pac['exposto']['miniaturas'] is True and pac['miniaturas']
    for rel in pac['miniaturas']:
        assert (job / rel).is_file()
    assert 'sugestoes/miniaturas/12.png' not in pac['miniaturas']
    # o sugestoes.json escrito a mao, como a skill manda: um alvo por camada ou grupo do pacote, uma funcao e uma
    # alternativa, sem numero alem do layer_id e sem texto livre
    ids = {c['layer_id'] for c in pac['camadas']}
    dados = {'esquema': 'sugestoes/1', 'pacote_sha256': sha, 'sugestoes': [
        {'layer_id': 10, 'funcao': 'titulo', 'alternativa': 'grafismo'},
        {'layer_id': 11, 'funcao': 'fundo', 'alternativa': 'imagem'},
        {'layer_id': 12, 'funcao': 'titulo', 'alternativa': 'texto_de_apoio'},
        {'layer_id': 13, 'funcao': 'logo_principal', 'alternativa': 'selo'}]}
    assert {s['layer_id'] for s in dados['sugestoes']} <= ids
    contratos.validar(dados, 'sugestoes/1')
    (job / 'sugestoes' / 'sugestoes.json').write_text(json.dumps(dados, ensure_ascii=False), encoding='utf-8')
    env = _rodar(_linha('sugestao importar'), job)
    assert env['codigo'] == 0 and env['situacao'] == 'ok', env
    assert env['contagens']['aceitas'] == 4 and env['contagens']['recusadas'] == 0, env['contagens']
    assert (job / 'sugestoes' / 'sugestoes-validadas.json').is_file()
    # o envelope que a skill explica ao DA nao traz nome nem texto
    bruto = json.dumps(env, ensure_ascii=False)
    assert NOME_GRUPO not in bruto and TEXTO_TITULO not in bruto

