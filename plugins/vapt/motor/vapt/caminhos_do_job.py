# -*- coding: utf-8 -*-
"""Os caminhos dos arquivos do job, declarados num lugar so (0.24.0, C7).

Cada caminho e relativo a pasta do job, salvo os nomes marcados como relativos a pasta do laudo, que valem tambem
para a pasta de saida de "vapt ler --saida". O modulo so usa pathlib: nao importa nada do vapt e nao le nem grava no
import. Por isso o rastro, a esteira de fases e os pacotes que os processos filhos carregam antes do gancho de
auditoria podem importa-lo no topo. Os leitores e os gravadores com esquema ficam em vapt.arquivos_do_job.

Os arquivos que ja tem um dono unico num modulo de feature ficam com ele (por exemplo briefing/historico,
medicoes/, entrega/previa e specs/bruto).
"""
from pathlib import Path

# ------------------------------------------------------------------ raiz do job
ESTADO = 'estado.json'
TRAVA = '.vapt.trava'
LOG = Path('log') / 'eventos.jsonl'
PASTAS_INICIAIS = ('entrada', 'laudo', 'log')

# ------------------------------------------------------------------ entradas congeladas
PASTA_ENTRADA = Path('entrada')
PREFIXO_ENTRADA = 'entrada/'
PREFIXO_KV = 'entrada/kv'
GLOB_KV = 'kv.*'
PADRAO_KV = 'entrada/kv.*'
CAMPANHA = 'entrada/campanha'
PREFIXO_CAMPANHA = CAMPANHA + '/'
ENTRADA_FONTES = 'entrada/fontes'
PREFIXO_FONTES = 'entrada/fontes/'
ENTRADA_SPECS = 'entrada/specs'
PREFIXO_SPECS = ENTRADA_SPECS + '/'

# ------------------------------------------------------------------ laudo
PASTA_LAUDO = Path('laudo')
NOME_LAUDO = 'laudo.json'
LAUDO = PASTA_LAUDO / NOME_LAUDO
LAUDO_FONTES = PASTA_LAUDO / 'laudo-fontes.json'
# relativos a pasta do laudo
PASTA_BRUTO = 'bruto'
PASTA_MINIATURAS = 'miniaturas'
PASTA_ASSETS = 'assets'
NOME_ESTRUTURA = 'estrutura.json'
MINIATURAS_DO_LAUDO = PASTA_LAUDO / PASTA_MINIATURAS
ASSETS_DO_LAUDO = PASTA_LAUDO / PASTA_ASSETS
PADRAO_ESTRUTURAS = 'laudo/bruto/*/estrutura.json'

# ------------------------------------------------------------------ fontes
BRUTO_FONTES = Path('fontes') / 'bruto'
NOME_LEITURA_FONTE = 'leitura.json'
CONFERENCIA_FONTES = Path('fontes') / 'conferencia.json'

# ------------------------------------------------------------------ design system e parametros
DS = Path('ds') / 'design-system.json'
LIMITES_DS = Path('ds') / 'limites.json'
PARAMETROS_COR = Path('parametros') / 'cor.json'

# ------------------------------------------------------------------ specs
RASCUNHO_SPECS = Path('specs') / 'rascunho.json'
FORMATOS_DO_JOB = Path('specs') / 'formatos-do-job.json'
CONFIRMACOES_SPECS = Path('specs') / 'confirmacoes.json'

# ------------------------------------------------------------------ pacotes do Claude
SUGESTOES = Path('sugestoes') / 'sugestoes.json'
SUGESTOES_VALIDADAS = Path('sugestoes') / 'sugestoes-validadas.json'
MAPEAMENTO_SPECS = Path('sugestoes') / 'mapeamento-specs.json'
PACOTE_MODELO = Path('sugestoes') / 'pacote-modelo.json'
PACOTE_SPECS = Path('sugestoes') / 'pacote-specs.json'

# ------------------------------------------------------------------ briefing
BRIEFING = Path('briefing') / 'briefing-confirmado.json'
TEXTO_COMO_IMAGEM = Path('briefing') / 'texto-como-imagem.json'
FORMATOS_DIGITADOS = Path('briefing') / 'formatos-digitados.json'

# ------------------------------------------------------------------ derivacao e render, um arquivo por formato
PASTA_DERIVACAO = Path('derivacao')
PASTA_RENDER = Path('render')
# relativos a pasta do render do formato
NOME_MASTER = 'master.png'
NOME_RENDER = 'render.json'
NOME_CONTRATO_RENDER = 'contrato.json'
NOME_PARADA = 'parada.json'

# ------------------------------------------------------------------ entrega
MANIFESTO_LICENCA = Path('manifesto-licenca.json')


def eh_job(pasta):
    """A pasta e um job do Vapt: tem estado.json."""
    return (Path(pasta) / ESTADO).is_file()


def estrutura_no_laudo(sha):
    """A estrutura da leitura do PSD, relativa a pasta do laudo."""
    return Path(PASTA_BRUTO) / sha / NOME_ESTRUTURA


def estrutura(sha):
    return PASTA_LAUDO / estrutura_no_laudo(sha)


def leitura_fonte(sha):
    return BRUTO_FONTES / sha / NOME_LEITURA_FONTE


def derivacao(formato):
    return PASTA_DERIVACAO / ('%s.json' % formato)


def render_do_formato(formato):
    return PASTA_RENDER / str(formato)


def master(formato):
    return render_do_formato(formato) / NOME_MASTER


def rel_do_kv(entradas):
    """O caminho do KV entre as entradas do estado, ou None. O job tem no maximo um."""
    return next((r for r in sorted(entradas) if r.startswith(PREFIXO_KV)), None)


def sha_do_kv(estado):
    """O sha256 do KV no estado do job, ou None. Tolera 'entradas' ausente e registro que nao e dict."""
    entradas = estado.get('entradas') or {}
    rel = rel_do_kv(entradas)
    info = entradas.get(rel) if rel is not None else None
    return info.get('sha256') if isinstance(info, dict) else None


def rels_de_fonte(entradas):
    """Os caminhos dos arquivos de fonte entre as entradas, em ordem."""
    return sorted(r for r in entradas if r.startswith(PREFIXO_FONTES))
