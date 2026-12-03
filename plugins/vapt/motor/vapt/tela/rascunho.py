# -*- coding: utf-8 -*-
"""Rascunho da tela de briefing (M7a, fatia 1): briefing/rascunho.json (decisoes-v1.md, 164 e 167; proposta do M7,
164, revisa a 82 so para a tela).

O que o DA escolhe e edita na tela (a versao da galeria e as edicoes de cada familia; no passo 2 e no Design system, a
funcao de cada grupo ou camada, a decisao das cobertas e a regra e a ancora de cada funcao, vapt.tela.funcoes)
fica salvo sozinho, a cada mudanca, neste arquivo. Regras:
  - so o servidor da tela grava (vapt.tela.servidor, rota POST /api/rascunho); escrever em briefing/** so a
    instrucao das skills proibe ao Claude (decisao n 226, 03/12/2026: o gancho PreToolUse saiu; risco declarado);
  - o rascunho nunca e o briefing confirmado: o preparar da derivacao e o portao de entrega leem so
    briefing/briefing-confirmado.json (vapt.briefing.modelo.ARQUIVO). "Salvar e seguir" grava o confirmado;
  - a chave e o hash do laudo: o rascunho gravado com outro laudo (o PSD relido muda os ids das camadas) nunca volta
    calado; ler devolve (None, True) e a tela avisa o DA;
  - o passo 2 e conferido contra o laudo antes da gravacao: indeterminado sem observacao, camada que o laudo nao tem e
    decisao de coberta numa camada que nao e coberta sao recusados (vapt.tela.funcoes.conferir);
  - a familia confirmada (decisoes-v1.md, 167) so nasce do ato "Confirmar familia" da janela (confirmar_familia, com
    o Disparo da tela); a pagina nunca manda a confirmacao, e a familia que muda depois dela volta a confirmada falsa;
  - a quebra de linha que o DA poe ou tira na familia (M7b, C1; decisoes-v1.md, 167 e 171) e edicao da familia: muda a
    familia como a versao e as edicoes, e a posicao inserida tem de cair num espaco do texto de agora (o do KV ou o
    editado na familia; _conferir_quebras). A quebra que o DA poe ou tira vale aprovada pelo proprio ato (origem da);
    a que o Vapt propos (origem proposta, M7b, C4) espera o clique "Aprovar quebra" da pagina, e a familia com
    quebra por aprovar nunca e confirmada (por_aprovar). Linhas do DA (0.9.4): o texto editado nunca quebra sozinho e
    o Vapt nao propoe quebra nele; a proposta de antes num texto editado sai na leitura da familia que nao esta
    confirmada (sem_proposta_velha);
  - cada familia guarda os formatos que a tela mostrava quando o DA mexeu nela pela ultima vez (revisao do M7b, fase
    A; so o servidor grava, _com_os_formatos): a tela casa o id com o grupo que divide mais formatos com eles
    (vapt.tela.estado.abas), e a familia que a tela nao mostra mais fica aqui com as edicoes dela;
  - cada familia guarda o arquivo de edicao dela (decisao 199, 1; 0.10.0; so o servidor grava): na primeira gravacao,
    o que a tela mostra pela regra (_com_a_estrutura), e ele fica enquanto o arquivo estiver na familia. So os atos da
    janela o trocam (trocar_arquivo, na familia sem edicao) e separam um arquivo em familia propria (separar e
    juntar, com a lista separados). A familia que a regra do tamanho separou (decisao 208) volta pelo mesmo ato
    "Juntar de volta" (juntar_por_tamanho, com a lista juntados na familia que a recebe: a regra nao a separa de
    novo). A confirmacao guarda o arquivo de edicao e o hash do layout de cada arquivo
    (decisao 199, 5); a confirmacao de antes da 0.10.0, sem eles, cai uma vez (confirmada_para), e a tela diz por que
    (vapt.tela.estado.RECONFIRMAR_0100);
  - a copia do layout de outra familia (decisao 215) so nasce do ato "Copiar o layout de outra familia" da janela
    (copiar_layout): as edicoes 'caixa' e o copiado_de sao do servidor, e a pagina so tira a copia inteira pelo
    Desfazer, com copia_desfeita igual ao copiado_de.em gravado (_com_a_copia);
  - gravacao atomica, com o esquema rascunho-tela/1 conferido antes. A origem e 'rascunho', ou 'fixture_de_teste' no
    modo de teste da tela (proposta do M7, 159c).
"""
import copy
from pathlib import Path

from vapt import arquivos, contratos

ESQUEMA = 'rascunho-tela/1'
ARQUIVO = Path('briefing') / 'rascunho.json'
ARQUIVO_LAUDO = Path('laudo') / 'laudo.json'
# o que a pagina manda; o resto (esquema, origem, atualizado_em) e do servidor. Os campos do passo 2 e do Design
# system (vapt.tela.funcoes) sao opcionais: o rascunho so com as familias continua valendo
CAMPOS_DA_PAGINA = ('job_id', 'laudo_sha256', 'familias')
CAMPOS_DO_PASSO_2 = ('funcoes', 'cobertas', 'design', 'design_camadas')
# as escolhas do passo 1 que mudam o layout (revisao do M7a): a prancheta de onde a peca sai (quadro, id do laudo) e o
# giro de cada formato (rotacoes, pela chave da folha). Vao ao briefing por vapt.briefing.salvar.escolhas_do_passo_1
CAMPOS_DO_PASSO_1 = ('quadro', 'rotacoes')
# tudo o que, mudado, muda o layout de todas as familias
CAMPOS_DAS_ESCOLHAS = CAMPOS_DO_PASSO_1 + CAMPOS_DO_PASSO_2
# o ato da janela que confirma uma familia (humano.ATOS_DA_TELA)
COMANDO_FAMILIA = 'familia confirmar'
# decisao 199 (0.10.0): os atos da janela que trocam o arquivo de edicao e separam um arquivo em familia propria (e o
# juntam de volta). So o servidor grava estes campos da familia; o que a pagina manda e jogado fora
COMANDO_TROCAR_ARQUIVO = 'familia trocar arquivo'
COMANDO_SEPARAR = 'familia separar'
COMANDO_JUNTAR = 'familia juntar'
# decisao 215: o ato da janela que copia o layout de outra familia da mesma orientacao (copiar_layout). So ele grava
# as edicoes 'caixa' e o copiado_de (_com_a_copia)
COMANDO_COPIAR = 'familia copiar layout'
# decisao 208: os arquivos que o DA juntou de volta depois que a regra do tamanho os separou (juntar_por_tamanho); a
# tela nao os separa de novo (vapt.tela.estado.abas)
CAMPOS_DO_SERVIDOR = ('confirmacao', 'formatos', 'cedidos', 'arquivo_de_edicao', 'separados', 'juntados',
                      'layout_mudou', 'arquivo_trocado', 'copiado_de')


class ErroRascunho(Exception):
    """O rascunho mandado pela pagina foi recusado. O motivo e um codigo fixo, que nao vai a pagina."""

    def __init__(self, motivo):
        super().__init__(motivo)
        self.motivo = motivo


def laudo_sha256(pasta):
    """Hash do laudo do job agora, ou None quando o job ainda nao tem laudo."""
    arq = Path(pasta) / ARQUIVO_LAUDO
    return arquivos.sha256_arquivo(arq) if arq.is_file() else None


