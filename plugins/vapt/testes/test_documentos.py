# -*- coding: utf-8 -*-
"""Os documentos de quem mexe no motor: o contrato, o historico tecnico e o resumo das decisoes.

- docs/contrato.md diz so a regra que vale: nenhum titulo comeca por um numero de versao, e o texto nao tem numero
  de versao (0.x.y, v0.x.y, ou 0.x depois de "desde a", "na" e "da") nem a linha da suite. A historia de cada regra
  fica em docs/historico-tecnico.md.
- docs/historico-tecnico.md tem uma secao por versao, da maior para a menor: a primeira e a versao do manifesto,
  e nenhuma versao se repete nem sai da ordem.
- docs/decisoes.md tem uma linha de porque para cada numero de decisao que o repositorio cita: o motor, a pagina, os
  testes, as skills e os passos comuns delas (references), os scripts, o contrato, o historico tecnico, o CHANGELOG
  e o README. Nos JSON, a fonte com "arquivo": "decisoes-v1.md" cita tambem o numero da "secao". Quem cita um
  numero sem linha ali deixa o leitor do repositorio sem o porque.
Tudo e lido como texto, sem abrir o motor.
"""
import json
import os
import re

from apoio.job import RAIZ_PLUGIN

RAIZ = RAIZ_PLUGIN.parent.parent
CONTRATO = RAIZ / 'docs' / 'contrato.md'
HISTORICO = RAIZ / 'docs' / 'historico-tecnico.md'
DECISOES = RAIZ / 'docs' / 'decisoes.md'
MANIFESTO = RAIZ_PLUGIN / '.claude-plugin' / 'plugin.json'

# um numero de versao do plugin (0.x.y); o endereco IP e a versao de outra biblioteca ficam de fora, porque o
# numero de versao do plugin nao vem colado a outro ponto com digito
VERSAO = re.compile(r'(?<![\w.])v?0\.\d+\.\d+(?!\.?\d)')
# a versao de duas partes so conta depois das palavras que a anunciam, porque 0.5 e 0.95 sao valores da tabela de
# limites
VERSAO_CURTA = re.compile(r'(?<![\w.])(?:desde a|até a|a partir da|na|da)\s+v?0\.\d+(?![\d.]?\d)', re.I)
# a marca que o script de entrega troca pela linha da suite; escrita em duas partes para o script nao achar esta linha
MARCA_DA_SUITE = 'SUITE' + '_LINHA'
LINHA_DA_SUITE = re.compile(r'su[ií]te\s+inteira', re.I)
TITULO_DO_HISTORICO = re.compile(r'^## (\d+\.\d+\.\d+) \(', re.M)
LINHA_DA_DECISAO = re.compile(r'^- n\u00ba(\d+):', re.M)

# onde o numero de decisao citado pede uma linha em docs/decisoes.md
AREAS = ('plugins/vapt/motor', 'plugins/vapt/tela', 'plugins/vapt/testes', 'plugins/vapt/skills',
         'plugins/vapt/references', 'plugins/vapt/scripts', 'docs/contrato.md', 'docs/historico-tecnico.md',
         'CHANGELOG.md', 'README.md')
EXTENSOES = ('.py', '.js', '.css', '.html', '.json', '.md', '.txt', '.toml')
PULADAS = ('__pycache__', '.pytest_cache', 'node_modules')


