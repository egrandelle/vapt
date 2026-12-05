# -*- coding: utf-8 -*-
"""Ajudantes dos testes das skills (0.24.0, C12): uma copia so do que os testes de cada skill usam.

As skills sao lidas pelo Claude. Os testes conferem o comportamento que o texto pede (quais linhas do motor a skill
roda, por qual chave do envelope ela decide, que passo ela cita), e nao a frase exata nem o numero do passo.
"""
import re
from pathlib import Path

from vapt import contratos, humano
from vapt.resultado import PEDIDOS  # noqa: F401 - a chave de topo do envelope que diz o que a recusa pede

RAIZ_PLUGIN = Path(__file__).resolve().parents[1]
SKILLS = RAIZ_PLUGIN / 'skills'
REFERENCIAS_DO_PLUGIN = RAIZ_PLUGIN / 'references'
PASSOS_COMUNS = REFERENCIAS_DO_PLUGIN / 'passos-comuns.md'
LIMITE_DE_LINHAS = 500  # numero-neutro: limite do plano do M7c, K6 ("abaixo de 500 linhas")
# os atos so do DA: os comandos de terminal (humano.COMANDOS) e os botoes da tela (humano.ATOS_DA_TELA)
ATOS_DO_DA = tuple(dict.fromkeys(humano.COMANDOS + humano.ATOS_DA_TELA + ('confirmar',)))
# a lista de leitura das skills dentro do job (arquitetura 7.4), a mesma de e2e/test_sugestao_roteiro.py
LEGIVEIS_NO_JOB = ('sugestoes/pacote-modelo.json', 'sugestoes/pacote-specs.json', 'sugestoes/sugestoes.json',
                   'sugestoes/mapeamento-specs.json')
# as citacoes, sempre pelo titulo: a secao de um arquivo ("`passos-comuns.md`, "Ambiente"") e o passo de uma skill
# ('o passo "Abrir a tela" da skill'). O passo da tela com nome ('no passo "Funções"') e outra coisa
CITACAO_DE_SECAO = re.compile(r'`([\w.-]+\.md)`, "((?:[^"`]|`[^`]*`)+)"')
CITACAO_DE_PASSO = re.compile(r'\bpasso "([^"]+)" da skill\b')
# a secao citada dentro do proprio arquivo ('a dica da seção "Dica do caminho absoluto"')
CITACAO_DE_SECAO_LOCAL = re.compile(r'\bseção "([^"]+)"')
CHAVE_DO_ENVELOPE = re.compile(r'\b(contagens|ids|numeros)\.([a-z][a-z0-9_]*)(?![a-z0-9_<])')
RECUSA_SOLTA = re.compile(r'`(recusa_[a-z0-9_]+)`')


def ler(arquivo):
    return Path(arquivo).read_text(encoding='utf-8')


def skill_md(skill):
    return SKILLS / skill / 'SKILL.md'


def frontmatter(texto):
    """{campo: valor} do frontmatter, ou None sem ele."""
    m = re.match(r'---\n(.*?)\n---\n', texto, re.S)
    if not m:
        return None
    return {k.strip(): v.strip() for k, v in (l.split(':', 1) for l in m.group(1).splitlines() if ':' in l)}


def chamadas_do_motor(texto):
    """As linhas do texto que chamam o motor."""
    return [l for l in texto.splitlines() if '-m vapt' in l]


def subcomando(linha):
    """O que vem depois de '--envelope' numa linha do motor, sem os textos entre aspas (PASTA, ARQUIVO). O que vem
    depois das aspas fica, para a conferencia dos atos do DA olhar a linha inteira."""
    return re.sub(r'"[^"]*"', '', linha.split('-m vapt --envelope', 1)[1]).strip()


def texto_com_comuns(skill):
    """O SKILL.md da skill junto com os passos comuns, que ela le com a ferramenta Read na abertura."""
    return ler(skill_md(skill)) + '\n' + ler(PASSOS_COMUNS)


def _itens_dos_passos(texto):
    secao = texto.split('## Passos', 1)[1]
    return [p for p in re.split(r'\n(?=\d+\. \*\*)', secao) if re.match(r'\d+\. \*\*', p)]


def passos_por_nome(texto):
    """{titulo: texto do passo} pelos itens '<n>. **Titulo.**' da secao Passos."""
    return {re.match(r'\d+\. \*\*(.+?)\.\*\*', p).group(1): p for p in _itens_dos_passos(texto)}


def nomes_por_numero(texto):
    """{numero: titulo} dos passos, para resolver a citacao 'passo N' de dentro da propria skill."""
    saida = {}
    for p in _itens_dos_passos(texto):
        m = re.match(r'(\d+)\. \*\*(.+?)\.\*\*', p)
        saida[int(m.group(1))] = m.group(2)
    return saida


def passos_citados(trecho, texto):
    """Os titulos dos passos que o trecho cita, pelo numero da propria skill ou pelo titulo."""
    numeros = nomes_por_numero(texto)
    citados = {numeros.get(int(n)) for n in re.findall(r'\bpasso (\d+)\b(?! da tela)', trecho)}
    citados |= set(CITACAO_DE_PASSO.findall(trecho))
    return citados - {None}


def titulos(texto):
    """Os titulos das secoes do arquivo, sem as marcas de cabecalho."""
    return [m.group(1).strip() for m in re.finditer(r'^#{1,6}\s+(.+)$', texto, re.M)]


def problemas_de_texto(texto):
    """Travessao, meia-risca e a construcao 'não é X, é Y'."""
    achados = ['travessão ou meia-risca' for c in ('\N{EM DASH}', '\N{EN DASH}') if c in texto]
    achados += ['contraste forçado: %s' % m.group(0) for m in re.finditer(r'não é [^,.\n]{1,40}, é ', texto)]
    return achados


# ------------------------------------------------------------------ o esquema do envelope
def _resolver(esquema, no):
    while isinstance(no, dict) and '$ref' in no:
        alvo = esquema
        for parte in no['$ref'].lstrip('#/').split('/'):
            alvo = alvo[parte]
        no = alvo
    return no


def esquema_do_envelope():
    return contratos.carregar_esquema('envelope/1')


def chave_declarada(grupo, chave, esquema=None):
    """True quando a chave de contagens, ids ou numeros esta declarada no esquema: pelo nome em properties ou por uma
    familia em patternProperties. O additionalProperties aberto nao conta como declaracao."""
    esquema = esquema or esquema_do_envelope()
    no = _resolver(esquema, esquema['properties'][grupo])
    if chave in no.get('properties', {}):
        return True
    return any(re.search(padrao, chave) for padrao in no.get('patternProperties', {}))


def pedidos_do_esquema(esquema=None):
    """Os valores que o esquema aceita na chave de topo pede."""
    esquema = esquema or esquema_do_envelope()
    no = _resolver(esquema, esquema['properties']['pede'])
    return tuple(no.get('enum', ()))