def ler(pasta, laudo_atual):
    """(rascunho, de_outro_laudo). (None, False) sem arquivo; (None, True) quando o arquivo e de outro laudo, nao segue
    o esquema ou nao se le: o rascunho velho nunca volta calado."""
    arq = Path(pasta) / ARQUIVO
    if not arq.is_file():
        return None, False
    try:
        dados = contratos.ler(arq, ESQUEMA)
    except contratos.ErroContrato:
        return None, True
    if laudo_atual is None or dados['laudo_sha256'] != laudo_atual:
        return None, True
    return sem_proposta_velha(dados), False


def _proposta_no_editado(f, q):
    """A quebra q da familia f e a proposta do Vapt (aprovada ou nao) num texto editado pelo DA na familia."""
    from vapt.derivacao import quebras as mq
    return q.get('origem') == 'proposta' and mq.texto_editado(f.get('edicoes'), q.get('elemento')) is not None


def sem_proposta_velha(dados):
    """Linhas do DA (0.9.4): o Vapt nao propoe mais quebra no texto editado. Na familia que nao esta confirmada, a
    quebra proposta de antes num texto editado (aprovada ou nao) sai na leitura, e as linhas voltam a ser as do DA: o
    rascunho velho nunca trava a confirmacao (por_aprovar) nem a previa. A familia confirmada fica como o DA a
    confirmou (a proposta aprovada e decisao dele). Devolve os dados, no lugar."""
    for f in (dados.get('familias') or {}).values():
        if not isinstance(f, dict) or f.get('confirmada') or not f.get('quebras'):
            continue
        f['quebras'] = [q for q in f['quebras'] if not _proposta_no_editado(f, q)]
    return dados


def origem_gravada(pasta):
    """A origem do rascunho que esta no job, sem conferir o esquema (None sem arquivo ou ilegivel)."""
    try:
        dados = arquivos.ler_json(Path(pasta) / ARQUIVO)
    except (OSError, ValueError):
        return None
    return dados.get('origem') if isinstance(dados, dict) else None


def gravar(pasta, recebido, *, job_id, laudo_atual, origem, familias_da_tela=None, elementos_da_tela=None,
           arquivos_da_tela=None):
    """Confere o rascunho mandado pela pagina e grava de forma atomica. ErroRascunho quando ele e de outro job, de
    outro laudo, nao segue o esquema, cita um elemento que a mestre da tela nao tem ou um grupo que nao comeca pelo
    elemento da edicao (vapt.tela.edicao.ids_conferem, 'edicao') ou leva um elemento a um tamanho fora dos limites
    da escala (vapt.tela.edicao.escala_fora, M7b, D3). Essas duas conferencias valem so para a familia com edicao
    nova, e o tamanho que o rascunho gravado ja tinha fora dos limites passa enquanto nao for para mais longe deles
    (revisao 1 da fase D): o que ja estava gravado nunca trava o job.
    familias_da_tela: {id: [formatos]} das familias que a tela mostra
    agora (o servidor da tela); com elas, cada familia guarda os formatos de quando o DA mexeu nela (_com_os_formatos).
    elementos_da_tela: {id do elemento: [layer_ids]} da mestre que a tela mostra agora; com eles, a quebra de linha
    so cita o elemento que existe e uma camada dele (_conferir_quebras). arquivos_da_tela: {id: arquivo de edicao}
    que a tela mostra agora (decisao 199, 1); com eles, a familia sem arquivo de edicao gravado (ou com um que saiu
    dela) grava o da tela (_com_a_estrutura). Devolve o que foi gravado."""
    from vapt.briefing import modelo
    from vapt.tela import funcoes
    if not isinstance(recebido, dict) or not set(CAMPOS_DA_PAGINA) <= set(recebido) or             not set(recebido) <= set(CAMPOS_DA_PAGINA + CAMPOS_DAS_ESCOLHAS):
        raise ErroRascunho('campos')
    if recebido['job_id'] != job_id:
        raise ErroRascunho('outro_job')
    if laudo_atual is None or recebido['laudo_sha256'] != laudo_atual:
        raise ErroRascunho('outro_laudo')
    familias = _familias_com_a_confirmacao(pasta, recebido['familias'], laudo_atual)
    anterior, _de_outro = ler(pasta, laudo_atual)
    familias = _com_os_formatos(familias, (anterior or {}).get('familias') or {}, familias_da_tela or {})
    familias = _com_a_estrutura(familias, (anterior or {}).get('familias') or {}, familias_da_tela or {},
                                arquivos_da_tela or {})
    familias = _com_a_copia(familias, (anterior or {}).get('familias') or {})
    if any((recebido.get(k) or {}) != ((anterior or {}).get(k) or {}) for k in CAMPOS_DAS_ESCOLHAS):
        # a prancheta, o giro, o passo 2 e o Design system mudam o layout de todas as familias: nenhuma confirmacao
        # fica (revisao do M7a)
        familias = {g: dict({k: v for k, v in f.items() if k != 'confirmacao'}, confirmada=False)
                    for g, f in familias.items()}
    dados = {'esquema': ESQUEMA, 'job_id': job_id, 'laudo_sha256': laudo_atual, 'origem': origem,
             'atualizado_em': modelo.agora(), 'familias': familias}
    dados.update({k: recebido[k] for k in CAMPOS_DAS_ESCOLHAS if k in recebido})
    try:
        contratos.validar(dados, ESQUEMA)
    except contratos.ErroContrato:
        raise ErroRascunho('esquema') from None
    from vapt.tela import edicao
    gravadas = {g: (f.get('edicoes') or []) for g, f in ((anterior or {}).get('familias') or {}).items()}
    # so a familia com edicao nova passa pela conferencia das edicoes (revisao 1 da fase D): o que ja estava gravado
    # nunca trava o rascunho inteiro
    novas = {g: f.get('edicoes') or [] for g, f in familias.items() if (f.get('edicoes') or []) != gravadas.get(g, [])}
    if not all(edicao.ids_conferem(eds, elementos_da_tela) for eds in novas.values()):
        # os elementos que existem na mestre da tela, e o grupo (M7b, D1) com o elemento da edicao primeiro, como a
        # previa confere
        raise ErroRascunho('edicao')
    if any(edicao.escala_fora(eds, gravadas.get(g)) for g, eds in novas.items()):
        # o tamanho de cada elemento entre os limites da escala (M7b, D3), como a previa confere; o tamanho que o
        # rascunho gravado ja tinha fora deles passa, enquanto nao for para mais longe
        raise ErroRascunho('escala')
    if any(f.get('quebras') for f in familias.values()):
        # a quebra cita a camada de texto e a posicao no texto de agora: confere contra o laudo
        laudo = _laudo(pasta)
        if laudo is None:
            raise ErroRascunho('laudo')
        _conferir_quebras(familias, laudo, elementos_da_tela)
    if any(k in dados for k in CAMPOS_DO_PASSO_2):
        # o passo 2 cita camadas: confere contra o laudo (indeterminado sem observacao, camada que nao existe)
        laudo = _laudo(pasta)
        if laudo is None:
            raise ErroRascunho('laudo')
        erros = funcoes.conferir(dados, laudo)
        if erros:
            raise ErroRascunho(erros[0])
    if dados.get('quadro') is not None:
        # a prancheta so entre as do laudo (decisao 1): o PSD sem prancheta nao tem o que escolher
        laudo = _laudo(pasta)
        quadros = {q.get('id') for q in ((laudo or {}).get('documento') or {}).get('quadros') or []}
        if dados['quadro'] not in quadros:
            raise ErroRascunho('quadro')
    try:
        contratos.gravar(Path(pasta) / ARQUIVO, dados, ESQUEMA)
    except contratos.ErroContrato:
        raise ErroRascunho('esquema') from None
    return dados