def numeros_citados(texto):
    """Devolve [(numero, inicio)] de cada numero de decisao citado no texto.

    N, M e K abaixo sao numeros. Formas aceitas (sem caixa, com ou sem acento):
      decisao N | decisão N | decisoes N e M | decisao n N | decisão nº N
      decisoes-v1.md, N, M e K | decisoes-v1.md, dd/mm nº N | decisoes-v1.md, n N
      decisoes-v1.md, arquitetura nº N e M a K | decisoes-v1.md, render n. N | decisoes-v1.md, n. N
      decisoes do Mx, N e M (a secao das decisoes de um marco)
      nºN | nº N | n.º N | nºs N e M | n N (so com n minusculo e sozinho)
      decisao-N | decisao_N (nome de regra ou de constante)
    A lista segue por virgula, "e", ";" e "a" (faixa, "M a K"), e pode quebrar a linha
    num comentario (#, //, *, --). Depois de virgula, um numero de um a quinze menor que o
    anterior e item da decisao anterior ("n N, item" cita so a N), e "item N" tambem.
    Numero seguido de ponto e digito (versao, secao), de barra (data, contador), de letra,
    de unidade ou de % nao conta.
    """
    import re
    esp = r'(?:[ \t]*\r?\n[ \t]*(?:#|//|\*|--)?)?[ \t]*'
    num = r'\d{1,3}(?!\d|[.,]\d|/|[^\W\d_]|[ \t]?(?:px|pt|%|kb|mb|graus|°))'
    marca = r'(?:n[ \t]*\.?[ \t]*º[ \t]*s?|nº|n(?=[ \t]+\d))'
    # depois de decisoes-v1.md, a marca vem tambem em ASCII: n. N e no N
    marca_v1 = r'(?:' + marca + r'|n\.(?=[ \t]*\d)|no(?=[ \t]+\d))'
    sep = (r'(?:' + esp + r',' + esp + r'(?:item[ \t]+\d+' + esp + r',?' + esp + r')?(?:e' + esp + r')?'
           r'|' + esp + r';' + esp + r'|[ \t]+e' + esp + r'|[ \t]+a' + esp + r')')
    lista = num + r'(?:' + sep + r'(?:' + marca + esp + r')?' + num + r')*'
    padroes = [
        # decisao N, decisoes N e M, decisao com a marca de numero
        r'(?<![\w-])decis(?:ao|ão|oes|ões)' + esp + r'(?:' + marca + esp + r')?(?P<l>' + lista + r')',
        # decisoes do Mx, N (a secao das decisoes de um marco)
        r'(?<![\w-])decis(?:oes|ões)' + esp + r'do' + esp + r'M\d+[a-z]?\d*' + esp + r',' + esp + r'(?:' + marca + esp
        + r')?(?P<l>' + lista + r')',
        # decisao-N, decisao_N, FONTE_DECISAO_N
        r'decis(?:ao|ão)[-_](?P<l>\d{1,3})(?!\d)',
        # decisoes-v1.md, [data] [arquitetura|render] [marca de numero] lista
        r'decis(?:oes|ões)-v1\.md`?' + esp + r',?' + esp + r'(?:\d{1,2}/\d{1,2}(?:/\d{4})?(?!\d)' + esp + r',?' + esp
        + r')?(?:(?:arquitetura|render)' + esp + r')?(?:' + marca_v1 + esp + r')?(?P<l>' + lista + r')',
        # a marca de numero (o ordinal, com ou sem ponto, no plural ou nao) e a lista
        r'(?<![\w-])n[ \t]*\.?[ \t]*ºs?' + esp + r'(?P<l>' + lista + r')',
        # n N (ASCII, n minusculo e sozinho)
        r'(?<![\w.\-/])(?-i:n)[ \t]+(?P<l>' + lista + r')',
    ]
    achados = {}
    for p in padroes:
        for m in re.finditer(p, texto, re.I):
            ini = m.start('l')
            if any(a <= ini < b for a, b in achados):
                continue
            corpo = m.group('l')
            nums = []
            item = False
            ultimo_sep = ''
            pos = 0
            for t in re.finditer(r'item[ \t]+\d+|\d{1,3}', corpo, re.I):
                entre = corpo[pos:t.start()]
                pos = t.end()
                if t.group(0).lower().startswith('item'):
                    item = True
                    continue
                v = int(t.group(0))
                virgula = ',' in entre
                faixa = re.search(r'(?:^|\s)a\s', entre) is not None
                if nums and faixa and v > nums[-1]:
                    nums.extend(range(nums[-1] + 1, v + 1))
                    item = False
                    continue
                if nums and (virgula or item) and v <= 15 and v < nums[-1]:
                    item = True
                    continue
                if item and v <= 15:
                    continue
                item = False
                nums.append(v)
            achados[(m.start(), m.end())] = [(n, ini) for n in nums]
    saida = []
    for chave in sorted(achados):
        saida.extend(achados[chave])
    return saida


def numeros_das_fontes(dados):
    """Devolve os numeros de decisao das fontes de um JSON ja lido.

    Cada objeto com "arquivo": "decisoes-v1.md" cita os numeros da "secao" dele. A secao e lida por pedaco, entre
    virgula e ponto e virgula, sem o que esta entre parenteses: o pedaco que comeca por N, ou por N e M, cita esses
    numeros ("29/10, respostas a pesquisa de render local, 3" cita a 3; "164 e 166 (previa)" cita a 164 e a 166).
    As outras formas da secao ficam com numeros_citados, que le o arquivo como texto.
    """
    import re
    saida = []
    pilha = [dados]
    while pilha:
        o = pilha.pop()
        if isinstance(o, dict):
            secao = o.get('secao')
            if o.get('arquivo') == 'decisoes-v1.md' and isinstance(secao, str):
                sem = re.sub(r'\([^()]*\)', '', secao)
                while sem != secao:
                    secao, sem = sem, re.sub(r'\([^()]*\)', '', sem)
                for pedaco in re.split(r'[,;]', secao):
                    m = re.match(r'\s*(\d{1,3}(?:\s+e\s+\d{1,3})*)(?![\d/.\w])', pedaco)
                    if m:
                        saida.extend(int(x) for x in re.findall(r'\d+', m.group(1)))
            pilha.extend(o.values())
        elif isinstance(o, list):
            pilha.extend(o)
    return sorted(saida)


def _arquivos_citantes():
    for area in AREAS:
        caminho = RAIZ / area
        if caminho.is_file():
            yield caminho
            continue
        for pasta, subs, nomes in os.walk(caminho):
            subs[:] = [s for s in subs if s not in PULADAS]
            for nome in sorted(nomes):
                if nome.endswith(EXTENSOES):
                    yield RAIZ / os.path.relpath(os.path.join(pasta, nome), RAIZ)