def _escolhas_da_familia(f):
    """O que o DA escolheu e editou na familia: a versao, as edicoes e as quebras de linha (M7b, C1). Mudar qualquer
    uma tira a confirmacao."""
    return (f.get('versao'), f.get('edicoes') or [], f.get('quebras') or [])


def por_aprovar(f):
    """As quebras de linha da familia f (do rascunho) que o Vapt propos e o DA ainda nao aprovou (M7b, C4). A
    proposta num texto editado nunca espera (Linhas do DA, 0.9.4: sem_proposta_velha)."""
    return [q for q in (f or {}).get('quebras') or [] if q.get('origem') == 'proposta' and not q.get('aprovada')
            and not _proposta_no_editado(f, q)]


def _conferir_quebras(familias, laudo, elementos=None):
    """As quebras de linha de cada familia contra o laudo (M7b, C1): uma por texto na familia, camada de texto do
    laudo, e os indices e as posicoes no texto de agora (o do KV, ou o editado pelo DA na familia, decisoes-v1.md, 171;
    vapt.derivacao.quebras.conferir_da_familia). Com os elementos da tela ({id: [layer_ids]}), o elemento citado
    existe e tem a camada, como a previa confere (vapt.tela.edicao.Editor._quebras_conferem; revisao 2 do C): o
    texto editado que conta e o desse elemento. ErroRascunho('quebras') no resto. O briefing confere de novo, com o
    elemento resolvido pelas funcoes (vapt.briefing.modelo.conferir)."""
    from vapt.derivacao import quebras as mq
    camadas = {c['identidade']['layer_id']: c for c in laudo['camadas']}
    for f in familias.values():
        vistos = set()
        for q in f.get('quebras') or []:
            c = camadas.get(q['layer_id'])
            if q['layer_id'] in vistos or c is None or c.get('tipo') != 'texto':
                raise ErroRascunho('quebras')
            if elementos is not None and q['layer_id'] not in (elementos.get(q['elemento']) or ()):
                raise ErroRascunho('quebras')
            vistos.add(q['layer_id'])
            editado = mq.texto_editado(f.get('edicoes'), q['elemento'])
            if mq.conferir_da_familia(c, q['manter'], q['inseridas'], editado) is not None:
                raise ErroRascunho('quebras')


def _familias_com_a_confirmacao(pasta, familias, laudo_atual):
    """As familias da pagina com a confirmacao que so o ato da janela grava (decisoes-v1.md, 167): a pagina nunca manda
    a confirmacao (o que ela manda e jogado fora); uma familia marcada confirmada so passa quando ja estava confirmada
    no rascunho gravado, com a mesma versao, as mesmas edicoes e as mesmas quebras, e leva a confirmacao gravada.
    Mexer depois da confirmacao pede confirmada falsa. ErroRascunho('confirmacao') no resto."""
    if not isinstance(familias, dict):
        raise ErroRascunho('esquema')
    anterior, _de_outro = ler(pasta, laudo_atual)
    gravadas = (anterior or {}).get('familias') or {}
    saida = {}
    for gid, f in familias.items():
        if not isinstance(f, dict):
            raise ErroRascunho('esquema')
        f = {k: v for k, v in f.items() if k not in CAMPOS_DO_SERVIDOR}
        if f.get('confirmada') is True:
            g = gravadas.get(gid) or {}
            if not g.get('confirmada') or _escolhas_da_familia(g) != _escolhas_da_familia(f):
                raise ErroRascunho('confirmacao')
            f['confirmacao'] = g['confirmacao']
        saida[gid] = f
    return saida


def _com_os_formatos(familias, gravadas, tela):
    """As familias da pagina com os formatos de cada uma (revisao do M7b, fase A), que so o servidor grava: a pagina
    nunca os manda (o que ela manda ja saiu em _familias_com_a_confirmacao). A familia que o DA mexeu agora (versao,
    edicoes ou quebras diferentes das gravadas, ou nova no rascunho) leva os formatos que a tela mostra para ela; a que
    nao mudou guarda os de antes, e assim a tela continua avisando que ela ganhou ou perdeu formatos ate o DA mexer
    nela ou confirma-la. A familia que a tela nao mostra mais guarda os formatos gravados, com as edicoes. Os formatos
    que a familia mexida agora leva de outra familia ficam marcados nesta (cedidos, _ceder)."""
    saida, mexidas = {}, []
    for gid, f in familias.items():
        g = gravadas.get(gid) or {}
        mudou = not g or _escolhas_da_familia(g) != _escolhas_da_familia(f)
        if mudou and gid in tela:
            saida[gid] = dict(f, formatos=list(tela[gid]))
            mexidas.append(gid)
            continue
        # o rascunho de antes desta revisao: os formatos da confirmacao, quando houver
        fids = g.get('formatos', (g.get('confirmacao') or {}).get('formatos'))
        if fids is None and gid in tela:
            fids = tela[gid]
        saida[gid] = dict(f, formatos=list(fids)) if fids is not None else dict(f)
        if g.get('cedidos'):
            saida[gid]['cedidos'] = list(g['cedidos'])
    for gid in mexidas:
        _ceder(saida, gid, tela[gid])
    return saida


def _ceder(familias, gid, formatos):
    """A familia gid acabou de ser mexida (ou confirmada) com estes formatos: cada outra familia que ainda os tem na
    lista dela (a lista de quando o DA mexeu nela, revisao do M7b, fase A) guarda em cedidos os que gid levou. A
    lista fica, e a tela continua dizendo que o formato saiu; quando ele volta, ele entrou de novo (o DA mexeu nele
    em outra familia no meio tempo), e a confirmacao velha nao vale (confirmada_para). Muda familias no lugar."""
    levados = set(formatos)
    for g, f in familias.items():
        comum = levados & set(f.get('formatos') or ()) if g != gid else set()
        if comum:
            f['cedidos'] = sorted(comum | set(f.get('cedidos') or ()))


def _com_a_estrutura(familias, gravadas, tela, arquivos):
    """As familias da pagina com o arquivo de edicao e os separados (decisao 199; 0.10.0), que so o servidor grava: a
    pagina nunca os manda (o que ela manda ja saiu em _familias_com_a_confirmacao). Cada familia guarda os gravados.
    A familia que a tela mostra (tela: {id: [formatos]}) sem arquivo de edicao gravado, ou com um que nao esta mais
    nela, grava o que a tela mostra (arquivos: {id: arquivo}, a regra de vapt.derivacao.proposta.arquivo_de_edicao):
    a escolha fica estavel dali em diante, e o arquivo maior que entra depois nao troca. Este e o caminho da migracao do
    rascunho de antes da 0.10.0: ele recebe o arquivo de edicao pela regra na primeira gravacao."""
    saida = {}
    for gid, f in familias.items():
        g = gravadas.get(gid) or {}
        f = dict(f)
        for k in ('arquivo_de_edicao', 'separados', 'juntados', 'layout_mudou', 'arquivo_trocado'):
            if g.get(k):
                f[k] = list(g[k]) if isinstance(g[k], list) else g[k]
        if gid in tela and arquivos.get(gid) and f.get('arquivo_de_edicao') not in tela[gid]:
            if f.get('arquivo_de_edicao') and (f.get('edicoes') or f.get('quebras')):
                # o arquivo em que o DA editou saiu da familia, e as edicoes dele (fracoes do arquivo de edicao)
                # passam a valer no arquivo da regra: a tela diz isso ate o DA confirmar de novo (revisao da 0.10.0;
                # nada calado)
                f['arquivo_trocado'] = {'de': f['arquivo_de_edicao'], 'para': arquivos[gid]}
            f['arquivo_de_edicao'] = arquivos[gid]
        saida[gid] = f
    return saida


def _com_a_copia(familias, gravadas):
    """As familias da pagina com a copia do layout de outra familia (decisao 215), que so o ato da janela grava
    (copiar_layout): as edicoes 'caixa' e o copiado_de. A pagina nunca cria nem muda uma caixa, e o copiado_de que ela
    manda ja saiu em _familias_com_a_confirmacao. Vale para cada familia da pagina e do rascunho gravado (a familia
    que some da pagina leva as caixas junto):
      - as caixas da pagina iguais as gravadas: a familia guarda o copiado_de gravado;
      - o Desfazer da copia (resposta 2 do Duda em 26/11): a pagina manda copia_desfeita igual ao copiado_de.em
        gravado e a familia como estava antes da copia (copiado_de.antes: a versao, as edicoes e as quebras). As caixas
        da pagina tem de ser as de antes, e a familia volta ao copiado_de de antes, quando havia, e aos avisos de
        arquivo trocado e de layout mudado de antes (arquivo_trocado e layout_mudou; a confirmacao nao volta). O campo
        copia_desfeita nunca e gravado; o que nao e igual ao gravado conta como nao mandado (a gravacao repetida da
        pagina depois do Desfazer passa);
      - o resto (caixa nova, mudada ou tirada sem o Desfazer, e o POST atrasado da pagina com a familia de antes da
        copia): ErroRascunho('copia'), e nada e gravado."""
    def caixas(eds):
        # o esquema ainda nao foi conferido: a lista torta e recusada aqui
        if not isinstance(eds, list):
            raise ErroRascunho('esquema')
        return [e for e in eds if isinstance(e, dict) and e.get('acao') == 'caixa']
    saida = {}
    for gid in list(familias) + [g for g in gravadas if g not in familias]:
        g = gravadas.get(gid) or {}
        f = familias.get(gid)
        if f is not None:
            f = dict(f)
            pede = f.pop('copia_desfeita', None)
        else:
            pede = None
        c = g.get('copiado_de')
        base = g.get('edicoes') or []
        volta = {}
        if c and pede is not None and pede == c.get('em'):
            # o Desfazer da copia: a base passa a ser a familia de antes dela, com os avisos de arquivo trocado e de
            # layout mudado que a copia tirou
            antes = c.get('antes') or {}
            base = antes.get('edicoes') or []
            volta = {k: copy.deepcopy(antes[k]) for k in ('arquivo_trocado', 'layout_mudou') if antes.get(k)}
            c = antes.get('copiado_de')
        velhas = caixas(base)
        if f is None:
            if velhas:
                raise ErroRascunho('copia')
            continue
        if caixas(f.get('edicoes') or []) != velhas:
            raise ErroRascunho('copia')
        f.pop('copiado_de', None)
        if velhas and c:
            f['copiado_de'] = c
        f.update(volta)
        saida[gid] = f
    return saida


def _familia_gravada(pasta, familia, laudo_atual, job_id):
    """(dados do rascunho, familia) gravados agora para os atos da estrutura (trocar_arquivo, separar e juntar)."""
    if laudo_atual is None or laudo_sha256(pasta) != laudo_atual:
        raise ErroRascunho('outro_laudo')
    dados, _de_outro = ler(pasta, laudo_atual)
    if dados is None:
        dados = {'esquema': ESQUEMA, 'job_id': job_id, 'laudo_sha256': laudo_atual, 'familias': {}}
    return dados, dict(dados['familias'].get(familia) or {'versao': None, 'confirmada': False, 'edicoes': []})


def _gravar_estrutura(pasta, dados, mudadas, disparo):
    """Grava o rascunho com as familias mudadas por um ato da estrutura: cada uma perde a confirmacao (a familia
    mudou de arquivos ou de arquivo de edicao, e o DA confere de novo)."""
    from vapt.briefing import modelo
    familias = dict(dados['familias'])
    for gid, f in mudadas.items():
        f = {k: v for k, v in f.items() if k != 'confirmacao'}
        f['confirmada'] = False
        familias[gid] = f
    teste = disparo.origem == modelo.ORIGEM_FIXTURE
    dados = dict(dados, familias=familias, origem=modelo.ORIGEM_FIXTURE if teste else modelo.ORIGEM_RASCUNHO,
                 atualizado_em=modelo.agora())
    contratos.gravar(Path(pasta) / ARQUIVO, dados, ESQUEMA)
    return dados


def trocar_arquivo(pasta, familia, arquivo, *, disparo, job_id, laudo_atual, formatos):
    """O ato "Trocar arquivo de edicao" da janela (decisao 199, 1; resposta 2 do Duda em 18/11): a familia sem edicao
    nem quebra de linha passa a ser editada em outro arquivo dela (formatos: os da familia na tela agora). A versao da
    galeria sai (a galeria e do arquivo de edicao) e a confirmacao cai. ErroRascunho('com_edicao') na familia com
    edicao; ErroRascunho('arquivo') no arquivo que nao e da familia. O Disparo vale um ato so."""
    from vapt import humano
    humano.conferir(disparo, COMANDO_TROCAR_ARQUIVO, consumir=True)
    dados, f = _familia_gravada(pasta, familia, laudo_atual, job_id)
    if f.get('edicoes') or f.get('quebras'):
        raise ErroRascunho('com_edicao')
    if arquivo not in formatos:
        raise ErroRascunho('arquivo')
    f.update(arquivo_de_edicao=arquivo, versao=None, formatos=list(formatos))
    f.pop('cedidos', None)
    f.pop('arquivo_trocado', None)
    return _gravar_estrutura(pasta, dados, {familia: f}, disparo)['familias'][familia]


def separar(pasta, familia, arquivo, *, disparo, job_id, laudo_atual, formatos, arquivo_de_edicao):
    """O ato "Separar em familia propria" da janela (decisao 199, 3): o arquivo (nunca o de edicao) sai da familia e
    vira uma familia com ele de arquivo de edicao. A familia de onde ele saiu guarda o arquivo em separados e perde a
    confirmacao; os formatos dela passam a ser os que ficam (a tela nao diz que ele "saiu": foi o DA que o tirou).
    ErroRascunho('arquivo') no arquivo de edicao, no que nao e da familia ou na familia de um arquivo so."""
    from vapt import humano
    humano.conferir(disparo, COMANDO_SEPARAR, consumir=True)
    dados, f = _familia_gravada(pasta, familia, laudo_atual, job_id)
    if arquivo not in formatos or arquivo == arquivo_de_edicao or len(formatos) < 2:  # numero-neutro: familia de um so
        raise ErroRascunho('arquivo')
    f['separados'] = sorted(set(f.get('separados') or ()) | {arquivo})
    f['formatos'] = [x for x in formatos if x != arquivo]
    f.setdefault('arquivo_de_edicao', arquivo_de_edicao)
    f.pop('cedidos', None)
    return _gravar_estrutura(pasta, dados, {familia: f}, disparo)['familias'][familia]