def _versao_do_manifesto():
    return json.loads(MANIFESTO.read_text(encoding='utf-8'))['version']


def test_nenhum_titulo_do_contrato_comeca_por_versao():
    titulos = [l for l in CONTRATO.read_text(encoding='utf-8').splitlines() if l.startswith('#')]
    assert titulos
    ruins = [l for l in titulos if re.match(r'#+\s*\(?0\.\d+\.\d+', l)]
    assert not ruins, ruins


def test_o_contrato_nao_tem_versao_nem_linha_da_suite():
    texto = CONTRATO.read_text(encoding='utf-8')
    assert MARCA_DA_SUITE not in texto
    assert not LINHA_DA_SUITE.search(texto), LINHA_DA_SUITE.search(texto).group(0)
    versoes = sorted({m.group(0) for rx in (VERSAO, VERSAO_CURTA) for m in rx.finditer(texto)})
    assert not versoes, versoes


def test_o_detector_de_versao_acha_a_versao_e_deixa_o_endereco():
    assert VERSAO.findall('vale desde a 0.23.0 (e na 0.9.1)') == ['0.23.0', '0.9.1']
    assert VERSAO.findall('escuta em 127.0.0.1 ou 0.0.0.0, com o psd-tools 1.26.0 e escala 0.5') == []
    assert VERSAO.findall('Vale desde a v0.30.0.') == ['v0.30.0']
    assert [m.group(0) for m in VERSAO_CURTA.finditer('Vale desde a 0.30. Saiu na v0.31.')] == ['desde a 0.30', 'na v0.31']
    assert not VERSAO_CURTA.search('a fracao de 0.5 a 0.95, com escala 0.5 e o pico na 0.95.1')
    assert LINHA_DA_SUITE.search('Suíte inteira: 1 passed') and LINHA_DA_SUITE.search('suite  inteira')


def test_a_primeira_secao_do_historico_e_a_versao_do_manifesto():
    versoes = TITULO_DO_HISTORICO.findall(HISTORICO.read_text(encoding='utf-8'))
    assert versoes, 'o historico tecnico nao tem secao de versao'
    assert versoes[0] == _versao_do_manifesto()
    repetidas = sorted({v for v in versoes if versoes.count(v) > 1})
    assert not repetidas, repetidas
    tuplas = [tuple(int(p) for p in v.split('.')) for v in versoes]
    fora_de_ordem = [(versoes[i], versoes[i + 1]) for i in range(len(tuplas) - 1) if tuplas[i] <= tuplas[i + 1]]
    assert not fora_de_ordem, fora_de_ordem


def test_cada_decisao_citada_tem_uma_linha_no_resumo():
    resumo = DECISOES.read_text(encoding='utf-8')
    linhas = LINHA_DA_DECISAO.findall(resumo)
    assert len(linhas) == len(set(linhas)), 'numero repetido em docs/decisoes.md'
    com_linha = {int(n) for n in linhas}
    sem_linha = {}
    for arq in _arquivos_citantes():
        texto = arq.read_text(encoding='utf-8', errors='replace')
        numeros = [n for n, _inicio in numeros_citados(texto)]
        if arq.suffix == '.json':
            numeros += numeros_das_fontes(json.loads(texto))
        for numero in numeros:
            if numero not in com_linha:
                sem_linha.setdefault(numero, arq.relative_to(RAIZ).as_posix())
    assert not sem_linha, sem_linha


def test_o_leitor_das_citacoes_acha_as_formas_do_projeto():
    def achados(texto):
        return [n for n, _ in numeros_citados(texto)]
    assert achados('a regra (decisao 159) e a nota (decisoes 222 e 224)') == [159, 222, 224]
    assert achados('# o piso (nº242, item 3)\n# e o teto (n 243)') == [242, 243]
    assert achados('decisoes-v1.md, 136 a 139') == [136, 137, 138, 139]
    assert achados('INVERSA_DECISAO_10 = 1') == [10]
    assert achados('a 0.23.0, 3/15, 24 px e a secao 8.1') == []
    assert achados('"secao": "01/11, decisoes do M4, 62"') == [62]
    assert achados('(decisoes-v1.md, render n. 3) e (decisoes-v1.md, render no 2)') == [3, 2]
    fonte = {'arquivo': 'decisoes-v1.md', 'secao': '29/10, respostas a pesquisa de render local, 3'}
    assert numeros_das_fontes({'limites': [{'fonte': fonte}]}) == [3]
    fonte = {'arquivo': 'decisoes-v1.md', 'secao': '164 e 166 (previa); 199 (2), a base'}
    assert numeros_das_fontes({'fonte': fonte}) == [164, 166, 199]
    assert numeros_das_fontes({'fonte': {'arquivo': 'outro.md', 'secao': '29/10, 3'}}) == []
    assert numeros_das_fontes({'fonte': {'arquivo': 'decisoes-v1.md', 'secao': '04/11/2026: proposta, secao 3'}}) == []