def juntar(pasta, familia, arquivo, *, disparo, job_id, laudo_atual):
    """O ato "Juntar de volta" da janela (decisao 199, 3): o arquivo separado volta a familia de onde saiu (familia),
    que perde a confirmacao e volta a leva-lo nos formatos. ErroRascunho('arquivo') no arquivo que ela nao separou."""
    from vapt import humano
    humano.conferir(disparo, COMANDO_JUNTAR, consumir=True)
    dados, f = _familia_gravada(pasta, familia, laudo_atual, job_id)
    if arquivo not in (f.get('separados') or ()):
        raise ErroRascunho('arquivo')
    resto = [x for x in f['separados'] if x != arquivo]
    if resto:
        f['separados'] = resto
    else:
        f.pop('separados')
    if f.get('formatos') is not None and arquivo not in f['formatos']:
        f['formatos'] = list(f['formatos']) + [arquivo]
    return _gravar_estrutura(pasta, dados, {familia: f}, disparo)['familias'][familia]


def juntar_por_tamanho(pasta, familia, arquivos, *, disparo, job_id, laudo_atual, formatos, filha=None):
    """O ato "Juntar de volta" na familia que o Vapt separou pelo tamanho (decisao 208, revisao da 163): os arquivos
    dela voltam a familia de onde sairam (familia; formatos: os dela na tela agora), que os guarda em juntados e perde
    a confirmacao. A regra do tamanho nao separa de novo o que esta em juntados (vapt.tela.estado.abas), e a tela nao
    diz que eles "entraram": foi o DA que os juntou. filha: o id da familia que volta; o arquivo que o DA tinha separado
    dela (separados) passa a ser separado da familia que a recebe, para o grupo dele continuar dizendo de onde saiu e o
    "Juntar de volta" dele valer (a filha some da tela). ErroRascunho('arquivo') sem arquivo ou com arquivo que ja esta
    na familia. O mesmo comando do juntar de um arquivo separado pelo DA (COMANDO_JUNTAR); o Disparo vale um ato so."""
    from vapt import humano
    humano.conferir(disparo, COMANDO_JUNTAR, consumir=True)
    dados, f = _familia_gravada(pasta, familia, laudo_atual, job_id)
    arquivos = list(arquivos or ())
    if not arquivos or any(a in formatos for a in arquivos):
        raise ErroRascunho('arquivo')
    f['juntados'] = sorted(set(f.get('juntados') or ()) | set(arquivos))
    f['formatos'] = list(formatos) + [a for a in arquivos if a not in formatos]
    f.pop('cedidos', None)
    mudadas = {familia: f}
    if filha is not None and filha != familia and (dados['familias'].get(filha) or {}).get('separados'):
        g = dict(dados['familias'][filha])
        f['separados'] = sorted(set(f.get('separados') or ()) | set(g.pop('separados')))
        mudadas[filha] = g
    return _gravar_estrutura(pasta, dados, mudadas, disparo)['familias'][familia]


def copiar_layout(pasta, familia, *, disparo, job_id, laudo_atual, formatos, versao, edicoes, quebras, copiado_de,
                  antes, versoes=None, partida=None, pecas=None, sem_edicao=None):
    """O ato "Copiar o layout de outra familia" da janela (decisao 215): a familia passa a partir do layout de agora
    do arquivo de edicao de outra familia da mesma orientacao. A copia ja vem feita e conferida pelo Editor da tela
    (vapt.tela.edicao.Editor.copia_entre_familias): a versao de partida, as edicoes (o texto, o alinhamento das
    linhas, os apagados e as caixas) e as quebras de linha substituem as da familia, e o copiado_de diz de onde veio
    e guarda a familia de antes (o Desfazer de um clique, _com_a_copia). antes: (versao, edicoes, quebras) da familia
    como a janela mostrou; diferentes das gravadas, ErroRascunho('mudou') e nada e gravado (a versao conta tambem como
    a pagina a recebe, versao_da_pagina, com versoes e partida: os ids da galeria da familia agora e a versao de partida
    dela, e a confirmacao velha para a tela tirada com formatos, pecas e sem_edicao; decisoes-v1.md, n 216, 4).
    formatos: os da familia na
    tela agora; as outras familias que ainda os tem guardam que esta os levou (cedidos). A confirmacao cai, e o aviso
    de layout mudado e de arquivo trocado sai (o DA acabou de trocar o layout inteiro; o Desfazer o devolve). O
    arquivo de edicao gravado passa a ser o da copia (copiado_de['para']). O Disparo vale um ato so."""
    from vapt import humano
    humano.conferir(disparo, COMANDO_COPIAR, consumir=True)
    dados, f = _familia_gravada(pasta, familia, laudo_atual, job_id)
    versao_a, edicoes_a, quebras_a = antes
    v_g, edicoes_g, quebras_g = _escolhas_da_familia(f)
    if versao_a not in (v_g, versao_da_pagina(f, formatos, pecas, sem_edicao, versoes, partida)) or \
            (edicoes_g, quebras_g) != (list(edicoes_a or []), list(quebras_a or [])):
        raise ErroRascunho('mudou')
    if quebras:
        laudo = _laudo(pasta)
        if laudo is None:
            raise ErroRascunho('laudo')
        _conferir_quebras({familia: dict(f, edicoes=edicoes, quebras=quebras)}, laudo)
    # o copiado_de.em e o nome da copia no Desfazer (_com_a_copia): nunca igual ao da copia de antes (duas copias no
    # mesmo segundo), para a gravacao repetida de um Desfazer nunca desfazer tambem a copia de antes
    anteriores = {(((copiado_de.get('antes') or {}).get('copiado_de')) or {}).get('em'),
                  (f.get('copiado_de') or {}).get('em')}
    em, n = copiado_de.get('em'), 1
    while em in anteriores:
        n += 1
        em = '%s#%d' % (copiado_de['em'], n)
    copiado_de = dict(copiado_de, em=em)
    # o aviso de arquivo trocado que so existia calculado (vapt.tela.estado.arquivo_trocado: o gravado saiu da familia,
    # e a familia tem edicoes): o arquivo de edicao passa a ser o 'para' logo abaixo, e sem isto o Desfazer da copia
    # devolveria as edicoes sem o aviso
    velho = f.get('arquivo_de_edicao')
    if (velho and velho != copiado_de['para'] and velho not in formatos and (f.get('edicoes') or f.get('quebras'))
            and not f.get('arquivo_trocado')):
        copiado_de['antes'] = dict(copiado_de.get('antes') or {},
                                   arquivo_trocado={'de': velho, 'para': copiado_de['para']})
    f.update(versao=versao, edicoes=list(edicoes), quebras=list(quebras or []), copiado_de=copiado_de,
             formatos=list(formatos))
    if not f['quebras']:
        f.pop('quebras')
    for k in ('cedidos', 'arquivo_trocado', 'layout_mudou'):
        f.pop(k, None)
    # a copia foi feita para o arquivo 'para' (o de edicao da familia agora): o gravado que ja saiu da familia fica
    # para tras, senao a tela diria que o arquivo foi trocado e que a copia deixou de valer
    f['arquivo_de_edicao'] = copiado_de['para']
    # as outras familias que ainda tem estes formatos na lista guardam que esta os levou (como no gravar e no
    # confirmar_familia): a confirmacao delas deixa de valer para eles (confirmada_para), e o resto fica
    fams = {g: dict(x) for g, x in dados['familias'].items()}
    fams[familia] = f
    _ceder(fams, familia, formatos)
    return _gravar_estrutura(pasta, dict(dados, familias=fams), {familia: f}, disparo)['familias'][familia]


def derrubar_por_layout(pasta, laudo_atual, quedas):
    """A confirmacao das familias cujo layout saiu diferente do confirmado no "Salvar e seguir" cai (decisao 199, 5;
    revisao da 0.10.0): sem isto, a tela continuava com a familia confirmada, o rodape dizia "Tudo confirmado", e o DA
    nao tinha botao para confirmar de novo. quedas: {id da familia: [arquivos que mudaram]}. Cada familia guarda os
    arquivos em layout_mudou, para a tela dizer quais foram, ate o DA confirmar de novo. Nao precisa de Disparo: e a
    consequencia da conferencia do servidor, e a familia so perde a confirmacao. Devolve o rascunho gravado, ou None."""
    dados, _de_outro = ler(pasta, laudo_atual)
    if dados is None or not quedas:
        return None
    familias = dict(dados['familias'])
    for gid, fids in quedas.items():
        if gid not in familias:
            continue
        f = {k: v for k, v in familias[gid].items() if k != 'confirmacao'}
        f.update(confirmada=False, layout_mudou=sorted(set(fids)))
        familias[gid] = f
    dados = dict(dados, familias=familias)
    contratos.gravar(Path(pasta) / ARQUIVO, dados, ESQUEMA)
    return dados


def estrutura(pasta):
    """({id: arquivo de edicao gravado}, {id: [separados]}, {id: [juntados]}) do rascunho gravado agora (decisao 199;
    0.10.0; juntados: decisao 208), vazios sem rascunho valido. A tela (vapt.tela.estado.abas) e a previa
    (vapt.tela.edicao.Editor) os leem."""
    dados, _de_outro = ler(pasta, laudo_sha256(pasta))
    arquivos, separados, juntados = {}, {}, {}
    for gid, f in ((dados or {}).get('familias') or {}).items():
        if f.get('arquivo_de_edicao'):
            arquivos[gid] = f['arquivo_de_edicao']
        if f.get('separados'):
            separados[gid] = list(f['separados'])
        if f.get('juntados'):
            juntados[gid] = list(f['juntados'])
    return arquivos, separados, juntados


def edicoes_gravadas(pasta, familia):
    """As edicoes da familia no rascunho gravado agora ([] sem a familia ou sem rascunho valido)."""
    dados, _de_outro = ler(pasta, laudo_sha256(pasta))
    return ((((dados or {}).get('familias') or {}).get(familia)) or {}).get('edicoes') or []


def versao_gravada(pasta, familia):
    """A versao da galeria que o DA escolheu para a familia no rascunho gravado agora (None sem escolha)."""
    dados, _de_outro = ler(pasta, laudo_sha256(pasta))
    return ((((dados or {}).get('familias') or {}).get(familia)) or {}).get('versao')


def versao_de_agora(versao, versoes):
    """A versao gravada, quando a galeria da familia ainda a tem (versoes: as da tela agora), ou None. A versao que a
    galeria nao tem mais (o rascunho da tela de antes da previa igual ao Salvar, M7b, que oferecia galeria a outros
    formatos devolvidos, ou a regular que saiu com a versao a mais, decisoes-v1.md, n 216, 4) nao e escolha do DA: a
    pagina recebe a familia com a versao de partida (versao_na_pagina, sem_confirmacao_velha), ou sem versao quando
    nao ha partida, e entao pede um clique na galeria antes de confirmar."""
    return versao if versao in (versoes or ()) else None


def versao_na_pagina(f, versoes=None, partida=None):
    """A versao da familia f do rascunho gravado como a pagina a recebe (sem_confirmacao_velha; decisoes-v1.md, n 216,
    4). versoes: os ids da galeria da familia na tela agora (vazio ou None: sem a galeria, na espera do motor, a versao
    gravada fica); partida: o id da versao de onde a familia parte sem escolha (Editor.versao_de_partida, a 1a sem
    falha). A versao gravada que a galeria nao tem mais, na familia nao confirmada, deixa de ser escolha: a familia
    "perde a escolha e volta a 1a" (n 216, 4), e a pagina a recebe com a partida e confirma sem clique na galeria (com
    ou sem a copia de outra familia valendo, decisao 215). So sem a partida na galeria (sem a 1a sem falha) ela vem
    None, e a pagina pede um clique na galeria antes de confirmar. A familia confirmada guarda a dela; a confirmada
    noutra versao da galeria (decisoes-v1.md, n 218, 7: o job gravado antes da 0.19.4) conta como nao confirmada
    (confirmada_na_galeria_de_agora)."""
    v = f.get('versao')
    if not versoes or v is None or v in versoes or confirmada_na_galeria_de_agora(f):
        return v
    return partida if partida in versoes else None


def versao_da_pagina(f, formatos, pecas=None, sem_edicao=None, versoes=None, partida=None):
    """A versao da familia f do rascunho gravado como a pagina a recebe (sem_confirmacao_velha): primeiro sai a
    confirmacao velha para a tela (confirmada_para, com formatos, pecas e sem_edicao da familia na tela agora), e so
    depois vale versao_na_pagina. Os conferidores do servidor (o "Confirmar familia" e a copia de outra familia) a usam
    para aceitar a versao que a pagina mostra (n 216, 4); sem isto, a familia confirmada sobre outras pecas guardava o
    id que saiu da galeria, e o servidor recusava sem motivo."""
    f = f or {}
    if f.get('confirmada') and not confirmada_para(f, formatos or (), pecas, sem_edicao):
        f = dict(f, confirmada=False)
    return versao_na_pagina(f, versoes, partida)


def quebras_gravadas(pasta, familia):
    """As quebras de linha da familia no rascunho gravado agora ([] sem a familia, sem quebra ou sem rascunho
    valido)."""
    dados, _de_outro = ler(pasta, laudo_sha256(pasta))
    return ((((dados or {}).get('familias') or {}).get(familia)) or {}).get('quebras') or []


def _vista_das_familias(familias):
    return {g: _escolhas_da_familia(f) + (bool(f.get('confirmada')),)
            for g, f in familias.items() if isinstance(f, dict)}


def mesma_vista(pasta, vista, versoes=None, partidas=None):
    """A vista da pagina (o rascunho como a janela o mostra, no formato que a pagina grava) e igual ao rascunho
    gravado agora: as familias (versao, edicoes, quebras e confirmada) e o passo 2 e o Design system. O ato "Salvar e
    seguir" so vale para o que o DA viu (revisao do M7a). versoes: {id: [ids da galeria da familia na tela agora]};
    partidas: {id: a versao de partida dela}; com elas, a versao gravada que a galeria nao tem mais, na familia nao
    confirmada, conta como a pagina a recebe (versao_na_pagina, sem_confirmacao_velha; n 216, 4). A familia confirmada
    noutra versao da galeria (n 218, 7) conta como nao confirmada, como a pagina a recebe (confirmada_para): o "Salvar e
    seguir" mandado direto recusa pela confirmacao que falta (pendencias), e nao por um rascunho diferente."""
    dados, _de_outro = ler(pasta, laudo_sha256(pasta))
    if dados is None or not isinstance(vista, dict) or not isinstance(vista.get('familias'), dict):
        return False
    if vista.get('laudo_sha256') != dados['laudo_sha256']:
        return False
    gravadas = {g: dict(f, confirmada=False) if isinstance(f, dict) and f.get('confirmada') and
                not confirmada_na_galeria_de_agora(f) else f for g, f in dados['familias'].items()}
    gravadas = _sem_a_versao_que_saiu(gravadas, versoes, partidas)
    if _vista_das_familias(vista['familias']) != _vista_das_familias(gravadas):
        return False
    return all((vista.get(k) or {}) == (dados.get(k) or {}) for k in CAMPOS_DAS_ESCOLHAS)


def _vale_pela_regra_de_antes(f, conf, antes):
    """A confirmacao feita pela regra de uma previa de antes que mostra a mesma familia: a de antes da decisao 185
    para a familia sem edicao, e a de antes da 0.9.6 para a familia sem texto editado (a caixa do texto editado passou
    a ser a das linhas do DA, e a previa dele muda: a confirmacao cai uma vez)."""
    if antes is None:
        return False
    if not isinstance(antes, dict):
        antes = {'sem_edicao': antes}
    edicoes = f.get('edicoes') or []
    if not edicoes and antes.get('sem_edicao') is not None and conf.get('pecas') == antes['sem_edicao']:
        return True
    sem_texto = not any(isinstance(e, dict) and e.get('acao') == 'texto' for e in edicoes)
    return sem_texto and antes.get('sem_texto') is not None and conf.get('pecas') == antes['sem_texto']


def confirmacao_da_0100(conf):
    """A confirmacao foi feita na tela da 0.10.0 ou depois (decisao 199, 5): ela leva o arquivo de edicao."""
    return bool((conf or {}).get('arquivo_de_edicao'))


def confirmada_de_antes(familia):
    """A familia do rascunho estava confirmada por uma tela de antes da 0.10.0 (a confirmacao sem arquivo de edicao):
    a confirmacao cai uma vez, e a tela diz por que."""
    f = familia or {}
    return bool(f.get('confirmada')) and not confirmacao_da_0100(f.get('confirmacao'))


def confirmada_na_galeria_de_agora(f):
    """A familia f do rascunho esta confirmada, e na galeria de agora (decisoes-v1.md, n 218, 7;
    galeria.confirmacao_da_galeria_de_agora)."""
    from vapt.derivacao import galeria as mg
    return bool(f.get('confirmada')) and mg.confirmacao_da_galeria_de_agora(f.get('confirmacao'))


def confirmada_para(familia, formatos, pecas=None, sem_edicao=None):
    """A familia do rascunho esta confirmada para estes formatos: a confirmacao guarda os formatos que o DA viu
    (revisao do M7a), e a familia de mesmo id que ganhou ou perdeu formatos (vapt.tela.estado.abas) pede a
    confirmacao de novo. pecas: a impressao do que a tela mostra hoje da familia
    (vapt.tela.estado.impressao_das_pecas); com ela, a confirmacao vale so se foi feita sobre as mesmas pecas (a
    area de spec e a galeria de cada formato), e a confirmacao sem impressao nao vale (revisao 3 da regra
    spec_por_confirmar). O formato que outra familia levou depois da confirmacao (cedidos) e voltou tambem pede a
    confirmacao de novo: no meio tempo o DA mexeu nele la (revisao do M7b, fase A). sem_edicao: a impressao das
    mesmas pecas pela regra da previa de antes da decisao 185 (estado.REGRA_SEM_EDICAO); vale tambem, so para a
    familia sem edicao do DA, cuja previa e a mesma pelas duas regras. sem_edicao pode ser tambem {'sem_edicao',
    'sem_texto'} (0.9.6): 'sem_texto' e a impressao pela regra de antes das linhas do DA
    (estado.REGRA_SEM_TEXTO_EDITADO), que vale so para a familia sem texto editado, cuja previa nao muda. A
    confirmacao dada noutra versao da galeria, ou sem ela (decisoes-v1.md, n 218, 7: o job gravado antes da 0.19.4),
    nao vale: a familia pede a confirmacao de novo uma vez, mexida ou nao, com o botao e o rodape de sempre."""
    f = familia or {}
    conf = f.get('confirmacao') or {}
    if not confirmada_na_galeria_de_agora(f):
        return False
    if pecas is not None and not confirmacao_da_0100(conf):
        # decisao 199 (5; resposta 3 do Duda em 18/11): a confirmacao de antes da 0.10.0 foi feita numa tela em que
        # cada arquivo partia da propria proposta. Agora os outros arquivos seguem o arquivo de edicao, e ela cai uma
        # vez, tambem na familia sem edicao (a tela diz por que, vapt.tela.estado.RECONFIRMAR_0100). As regras de
        # antes (_vale_pela_regra_de_antes) deixam de salvar essa confirmacao
        return False
    if pecas is not None and conf.get('pecas') != pecas and not _vale_pela_regra_de_antes(f, conf, sem_edicao):
        return False
    if set(f.get('cedidos') or ()) & set(formatos):
        return False
    return bool(f.get('confirmada')) and conf.get('formatos') == list(formatos)


def sem_confirmacao_velha(dados, familias, pecas=None, sem_edicao=None, versoes=None, partidas=None):
    """O rascunho com a confirmacao tirada da familia que hoje tem outros formatos ou outras pecas (ou que a tela nao
    tem mais). familias: {id: [formatos]}; pecas e sem_edicao: {id: impressao} (confirmada_para). versoes: {id: [ids
    da galeria da familia na tela agora]}; partidas: {id: a versao de partida dela}; com elas, a familia nao
    confirmada cuja versao gravada a galeria nao tem mais (a 4a regular que saiu quando a versao a mais entrou,
    decisoes-v1.md, n 216, 4) perde a escolha e volta a 1a (versao_na_pagina): a partida, e a pagina confirma sem
    clique na galeria (sem a partida na galeria, None, e a pagina pede o clique). A familia confirmada noutra versao da
    galeria (n 218, 7) perde a confirmacao aqui (confirmada_para). Sem a galeria (a lista vazia, na espera do motor), a
    versao fica. Nao grava."""
    if dados is None:
        return None
    saida = dict(dados, familias={})
    for g, f in (dados.get('familias') or {}).items():
        if f.get('confirmada') and not confirmada_para(f, familias.get(g, ()), (pecas or {}).get(g),
                                                       (sem_edicao or {}).get(g)):
            f = {k: v for k, v in f.items() if k != 'confirmacao'}
            f['confirmada'] = False
        saida['familias'][g] = f
    saida['familias'] = _sem_a_versao_que_saiu(saida['familias'], versoes, partidas)
    return saida


def _sem_a_versao_que_saiu(familias, versoes, partidas=None):
    """As familias com a versao como a pagina a recebe (versao_na_pagina) na nao confirmada cuja versao gravada a
    galeria nao tem mais (versoes: {id: [ids da galeria agora]}, a lista vazia, sem a galeria, nao conta; partidas:
    {id: a versao de partida}). A familia de antes da copia de outra familia (copiado_de.antes, e a de antes da copia de
    antes), que o Desfazer da copia devolve a pagina, vem pela mesma regra, sem a confirmacao (o Desfazer nunca a
    devolve): o rascunho gravado com a copia feita quando a galeria ainda tinha a versao que saiu nao devolve esse id
    a pagina (n 216, 4). Nao muda o dict recebido."""
    saida = {}
    for g, f in familias.items():
        if isinstance(f, dict):
            v = versao_na_pagina(f, (versoes or {}).get(g), (partidas or {}).get(g))
            if v != f.get('versao'):
                f = dict(f, versao=v)
            c = _copia_na_pagina(f.get('copiado_de'), (versoes or {}).get(g), (partidas or {}).get(g))
            if c is not f.get('copiado_de'):
                f = dict(f, copiado_de=c)
        saida[g] = f
    return saida


def _copia_na_pagina(c, versoes, partida):
    """O copiado_de c com a versao da familia de antes da copia (antes.versao), e a das copias de antes dela, como a
    pagina a recebe (versao_na_pagina, sem a confirmacao). O mesmo c quando nada muda."""
    if not isinstance(c, dict) or not isinstance(c.get('antes'), dict):
        return c
    antes = c['antes']
    novo = dict(antes)
    if 'versao' in antes:
        novo['versao'] = versao_na_pagina(dict(antes, confirmada=False), versoes, partida)
    if antes.get('copiado_de') is not None:
        novo['copiado_de'] = _copia_na_pagina(antes['copiado_de'], versoes, partida)
    if novo.get('versao') == antes.get('versao') and novo.get('copiado_de') is antes.get('copiado_de'):
        return c
    return dict(c, antes=novo)


def confirmar_familia(pasta, familia, versao, *, disparo, job_id, laudo_atual, edicoes=None, formatos=None,
                      pecas=None, quebras=None, versoes=None, arquivo_de_edicao=None, layouts=None, partida=None,
                      sem_edicao=None, efetiva=None):
    """O ato "Confirmar familia" da janela (decisoes-v1.md, 167): a familia fica confirmada no rascunho, com a versao
    mostrada e as edicoes gravadas, e a confirmacao leva a origem e o meio do Disparo da tela e os formatos da familia.
    edicoes e quebras: as edicoes e as quebras de linha que a janela mostrou (revisao do C: a quebra e edicao da
    familia); diferentes das gravadas, ErroRascunho('mudou') e nada e gravado. versoes: as da galeria da familia na
    tela agora; com elas, a versao gravada que a galeria nao tem mais, na familia nao confirmada, conta como a partida
    (o id da versao de onde a familia parte sem escolha), ou como nenhuma sem a partida na galeria (versao_na_pagina; a confirmacao velha para a tela, com pecas e sem_edicao, ja tirada, versao_da_pagina), e a
    confirmacao grava a versao que a janela mostrou. efetiva: o id da versao de onde a previa partiu de fato
    (Editor.previa, 'versao_efetiva'; n 216, 4), gravado no lugar do cartao clicado quando a galeria da previa, com as
    quebras do rascunho, nao o tem. A confirmacao leva a versao da galeria de agora (galeria.GALERIA_VERSAO;
    decisoes-v1.md, n 218, 7). arquivo_de_edicao e layouts (decisao 199, 5; 0.10.0): o arquivo
    de edicao e o hash do layout de cada arquivo como a janela mostrou; vao a confirmacao (a impressao da 175). A
    familia com
    quebra de linha proposta pelo Vapt e ainda sem a aprovacao do DA nao e confirmada:
    ErroRascunho('quebra_proposta') (M7b, C4). O Disparo vale um ato so. Devolve a familia gravada."""
    from vapt import humano
    from vapt.briefing import modelo
    from vapt.derivacao import galeria as mg
    humano.conferir(disparo, COMANDO_FAMILIA, consumir=True)
    if laudo_atual is None or laudo_sha256(pasta) != laudo_atual:
        raise ErroRascunho('outro_laudo')
    dados, _de_outro = ler(pasta, laudo_atual)
    if dados is None:
        dados = {'esquema': ESQUEMA, 'job_id': job_id, 'laudo_sha256': laudo_atual, 'familias': {}}
    f = dict(dados['familias'].get(familia) or {'edicoes': []})
    if edicoes is not None and (f.get('edicoes') or []) != edicoes:
        raise ErroRascunho('mudou')
    if quebras is not None and (f.get('quebras') or []) != quebras:
        raise ErroRascunho('mudou')
    if (f.get('versao') if versoes is None else
            versao_de_agora(versao_na_pagina(f, versoes, partida) if formatos is None else
                            versao_da_pagina(f, formatos, pecas, sem_edicao, versoes, partida), versoes)) != versao:
        # a versao confirmada e a que o DA clicou na galeria, gravada no rascunho (revisao do M7a)
        raise ErroRascunho('mudou')
    if por_aprovar(f):
        # a quebra que o Vapt propos pede o clique do DA antes (arquitetura-v1.md, item 9)
        raise ErroRascunho('quebra_proposta')
    conf = {'origem': disparo.origem, 'meio': disparo.meio, 'em': modelo.agora(), 'galeria': mg.GALERIA_VERSAO}
    if formatos is not None:
        conf['formatos'] = list(formatos)
        # a familia passa a ser destes formatos (revisao do M7b, fase A): o aviso de que ela mudou sai com a confirmacao
        f['formatos'] = list(formatos)
        f.pop('cedidos', None)
    if pecas is not None:
        conf['pecas'] = pecas
    if arquivo_de_edicao is not None:
        conf['arquivo_de_edicao'] = arquivo_de_edicao
        f['arquivo_de_edicao'] = arquivo_de_edicao
    if layouts is not None:
        conf['layouts'] = dict(sorted(layouts.items()))
    f.update(versao=versao if versao is None or efetiva is None else efetiva, confirmada=True, confirmacao=conf)
    f.pop('layout_mudou', None)  # o DA conferiu os arquivos de novo (derrubar_por_layout)
    f.pop('arquivo_trocado', None)  # e viu as edicoes no arquivo de edicao de agora (_com_a_estrutura)
    dados['familias'] = dict(dados['familias'], **{familia: f})
    if formatos is not None:
        # as outras familias que ainda tinham estes formatos na lista guardam que esta os levou
        dados['familias'] = {g: dict(x) for g, x in dados['familias'].items()}
        _ceder(dados['familias'], familia, formatos)
    teste = disparo.origem == modelo.ORIGEM_FIXTURE
    dados.update(origem=modelo.ORIGEM_FIXTURE if teste else modelo.ORIGEM_RASCUNHO, atualizado_em=modelo.agora())
    contratos.gravar(Path(pasta) / ARQUIVO, dados, ESQUEMA)
    return f


def _laudo(pasta):
    """O laudo do job como dado (so as camadas, sem conferir o esquema inteiro), ou None quando nao se le."""
    try:
        laudo = arquivos.ler_json(Path(pasta) / ARQUIVO_LAUDO)
    except (OSError, ValueError):
        return None
    if not isinstance(laudo, dict) or not isinstance(laudo.get('camadas'), list):
        return None
    try:
        {c['identidade']['layer_id'] for c in laudo['camadas']}
    except (KeyError, TypeError):
        return None
    return laudo
