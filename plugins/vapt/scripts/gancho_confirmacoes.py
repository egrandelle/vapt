# -*- coding: utf-8 -*-
"""Gancho PreToolUse do plugin: o Claude nunca dispara o que so o DA dispara.

Roda com o Python do PATH, so com a biblioteca padrao, na forma exec (hooks/hooks.json):

    python -I -B ${CLAUDE_PLUGIN_ROOT}/scripts/gancho_confirmacoes.py

Le da entrada padrao o JSON do evento (tool_name e tool_input) e nega (permissionDecision "deny"):
  - nas ferramentas Bash e PowerShell, comando que chama o render, a confirmacao de linkado, a confirmacao de spec,
    a do briefing, o aprovar, o entregar ou o parametros-entrega do Vapt (pela linha de comando ou pelo codigo
    Python do motor), que
    mexe na conferencia do disparo humano, ou que escreve num arquivo que so o DA grava;
  - nas ferramentas que gravam arquivo (Write, Edit, MultiEdit, NotebookEdit), arquivo que so o DA grava ou que so o
    motor grava: tudo em briefing/** (o briefing confirmado, o rascunho da tela briefing/rascunho.json, o historico,
    a aprovacao e, desde a 0.9.2, os formatos digitados na tela inclusive) e em derivacao/**, o estado.json do job,
    specs/confirmacoes.json, master, render.json e contrato de render/, o que esta em entrega/, o manifesto e o relatorio da entrega e parametros/entrega.json
    (decisoes-v1.md, 159; proposta do M7, 160c). O codigo-fonte do pacote (vapt/briefing/<modulo>.py,
    vapt/derivacao/<modulo>.py, vapt/entrega/<modulo>.py) continua editavel;
  - a ferramenta do painel de terminal do app do Claude (mcp__terminal__run_in_terminal), sempre, como pede a
    decisoes-v1.md, 160, com o motivo MOTIVO_PAINEL: o painel roda no shell do DA, onde o Claude tira as marcas de
    ambiente e, com um salto (explorer.exe abrindo um script), a cadeia de pais que o motor confere;
  - nas ferramentas Bash e PowerShell, pedido as rotas do servidor da tela no loopback (ROTA_DA_TELA), comando que cita
    o perfil temporario do navegador da tela (PERFIL_DA_TELA, com curinga inclusive), codigo que chama o processo de
    fundo ou o servidor da tela (CODIGO_DA_TELA), despejo de memoria de processo (DESPEJO_DE_MEMORIA: o token, a
    sessao e as fontes ficam na memoria do processo de fundo) e teclas ou cliques simulados (TECLAS_SIMULADAS: a
    janela da tela tem DevTools); nas ferramentas de arquivo, escrita no perfil da tela; nas de leitura (Read, Glob,
    Grep), caminho ou padrao no perfil da tela; nas de navegador (mcp__claude-in-chrome__*, mcp__Claude_Browser__*,
    WebFetch), as rotas da tela, o cookie dela (COOKIE_DA_TELA), o cabecalho e a meta do token CSRF das escritas
    (CSRF_DA_TELA; o Claude nunca chega as rotas de escrita da tela) e o perfil. O "vapt tela abrir" passa: quem abre a
    tela e o Claude (decisoes-v1.md, 159), e o token da entrada nunca sai do processo de fundo;
  - escrita no aval do download do Chromium com janela (aval-chromium-janela.json, decisoes-v1.md, 158), que so o DA
    da.
  - desde o M7c (P1), a leitura do job pelo Claude so pelo que a secao 7.4 da arquitetura permite: dentro de uma pasta
    de job (achada subindo do caminho pedido ate um estado.json), so PERMITIDOS_NO_JOB e sugestoes/miniaturas/**; fora
    de um job, nunca PSD, PSB, arquivo de fonte (EXTENSOES_FONTE, igual a do motor) nem a biblioteca de marcas (desde
    30/11/2026, so no territorio do Vapt, ver abaixo). Vale
    para Read, Glob e Grep, para os comandos de leitura da Bash e da PowerShell (VERBO_DE_LEITURA, python -c, open()
    e para as ferramentas que sobem arquivo ou agem sem o DA (mcp__*, Artifact, SendUserFile), com a entrada inteira
    conferida como texto (TEXTO_QUE_SOBE) e cada caminho dela pela mesma regra. A busca recursiva com raiz que contem
    pasta negada e negada, menos na raiz sugestoes/ (e, na busca de conteudo, so sem o arquivo de segredos abaixo). Os
    comandos job criar, trocar-entrada e remover-entrada do motor pelo interpretador do interpretador.json passam com
    PSD ou fonte no argumento: o motor le o arquivo no processo filho isolado (7.6). Um script gravado antes e rodado
    com outro caminho continua de fora (risco declarado na 7.6). Desde a revisao do P1, no terminal (Bash, PowerShell e
    Monitor) o caminho do job e conferido com qualquer verbo (decidir_leitura_por_comando), o alvo real de uma ligacao
    simbolica e a ligacao fisica na lista permitida tambem, e o root do Artifact e base dos caminhos de files.
  - desde o M7c (M2), a escrita na biblioteca de marcas (perfil de marca, <biblioteca>/marcas/<id>/perfil-marca.json;
    desde a 0.19.0, nº213, e a biblioteca antiga da agencia, sem uso pelo motor, e a regra sai na 0.20.0; desde
    30/11/2026, so pesa dentro da biblioteca configurada ou com outra evidencia de territorio): nas
    ferramentas de arquivo, caminho com um segmento marcas (pelo nome pedido, relativo ao cwd, e pelo alvo real); no
    terminal, caminho com um segmento marcas (ou o cwd dentro de marcas) junto com escrita, apagamento ou criacao de
    pasta (ESCRITA_EM_MARCAS) e o perfil-marca.json em ARQUIVOS_DO_DA, com o motivo MOTIVO_MARCA. A leitura de marcas
    ja era negada desde o P1. Revisao do M2: o segmento marcas. (o Windows tira o ponto), o nome marcas sozinho com
    verbo que apaga ou grava por codigo, e o curinga ou a ligacao que cai na biblioteca.
  - desde o M7c (S3), a escrita do Claude no que so o motor grava em sugestoes/ (sugestoes/miniaturas/**,
    pacote-modelo.json, pacote-specs.json e sugestoes-validadas.json), com o motivo MOTIVO_SUGESTOES: nas ferramentas
    de arquivo pelo caminho pedido e pelo alvo real; no terminal pelo alvo de redirecao, pelo destino de copia,
    movimento e ligacao, pelos verbos que gravam o argumento e pelo codigo que grava arquivo
    (decidir_escrito_do_motor_por_comando); e o codigo do motor que grava esses arquivos (CODIGO_DE_SUGESTOES), num
    comando que roda codigo. O Claude escreve so sugestoes.json e mapeamento-specs.json e roda "vapt sugestao
    importar". Revisao do S3: a palavra do shell com aspas no meio, escape, chaves ou variavel; o nome montado na hora
    numa pasta sugestoes; a ligacao fisica (fsutil hardlink, mklink /H, link, cp -l e cp -s); o comando dentro de outro
    (bash -c, cmd /c, powershell -Command, Start-Process, xargs); o nome do modulo ou da funcao do motor montado em
    pedacos junto com importacao dinamica. Buscar no fonte (grep, rg, git, Select-String) e copiar dali para fora com o
    mesmo nome seguem.
Escrita pelo terminal inclui redirecao, copia, movimento e troca de nome (os.replace, os.rename, shutil,
Rename-Item, ren, Move-Item, Copy-Item) e a opcao --saida do motor. O motor chamado como vapt, vapt.exe,
vapt.cli ou vapt.__main__ conta igual. O comando e conferido como chegou e normalizado (sem aspas, sem o
escape ^ do cmd e ` do PowerShell, caminhos sem ./, // e segmento/..), e subcomando numa variavel ($c, %c%) e negado; o
caminho das ferramentas de arquivo tambem e normalizado.
Com a negacao, o Claude recebe o motivo: o ato e do DA, na tela do Vapt (MOTIVO), ou a leitura nao e permitida
(MOTIVO_LEITURA). Sem negacao, o
gancho nao imprime nada e o Claude Code segue o fluxo normal de permissao. O codigo de saida e sempre 0.

Desde a revisao do M7a, o codigo que cita o Vapt e chama os gravadores de baixo do motor (contratos.gravar,
arquivos.gravar_*_atomico) e negado sempre, e a escrita com caminho do DA pela constante de um modulo (mb.ARQUIVO) ou
montado por partes entre aspas (Path(j, 'briefing', 'x.json')) tambem.
Desde a segunda revisao do M7b, fase B, o comando que importa um modulo de teste do plugin (MODULO_DE_TESTE: os testes
da tela trazem o servidor, os atos e os ajudantes HTTP), que cita o servidor ou os atos da tela pelo nome
(ServidorTela, atos_do_job, em CODIGO_DA_TELA) ou que tira do ambiente uma marca do Claude (MARCA_DO_CLAUDE com
TIRA_DO_AMBIENTE, ou o ambiente zerado) tambem e negado, cite o Vapt ou nao. Rodar e ler os testes seguem.
Este gancho cobre o caminho direto do Claude, pelo texto do comando e pelo caminho do arquivo: nao le o conteudo de um
script gravado antes nem resolve caminho montado por partes ou nome de modulo partido, entao barra o engano e nao o
desvio feito de proposito (docs/m1-interfaces.md, M6). O motor confere o console de novo (vapt.humano) so no
comando; um arquivo do DA escrito a mao nao tem prova de quem gravou (confirmado_por e dado sem segredo). Os riscos
residuais (esse e o de um processo do mesmo usuario, fora do Claude, que escreve teclas num console) ficam declarados.

Revisao de 23/11/2026 (falsos positivos vistos no uso): a palavra solta de um texto livre numa ferramenta mcp__ so
conta como caminho com barra, unidade, til, curinga ou extensao negada (o valor inteiro de um campo segue contando
quando existe); a leitura pelo terminal acompanha o cd literal feito antes no mesmo comando (_segmentos_com_pasta); e
as redirecoes que nao gravam arquivo (2>&1, > $null, > /dev/null, > NUL) nao contam como escrita (_escreve).

Revisao de 25/11/2026 (falsos positivos do codigo que grava arquivo): com CODIGO_QUE_GRAVA no comando, a variavel do
shell atribuida uma vez so, com valor literal, no comeco do comando (D="/pasta"; ... "$D") e trocada pelo valor e
conferida como caminho (_variaveis_literais); e o curinga do codigo (sys.argv[1], r'[^"]+', a * b) so conta quando pode
alcancar um escrito do motor ou quando a pasta e a sugestoes (_curinga_alcanca_o_motor). A variavel que o gancho nao
resolve continua negada.

Revisao de 30/11/2026 (escopo do gancho): o gancho so nega quando a acao toca o territorio do Vapt. As regras acima
ficam como estavam (_decidir_pelas_regras), e cada saida que nega tem uma categoria:
  - global, vale em qualquer pasta: os comandos e o codigo do motor (SUBCOMANDO, CODIGO, CONSTANTE_DE_CAMINHO com vapt,
    motor_geral, CODIGO_DE_SUGESTOES), os atos do DA e os nomes proprios dos arquivos dele (NOMES_PROPRIOS_DO_DA), a
    tela (ROTA_DA_TELA, CODIGO_DA_TELA, COOKIE_DA_TELA, CSRF_DA_TELA, PERFIL_DA_TELA), o painel, a marca do Claude
    tirada do ambiente (MARCA_DO_CLAUDE com TIRA_DO_AMBIENTE, AMBIENTE_ZERADO), MODULO_DE_TESTE, DESPEJO_DE_MEMORIA,
    TECLAS_SIMULADAS e os escritos do motor em sugestoes/ citados pelo nome (NOMES_DO_MOTOR_EM_SUGESTOES, a pasta
    sugestoes/miniaturas e o curinga que os alcanca);
  - territorial, todo o resto: a extensao de PSD e de fonte, o nome incerto em sugestoes/ (variavel, cd que o gancho
    nao acompanha), TEXTO_QUE_SOBE e a extensao no envio, a regra de marcas, as pastas e os arquivos do DA de nome
    comum (briefing/, entrega/, derivacao/, PARTE_DO_DA sem o codigo ou o comando do motor no texto, MARCA_DO_MOTOR,
    render/<f>/, o estado.json) e a leitura do job.
A saida territorial so nega com evidencia de territorio (_Territorio): sem cwd no evento; ou o cwd, ou um caminho
citado em qualquer texto da entrada (por qualquer das leituras de _Territorio._leituras), dentro de um job (estado.json
acima), dentro da biblioteca configurada (options.biblioteca_agencia de vapt@* em pluginConfigs no settings.json de
CLAUDE_CONFIG_DIR ou de ~/.claude) ou numa pasta que contem um job no limite da busca. Uma pasta qualquer chamada marcas
nao e evidencia: so a biblioteca configurada conta (decisao do Duda de 30/11/2026). Sem evidencia, a saida territorial
vira None, e so uma saida global nega (decidir_com_motivo). Com evidencia, a decisao e a de antes, sem mudanca: a duvida
dentro do territorio nega; so fora dele a duvida libera. O cd que o gancho nao acompanha (bash -c, os.chdir, Join-Path,
tar -C, cwd=) pesa so pelo que cita: a pasta dele entra na evidencia, mas ele nao e evidencia por si.
Quarta rodada da revisao (30/11/2026): o caminho longo e normalizado antes de qualquer limite; as leituras ganham o
provedor do PowerShell (FileSystem::), o escape no nome (j\\ob, \\157, \\x6f), file://localhost/, ${NOME:-valor}, cada
valor de uma variavel redefinida, a cadeia de cd na ordem do texto e os literais juntos (os.path.join, +, Path / 'x',
espaco escapado); o caminho que nao existe tem a evidencia do ancestral mais fundo que existe, e esse ancestral entra na
busca (menos a raiz de uma unidade, que so conta citada como tal: '</p>' ou 'a / b' no conteudo nao a citam); a pasta
que so contem a biblioteca configurada conta so na busca ou na copia em arvore; o conteudo grande nao vira evidencia
pelo tamanho; e o curinga que alcanca um escrito do motor, com a pasta incerta, e global como o nome dele.
Quinta rodada (01/12/2026, falsos positivos fora do territorio): a pasta do DA montada por partes so e global com o
codigo ou o comando do motor no texto (MARCA_DO_MOTOR), nao com a palavra vapt solta (vapt-site, notas_vapt.py, um
comentario); a pasta do usuario so vira base com o texto que enraiza um caminho nela (CASA: Path.home(), expanduser,
$HOME, %USERPROFILE%, o ~ que comeca um caminho; nao a palavra home nem ~2x), e essa base e conferida so para cima (o .
nunca e resolvido contra ela); o ancestral de um caminho que nao existe que cai na pasta do usuario ou acima dela nao
entra na busca de cima para baixo ('~/lib/x', o alias do Vite); a ferramenta que sobe pasta (mcp__*, Artifact,
SendUserFile) percorre so a pasta citada, e o cwd que so contem a biblioteca configurada nao vira territorio pelo tipo
dela; e o conteudo com milhares de caminhos relativos e conferido pelas listas das pastas (lidas uma vez), com o
ancestral achado da raiz para baixo e um orcamento de trabalho (LIMITE_DE_TRABALHO) que, no estouro, ainda roda a busca
de cima para baixo e conta como territorio so com uma palavra do Vapt no evento.
"""
import fnmatch
import glob
import json
import os
import re
import stat
import sys

MOTIVO = ('O Vapt recusa este comando pelo Claude: render, confirmação de linkado, confirmação de spec, '
          'confirmação de briefing, aprovação, entrega e parâmetros de entrega só partem do DA, por um clique na '
          'tela do Vapt. Diga ao DA que isso se faz na tela, onde o Vapt pergunta e grava. Não tente outro '
          'caminho para o mesmo efeito.')
# M7c, P1: a leitura do job pelo Claude so pelo que a secao 7.4 da arquitetura permite
MOTIVO_LEITURA = ('O Vapt recusa esta leitura pelo Claude. Dentro da pasta de um job, o Claude lê só o pacote para '
                  'o modelo e as sugestões, na pasta sugestoes/; o PSD, os arquivos de fonte, o laudo, o briefing, o '
                  'render, a entrega e a biblioteca de marcas não chegam ao Claude nem à API. O que o DA precisa ver '
                  'está na tela do Vapt. Não tente outro caminho para o mesmo efeito.')
# M7c, M2; nº213: a pasta marcas e a biblioteca antiga da agencia, sem uso pelo motor desde a 0.19.0; o Claude nao
# grava nem apaga nela (a regra sai na 0.20.0)
MOTIVO_MARCA = ('O Vapt recusa esta gravação pelo Claude: a pasta marcas é a biblioteca antiga da agência, e o Vapt '
                'não a usa mais. O Claude não grava nem apaga nela; o que fazer com essa pasta, quem decide é o DA. '
                'Não tente outro caminho para o mesmo efeito.')
# M7c, S3: o pacote para o modelo, as miniaturas e as sugestoes conferidas so o motor grava
MOTIVO_SUGESTOES = ('O Vapt recusa esta gravação pelo Claude: o pacote para o modelo, o pacote das specs, as '
                    'miniaturas e as sugestões conferidas só o motor grava. O Claude escreve só sugestoes/sugestoes.json '
                    '(e sugestoes/mapeamento-specs.json) e depois roda o comando sugestao importar do motor. Não tente '
                    'outro caminho para o mesmo efeito.')
MOTIVO_PAINEL = ('O Vapt recusa comandos do Claude no painel de terminal do app: o painel roda no terminal do DA, '
                 'e o que só o DA faz não parte do Claude. O que não é do DA (job proxima, doctor) segue pelas '
                 'ferramentas Bash ou PowerShell; o resto só parte do DA. Não tente outro caminho para o mesmo efeito.')
# a Monitor do Claude Code tambem roda um comando no shell (revisao do P1, M7c): as mesmas regras da Bash
FERRAMENTAS_DE_COMANDO = ('Bash', 'PowerShell', 'Monitor')
FERRAMENTAS_DE_ARQUIVO = ('Write', 'Edit', 'MultiEdit', 'NotebookEdit')
# ferramenta do app do Claude que digita um comando no painel de terminal, no shell do DA e fora da sandbox
# (decisoes-v1.md, 160). O motor recusa o painel (vapt.humano, marcas medidas do painel); o gancho nega a
# ferramenta sempre: o texto do comando nao diz o que ele faz (string partida, script gravado antes). A
# mcp__terminal__open_terminal_tab nao digita comando nenhum e fica de fora
FERRAMENTAS_DO_PAINEL = ('mcp__terminal__run_in_terminal',)
FERRAMENTAS_DE_LEITURA = ('Read', 'Glob', 'Grep')
CAMPOS_DE_LEITURA = ('file_path', 'path', 'pattern', 'glob', 'notebook_path')
# ferramentas de navegador e de rede do Claude: o que elas pedem e conferido pelo texto inteiro da entrada
PREFIXOS_DE_NAVEGADOR = ('mcp__claude-in-chrome__', 'mcp__Claude_Browser__')
FERRAMENTAS_DE_REDE = ('WebFetch',)
# subcomandos humanos do Vapt, depois de "vapt" e de opcoes globais quaisquer. Os mesmos de
# vapt.humano.COMANDOS, com teste (aprovar e entregar: decisoes-v1.md, 138 e 142)
SUBCOMANDOS_HUMANOS = ('render', 'linkado confirmar', 'spec confirmar', 'briefing confirmar', 'aprovar', 'entregar',
                       'parametros-entrega')
_PRIMEIRAS = sorted({c.split()[0] for c in SUBCOMANDOS_HUMANOS})
SUBCOMANDO = re.compile(r'vapt(?:\.exe|\.cli|\.__main__)?["\']?(?:\s+--?[\w-]+(?:[ =](?!%s)[^\s|;&]+)?)*'
                        r'\s+(%s)(?![\w./\\-])' % ('|'.join(r'%s\b' % c for c in _PRIMEIRAS),
                                                 '|'.join(r'\s+'.join(c.split()) for c in SUBCOMANDOS_HUMANOS)),
                        re.IGNORECASE)
# subcomando passado numa variavel (PowerShell $c, cmd %c%): o gancho nao sabe qual e, entao nega
SUBCOMANDO_EM_VARIAVEL = re.compile(r'vapt(?:\.exe|\.cli|\.__main__)?(?:\s+--?[\w-]+(?:[ =][^\s|;&]+)?)*\s+[$%]',
                                    re.IGNORECASE)
# codigo do motor que grava o que so o DA grava, ou que mexe na conferencia. Da aprovacao e da entrega: os modulos
# vapt.entrega.aprovacao e vapt.entrega.validar, o registro, o selo e a gravacao deles e os handlers do aprovar
# e do entregar (o selo dos registros, registro_sha256 e relatorio_sha256, so pega mexida acidental: e um sha256 sem
# segredo e nao prova quem gravou)
CODIGO = re.compile(r'renderizar\s*\(|linkados\s*\.\s*(confirmar|sessao)|confirmar\s*\.\s*sessao|'
                    r'vapt\s*\.\s*humano|from\s+vapt\s+import\s+[^\n;]*\bhumano\b|\bhumano\s*\.\s*\w+\s*=|'
                    r'_SELOS|console_interativo|'
                    r'vapt\s*\.\s*entrega\s*\.\s*(aprovacao|validar|parametros|_\w)|'
                    r'from\s+vapt\s*\.\s*entrega\s+import\s+[^\n;]*\b(aprovacao|validar|parametros)\b|'
                    r'from\s+vapt\s+import\s+[^\n;]*\bentrega\b|'
                    r'aprovacao\s*\.\s*(registro|gravar|selo|ARQUIVO)\b|validar\s*\.\s*(gravar|_trocar|selo|relatorio)\s*\(|'
                    r'\b_(aprovar|entregar|parametros_entrega)\s*\(|'
                    # o nucleo comum da aprovacao (vapt.entrega.nucleo_aprovar, M7b B4), os atos longos da tela
                    # (vapt.tela.ato_aprovar e ato_render), o humano lido como atributo de outro modulo do motor
                    # (portao.humano, execucao.humano) e as funcoes que abrem a sessao e emitem o Disparo da tela
                    # (revisao do M7b, fase B). O nome de arquivo .py do nucleo segue livre (git diff, sed no fonte)
                    r'\bnucleo_aprovar\b(?!\.py)|\.\s*humano\b(?!\.py)|\babrir_sessao_tela\b|\bexigir_tela\b|'
                    r'vapt\s*\.\s*tela\s*\.\s*ato_\w+|from\s+vapt\s*\.\s*tela\s+import\s+[^\n;]*\bato_\w+|'
                    # os gravadores do M7 (revisao do M7a): o briefing confirmado (vapt.briefing.salvar e a gravacao
                    # com historico), o rascunho da tela e os atos da janela (vapt.tela.rascunho e .atos) e o modo
                    # de dados (vapt.job.modo_dados, decisoes-v1.md, 170), pelo modulo ou pela funcao
                    r'vapt\s*\.\s*briefing\s*\.\s*salvar\b|from\s+vapt\s*\.\s*briefing\s+import\s+[^\n;]*\bsalvar\b|'
                    r'vapt\s*\.\s*tela\s*\.\s*(?:rascunho|atos)\b|'
                    r'from\s+vapt\s*\.\s*tela\s+import\s+[^\n;]*\b(?:rascunho|atos)\b|'
                    r'vapt\s*\.\s*job\s*\.\s*modo_dados\b|from\s+vapt\s*\.\s*job\s+import\s+[^\n;]*\bmodo_dados\b|'
                    r'gravar_com_historico|confirmar_familia|confirmar_da_tela|'
                    # a declaracao do DA de texto como imagem (0.9.1, vapt.fontes.como_imagem): o modulo, a importacao
                    # dele e as funcoes que aplicam a declaracao na conferencia de fontes
                    r'vapt\s*\.\s*fontes\s*\.\s*como_imagem\b|'
                    r'from\s+vapt\s*\.\s*fontes\s+import\s+[^\n;]*\bcomo_imagem\b|'
                    r'\bcomo_imagem\s*\.\s*(?:gravar|reaplicar|aplicar|remover)\b|'
                    # os formatos digitados pelo DA na tela (0.9.2, vapt.specs.digitados): o modulo, a importacao
                    # dele e a funcao que grava
                    r'vapt\s*\.\s*specs\s*\.\s*digitados\b|'
                    r'from\s+vapt\s*\.\s*specs\s+import\s+[^\n;]*\bdigitados\b|'
                    r'\bdigitados\s*\.\s*gravar\b|'
                    # a fase gravada em dia no proprio processo (vapt.job.nucleo.renovar_fase, so do ato de spec da
                    # tela) e o estado.json pelo codigo (gravar_estado): carimbariam como em dia uma saida de fase escrita
                    # a mao, como specs/formatos-do-job.json (revisao do M7a)
                    r'\brenovar_fase\b|\bgravar_estado\b|'
                    r'\btela\s*\.\s*(?:rascunho|atos)\b|\bbriefing\s*\.\s*salvar\b|\bjob\s*\.\s*modo_dados\b|'
                    # os gravadores do motor por baixo de todos os outros (revisao do M7a): contratos.gravar e os
                    # gravar_*_atomico de vapt.arquivos gravam qualquer arquivo do DA com o caminho que receberem
                    r'\bcontratos\s*\.\s*gravar\b|\bgravar_(?:bytes|texto|json)_atomico\b', re.IGNORECASE)
# caminho de arquivo do DA pela constante de um modulo do motor (mb.ARQUIVO, mc.ARQUIVO_LINKADOS, PASTA_HISTORICO):
# nega junto com uma escrita no comando que cita o Vapt (revisao do M7a)
CONSTANTE_DE_CAMINHO = re.compile(r'\b\w+\s*\.\s*(?:ARQUIVO|PASTA)\w*\b')
# caminho montado por partes, com a pasta do DA como parte entre aspas (Path(j, 'briefing', 'x.json'),
# Path(j) / 'briefing' / 'x.json'): nega junto com uma escrita, no comando como chegou
PARTE_DO_DA = re.compile(r'[\'"](?:briefing|derivacao|entrega|specs|render|parametros)[\'"]\s*[,/)]', re.IGNORECASE)
# o codigo ou o comando do motor num texto (revisao de 01/12/2026, quinta rodada do escopo): a importacao do pacote
# (import vapt, from vapt, import_module('vapt...'), python -m vapt), um modulo dele lido como atributo (vapt.briefing,
# vapt.job; nao o nome de arquivo vapt.py nem vapt.md) e o executavel na posicao de comando (vapt job ..., .venv/
# Scripts/vapt.exe ...). Sensivel a caixa, como o import do Python. Torna global a pasta do DA montada por partes
# (PARTE_DO_DA); a palavra vapt solta num caminho (vapt-site, notas_vapt.py) ou num comentario nao conta
MARCA_DO_MOTOR = re.compile(
    r'\b(?:from|import)\s+vapt\b|-m\s+vapt\b|'
    r'(?:import_module|__import__|run_module)\s*\(\s*[rRbBuU]?[\'"]vapt\b|'
    r'(?<![\w.-])vapt\.(?!(?:py[cdiw]?|md|json|txt|toml|cfg|ini|log|html?|css|[jt]sx?|svg|png|jpe?g|lock|'
    r'ya?ml|zip|bak)\b)[A-Za-z_]|'
    r'(?:^|[|;&(\n`]|\$\()\s*(?:&\s*)?(?:[^\s|;&()\'"]*[/\\])?vapt(?:\.exe)?["\']?(?=\s|$)')
# entrega/** (menos o codigo-fonte do pacote: vapt/entrega/<modulo>.py e o __pycache__ dele), o manifesto e o
# relatorio da entrega e os parametros de entrega do job (sentido da rotacao, decisoes-v1.md, 139) tambem sao do DA ou
# do motor. A excecao do codigo-fonte vale so logo depois de vapt/ e para um nome de modulo inteiro, que termina o
# caminho (nada de aprovados/x.py, {a.jpg,x.py}, a.jpg,x.py, kv.py.jpg nem x.md)
FONTE_DO_PACOTE = r'(?:__pycache__/)?\w+(?:\.[\w-]+)?\.pyc?(?![\w.\\/{},-])'
# briefing/** e derivacao/** inteiros (M7a, fatia 1: o rascunho da tela, o historico e subpastas), com a mesma excecao
# do codigo-fonte do pacote; e o estado.json do job (decisoes-v1.md, 170: o modo de dados sai da tela, nunca do Claude)
ARQUIVOS_DO_DA = re.compile(r'(^|[\\/])((?<!skills[\\/])(?:(?<!vapt[\\/])briefing[\\/]|briefing[\\/](?!%(f)s))|'
                            r'(?<!skills[\\/])(?:(?<!vapt[\\/])derivacao[\\/]|derivacao[\\/](?!%(f)s))|'
                            r'estado\.json\b|'
                            r'specs[\\/]confirmacoes\.json|render[\\/][^\\/]+[\\/]'
                            r'(master\.png|render\.json|contrato\.json)|linkados-confirmados\.json|'
                            r'(?<!vapt[\\/])entrega[\\/]|entrega[\\/](?!%(f)s)|manifesto-licenca\.json|relatorio-entrega\.json|'
                            r'parametros[\\/]entrega\.json|aval-chromium-janela\.json|'
                            # a declaracao do texto como imagem (0.9.1) tambem so pelo nome, com o cwd em briefing
                            r'texto-como-imagem\.json\b|'
                            # os formatos digitados pelo DA na tela (0.9.2), tambem so pelo nome
                            r'formatos-digitados\.json\b|'
                            # o perfil de marca (M7c, M2): marcas/<id>/perfil-marca.json, ou so o nome, com o cwd na
                            # pasta da marca. Biblioteca antiga, sem uso pelo motor; sai na 0.20.0 (nº213)
                            r'(?:marcas[\\/][^\\/]+[\\/])?perfil-marca\.json\b)' % {'f': FONTE_DO_PACOTE},
                            re.IGNORECASE)
# a biblioteca de marcas no texto de um comando: o segmento marcas de um caminho (M7c, M2). Um arquivo chamado
# marcas.md fica de fora
# Revisao do M2: o segmento marcas. ou "marcas. " tambem conta, porque o Windows tira o ponto e o espaco do fim do
# segmento ao abrir o caminho (o arquivo marcas.md continua de fora)
SEGMENTO_MARCAS = re.compile(r'(?<![\w.-])marcas[.\s]*[\\/]|[\\/]marcas(?![\w.-])|[\\/]marcas\.+(?![.\w-])',
                             re.IGNORECASE)
# revisao do M2: o nome marcas sozinho (um argumento de codigo como os.path.join(b, 'marcas'), ou rm -rf marcas depois
# de um cd), negado so com um verbo que apaga, move, copia ou grava por codigo. O > sozinho nao conta, para o texto
# comum (echo as marcas > notas.txt) seguir
NOME_MARCAS = re.compile(r'(?<![\w.-])marcas\.*(?![\w.-])', re.IGNORECASE)
ESCRITA_FORTE = re.compile(r'\b(?:cp|mv|ren|rename)\b|copy|move|New-Item|Set-Content|Out-File|Add-Content|'
                           r'\bsed\s+-i|write_text|write_bytes|open\s*\(|os\s*\.\s*(?:replace|rename|link|symlink)|'
                           r'shutil\s*\.|Rename-Item|Move-Item|Copy-Item|--saida|mkdir|unlink|rmdir', re.IGNORECASE)
# curinga num caminho de comando que grava: no maximo tantos nomes conferidos pelo que existe
LIMITE_DO_CURINGA = 2000  # numero-neutro: so limita o tempo do gancho num curinga largo
# o que grava, apaga, cria pasta ou liga no terminal, alem de ESCRITA (M7c, M2): o perfil nunca e apagado
ESCRITA_EM_MARCAS = re.compile(r'(?<![\w-])(?:rm|rmdir|rd|del|erase|mkdir|md|touch|truncate|unlink|ln|mklink|ri|ni|'
                               r'Remove-Item|Clear-Content|rmtree|makedirs|remove|removedirs|chmod|attrib|icacls)'
                               r'(?![\w-])', re.IGNORECASE)
# tela de briefing (M7a2; decisoes-v1.md, 159; proposta do M7, 160c): o Claude abre a tela ("vapt tela abrir"
# passa), mas nao pede as rotas do servidor dela no loopback (a entrada, a api, a fonte, os assets e o controle), nao
# chama o processo de fundo nem o servidor pelo codigo e nao toca no perfil temporario do navegador da tela (pastas
# dsd-, o arquivo do dono)
ROTA_DA_TELA = re.compile(r'(?:127\.0\.0\.1|localhost|\[?::1\]?)(?::[^/\s]*)?/+(?:entrar|api|fonte|asset|controle|'
                          r'render|final|tela\.(?:js|css)|fontes\.css)\b', re.IGNORECASE)
# o perfil pelo nome, ou por curinga logo depois do prefixo dsd- (dsd-t*, dsd-*)
PERFIL_DA_TELA = re.compile(r'(?<![\w-])dsd-(?:tela|nasce)-|dsd-dono\.json|(?<![\w-])dsd-[\w-]*[*?\[]', re.IGNORECASE)
COOKIE_DA_TELA = re.compile(r'dsd_tela', re.IGNORECASE)
# o cabecalho do token CSRF das escritas da tela e a meta da pagina que o entrega (vapt.tela.servidor)
CSRF_DA_TELA = re.compile(r'x-vapt-csrf|dsd-csrf', re.IGNORECASE)
# despejo da memoria de um processo (rundll32 comsvcs.dll MiniDump, procdump, createdump do .NET)
DESPEJO_DE_MEMORIA = re.compile(r'minidump|procdump|createdump', re.IGNORECASE)
# teclas e cliques simulados numa janela (SendKeys do Windows Forms e do WScript.Shell, AppActivate, SendInput)
TECLAS_SIMULADAS = re.compile(r'sendkeys|sendwait|sendinput|keybd_event|mouse_event|appactivate|setcursorpos',
                              re.IGNORECASE)
CODIGO_DA_TELA = re.compile(r'vapt\s*\.\s*tela\s*\.\s*(?:processo|servidor)\b|'
                            r'from\s+vapt\s*\.\s*tela\s+import\s+[^\n;]*\b(?:processo|servidor)\b|'
                            # o servidor e os atos da tela pelo nome, lidos como atributo de qualquer modulo (segunda
                            # revisao do M7b, fase B: test_tela_ato_render.ts.ServidorTela, test_tela_ato_aprovar.ta)
                            r'\bServidorTela\b|\batos_do_job\b',
                            re.IGNORECASE)
# modulo de teste do plugin importado num comando (segunda revisao do M7b, fase B): os testes da tela trazem o servidor,
# os atos e os ajudantes HTTP com cookie e CSRF (_entrar, _pedir, _confirmar), e uma linha comum subiria a tela e
# aprovaria pelo caminho do clique do DA. Rodar e ler os testes seguem (pytest testes/test_x.py, cat, git diff): so o
# import do modulo pelo nome e negado
MODULO_DE_TESTE = re.compile(r'\bimport[ \t]+[\w \t,.]*?\b(?:test_\w+|conftest)\b(?!\.py)|'
                             r'\bfrom[ \t]+[\w.]*?\b(?:test_\w+|conftest)[ \t]+import\b|'
                             r'(?:import_module|__import__|run_module|run_path|spec_from_file_location|SourceFileLoader)'
                             r'\s*\([^)]*\b(?:test_\w+|conftest)\b', re.IGNORECASE)
# as marcas do Claude tiradas do ambiente (vapt.humano.VARIAVEIS_DO_CLAUDE e as do painel): o processo da tela so
# confere essas marcas (ambiente_da_tela), e sem elas o Disparo sairia com meio tela e origem da. Nega a remocao ou a troca
# de uma marca pelo nome (o nome em maiusculas, como o ambiente o tem) e o ambiente zerado (segunda revisao do M7b,
# fase B). Ler o ambiente segue
MARCA_DO_CLAUDE = re.compile(r'\b(?:CLAUDE\w*|AI_AGENT|TERM_PROGRAM)\b')
TIRA_DO_AMBIENTE = re.compile(r'environ\s*\.\s*(?:pop|popitem|clear|update|setdefault|__delitem__)\b|'
                              r'\bdel\s+os\s*\.\s*environ|environ\s*\[[^\]]*\]\s*=(?!=)|\b(?:un|put)setenv\b|'
                              r'\bunset\b|\benv\s+(?:-\w*u\b|--unset)|Remove-Item\b[^\n|;]*\benv:|'
                              r'\$env:\w+\s*=(?!=)|SetEnvironmentVariable|\bset\s+\w+=', re.IGNORECASE)
AMBIENTE_ZERADO = re.compile(r'\benv\s+(?:-\w*i\b|--ignore-environment)|environ\s*\.\s*clear\b|UseNewEnvironment',
                             re.IGNORECASE)
ESCRITA = re.compile(r'(>|\btee\b|Set-Content|Out-File|Add-Content|\bcp\b|\bmv\b|copy|move|New-Item|\bsed\s+-i|'
                     r'write_text|write_bytes|open\s*\(|os\s*\.\s*(replace|rename|link|symlink)|shutil\s*\.|'
                     r'Rename-Item|\bren\b|\brename\b|Move-Item|Copy-Item|--saida)', re.IGNORECASE)
# revisao de 23/11/2026: a redirecao que nao grava arquivo (2>&1, >&2, > $null, > /dev/null, > NUL) nao conta como
# escrita. Sem isso, "pytest ... 2>&1" com uma palavra como briefing no -k era negado como escrita numa pasta do DA
REDIRECAO_SEM_ARQUIVO = re.compile(r'[\d*]?>>?\s*(?:&\s*\d+|\$null|/dev/null|nul)(?![\w.:\\/-])', re.IGNORECASE)


def _escreve(comando):
    """O casamento de ESCRITA no comando, sem as redirecoes que nao gravam arquivo."""
    return ESCRITA.search(REDIRECAO_SEM_ARQUIVO.sub(' ', comando))


# ------------------------------------------------------------------ escopo do gancho (revisao de 30/11/2026)
# A categoria de cada saida que nega. As globais valem em qualquer pasta; as territoriais negam so com evidencia de
# territorio (_Territorio). A segunda passada de decidir_com_motivo pesa so as globais (_SO_AS_GLOBAIS ligado); na
# primeira, e em toda chamada direta das funcoes de decisao, _territorial() e True e cada condicao fica como estava.
# Cada saida territorial leva "and _territorial()" (ou "_territorial() and") e um comentario curto com o motivo; as
# globais levam so o comentario
_SO_AS_GLOBAIS = [False]


def _territorial():
    """True quando as saidas territoriais contam: sempre, menos na passada que so pesa as globais."""
    return not _SO_AS_GLOBAIS[0]


# os nomes proprios dos arquivos do DA, que so o Vapt usa: saida global. O aval do Chromium fica na pasta de dados do
# plugin, fora de qualquer job, e os outros sao atos do DA pelo nome (um projeto qualquer nao tem esses arquivos). O
# estado.json (decisao do Duda de 30/11/2026), as pastas de nome comum (briefing/, derivacao/, entrega/, render/<f>/,
# parametros/entrega.json) e o perfil de marca (regra de marcas) ficam territoriais
NOMES_PROPRIOS_DO_DA = re.compile(r'aval-chromium-janela\.json|linkados-confirmados\.json|specs[\\/]confirmacoes\.json|'
                                  r'manifesto-licenca\.json|relatorio-entrega\.json|texto-como-imagem\.json|'
                                  r'formatos-digitados\.json', re.IGNORECASE)


# ------------------------------------------------------------------ leitura do job (M7c, P1; arquitetura 7.4 e 7.6)
# as mesmas de vapt.arquivos.EXTENSOES_FONTE (teste de igualdade): o gancho roda so com a biblioteca padrao. Desde
# 30/11/2026, a extensao negada e saida territorial: numa pasta sem evidencia de territorio, fonte e PSD sao arquivos
# comuns
EXTENSOES_FONTE =('.ttf', '.otf', '.woff', '.woff2', '.ttc', '.otc', '.dfont', '.pfb', '.pfm', '.afm', '.eot',
                   '.pfa', '.fon', '.fnt', '.bdf', '.pcf', '.suit', '.lwfn', '.t42')
EXTENSOES_NEGADAS = ('.psd', '.psb') + EXTENSOES_FONTE
EXTENSAO_NEGADA = re.compile(r'\.(?:%s)(?![\w-])' % '|'.join(re.escape(e[1:]) for e in EXTENSOES_NEGADAS),
                             re.IGNORECASE)
ESTADO_DO_JOB = 'estado.json'
# dentro de um job, o Claude le so isto (relativo a pasta do job)
PERMITIDOS_NO_JOB = ('sugestoes/pacote-modelo.json', 'sugestoes/pacote-specs.json', 'sugestoes/sugestoes.json',
                     'sugestoes/mapeamento-specs.json')
PASTA_PERMITIDA_NO_JOB = 'sugestoes/miniaturas'
RAIZ_DE_BUSCA_NO_JOB = 'sugestoes'
# a biblioteca da agencia (perfis de marca). Biblioteca antiga, sem uso pelo motor; sai na 0.20.0 (nº213). Desde
# 30/11/2026, a regra de marcas e saida territorial, e uma pasta qualquer chamada marcas nao e evidencia: so pesa dentro
# da biblioteca configurada ou com outra evidencia (decisao do Duda)
PASTA_DE_MARCAS = 'marcas'
# ferramentas que sobem arquivo local para fora ou agem sem o DA: mcp__* (navegador e uso do computador inclusive),
# Artifact e SendUserFile. A entrada inteira e conferida como texto (desde 30/11/2026, saida territorial)
FERRAMENTAS_QUE_SOBEM = ('Artifact', 'SendUserFile')
PREFIXO_MCP = 'mcp__'
TEXTO_QUE_SOBE = re.compile(r'(?:^|[/\s"\'=:,(\[{])(?:entrada|laudo|render|entrega|briefing|marcas)/', re.IGNORECASE)
# comandos de leitura pela Bash e pela PowerShell, na posicao de comando (inicio, depois de |, ;, &, (, $( ou xargs)
VERBO_DE_LEITURA = re.compile(
    r'(?:^|[|;&({\n]|\$\(|\bxargs\s)\s*(?:&\s*)?(?:sudo\s+)?(?:[\w.:-]*[/\\])?'
    r'(?:cat|type|gc|get-content|head|tail|more|less|cp|copy|copy-item|cpi|select-string|sls|findstr|grep|egrep|'
    r'fgrep|rg|sed|awk|nl|xxd|od|strings|base64|import-csv)(?:\.exe)?(?![\w-])', re.IGNORECASE)
LEITURA_POR_CODIGO = re.compile(r'\bpy(?:thon[\d.]*)?(?:\.exe)?["\']?\s+(?:-[A-Za-z]+\s+)*-c\b|\bopen\s*\(|'
                                r'read_text|read_bytes', re.IGNORECASE)
BUSCA_RECURSIVA = re.compile(r'\b[ef]?grep\b[^|;&\n]*\s-(?:[A-Za-z]*[rR][A-Za-z]*|-recursive)\b|'
                             r'(?:^|[|;&(\s])rg(?:\.exe)?(?![\w-])|\bfindstr\b[^|;&\n]*\s/s\b|-Recurse\b|'
                             r'\b(?:cp|copy-item|cpi)\b[^|;&\n]*\s-(?:[A-Za-z]*[rR][A-Za-z]*)\b', re.IGNORECASE)
# revisao do P1: o que leva uma pasta inteira (copia em arvore, pacote, envio de pasta, find com -exec, xargs). Com a
# busca recursiva, a pasta citada que contem um job ou a biblioteca de marcas e negada
COPIA_EM_ARVORE = re.compile(r'(?<![\w-])(?:tar|zip|7z|7za|robocopy|xcopy|rsync|scp|rclone|gsutil|compress-archive)'
                             r'(?:\.exe)?(?![\w-])|\bfind\b[^|;&\n]*\s-(?:exec|execdir|ok)\b|\bxargs\b', re.IGNORECASE)
# revisao do P1: comandos que sobem arquivo para fora. Contam como leitura: o caminho citado e conferido mesmo que ainda
# nao exista
VERBO_DE_ENVIO = re.compile(r'(?<![\w-])(?:curl|wget|scp|sftp|ftp|rsync|rclone|gsutil|nc|ncat|bitsadmin|certutil|'
                            r'invoke-webrequest|iwr|invoke-restmethod|irm|start-bitstransfer)(?:\.exe)?(?![\w-])',
                            re.IGNORECASE)
# revisao do P1: qualquer comando do motor (python -m vapt ...), sozinho, passa pela regra do job: e o motor que
# decide o que sai do job (7.6). O interpretador tem nome de python ou e o do interpretador.json
# leva 4: aceita as opcoes do interpretador sem argumento antes de -m (a forma das skills e "PY" -I -B -m vapt)
OPCOES_DO_INTERPRETADOR = r'(?:\s+-[IBEsSuOPq]+)*'
MOTOR_GERAL = re.compile(r'^\s*(?:&\s*)?(?P<py>"[^"]+"|\'[^\']+\'|[^\s"\']+)' + OPCOES_DO_INTERPRETADOR +
                         r'\s+-m\s+vapt(?=\s|$)', re.IGNORECASE)
NOME_DE_PYTHON = re.compile(r'(?:pythonw?[\d.]*|py)(?:\.exe)?', re.IGNORECASE)
# os comandos do motor que recebem PSD ou fonte no argumento: o motor le o arquivo no processo filho isolado (7.6)
COMANDO_DO_MOTOR = re.compile(r'^\s*(?:&\s*)?(?P<py>"[^"]+"|\'[^\']+\'|[^\s"\']+)' + OPCOES_DO_INTERPRETADOR +
                              r'\s+-m\s+vapt'
                              r'(?:\s+--?[\w-]+(?:[ =](?!job\b)[^\s|;&<>]+)?)*\s+job\s+'
                              r'(?:criar|trocar-entrada|remover-entrada)(?=\s|$)', re.IGNORECASE)
NOME_INTERPRETADOR = 'interpretador.json'
# a busca de cima para baixo por um job ou pela biblioteca: limitada, para o gancho responder rapido
BUSCA_PROFUNDIDADE = 4
BUSCA_LIMITE = 4000
# as pastas ocultas entram (revisao do P1: um job em .cache/ escapava do grep -r); a busca e em largura, o raso primeiro
PASTAS_PULADAS = ('node_modules', '__pycache__', 'site-packages', '.git')
# caminhos conferidos por entrada de ferramenta que sobe arquivo (texto longo nao trava o gancho)
LIMITE_DE_CANDIDATOS = 500


# ------------------------------------------------------------------ escritos do motor em sugestoes/ (M7c, S3)
# o que so o motor grava em sugestoes/: os dois pacotes, a pasta das miniaturas e as sugestoes conferidas. O Claude
# escreve so sugestoes.json e mapeamento-specs.json
NOMES_DO_MOTOR_EM_SUGESTOES = ('pacote-modelo.json', 'pacote-specs.json', 'sugestoes-validadas.json')
PASTA_DE_SUGESTOES = 'sugestoes'
PASTA_DE_MINIATURAS = 'miniaturas'
# verbos do terminal: o destino e o ultimo argumento (ou o de -t, -Destination), ou todo argumento e gravado
VERBOS_DESTINO_NO_FIM = ('cp', 'copy', 'mv', 'move', 'copy-item', 'cpi', 'move-item', 'mi', 'rename-item', 'rni', 'ren',
                         'rename', 'robocopy', 'xcopy', 'install', 'rsync', 'scp', 'ditto')
# revisao do S3: fsutil (fsutil hardlink create) e link entram; a ligacao fisica a um escrito do motor deixa o Claude
# gravar nele por outro nome
VERBOS_QUE_GRAVAM = ('tee', 'tee-object', 'set-content', 'sc', 'out-file', 'add-content', 'ac', 'new-item', 'ni',
                     'touch', 'mkdir', 'md', 'truncate', 'clear-content', 'clc', 'ln', 'mklink', 'dd', 'export-csv',
                     'link', 'fsutil')
VERBOS_DE_PASTA = ('cd', 'chdir', 'pushd', 'set-location', 'sl')
VERBOS_QUE_DESFAZEM_PASTA = ('popd', 'pop-location')
OPCOES_DE_DESTINO = ('-t', '--target-directory', '-destination', '-dest', '-newname')
# revisao do S3: a copia que liga em vez de copiar (cp -l, cp -s, cp -al, --link, --symbolic-link) confere todo argumento
OPCAO_DE_LIGACAO = re.compile(r'^(?:-[a-zA-Z]*[ls][a-zA-Z]*|--link|--symbolic-link)$')
VERBOS_QUE_LIGAM_COM_OPCAO = ('cp',)
# revisao do S3: o comando dentro de outro (bash -c, cmd /c, powershell -Command, Start-Process, xargs) e conferido de
# novo, na mesma pasta. O que vem depois da opcao do embrulho e o comando; sem ela, os argumentos sem as opcoes
VERBOS_QUE_EMBRULHAM = ('bash', 'sh', 'zsh', 'dash', 'ksh', 'fish', 'busybox', 'cmd', 'powershell', 'pwsh', 'wsl',
                        'start', 'call', 'xargs', 'start-process', 'saps', 'invoke-expression', 'iex', 'nice',
                        'nohup', 'runas', 'parallel')
OPCOES_DO_EMBRULHO = ('-c', '/c', '/k', '/r', '-command', '-commandwithargs')
PROFUNDIDADE_DO_EMBRULHO = 4  # numero-neutro: so limita a conferencia de comando dentro de comando
# revisao do S3: a palavra do shell cola os pedacos entre aspas ao resto (sugestoes-"validadas".json e uma palavra so)
PALAVRA_DO_SHELL = re.compile(r'(?:"[^"]*"|\'[^\']*\'|[^\s"\'])+')
REDIRECAO = re.compile(r'(?:^|[^<>\d])\d?\*?>>?\|?\s*((?:"[^"]*"|\'[^\']*\'|[^\s|;&<>"\'])+)')
SO_A_REDIRECAO = re.compile(r'\d?\*?>>?\|?\s*(?:"[^"]*"|\'[^\']*\'|[^\s|;&<>"\'])+')
SEPARADOR_DE_COMANDO = re.compile(r'\|\|?|&&|;|\n|(?<![>\d])&(?!\d)')
# revisao do S3: o nome que o shell monta na hora (variavel, substituicao de comando, curinga); na pasta do cd, chaves
NOME_MONTADO = re.compile(r'[$%`*?\[]')
PASTA_MONTADA = re.compile(r'[$%`*?\[{]')
# revisao de 25/11/2026: no codigo que grava, so a expansao do shell (variavel, substituicao, %VAR% do cmd) deixa o nome
# incerto em qualquer pasta; o curinga (* ? [) do codigo conta quando pode alcancar um escrito do motor. Desde
# 30/11/2026, o nome incerto e saida territorial (so nega com evidencia de territorio); o curinga que alcanca um escrito
# do motor e global
NOME_MONTADO_PELO_SHELL = re.compile(r'[$`]|%\w+%')
CURINGA = re.compile(r'[*?\[]')
SO_CURINGA = re.compile(r'[*?]+')
MUDA_DE_PASTA = re.compile(r'chdir|Set-Location|Push-Location|(?<![\w-])(?:cd|pushd|sl)(?![\w-])', re.IGNORECASE)
# a variavel atribuida no comeco do comando: Bash (NOME=valor, export NOME=valor) e PowerShell ($NOME = "valor"), com
# valor literal (sem $, crase nem barra invertida), seguida de ;, && ou quebra de linha
ATRIBUICAO_NO_COMECO = re.compile(
    r'\s*(?:(?:export|declare|local|readonly)\s+)?(?P<b>[A-Za-z_]\w*)='
    r'(?P<vb>"[^"$`\\\n]*"|\'[^\'\n]*\'|[^\s;&|$`"\'\\<>()]+)'
    r'|\s*\$(?P<p>[A-Za-z_]\w*)\s*=\s*(?P<vp>"[^"$`\n]*"|\'[^\'\n]*\')')
FIM_DA_ATRIBUICAO = re.compile(r'[ \t]*(?:;|&&|\n)')
USO_DE_VARIAVEL = re.compile(r'\$\{([A-Za-z_]\w*)\}|\$([A-Za-z_]\w*)')
LIMITE_DAS_CHAVES = 64  # numero-neutro: so limita a expansao de chaves que o gancho confere
# codigo que grava arquivo (Python, PowerShell, Node): nega com um caminho protegido em qualquer ponto do comando
CODIGO_QUE_GRAVA = re.compile(r'write_text|write_bytes|WriteAll\w*|AppendAll\w*|'
                              r'\bFile\s*\]?\s*::\s*(?:Create|Open\w*|Copy|Move|Replace)|'
                              r'\bos\s*\.\s*(?:replace|rename|renames|link|symlink|makedirs|mkdir|open)\b|shutil\s*\.|'
                              r'\.\s*(?:touch|mkdir|hardlink_to|symlink_to)\s*\(|\)\s*\.\s*(?:rename|replace)\s*\(|'
                              r'open\s*\([^)]*[\'"][rbt]*[wax][rbt+]*[\'"]|'
                              r'\b(?:writeFile|appendFile|copyFile|writeFileSync|appendFileSync|copyFileSync)\b|'
                              r'\bgravar\w*\s*\(',
                              re.IGNORECASE)
# o codigo do motor que grava esses arquivos (os modulos e as funcoes que gravam): o Claude roda so a linha de comando
# (sugestao pacote, sugestao importar)
CODIGO_DE_SUGESTOES = re.compile(
    r'vapt[\s\'")\]]*\.\s*sugestao\s*\.\s*(?:importar|pacote|miniaturas|specs)(?![\w-])|'
    r'from\s+vapt\s*\.\s*sugestao\s+import\s+[^\n;]*\b(?:importar|pacote|miniaturas|specs)\b|'
    r'(?:fromlist|getattr|import_module|__import__|find_spec|run_module|sys\s*\.\s*modules)[^\n;]*?'
    r'[\'"]\.?sugestao\.(?:importar|pacote|miniaturas|specs)[\'"]|'
    r'\b(?:gravar_pacote|refazer_pacotes?|gravar_miniaturas|gravar_validadas|apagar_escritos_do_claude)\b',
    re.IGNORECASE)
# revisao do S3: o nome do modulo ou da funcao montado em pedacos ('vapt.sug' + 'estao', '_'.join([...])). Com
# importacao dinamica no comando, o texto e conferido em minusculas, so com letras e algarismos
IMPORTACAO_DINAMICA = re.compile(r'import_module|__import__|importlib|runpy|run_module|run_path|find_spec|spec_from|'
                                 r'SourceFileLoader|pkgutil|zipimport|sys\s*\.\s*modules|getattr|__dict__|'
                                 r'\b(?:exec|eval|compile|globals|vars)\s*\(', re.IGNORECASE)
CODIGO_DE_SUGESTOES_ACHATADO = re.compile(r'sugestao(?:importar|pacote|miniaturas|specs)|gravarpacote|'
                                          r'refazerpacotes?|gravarminiaturas|gravarvalidadas|apagarescritosdoclaude')
# a linha de comando do motor e o pytest nao rodam codigo escrito no comando: saem do texto antes da conferencia
CHAMADA_DO_MOTOR_OU_DO_TESTE = re.compile(r'-m\s+(?:vapt|pytest)\b[^\n|;&]*', re.IGNORECASE)
# revisao do S3: comando so de busca e leitura nao roda codigo; o nome da funcao nele e busca no fonte
VERBOS_SO_DE_LEITURA = ('grep', 'egrep', 'fgrep', 'rg', 'ag', 'ack', 'findstr', 'select-string', 'sls', 'git', 'cat',
                        'type', 'get-content', 'gc', 'head', 'tail', 'less', 'more', 'ls', 'dir', 'get-childitem',
                        'gci', 'wc', 'sort', 'uniq', 'diff', 'fc', 'pwd', 'which', 'where', 'get-command', 'gcm')


def _partes_do_caminho(caminho):
    """Os segmentos do caminho em minusculas, sem o ponto e o espaco do fim (o Windows os tira) e sem o fluxo
    alternativo do NTFS (nome:fluxo)."""
    partes = [p for p in re.split(r'[\\/]', caminho) if p]
    saida = []
    for i, p in enumerate(partes):
        if i > 0 or not re.match(r'^[A-Za-z]:$', p):
            p = p.split(':')[0]
        saida.append(p.rstrip(' .').lower())
    return saida


def _escrito_do_motor(caminho):
    """True se o caminho absoluto e um arquivo que so o motor grava em sugestoes/ (ou a pasta das miniaturas)."""
    partes = _partes_do_caminho(caminho)
    for i in range(len(partes) - 1):
        if partes[i] != PASTA_DE_SUGESTOES:
            continue
        if partes[i + 1] == PASTA_DE_MINIATURAS:
            return True
        if partes[i + 1] in NOMES_DO_MOTOR_EM_SUGESTOES and i + 1 == len(partes) - 1:
            return True
    return False


def _desaspar(palavra):
    """A palavra como o shell a entrega: sem as aspas (inclusive as do meio) e sem o escape do PowerShell (`)."""
    pedacos = [next(g for g in m.groups() if g is not None)
               for m in re.finditer(r'"([^"]*)"|\'([^\']*)\'|([^"\']+)', palavra)]
    return re.sub(r'`(.)', r'\1', ''.join(pedacos))


def _chaves(palavra):
    """As palavras que a expansao de chaves da Bash produz ({a,b}), ate LIMITE_DAS_CHAVES."""
    m = re.search(r'\{([^{}]*,[^{}]*)\}', palavra)
    if not m:
        return [palavra]
    saida = []
    for parte in m.group(1).split(','):
        for e in _chaves(palavra[:m.start()] + parte + palavra[m.end():]):
            saida.append(e)
            if len(saida) >= LIMITE_DAS_CHAVES:
                return saida
    return saida


def _segmentos(comando):
    """Os comandos encadeados (|, ||, &&, ;, &, quebra de linha), sem partir o que esta entre aspas."""
    partes, atual, aspa, i = [], [], None, 0
    while i < len(comando):
        ch = comando[i]
        if aspa:
            aspa = None if ch == aspa else aspa
        elif ch in '"\'':
            aspa = ch
        else:
            m = SEPARADOR_DE_COMANDO.match(comando, i)
            if m and m.end() > i:
                partes.append(''.join(atual))
                atual = []
                i = m.end()
                continue
        atual.append(ch)
        i += 1
    partes.append(''.join(atual))
    return partes


def _cita_escrito_do_motor(comando):
    """True se o comando cita, de qualquer jeito, um dos arquivos do motor ou a pasta das miniaturas."""
    for t in (re.sub('[\'"^`]', '', comando), re.sub('[\'"^`\\\\]', '', comando)):
        t = t.lower().replace('\\', '/')
        if any(n in t for n in NOMES_DO_MOTOR_EM_SUGESTOES) or 'sugestoes/miniaturas' in t:
            return True
    return False


def _pasta_e_de_sugestoes(pasta):
    return any(PASTA_DE_SUGESTOES in _partes_do_caminho(p) for p in (pasta, _real(pasta)))


def _variaveis_literais(comando):
    """{nome: valor} das variaveis atribuidas uma vez so, com valor literal, no comeco do comando. A variavel que volta
    a aparecer no resto do comando sem ser uso ($NOME, ${NOME}), como nova atribuicao, read, for, -v ou Set-Variable,
    fica de fora (incerta). O nome e conferido sem caixa: o PowerShell nao distingue."""
    vistas, pos = {}, 0
    while True:
        m = ATRIBUICAO_NO_COMECO.match(comando, pos)
        fim = FIM_DA_ATRIBUICAO.match(comando, m.end()) if m else None
        if not fim:
            break
        nome = (m.group('b') or m.group('p')).lower()
        valor = m.group('vb') if m.group('b') else m.group('vp')
        if valor[:1] in ('"', "'"):
            valor = valor[1:-1]
        vistas[nome] = None if nome in vistas else valor
        pos = fim.end()
    resto = comando[pos:]
    saida = {}
    for nome, valor in vistas.items():
        if valor is None or NOME_MONTADO_PELO_SHELL.search(valor):
            continue
        n = re.escape(nome)
        if re.search(r'(?<![\w$])(?<!\$\{)' + n + r'(?![\w])', resto, re.IGNORECASE):
            continue
        if re.search(r'\$\{?' + n + r'\}?\s*(?:[-+*/%]?=(?!=)|\+\+|--)', resto, re.IGNORECASE):
            continue
        saida[nome] = valor
    return saida


def _expandir_variaveis(palavra, variaveis):
    """A palavra com as variaveis resolvidas trocadas pelo valor; as outras ficam como estao (e seguem incertas)."""
    if not variaveis or '$' not in palavra:
        return palavra
    return USO_DE_VARIAVEL.sub(
        lambda m: variaveis.get((m.group(1) or m.group(2)).lower(), m.group(0)), palavra)


def _curinga_alcanca_o_motor(caminho, muda_de_pasta):
    """True se algum segmento com curinga pode casar com um escrito do motor (pacote-m*.json, miniatura?). O segmento
    so de curinga (*, ?) conta quando o comando muda de pasta; sem isso, ele cai no cwd e a conferencia do curinga em
    _protegido ja o expande."""
    alvos = NOMES_DO_MOTOR_EM_SUGESTOES + (PASTA_DE_MINIATURAS,)
    for parte in _partes_do_caminho(caminho):
        if not CURINGA.search(parte):
            continue
        if SO_CURINGA.fullmatch(parte) and not muda_de_pasta:
            continue
        if any(fnmatch.fnmatchcase(a, parte) for a in alvos):
            return True
    return False


def _protegido(caminho, cwd, pelo_nome=False, cita=False, codigo=False, muda_de_pasta=False):
    """True se a palavra do shell, como destino de escrita, cai num escrito do motor em sugestoes/: pelo nome pedido,
    pelo alvo real (ligacao simbolica de nome inocente) e pelo curinga que se expande para ele.

    Revisao do S3: a palavra chega crua; as chaves se expandem, as aspas do meio e o escape do PowerShell saem, e o
    escape da Bash (\\) e tirado numa segunda leitura. O nome montado na hora (variavel, substituicao de comando,
    curinga) conta quando a parte fixa dele cai numa pasta sugestoes, quando o comando cita um dos arquivos do motor
    (cita) ou quando a pasta e incerta (pelo_nome). pelo_nome: o nome sozinho de um dos arquivos do motor conta em
    qualquer pasta (cd que o gancho nao acompanha, codigo que muda de pasta).

    Revisao de 25/11/2026: codigo=True (palavra do comando com codigo que grava): o nome com curinga e sem expansao do
    shell conta so quando o curinga pode alcancar um escrito do motor, quando o comando cita um deles ou quando a pasta
    e a sugestoes; o nome com variavel, substituicao ou %VAR% segue contando em qualquer pasta."""
    bruto = caminho.strip()
    if not bruto:
        return False
    for expandido in _chaves(bruto):
        limpo = _desaspar(expandido).strip()
        if not limpo or limpo.startswith('-') or re.match(r'^/[A-Za-z?]{1,2}(?::.*)?$', limpo):
            continue
        montado = bool(NOME_MONTADO.search(expandido))
        so_do_codigo = codigo and montado and not NOME_MONTADO_PELO_SHELL.search(expandido)
        for c in {limpo, limpo.replace('\\', '')} if '\\' in limpo else {limpo}:
            if pelo_nome:
                partes = _partes_do_caminho(c)
                # global: o nome de um escrito do motor, citado
                if partes and partes[-1] in NOMES_DO_MOTOR_EM_SUGESTOES:
                    return True
            try:
                alvo = _absoluto(c, cwd)
            except (OSError, ValueError):
                continue
            # global: o caminho cita sugestoes/<escrito do motor> ou sugestoes/miniaturas (ou a ligacao cai nele)
            if _escrito_do_motor(alvo) or _escrito_do_motor(_real(alvo)):
                return True
            if montado:
                fixo = NOME_MONTADO.split(c)[0]
                corte = max(fixo.rfind('/'), fixo.rfind('\\'))
                try:
                    pasta = _absoluto(fixo[:corte + 1] if corte >= 0 else '.', cwd)
                except (OSError, ValueError):
                    # territorial: a pasta fixa do nome montado nao se resolve (duvida)
                    if _territorial():
                        return True
                    continue
                if so_do_codigo:
                    # global: o comando cita um escrito do motor, ou o curinga pode alcanca-lo; territorial: a pasta
                    # sugestoes de nome comum
                    if cita or _curinga_alcanca_o_motor(c, muda_de_pasta) or \
                            (_pasta_e_de_sugestoes(pasta) and _territorial()):
                        return True
                # global: o comando cita um escrito do motor, ou, com a pasta incerta, o curinga pode alcanca-lo
                # (quarta rodada: equivale a citar o nome); territorial: o resto do nome incerto (variavel, cd que o
                # gancho nao acompanha) e a pasta sugestoes de nome comum
                elif cita or (pelo_nome and (_territorial() or _curinga_alcanca_o_motor(c, True))) or \
                        (_pasta_e_de_sugestoes(pasta) and _territorial()):
                    return True
            # global: o curinga que, pelo que existe, se expande para um escrito do motor
            if _sem_curinga(alvo) != alvo:
                vistos = 0
                try:
                    for achado in glob.iglob(alvo):
                        vistos += 1
                        if vistos > LIMITE_DO_CURINGA:
                            return False
                        if _escrito_do_motor(achado) or _escrito_do_motor(_real(achado)):
                            return True
                except (OSError, ValueError, re.error):
                    return False
    return False


def decidir_escrito_do_motor_por_arquivo(caminho, cwd):
    """'deny' quando uma ferramenta de arquivo grava o que so o motor grava em sugestoes/ (M7c, S3)."""
    if not caminho.strip():
        return None
    alvo = _absoluto(caminho, cwd)
    # global: o caminho cita sugestoes/<escrito do motor> ou sugestoes/miniaturas (ou a ligacao cai nele)
    return 'deny' if _escrito_do_motor(alvo) or _escrito_do_motor(_real(alvo)) else None


def _palavras(segmento):
    """As palavras do segmento como o shell as entrega (sem aspas)."""
    return [_desaspar(p) for p in PALAVRA_DO_SHELL.findall(segmento)]


def _verbo(palavras):
    """(indice, verbo em minusculas sem pasta e sem .exe) do comando do segmento."""
    for i, p in enumerate(palavras):
        nome = re.split(r'[\\/]', p.strip('&('))[-1].lower()
        if nome in ('', 'sudo', 'env', 'command', 'builtin', 'exec', 'time', 'nohup'):
            continue
        return i, re.sub(r'\.exe$', '', nome)
    return None, ''


def _opcao(p):
    return p.startswith('-') or bool(re.match(r'^/[A-Za-z?]{1,2}(?::.*)?$', p))


def _comando_embrulhado(args):
    """O comando que vai dentro do embrulho: o que vem depois de -c, /c ou -Command; sem a opcao, os argumentos sem as
    opcoes (Start-Process cmd -ArgumentList '/c ...', xargs -I{} cp ...)."""
    for k, a in enumerate(args):
        if a.lower() in OPCOES_DO_EMBRULHO:
            return ' '.join(args[k + 1:])
    return ' '.join(a for a in args if not a.startswith('-'))


def _roda_codigo(comando):
    """True se algum comando encadeado nao e so de busca ou leitura (grep, rg, git, cat, Select-String)."""
    for segmento in _segmentos(comando):
        i, verbo = _verbo(_palavras(segmento))
        if i is not None and verbo not in VERBOS_SO_DE_LEITURA:
            return True
    return False


def _codigo_do_motor_que_grava(comando):
    """True quando o comando roda o codigo do motor que grava em sugestoes/: o modulo ou a funcao pelo nome, ou montado
    em pedacos junto com importacao dinamica (revisao do S3). A linha de comando do motor e o pytest saem do texto
    antes; busca no fonte nao roda codigo e segue."""
    if not _roda_codigo(comando):
        return False
    texto = CHAMADA_DO_MOTOR_OU_DO_TESTE.sub(' ', comando)
    for c in (texto, normalizar(texto)):
        if CODIGO_DE_SUGESTOES.search(c):
            return True
    if IMPORTACAO_DINAMICA.search(texto):
        return bool(CODIGO_DE_SUGESTOES_ACHATADO.search(re.sub(r'[^a-z0-9]', '', texto.lower())))
    return False


def decidir_escrito_do_motor_por_comando(comando, cwd, _profundidade=0, _incerta=None, _cita=None):
    """'deny' quando um comando da Bash, da PowerShell ou da Monitor grava o que so o motor grava em sugestoes/ (M7c,
    S3): redirecao, o destino de copia, movimento, troca de nome ou ligacao, os verbos que gravam o argumento (tee,
    Set-Content, Out-File, New-Item, touch, mkdir, sed -i, fsutil, link, cp -l), o codigo que grava arquivo com o
    caminho no comando e o codigo do motor que grava esses arquivos. O cd feito antes no mesmo comando muda a pasta dos
    caminhos relativos; o cd que o gancho nao acompanha (variavel, curinga, popd) deixa a pasta incerta, e o nome
    sozinho de um dos arquivos do motor passa a contar. O comando dentro de outro (bash -c, cmd /c) e conferido de
    novo. Ler e copiar dali para fora seguem."""
    # as saidas abaixo tem a categoria de _protegido; a do codigo do motor e a do embrulho fundo sao globais
    if _profundidade == 0:
        # global: o codigo do motor que grava em sugestoes/
        if _codigo_do_motor_que_grava(comando):
            return 'deny'
        if CODIGO_QUE_GRAVA.search(comando):
            variaveis = _variaveis_literais(comando)
            muda = bool(MUDA_DE_PASTA.search(comando))
            cita_motor = _cita_escrito_do_motor(comando)
            for c in candidatos(comando)[:LIMITE_DE_CANDIDATOS]:
                if _protegido(_expandir_variaveis(c, variaveis), cwd, pelo_nome=True, cita=cita_motor, codigo=True,
                              muda_de_pasta=muda):
                    return 'deny'
    cita = _cita_escrito_do_motor(comando) if _cita is None else _cita
    incerta = (not cwd) if _incerta is None else _incerta
    pasta = cwd
    for segmento in _segmentos(comando):
        for m in REDIRECAO.finditer(segmento):
            if _protegido(m.group(1), pasta, incerta, cita):
                return 'deny'
        cruas = PALAVRA_DO_SHELL.findall(SO_A_REDIRECAO.sub(' ', segmento))
        palavras = [_desaspar(p) for p in cruas]
        i, verbo = _verbo(palavras)
        if i is None:
            continue
        args, crus = palavras[i + 1:], cruas[i + 1:]
        livres = [c for a, c in zip(args, crus) if not _opcao(a)]
        if verbo in VERBOS_DE_PASTA:
            if not livres:
                pasta = os.path.expanduser('~')
            elif PASTA_MONTADA.search(livres[0]) or _desaspar(livres[0]) == '-':
                incerta = True
            else:
                pasta = _absoluto(_desaspar(livres[0]), pasta)
            continue
        if verbo in VERBOS_QUE_DESFAZEM_PASTA:
            incerta = True
            continue
        if verbo in VERBOS_QUE_EMBRULHAM:
            dentro = _comando_embrulhado(args)
            if _profundidade >= PROFUNDIDADE_DO_EMBRULHO:
                # global: o comando embrulhado fundo cita um escrito do motor
                if _cita_escrito_do_motor(dentro):
                    return 'deny'
            elif dentro and decidir_escrito_do_motor_por_comando(dentro, pasta, _profundidade + 1, incerta,
                                                                cita) == 'deny':
                return 'deny'
            continue
        liga = verbo in VERBOS_QUE_LIGAM_COM_OPCAO and any(OPCAO_DE_LIGACAO.match(a) for a in args)
        if liga or verbo in VERBOS_QUE_GRAVAM or (verbo == 'sed' and any(re.match(r'^-\w*i', a) for a in args)):
            if any(_protegido(c, pasta, incerta, cita) for c in livres):
                return 'deny'
            continue
        if verbo in VERBOS_DESTINO_NO_FIM and livres:
            destinos = [crus[k + 1] for k, a in enumerate(args[:-1]) if a.lower() in OPCOES_DE_DESTINO]
            destinos = destinos or [livres[-1]]
            fontes = [c for c in livres if c not in destinos]
            for d in destinos:
                if _protegido(d, pasta, incerta, cita):
                    return 'deny'
                d_limpo = _desaspar(d)
                d_abs = _absoluto(d_limpo, pasta)
                if os.path.isdir(d_abs) or d_limpo.endswith(('/', '\\')):
                    for f in fontes:
                        nome = re.split(r'[\\/]', _desaspar(f).rstrip('/\\'))[-1]
                        if nome and _protegido(os.path.join(d_abs, nome), pasta):
                            return 'deny'
    return None


def _absoluto(caminho, cwd):
    """O caminho como o sistema o abre: barras normalizadas, file:// e /c/ do Git Bash viram caminho do Windows,
    relativo ao cwd do evento."""
    c = caminho.strip().strip('\'"').replace('\\', '/')
    if c.lower().startswith('file:///'):
        c = c[8:] if re.match(r'^[A-Za-z]:/', c[8:]) else c[7:]
    elif c.lower().startswith('file://'):
        c = c[7:]
    if os.name == 'nt':
        m = re.match(r'^/([A-Za-z])/(.*)$', c)
        if m:
            c = '%s:/%s' % (m.group(1).upper(), m.group(2))
    c = os.path.expanduser(c)
    if not (os.path.isabs(c) or re.match(r'^[A-Za-z]:/', c)):
        c = os.path.join(cwd or os.getcwd(), c)
    return os.path.normpath(c)


def _sem_curinga(caminho):
    """A parte do caminho antes do primeiro segmento com curinga."""
    partes = re.split(r'[\\/]', caminho)
    fixas = []
    for p in partes:
        if re.search(r'[*?\[{]', p):
            break
        fixas.append(p)
    base = os.sep.join(fixas)
    if re.match(r'^[A-Za-z]:$', base):
        base += os.sep
    return base or os.sep


def _real(caminho):
    try:
        return os.path.realpath(caminho)
    except (OSError, ValueError):
        return caminho


def pasta_do_job(caminho):
    """A pasta do job que contem o caminho: sobe ate achar um estado.json; None fora de um job."""
    d = caminho
    while True:
        try:
            if os.path.isfile(os.path.join(d, ESTADO_DO_JOB)):
                return d
        except (OSError, ValueError):
            pass
        pai = os.path.dirname(d)
        if not pai or pai == d:
            return None
        d = pai


def _relativo(caminho, job):
    try:
        rel = os.path.relpath(caminho, job).replace('\\', '/')
    except ValueError:
        return None
    return '' if rel == '.' else rel


def _rel_permitido(rel):
    r = rel.lower()
    return r in PERMITIDOS_NO_JOB or r.startswith(PASTA_PERMITIDA_NO_JOB + '/')


def _tem_marcas(caminho):
    # revisao do M2: sem o ponto e o espaco do fim do segmento, que o Windows tira ao abrir (marcas. e marcas)
    return any(p.rstrip(' .').lower() == PASTA_DE_MARCAS for p in re.split(r'[\\/]', caminho))


def _contem_pasta_negada(raiz):
    """Busca limitada de cima para baixo: True se ha um job (estado.json) ou a biblioteca de marcas abaixo da raiz."""
    pilha, vistos = [(raiz, 0)], 0
    while pilha:
        d, nivel = pilha.pop(0)
        try:
            with os.scandir(d) as it:
                entradas = list(it)
        except (OSError, ValueError):
            continue
        for e in entradas:
            vistos += 1
            if vistos > BUSCA_LIMITE:
                return False
            nome = e.name.lower()
            try:
                if nome == ESTADO_DO_JOB and e.is_file():
                    return True
                if e.is_dir(follow_symlinks=False):
                    if nome == PASTA_DE_MARCAS:
                        return True
                    if nivel + 1 < BUSCA_PROFUNDIDADE and nome not in PASTAS_PULADAS:
                        pilha.append((e.path, nivel + 1))
            except OSError:
                continue
    return False


def _sugestoes_com_arquivo_negado(pasta, job):
    """True se ha, abaixo da pasta (dentro de sugestoes/), um arquivo fora da lista permitida (o de segredos)."""
    for raiz, _pastas, arquivos in os.walk(pasta):
        for nome in arquivos:
            p = os.path.join(raiz, nome)
            rel = _relativo(p, job)
            if rel is None or not _rel_permitido(rel) or _ligado(p):
                return True
    return False


def _ligado(caminho):
    """True se o arquivo tem mais de um nome (ligacao fisica): na lista permitida, pode ser o PSD ou a fonte do job com
    outro nome (revisao do P1). O realpath nao desfaz ligacao fisica."""
    try:
        return os.path.isfile(caminho) and os.stat(caminho).st_nlink > 1
    except (OSError, ValueError):
        return False


def _negado_pelo_nome(caminho):
    ultimo = re.split(r'[\\/]', caminho)[-1]
    return bool(EXTENSAO_NEGADA.search(ultimo)) or _tem_marcas(caminho)


def decidir_caminho(caminho, cwd, busca=None, recursiva=False):
    """'deny' ou None para um caminho pedido. busca None: ler o caminho; 'nomes': listar (Glob); 'conteudo': buscar
    no conteudo (Grep, grep -r, rg). recursiva: a busca desce nas pastas, e a pasta que contem um job ou a biblioteca de
    marcas e negada.

    Revisao de 30/11/2026: toda saida que nega aqui e territorial (extensao de PSD e de fonte, marcas, a pasta que
    contem um job e a leitura do job): na passada que so pesa as globais, a funcao devolve None."""
    if not _territorial():
        return None
    alvo = _absoluto(caminho, cwd)
    if _negado_pelo_nome(alvo):
        return 'deny'
    base = _sem_curinga(alvo)
    com_curinga = base != alvo
    real = _real(base)
    # revisao do P1: a ligacao simbolica (ou o nome curto 8.3) de nome inocente e conferida pelo alvo real
    if _negado_pelo_nome(real):
        return 'deny'
    job = pasta_do_job(real)
    if job is None:
        if busca and recursiva and os.path.isdir(real) and _contem_pasta_negada(real):
            return 'deny'
        return None
    rel = _relativo(real, job)
    if rel is None:
        return 'deny'
    if busca == 'conteudo' and os.path.isfile(real):
        busca = None
    if busca is None:
        if com_curinga:
            return None if rel.lower() == PASTA_PERMITIDA_NO_JOB or _rel_permitido(rel) else 'deny'
        return None if _rel_permitido(rel) and not _ligado(real) else 'deny'
    if rel.lower() == RAIZ_DE_BUSCA_NO_JOB or rel.lower().startswith(RAIZ_DE_BUSCA_NO_JOB + '/'):
        if busca == 'nomes':
            return None
        return 'deny' if os.path.isdir(real) and _sugestoes_com_arquivo_negado(real, job) else None
    return 'deny'


def _parece_caminho(texto, cwd, pela_existencia=True):
    """True se o texto pode ser caminho: tem barra, curinga, letra de unidade, til ou extensao negada, ou (com
    pela_existencia) existe relativo ao cwd."""
    t = texto.strip()
    if not t or t[0] in '-$%' or re.search(r'[\'"<>|\n]', t) or len(t) > 1000:
        return False
    if '://' in t and not t.lower().startswith('file://'):
        return False
    if re.match(r'^/[A-Za-z?]{1,2}(?::.*)?$', t):  # opcao do cmd (/s, /i, /c:x)
        return False
    if re.search(r'[\\/*?]', t) or re.match(r'^[A-Za-z]:', t) or EXTENSAO_NEGADA.search(t) or t.startswith('~'):
        return True
    if not pela_existencia:
        return False
    try:
        return os.path.exists(os.path.join(cwd or os.getcwd(), t))
    except (OSError, ValueError):
        return False


def candidatos(texto):
    """Os pedacos do texto que podem ser caminho: o que esta entre aspas e as palavras soltas."""
    achados = []
    citados = []
    for padrao in (r"'([^'\n]*)'", r'"([^"\n]*)"'):
        citados += [m.group(1) for m in re.finditer(padrao, texto)]
    achados += citados
    sem_aspas = re.sub(r"'[^'\n]*'|\"[^\"\n]*\"", ' ', texto)
    # revisao do P1: o que esta entre aspas tambem e partido em palavras ("$(<arquivo)", bash -c "cat arquivo"), e o
    # @ do curl (-F f=@arquivo, --data-binary @arquivo) sai da frente
    for parte in [sem_aspas] + citados:
        for t in re.split(r'[\s|;&<>(),=]+', parte):
            t = t.strip('{}[]`^').lstrip('@$')
            if t:
                achados.append(t)
    return [re.sub(r'^-\w+:(?!/)', '', a) for a in achados if a]


def _interpretador():
    dados = os.environ.get('CLAUDE_PLUGIN_DATA')
    if not dados:
        return None
    try:
        with open(os.path.join(dados, NOME_INTERPRETADOR), 'rb') as f:
            py = json.loads(f.read().decode('utf-8')).get('python')
    except (OSError, ValueError, AttributeError):
        return None
    return py if isinstance(py, str) and py else None


def _mesmo_arquivo(a, b):
    return os.path.normcase(os.path.normpath(a.replace('/', os.sep))) == \
        os.path.normcase(os.path.normpath(b.replace('/', os.sep)))


def comando_do_motor(comando):
    """True se o comando e so um job criar, trocar-entrada ou remover-entrada do motor pelo interpretador do
    interpretador.json, sem outro comando encadeado."""
    m = COMANDO_DO_MOTOR.match(comando)
    if not m:
        return False
    pedido = m.group('py').strip('\'"')
    py = _interpretador()
    if py:
        if not _mesmo_arquivo(pedido, py):
            return False
    elif os.environ.get('CLAUDE_PLUGIN_DATA') or not NOME_DE_PYTHON.fullmatch(re.split(r'[\\/]', pedido)[-1]):
        # sem CLAUDE_PLUGIN_DATA no processo do gancho, nao ha como conferir o interpretador: vale um com nome de python,
        # como antes da revisao do P1. Com a pasta de dados e sem um interpretador.json legivel, nada passa
        return False
    resto = comando[m.end('py'):]
    return not re.search(r'[|;&<>\n`]|\$\(', resto)


def motor_geral(comando):
    """True se o comando e so uma chamada do motor (python -m vapt ...), sem outro comando encadeado, pelo
    interpretador do interpretador.json ou por um interpretador com nome de python."""
    m = MOTOR_GERAL.match(comando)
    if not m:
        return False
    py = m.group('py').strip('\'"')
    certo = _interpretador()
    if not (NOME_DE_PYTHON.fullmatch(re.split(r'[\\/]', py)[-1]) or (certo and _mesmo_arquivo(py, certo))):
        return False
    return not re.search(r'[|;&<>\n`]|\$\(', comando[m.end():])


def decidir_leitura_por_comando(comando, cwd):
    """'deny' quando um comando da Bash ou da PowerShell cita um caminho que o Claude nao le.

    Desde a revisao do P1, com qualquer verbo: o gancho nao conhece todos os jeitos de ler (env cat, find -exec, jq,
    [IO.File]::ReadAllText, node -e), de copiar ou ligar (robocopy, mv, tar, ln, New-Item HardLink) nem de subir
    (curl -F @, Invoke-WebRequest -InFile). Todo caminho dentro de um job fora da lista permitida e negado. Fora de um
    job, PSD, fonte e marcas sao negados quando o arquivo existe, ou sempre com um verbo de leitura ou de envio. Com
    copia em arvore ou busca recursiva, a pasta que contem um job ou a biblioteca de marcas e negada. A chamada do
    motor sozinha passa pela regra do job (o motor decide o que sai, 7.6); PSD e fonte no argumento dela so nos tres
    comandos de entrada pelo interpretador do interpretador.json."""
    if comando_do_motor(comando):
        return None
    do_motor = motor_geral(comando)
    if not do_motor and not _territorial():
        # na passada que so pesa as globais, sem o motor nenhuma saida daqui nega (todas vem de decidir_caminho); a
        # volta pelos candidatos so gastaria tempo (quarta rodada)
        return None
    leitura = bool(VERBO_DE_LEITURA.search(comando) or LEITURA_POR_CODIGO.search(comando) or
                   VERBO_DE_ENVIO.search(comando))
    recursiva = bool(BUSCA_RECURSIVA.search(comando) or COPIA_EM_ARVORE.search(comando))
    pasta_citada = False
    pasta_da_busca = None
    for segmento, pasta in _segmentos_com_pasta(comando, cwd):
        if pasta_da_busca is None and BUSCA_RECURSIVA.search(segmento):
            pasta_da_busca = pasta
        for c in candidatos(segmento):
            if not _parece_caminho(c, pasta):
                continue
            alvo = _absoluto(c, pasta)
            base = _sem_curinga(alvo)
            com_curinga = base != alvo
            real = _real(base)
            if do_motor:
                # global: o comando do motor com PSD, fonte ou marcas fora dos tres comandos de entrada. As outras
                # saidas desta funcao vem de decidir_caminho (territoriais)
                if _negado_pelo_nome(alvo) or _negado_pelo_nome(real):
                    return 'deny'
                continue
            e_pasta = os.path.isdir(real)
            pasta_citada = pasta_citada or e_pasta
            no_job = pasta_do_job(real) is not None
            if not (leitura or no_job):
                # sem verbo de leitura e fora de um job: so o arquivo que existe (git diff -- "*.psd" segue)
                if com_curinga or not os.path.lexists(alvo):
                    continue
            busca = 'conteudo' if (e_pasta or com_curinga) and (no_job or recursiva) else None
            if decidir_caminho(c, pasta, busca=busca, recursiva=recursiva) == 'deny':
                return 'deny'
    if not do_motor and recursiva and not pasta_citada and BUSCA_RECURSIVA.search(comando):
        raiz = pasta_da_busca or cwd or os.getcwd()
        return decidir_caminho(raiz, raiz, busca='conteudo', recursiva=True)
    return None


def _segmentos_com_pasta(comando, cwd):
    """Cada comando encadeado com a pasta em que ele roda (revisao de 23/11/2026): o cd literal feito antes no mesmo
    comando (cd, chdir, pushd, Set-Location, sl, Push-Location) muda a pasta dos caminhos relativos dos comandos
    seguintes. O alvo do cd e conferido como caminho no proprio segmento, pela pasta de antes. O cd que o gancho nao
    acompanha (variavel, curinga, chaves, cd -, popd, cd sem argumento) volta a pasta do evento, a conferencia de antes
    desta revisao. Sem isso, "cd <repo> && grep -r x ." era conferido contra o cwd do evento."""
    pasta = cwd
    saida = []
    for segmento in _segmentos(comando):
        saida.append((segmento, pasta))
        cruas = PALAVRA_DO_SHELL.findall(SO_A_REDIRECAO.sub(' ', segmento))
        palavras = [_desaspar(p) for p in cruas]
        i, verbo = _verbo(palavras)
        if i is None:
            continue
        if verbo in VERBOS_QUE_DESFAZEM_PASTA:
            pasta = cwd
            continue
        if verbo not in VERBOS_DE_PASTA + ('push-location',):
            continue
        livres = [c for a, c in zip(palavras[i + 1:], cruas[i + 1:]) if not _opcao(a)]
        if not livres or PASTA_MONTADA.search(livres[0]) or _desaspar(livres[0]) == '-':
            pasta = cwd
            continue
        try:
            pasta = _absoluto(_desaspar(livres[0]), pasta)
        except (OSError, ValueError):
            pasta = cwd
    return saida


def decidir_leitura(ferramenta, entrada, cwd):
    """Read, Glob e Grep pelo que a 7.4 permite."""
    if ferramenta == 'Read':
        caminho = str(entrada.get('file_path') or entrada.get('notebook_path') or '')
        return decidir_caminho(caminho, cwd) if caminho else None
    if ferramenta == 'Glob':
        padrao = str(entrada.get('pattern') or '')
        raiz = str(entrada.get('path') or cwd or os.getcwd())
        alvo = padrao if re.match(r'^(?:[A-Za-z]:)?[\\/]', padrao) else os.path.join(raiz, padrao)
        return decidir_caminho(alvo, cwd, busca='nomes', recursiva='**' in padrao)
    if ferramenta == 'Grep':
        filtro = str(entrada.get('glob') or '')
        # territorial: a extensao negada ou marcas no filtro (as outras saidas vem de decidir_caminho, territoriais)
        if (EXTENSAO_NEGADA.search(filtro) or _tem_marcas(filtro)) and _territorial():
            return 'deny'
        raiz = str(entrada.get('path') or cwd or os.getcwd())
        return decidir_caminho(raiz, cwd, busca='conteudo', recursiva=True)
    return None


def _textos(valor):
    if isinstance(valor, dict):
        for k, v in valor.items():
            yield str(k)
            yield from _textos(v)
    elif isinstance(valor, (list, tuple)):
        for v in valor:
            yield from _textos(v)
    elif valor is not None:
        yield str(valor)


def decidir_envio(entrada, cwd):
    """'deny' quando a ferramenta que sobe arquivo ou age sem o DA cita PSD, fonte, uma pasta do job que o Claude nao
    le ou a biblioteca de marcas.

    Revisao de 30/11/2026: toda saida que nega aqui e territorial (TEXTO_QUE_SOBE, a extensao e os caminhos, por
    decidir_caminho): na passada que so pesa as globais, a funcao devolve None."""
    if not _territorial():
        return None
    texto = _texto_da_entrada(entrada)
    for t in (texto, _caminhos(texto)):
        if EXTENSAO_NEGADA.search(t) or TEXTO_QUE_SOBE.search(t):
            return 'deny'
    # revisao do P1: o root do Artifact (e de qualquer ferramenta que o traga) e mais uma base dos caminhos relativos, e a
    # pasta citada e conferida inteira (uma ferramenta que sobe pasta leva o job junto)
    bases = [cwd]
    root = entrada.get('root')
    if isinstance(root, str) and root.strip():
        bases.append(_absoluto(root, cwd))
    conferidos = 0
    for s in _textos(entrada):
        # revisao de 23/11/2026: o valor inteiro de um campo conta como caminho quando existe ({"folder": "testes"});
        # a palavra solta tirada de um texto livre so com barra, unidade, til, curinga ou extensao negada. Sem isso, o
        # texto "rodar os testes" numa ferramenta do app era negado porque havia uma pasta testes/ com jobs no cwd
        for c, inteiro in [(s, True)] + [(p, False) for p in candidatos(s)]:
            for base in bases:
                if conferidos >= LIMITE_DE_CANDIDATOS:
                    return None
                if not _parece_caminho(c, base, pela_existencia=inteiro):
                    continue
                conferidos += 1
                busca = 'conteudo' if os.path.isdir(_real(_sem_curinga(_absoluto(c, base)))) else None
                if decidir_caminho(c, base, busca=busca, recursiva=True) == 'deny':
                    return 'deny'
    return None


def _caminhos(texto):
    """Barras para /, sem /./, sem // e sem segmento/.. (o Windows resolve o .. pelo texto do caminho)."""
    s = texto.replace('\\', '/')
    while True:
        novo = re.sub(r'(?<=[^/:])/{2,}', '/', re.sub(r'/\.(?=/)', '', s))
        novo = re.sub(r'(^|/)(?!\.\.(?:/|$))[^/\s|;&<>,{}]+/\.\.(?:/|$)', r'\1', novo)
        if novo == s:
            return s
        s = novo


def normalizar(comando):
    """O comando como o shell o le, para o casamento: sem aspas, sem o escape do cmd (^) e do PowerShell (`), e com os
    caminhos normalizados (_caminhos)."""
    return _caminhos(re.sub('[\'"^`]', '', comando))


def decidir_painel(entrada, cwd_da_sessao=None):
    """'deny' sempre (decisoes-v1.md, 160): o comando do painel roda no shell do DA, e o texto dele nao diz o que ele
    faz."""
    return 'deny'


def _texto_da_entrada(entrada):
    try:
        return json.dumps(entrada, ensure_ascii=False)
    except (TypeError, ValueError):
        return str(entrada)


def decidir_navegador(entrada):
    """'deny' quando a ferramenta de navegador ou de rede pede as rotas da tela, mexe no cookie dela ou cita o
    perfil."""
    texto = _texto_da_entrada(entrada)
    for t in (texto, _caminhos(texto)):
        # global: as rotas, o cookie, o perfil e o CSRF da tela (ROTA_DA_TELA de qualquer projeto no loopback fica
        # negada em qualquer lugar, por enquanto: decisao do Duda de 30/11/2026)
        if ROTA_DA_TELA.search(t) or COOKIE_DA_TELA.search(t) or PERFIL_DA_TELA.search(t) or CSRF_DA_TELA.search(t):
            return 'deny'
    return None


def decidir_marca_por_arquivo(caminho, cwd):
    """'deny' quando uma ferramenta de arquivo grava na biblioteca de marcas (M7c, M2): caminho com um segmento marcas,
    pelo nome pedido, relativo ao cwd do evento, e pelo alvo real (ligacao simbolica de nome inocente).

    Revisao de 30/11/2026: as duas saidas sao territoriais (regra de marcas e perfil de marca)."""
    if not caminho.strip() or not _territorial():
        return None
    if ARQUIVOS_DO_DA.search(_caminhos(caminho)) and re.search(r'perfil-marca\.json', caminho, re.IGNORECASE):
        return 'deny'
    alvo = _absoluto(caminho, cwd)
    if _tem_marcas(alvo) or _tem_marcas(_real(alvo)):
        return 'deny'
    return None


def decidir_marca_por_comando(comando, cwd):
    """'deny' quando um comando da Bash, da PowerShell ou da Monitor grava, apaga ou cria pasta na biblioteca de marcas
    (M7c, M2).

    Revisao de 30/11/2026: as tres saidas sao territoriais (regra de marcas e perfil de marca)."""
    if not _territorial():
        return None
    cwd_em_marcas = bool(cwd) and (_tem_marcas(cwd) or _tem_marcas(_real(cwd)))
    escreve_algum = False
    for c in (comando, normalizar(comando)):
        escreve = _escreve(c) or ESCRITA_EM_MARCAS.search(c)
        escreve_algum = escreve_algum or bool(escreve)
        if escreve and (SEGMENTO_MARCAS.search(c) or cwd_em_marcas or re.search(r'perfil-marca\.json\b', c, re.I)):
            return 'deny'
        if (ESCRITA_EM_MARCAS.search(c) or ESCRITA_FORTE.search(c)) and NOME_MARCAS.search(c):
            return 'deny'
    if escreve_algum and _caminho_cai_em_marcas(comando, cwd):
        return 'deny'
    return None


def _caminho_cai_em_marcas(comando, cwd):
    """Revisao do M2: um caminho do comando que, pelo que existe, cai na biblioteca de marcas (o curinga que a expande,
    rm -rf <bib>/marc*, e a ligacao de nome inocente que aponta para ela)."""
    vistos = 0
    for c in candidatos(comando)[:LIMITE_DE_CANDIDATOS]:
        if not _parece_caminho(c, cwd):
            continue
        alvo = _absoluto(c, cwd)
        if _tem_marcas(alvo) or _tem_marcas(_real(alvo)):
            return True
        if _sem_curinga(alvo) == alvo:
            continue
        try:
            achados = glob.iglob(alvo)
            for achado in achados:
                vistos += 1
                if vistos > LIMITE_DO_CURINGA:
                    return False
                if _tem_marcas(achado) or _tem_marcas(_real(achado)):
                    return True
        except (OSError, ValueError, re.error):
            continue
    return False


def _decidir_pelas_regras(evento):
    """('deny', motivo) ou (None, None) pelas regras, sem o filtro do territorio (revisao de 30/11/2026). Na passada
    que so pesa as globais (_SO_AS_GLOBAIS), as saidas territoriais nao negam."""
    ferramenta = evento.get('tool_name') or ''
    entrada = evento.get('tool_input') or {}
    if not isinstance(entrada, dict):
        entrada = {'valor': entrada}
    cwd = evento.get('cwd') or None
    # global: o painel, sempre (decisoes-v1.md, 160)
    if ferramenta in FERRAMENTAS_DO_PAINEL:
        return (decidir_painel(entrada, cwd), MOTIVO_PAINEL)
    if ferramenta.startswith(PREFIXOS_DE_NAVEGADOR) or ferramenta in FERRAMENTAS_DE_REDE:
        if decidir_navegador(entrada) == 'deny':
            return ('deny', MOTIVO)
    if ferramenta.startswith(PREFIXO_MCP) or ferramenta in FERRAMENTAS_QUE_SOBEM:
        return ('deny', MOTIVO_LEITURA) if decidir_envio(entrada, cwd) == 'deny' else (None, None)
    if ferramenta in FERRAMENTAS_DE_LEITURA:
        for campo in CAMPOS_DE_LEITURA:
            # global: o perfil da tela
            if PERFIL_DA_TELA.search(_caminhos(str(entrada.get(campo) or ''))):
                return ('deny', MOTIVO)
        return ('deny', MOTIVO_LEITURA) if decidir_leitura(ferramenta, entrada, cwd) == 'deny' else (None, None)
    if ferramenta in FERRAMENTAS_DE_COMANDO:
        bruto = str(entrada.get('command') or '')
        if decidir_marca_por_comando(bruto, cwd) == 'deny':
            return ('deny', MOTIVO_MARCA)
        if _decidir_comando(bruto) == 'deny' or decidir_pasta_do_da_por_comando(bruto, cwd) == 'deny':
            return ('deny', MOTIVO)
        if decidir_leitura_por_comando(bruto, cwd) == 'deny':
            return ('deny', MOTIVO_LEITURA)
        if decidir_escrito_do_motor_por_comando(bruto, cwd) == 'deny':
            return ('deny', MOTIVO_SUGESTOES)
        return (None, None)
    if ferramenta in FERRAMENTAS_DE_ARQUIVO:
        caminho = str(entrada.get('file_path') or entrada.get('notebook_path') or '')
        if decidir_marca_por_arquivo(caminho, cwd) == 'deny':
            return ('deny', MOTIVO_MARCA)
        # territorial: as pastas e os arquivos do DA de nome comum e o estado.json; global: os nomes proprios do DA e o
        # perfil da tela
        if (ARQUIVOS_DO_DA.search(_caminhos(caminho)) and
                (NOMES_PROPRIOS_DO_DA.search(_caminhos(caminho)) or _territorial())) or \
                PERFIL_DA_TELA.search(_caminhos(caminho)):
            return ('deny', MOTIVO)
        if decidir_escrito_do_motor_por_arquivo(caminho, cwd) == 'deny':
            return ('deny', MOTIVO_SUGESTOES)
    return (None, None)


def decidir_com_motivo(evento):
    """('deny', motivo) ou (None, None). Revisao de 30/11/2026 (escopo do gancho): a decisao das regras
    (_decidir_pelas_regras) passa por um filtro de saida. Se ela nao nega, None. Se nega, uma segunda passada pesa so as
    saidas globais; a saida territorial so nega com evidencia de territorio (_Territorio), e entao a decisao e a das
    regras, intacta. Sem evidencia, fica a da passada global (ou None)."""
    decisao, motivo = _decidir_pelas_regras(evento)
    if decisao != 'deny':
        return (None, None)
    _SO_AS_GLOBAIS[0] = True
    try:
        so_global = _decidir_pelas_regras(evento)
    finally:
        _SO_AS_GLOBAIS[0] = False
    if so_global == (decisao, motivo) or _Territorio(evento).tem_evidencia():
        return (decisao, motivo)
    return so_global if so_global[0] == 'deny' else (None, None)


# revisao de seguranca do 0.9.1: as pastas inteiras do DA (briefing, derivacao, entrega) num comando que grava, pelo
# cwd do evento ou por um caminho que termina nelas, sem a barra do fim (cd <job>/briefing && echo > x.json, cp x.json
# <job>/briefing, Copy-Item -Destination <job>\briefing). O codigo-fonte do pacote (vapt/<pasta>) e as skills ficam
# de fora, como em ARQUIVOS_DO_DA
# 0.18.0: vapt e skills so como pasta inteira; a pasta do job padrao, output-vapt, termina em "vapt" e continua negada
PASTA_INTEIRA_DO_DA = re.compile(r'(?:^|/)(?<!/vapt/)(?<!^vapt/)(?<!/skills/)(?<!^skills/)'
                                 r'(?:briefing|derivacao|entrega)[.\s]*(?:/|$)', re.IGNORECASE)
MUDA_DE_PASTA = re.compile(r'(?<![\w-])(?:cd|chdir|pushd|sl|Set-Location|Push-Location)(?![\w-])', re.IGNORECASE)


def _na_pasta_do_da(caminho):
    return bool(PASTA_INTEIRA_DO_DA.search(caminho.replace('\\', '/')))


def decidir_pasta_do_da_por_comando(comando, cwd):
    """'deny' quando um comando grava com o cwd do evento dentro de uma pasta do DA, ou cita uma pasta do DA (o caminho
    resolvido pelo cwd) junto com uma escrita. A palavra solta (cd briefing, cp x briefing) conta so com uma escrita
    forte ou uma troca de pasta, para o texto comum (echo o briefing > notas.txt) seguir.

    Revisao de 30/11/2026: as duas saidas sao territoriais (briefing/, derivacao/ e entrega/ tem nome comum)."""
    if not (_escreve(comando) or ESCRITA_FORTE.search(comando)) or not _territorial():
        return None
    if cwd and (_na_pasta_do_da(cwd) or _na_pasta_do_da(_real(cwd))):
        return 'deny'
    forte = bool(ESCRITA_FORTE.search(comando) or MUDA_DE_PASTA.search(comando))
    for c in candidatos(comando)[:LIMITE_DE_CANDIDATOS]:
        t = c.strip().strip('\'"')
        if not t or not re.search(r'(?i)(?:briefing|derivacao|entrega)', t):
            continue
        if not forte and not re.search(r'[\\/]', t):
            continue
        alvo = _absoluto(t, cwd)
        if _na_pasta_do_da(alvo) or _na_pasta_do_da(_real(alvo)):
            return 'deny'
    return None


# revisao do 0.9.2: o modulo de um ato do DA da tela (os formatos digitados e o texto como imagem) montado em partes
# com importacao dinamica ("s.__name__ + '.digitados'"), como em sugestoes/ (CODIGO_DE_SUGESTOES_ACHATADO). O texto e
# conferido em minusculas, so com letras e algarismos
ATOS_DO_DA_ACHATADOS = re.compile(r'digitados|comoimagem')


def _ato_do_da_montado(comando):
    """True quando o comando roda codigo com importacao dinamica e cita o modulo de um ato do DA da tela, mesmo em
    partes. Busca no fonte nao roda codigo e segue."""
    if not _roda_codigo(comando) or not IMPORTACAO_DINAMICA.search(comando):
        return False
    texto = CHAMADA_DO_MOTOR_OU_DO_TESTE.sub(' ', comando)
    return bool(IMPORTACAO_DINAMICA.search(texto) and
                ATOS_DO_DA_ACHATADOS.search(re.sub(r'[^a-z0-9]', '', texto.lower())))


def _decidir_comando(bruto):
    """As regras dos atos do DA e da tela num comando da Bash ou da PowerShell."""
    # territorial: a pasta do DA montada por partes (o nome e comum); global so com o codigo ou o comando do motor no
    # texto (MARCA_DO_MOTOR: o motor monta o caminho do job sem deixar um caminho que sirva de evidencia). Quinta rodada
    # (01/12/2026): a palavra vapt solta (vapt-site, notas_vapt.py, um comentario) nao torna a regra global
    if PARTE_DO_DA.search(bruto) and _escreve(bruto) and (MARCA_DO_MOTOR.search(bruto) or _territorial()):
        return 'deny'
    for comando in (bruto, normalizar(bruto)):
        # global: a constante de caminho de um modulo do motor
        if 'vapt' in comando and CONSTANTE_DE_CAMINHO.search(comando) and _escreve(comando):
            return 'deny'
        # global: o subcomando humano do motor
        if SUBCOMANDO.search(comando) or SUBCOMANDO_EM_VARIAVEL.search(comando):
            return 'deny'
        # global: o codigo do motor que grava o que so o DA grava, ou o ato do DA montado
        if 'vapt' in comando and CODIGO.search(comando):
            return 'deny'
        if 'vapt' in comando and _ato_do_da_montado(comando):
            return 'deny'
        # territorial: as pastas e os arquivos do DA de nome comum e o estado.json; global: os nomes proprios
        if ARQUIVOS_DO_DA.search(comando) and _escreve(comando) and \
                (NOMES_PROPRIOS_DO_DA.search(comando) or _territorial()):
            return 'deny'
        # global: as rotas, o perfil e o codigo da tela, o CSRF, o modulo de teste, a marca do Claude tirada do
        # ambiente, o despejo de memoria e as teclas simuladas
        if ROTA_DA_TELA.search(comando) or PERFIL_DA_TELA.search(comando) or CODIGO_DA_TELA.search(comando):
            return 'deny'
        if CSRF_DA_TELA.search(comando) or MODULO_DE_TESTE.search(comando):
            return 'deny'
        if AMBIENTE_ZERADO.search(comando) or                 (MARCA_DO_CLAUDE.search(comando) and TIRA_DO_AMBIENTE.search(comando)):
            return 'deny'
        if DESPEJO_DE_MEMORIA.search(comando) or TECLAS_SIMULADAS.search(comando):
            return 'deny'
    return None


# ------------------------------------------------------------------ evidencia de territorio (revisao de 30/11/2026)
# a biblioteca configurada do plugin: options.biblioteca_agencia de vapt@<marketplace> em pluginConfigs, no settings.json
# de CLAUDE_CONFIG_DIR ou de ~/.claude. Uma pasta qualquer chamada marcas nao e evidencia (decisao do Duda de 30/11/2026)
NOME_DAS_CONFIGURACOES = 'settings.json'
NOME_DO_PLUGIN = 'vapt'
OPCAO_DA_BIBLIOTECA = 'biblioteca_agencia'
# a busca de cima para baixo da evidencia: ate BUSCA_LIMITE entradas por pasta, como _contem_pasta_negada, e este
# orcamento no evento inteiro. A pasta cortada pelo limite ou pelo orcamento, e a raiz de uma unidade citada como tal
# (nunca varrida), conta como territorio so com uma palavra do Vapt no evento (EVIDENCIA_DO_VAPT)
ORCAMENTO_DA_BUSCA = 2 * BUSCA_LIMITE  # numero-neutro: so limita o tempo do gancho
# as conferencias de caminho (cada leitura contra cada base) no evento inteiro, depois dos atalhos pela lista da pasta.
# No estouro, a conferencia para (os caminhos absolutos vem primeiro), a busca de cima para baixo ainda roda, e o resto
# conta como territorio so com uma palavra do Vapt no evento, como o corte da busca (quinta rodada, 01/12/2026)
LIMITE_DE_TRABALHO = 20000  # numero-neutro: so limita o tempo do gancho (peso 4 pelo disco, 1 pela lista)
EVIDENCIA_DO_VAPT = re.compile(r'estado\.json|sugestoes|pacote-modelo|laudo|(?:entrada|render|entrega|briefing)/|vapt',
                               re.IGNORECASE)
# a troca de pasta literal em qualquer ponto do texto (cd, chdir, pushd, Set-Location, Push-Location e sl com as opcoes;
# -C do tar, do git e do make; --directory; -WorkingDirectory; os.chdir(...); cwd=...; Join-Path <pasta>): a pasta e
# mais uma base dos caminhos relativos do evento, alem do cwd. O gancho nao acompanha essa troca nas regras; aqui ela so
# aponta onde procurar
TROCA_DE_PASTA = re.compile(
    r'(?:(?<![\w-])(?:cd|chdir|pushd|sl|Set-Location|Push-Location)(?:\s+(?:/d|-\w+))*\s+'
    r'|(?<![\w-])(?-i:-C)\s*|--directory[=\s]\s*|-WorkingDirectory\s+|\bchdir\s*\(\s*r?|\bcwd\s*=\s*r?'
    r'|Join-Path\s+(?:-Path\s+)?)'
    r'("[^"\n]*"|\'[^\'\n]*\'|[^\s;&|()\'"]+)', re.IGNORECASE)
# as bases cruzadas (cada troca de pasta contra todas as bases anteriores) param neste numero; a cadeia (cada troca
# contra a pasta corrente, na ordem do texto, e o alvo absoluto) entra sempre, ate LIMITE_DA_CADEIA, e o estouro conta
# como evidencia (duvida nega). Quarta rodada: com 4 cd relativos, as bases cruzadas dobravam ate o limite e o cd
# literal seguinte ficava de fora
LIMITE_DE_BASES = 16  # numero-neutro: so limita o tempo do gancho
LIMITE_DA_CADEIA = 64  # numero-neutro: so limita o tempo do gancho
# o texto que leva o caminho relativo para a pasta do usuario (Path.home(), expanduser, os.homedir(), $HOME, ${HOME},
# $env:USERPROFILE, %USERPROFILE%, os.environ['HOME'], GetFolderPath, Join-Path $HOME e o ~ que comeca um caminho).
# Quinta rodada (01/12/2026): a palavra home solta (uma mensagem de commit, homepage) e o ~ que nao comeca um caminho
# (~2x menor, ~30%) nao contam. A pasta do usuario que entra so por isto e conferida so para cima: nunca entra na busca
# de cima para baixo, e o . e o .. nao sao resolvidos contra ela (_tem_evidencia)
CASA = re.compile(r'\.\s*home\s*\(|\bhomedir\s*\(|expanduser|getfolderpath|'
                  r'\$\{?(?:env:)?(?:home|userprofile|homedrive|homepath)\b|%(?:home|userprofile|homedrive|homepath)%|'
                  r'[\'"](?:home|userprofile)[\'"]|'
                  r'(?<![^\s=(\'"`,;|&])~(?=[\\/]|$|[\s\'"`;|&)])', re.IGNORECASE)
# as atribuicoes literais do texto (Bash NOME=valor, PowerShell $NOME = valor e $env:NOME = valor, Set-Variable,
# Set-Item Env:, printf -v): todos os valores contam, inclusive os redefinidos
ATRIBUICAO_LITERAL = re.compile(
    r'(?:(?<![\w$.-])(?:export\s+|declare\s+(?:-\w+\s+)*|local\s+|readonly\s+|set\s+)?(?P<b>[A-Za-z_]\w*)=(?!=)'
    r'|\$(?:env:)?(?P<p>[A-Za-z_]\w*)\s*=(?!=)\s*'
    r'|Set-Variable\s+(?:-Name\s+)?(?P<sv>[A-Za-z_]\w*)\s+(?:-Value\s+)?'
    r'|Set-Item\s+(?:-Path\s+)?Env:(?P<si>[A-Za-z_]\w*)\s+(?:-Value\s+)?'
    r'|printf\s+-v\s+(?P<pf>[A-Za-z_]\w*)\s+)'
    r'(?P<v>"[^"\n]*"|\'[^\'\n]*\'|[^\s;&|<>()\'"`]+)', re.IGNORECASE)
USO_AMPLO_DE_VARIAVEL = re.compile(r'\$\{env:(\w+)\}|\$env:(\w+)|\$\{(\w+)\}|\$(\w+)|%(\w+)%', re.IGNORECASE)
# as combinacoes de valores das variaveis redefinidas de um pedaco: todas ate este numero; acima, o pedaco sem espaco
# (um caminho) conta como evidencia (duvida nega) e o pedaco com espaco (uma linha de comando inteira) varia uma
# variavel de cada vez
LIMITE_DE_COMBINACOES = 64  # numero-neutro: so limita o tempo do gancho
# ${NOME:-valor}, ${NOME-valor}, ${NOME:=valor}, ${NOME=valor} (e + e ?): o valor literal e uma leitura (quarta rodada)
VALOR_PADRAO = re.compile(r'\$\{\w+:?[-=+?]([^}]*)\}')
PREFIXO_UNC_LONGO = re.compile(r'^(?:\\\\|//)\?(?:\\|/)UNC(?:\\|/)', re.IGNORECASE)
PREFIXO_LONGO = re.compile(r'^(?:\\\\|//)[?.](?:\\|/)')
# o provedor do PowerShell antes do caminho (FileSystem::C:\..., Microsoft.PowerShell.Core\FileSystem::C:\...)
PROVEDOR_DO_POWERSHELL = re.compile(r'^(?:[\w.]+[\\/])?FileSystem::', re.IGNORECASE)
# o host local de uma URL file:// (o navegador e o curl abrem file://localhost/C:/x como file:///C:/x)
HOST_LOCAL_DO_FILE = re.compile(r'^//(?:localhost|127\.0\.0\.1|\[::1\])(?=/)', re.IGNORECASE)
# o escape de codigo dentro de um caminho (Python, JavaScript, printf): \157, \x6f, \u006f, \U0000006f e \\
ESCAPE_DE_CODIGO = re.compile(r'\\(?:([0-7]{1,3})|x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})|U([0-9A-Fa-f]{8})|(\\))')
# literais de texto em sequencia, separados por virgula, + ou / (os.path.join(r'a', 'b'), 'a' + '\b', Path(r'a')/'b'):
# juntos, sao mais um pedaco (com / entre eles, menos no +)
LITERAL = r'''[rRbBuUfF]{0,2}(?:"[^"\n]*"|'[^'\n]*')'''
SEPARADOR_DE_LITERAIS = r'''\s*\)?\s*([,+/])\s*(?:[\w.]+\s*\(\s*)?'''
LITERAIS_EM_SEQUENCIA = re.compile(r'%s(?:%s%s)+' % (LITERAL, SEPARADOR_DE_LITERAIS, LITERAL))
# o que deixa o nome incerto: curinga, chaves, variavel e substituicao
NOME_INCERTO = re.compile(r'[\[{*?$%`]')
# o que pode virar outra leitura do pedaco: sem nada disso, a unica leitura e o proprio pedaco
LEITURA_A_MAIS = re.compile(r'[$%\\:~\[{*?`]')
# acima deste numero de pedacos, so os que tem cara de caminho (barra, unidade, til, variavel) sao conferidos; acima
# dele de novo, a evidencia nao e conferida e conta (duvida nega). Quarta rodada: o conteudo grande (um SVG de logo)
# nao vira evidencia so pelo tamanho
LIMITE_DE_PEDACOS = 20000  # numero-neutro: so limita o tempo do gancho
CARA_DE_CAMINHO = re.compile(r'[\\/:~$%]')
# o pedaco que comeca como caminho absoluto, por variavel ou por URL file: (conferido antes dos relativos)
ABSOLUTO_NO_COMECO = re.compile(r'[/\\~$%]|[A-Za-z]:|file:', re.IGNORECASE)
LIMITE_DOS_CANDIDATOS = 20000  # numero-neutro: so limita o tempo do gancho (caracteres de um texto)
# o pedaco que e so um nome solto (sem barra, unidade, til, variavel, curinga, aspas nem espaco ou ponto no fim): com
# muitos pedacos, ele so e conferido quando e o nome de uma entrada de uma base
NOME_COM_ALGO_A_MAIS = re.compile(r'''[$%\\/:~\[{*?`\s'"]|\.$''')
# as entradas lidas de uma vez de uma pasta (scandir) quando muitos nomes dela sao conferidos; acima disso, um a um
LIMITE_DA_LISTA = 20000  # numero-neutro: so limita o tempo do gancho
CONSULTAS_ANTES_DA_LISTA = 16  # numero-neutro: so limita o tempo do gancho
# o que leva a busca para dentro de uma pasta citada inteira: so com isso a pasta que contem a biblioteca configurada
# (sem estar nela) e territorio (quarta rodada: a casa, o Desktop e a pasta irma da biblioteca nao sao)
BUSCA_EM_ARVORE = re.compile(r'\bfind\b|\bls\b[^|;&\n]*\s-\w*R|\bdir\b[^|;&\n]*\s/s\b|\btree\b|Get-ChildItem|\bgci\b',
                             re.IGNORECASE)


def _biblioteca():
    """A biblioteca configurada do plugin (options.biblioteca_agencia de vapt@<marketplace> em pluginConfigs, no
    settings.json de CLAUDE_CONFIG_DIR ou de ~/.claude), normalizada; None sem ela ou sem leitura."""
    raiz = os.environ.get('CLAUDE_CONFIG_DIR') or os.path.join(os.path.expanduser('~'), '.claude')
    try:
        with open(os.path.join(raiz, NOME_DAS_CONFIGURACOES), 'rb') as f:
            dados = json.loads(f.read().decode('utf-8-sig'))
        for nome, conf in (dados.get('pluginConfigs') or {}).items():
            if str(nome).split('@')[0].lower() != NOME_DO_PLUGIN or not isinstance(conf, dict):
                continue
            valor = (conf.get('options') or {}).get(OPCAO_DA_BIBLIOTECA)
            if isinstance(valor, str) and valor.strip() and '${' not in valor:
                return os.path.normpath(os.path.expanduser(valor.strip()))
    except (OSError, ValueError, AttributeError, TypeError):
        return None
    return None


def _dentro_de(caminho, raiz):
    c = os.path.normcase(os.path.normpath(caminho))
    r = os.path.normcase(os.path.normpath(raiz))
    return c == r or c.startswith(r.rstrip('\\/') + os.sep)


def _sem_percentual(texto):
    """O texto com o %XX de uma URL file:// decodificado (bytes em UTF-8)."""
    try:
        return re.sub(rb'%([0-9A-Fa-f]{2})', lambda m: bytes([int(m.group(1), 16)]),
                      texto.encode('utf-8')).decode('utf-8', 'replace')
    except (UnicodeError, ValueError):
        return texto


def _sem_escape_de_codigo(texto):
    """O texto com os escapes de codigo (\\157, \\x6f, \\u006f, \\\\) decodificados; o resto fica."""
    def troca(m):
        if m.group(5):
            return '\\'
        try:
            n = int(m.group(1), 8) if m.group(1) else int(m.group(2) or m.group(3) or m.group(4), 16)
            return chr(n) if n else m.group(0)
        except (ValueError, OverflowError):
            return m.group(0)
    return ESCAPE_DE_CODIGO.sub(troca, texto)


def _primeiro_nome(leitura):
    """O primeiro nome de uma leitura relativa, como chave da lista de uma pasta (_Territorio._ler_filhos); None quando
    a lista nao decide (caminho absoluto, unidade, til, . ou .., ponto ou espaco no fim)."""
    c = leitura.strip().strip('\'"').replace('\\', '/')
    if not c or c[0] == '/' or ':' in c or '~' in c:
        return None
    nome = c.split('/', 1)[0]
    if not nome or nome in ('.', '..') or nome[-1] in '. \t':
        return None
    return os.path.normcase(nome)


def _e_raiz(caminho):
    """True para a raiz de uma unidade (C:\\) ou de um compartilhamento (\\\\srv\\pasta)."""
    return os.path.dirname(caminho) == caminho or \
        bool(re.match(r'^(?:\\\\|//)[^\\/]+[\\/][^\\/]+[\\/]?$', caminho))


class _Territorio(object):
    """A evidencia de que o evento toca o territorio do Vapt (revisao de 30/11/2026). Ampla e conservadora: quem erra
    para mais so nega mais dentro do que as regras ja negavam. Verdadeira sem cwd; ou com o cwd, ou um caminho de
    qualquer texto da entrada (por qualquer leitura de _leituras, contra o cwd e cada pasta de TROCA_DE_PASTA), dentro
    de um job (estado.json acima) ou da biblioteca configurada, ou numa pasta (o cwd ou uma pasta citada) que contem um
    job no limite da busca. A pasta que so contem a biblioteca conta quando o evento busca ou copia em arvore nela (o
    cwd, so com Grep, Glob e a busca ou a copia recursiva do terminal; a pasta citada, tambem com as ferramentas que
    sobem pasta). A pasta cortada pelo limite ou pelo orcamento, e a raiz de uma unidade citada como tal, contam so com
    uma palavra do Vapt no evento.

    Quarta rodada (30/11/2026): o caminho que nao existe tem a evidencia do ancestral mais fundo que existe (achado de
    cima para baixo, com memoria por pasta e, quando muitos nomes de uma pasta sao conferidos, com a lista dela lida de
    uma vez); esse ancestral entra na busca, menos a raiz de uma unidade, que so entra citada como tal.

    Quinta rodada (01/12/2026): esse ancestral tambem nao entra quando e a pasta do usuario ou uma acima dela; a pasta do
    usuario que entra so por CASA e base conferida so para cima; o ancestral e achado da raiz para baixo e, com muitos
    pedacos, pelas listas das pastas; e o trabalho tem o orcamento LIMITE_DE_TRABALHO."""

    def __init__(self, evento):
        self.cwd = evento.get('cwd') or None
        entrada = evento.get('tool_input')
        self.textos = [t for t in _textos(entrada) if t]
        self.texto = '\n'.join(self.textos)
        self.raiz_dada = entrada.get('root') if isinstance(entrada, dict) and \
            isinstance(entrada.get('root'), str) and entrada.get('root').strip() else None
        self.palavra_do_vapt = bool(EVIDENCIA_DO_VAPT.search(self.texto.replace('\\', '/')))
        ferramenta = str(evento.get('tool_name') or '')
        # a busca ou a copia que entra numa pasta inteira: so com ela a pasta que contem a biblioteca configurada conta.
        # Grep, Glob, grep -r, cp -r, tar, find e ls -R percorrem tambem o cwd (sem pasta, a busca e nele); as
        # ferramentas que sobem pasta (mcp__*, Artifact, SendUserFile) percorrem so a pasta citada na entrada. Quinta
        # rodada (01/12/2026): o cwd que contem a biblioteca nao vira territorio so pelo tipo da ferramenta (a lista de
        # tarefas, o recap, o arquivo enviado de fora da biblioteca)
        self.arvore_no_cwd = ferramenta in ('Grep', 'Glob') or \
            (ferramenta in FERRAMENTAS_DE_COMANDO and bool(BUSCA_RECURSIVA.search(self.texto) or
                                                          COPIA_EM_ARVORE.search(self.texto) or
                                                          BUSCA_EM_ARVORE.search(self.texto)))
        self.arvore_citada = self.arvore_no_cwd or ferramenta.startswith(PREFIXO_MCP) or \
            ferramenta in FERRAMENTAS_QUE_SOBEM
        self.casa = None
        self.trabalho = 0
        self.cansado = False
        self.orcamento = ORCAMENTO_DA_BUSCA
        self.estouro = False
        self._acima = {}
        self._buscados = {}
        self._bib = False
        self._lit = None
        self._tipos = {}
        self._existentes = {}
        self._filhos = {}
        self._consultas = {}
        self._no_territorio = {}

    # -------------------------------------------------------------- o que existe (com memoria)
    def _ler_filhos(self, pasta):
        k = os.path.normcase(pasta)
        if k in self._filhos:
            return self._filhos[k]
        filhos = {}
        try:
            with os.scandir(pasta) as it:
                for e in it:
                    if len(filhos) >= LIMITE_DA_LISTA:
                        filhos = None
                        break
                    try:
                        tipo = 2 if e.is_dir() else 1
                    except OSError:
                        tipo = 1
                    # pelo normcase (o do sistema) e pelo lower (o do atalho dos nomes soltos)
                    filhos[os.path.normcase(e.name)] = filhos[e.name.lower()] = tipo
        except NotADirectoryError:
            filhos = {}  # um arquivo nao tem entradas (quinta rodada, 01/12/2026)
        except (OSError, ValueError):
            filhos = None
        self._filhos[k] = filhos
        return filhos

    def _tipo(self, caminho):
        """0 (nao existe), 1 (arquivo) ou 2 (pasta), com memoria; pela lista da pasta mae quando muitos nomes dela ja
        foram conferidos (o nome com ponto ou espaco no fim, til ou dois-pontos vai ao disco, que o normaliza)."""
        k = os.path.normcase(caminho)
        t = self._tipos.get(k)
        if t is not None:
            return t
        mae = os.path.dirname(caminho)
        nome = os.path.basename(caminho)
        filhos = None
        if mae and mae != caminho and nome and not re.search(r'[.\s]$|[~:]', nome):
            km = os.path.normcase(mae)
            self._consultas[km] = self._consultas.get(km, 0) + 1
            if km in self._filhos or self._consultas[km] > CONSULTAS_ANTES_DA_LISTA:
                filhos = self._ler_filhos(mae)
        if filhos is not None:
            t = filhos.get(os.path.normcase(nome), 0)
        else:
            try:
                t = 2 if stat.S_ISDIR(os.stat(caminho).st_mode) else 1
            except (OSError, ValueError):
                t = 0
        self._tipos[k] = t
        return t

    def _existente(self, caminho):
        """O ancestral mais fundo do caminho que existe (o proprio caminho, se existe), achado de cima para baixo (da
        raiz, conferindo cada nome ate o primeiro que falta, com memoria); None se nem a raiz existe."""
        if '\x00' in caminho:
            return None
        d = os.path.normpath(caminho)
        chave = os.path.normcase(d)
        if chave in self._existentes:
            return self._existentes[chave]
        # quinta rodada (01/12/2026): o caminho e partido uma vez e conferido da raiz para baixo, ate o primeiro nome
        # que falta. Subir por dirname custava o quadrado do tamanho num texto inteiro com milhares de barras (um JSON
        # sem quebra de linha gravado como conteudo)
        unidade, resto = os.path.splitdrive(d)
        if resto[:1] in ('\\', '/'):
            atual = unidade + os.sep
        else:
            atual = unidade
        partes = [p for p in re.split(r'[\\/]+', resto) if p]
        if atual:
            ka = os.path.normcase(atual)
            if ka not in self._existentes:
                self._existentes[ka] = atual if self._tipo(atual) == 2 else None
            achado = self._existentes[ka]
            if achado is None:
                self._existentes[chave] = None
                return None
        else:
            achado = None
        for parte in partes:
            proximo = os.path.join(atual, parte) if atual else parte
            kp = os.path.normcase(proximo)
            if kp in self._existentes:
                memo = self._existentes[kp]
                if memo is None or os.path.normcase(memo) != kp:
                    achado = memo  # o nome falta: o ancestral que existe ja esta na memoria
                    break
            else:
                tipo = self._tipo(proximo)
                # o primeiro nome de um caminho sem raiz tem de ser pasta, como antes
                if tipo == 0 or (not atual and tipo != 2):
                    self._existentes[kp] = achado
                    break
                self._existentes[kp] = proximo
            achado = atual = proximo
        self._existentes[chave] = achado
        return achado

    # -------------------------------------------------------------- o que conta como territorio
    def biblioteca(self):
        if self._bib is False:
            bib = _biblioteca()
            self._bib = [b for b in {bib, _real(bib)} if b] if bib else []
        return self._bib

    def job_acima(self, caminho):
        """True se ha um estado.json no caminho ou num ancestral (pasta_do_job, com memoria das pastas vistas)."""
        d = os.path.normpath(caminho)
        vistas, achou = [], False
        while True:
            k = os.path.normcase(d)
            if k in self._acima:
                achou = self._acima[k]
                break
            vistas.append(k)
            try:
                if os.path.isfile(os.path.join(d, ESTADO_DO_JOB)):
                    achou = True
                    break
            except (OSError, ValueError):
                pass
            pai = os.path.dirname(d)
            if not pai or pai == d:
                break
            d = pai
        for k in vistas:
            self._acima[k] = achou
        return achou

    def no_territorio(self, caminho):
        """O caminho (pedido ou real) fica dentro de um job ou da biblioteca configurada. O que nao existe tem a
        evidencia do ancestral mais fundo que existe (nenhum estado.json fica abaixo dele)."""
        try:
            if any(_dentro_de(caminho, b) for b in self.biblioteca()):
                return True
            base = self._existente(caminho)
            if base is None:
                return False
            k = os.path.normcase(base)
            if k not in self._no_territorio:
                alvos = [base]
                real = _real(base)
                if os.path.normcase(real) != k:
                    alvos.append(real)
                self._no_territorio[k] = any(self.job_acima(a) or any(_dentro_de(a, b) for b in self.biblioteca())
                                             for a in alvos)
            return self._no_territorio[k]
        except (OSError, ValueError):
            return False

    def contem(self, pasta, citada=True):
        """A busca limitada de cima para baixo: True se ha um job (estado.json) abaixo da pasta, ou, quando o evento
        busca ou copia em arvore nessa pasta, a biblioteca configurada no limite de profundidade; a pasta cortada
        (limite, orcamento, raiz de unidade) conta so com uma palavra do Vapt no evento. citada diz se a pasta vem da
        entrada (o cwd sozinho nao vem): as ferramentas que sobem pasta percorrem so a citada."""
        arvore = self.arvore_no_cwd or (citada and self.arvore_citada)
        k = (os.path.normcase(os.path.normpath(pasta)), arvore)
        if k not in self._buscados:
            self._buscados[k] = self._buscar(os.path.normpath(pasta), arvore)
        return self._buscados[k]

    def _buscar(self, raiz, arvore):
        if _e_raiz(raiz):
            return self.palavra_do_vapt
        # quarta rodada: a pasta que so contem a biblioteca (a casa, o Desktop, a pasta irma) conta so na busca ou na
        # copia em arvore, que entra nela (as regras negam a busca recursiva que alcanca marcas)
        for b in self.biblioteca() if arvore else ():
            try:
                rel = os.path.relpath(b, raiz)
            except ValueError:
                continue
            if rel != '.' and not rel.startswith('..') and rel.count(os.sep) + 1 <= BUSCA_PROFUNDIDADE:
                return True
        limite = min(BUSCA_LIMITE, self.orcamento)
        if limite <= 0:
            return self.palavra_do_vapt
        pilha, vistos = [(raiz, 0)], 0
        while pilha:
            d, nivel = pilha.pop(0)
            try:
                with os.scandir(d) as it:
                    entradas = list(it)
            except (OSError, ValueError):
                continue
            for e in entradas:
                vistos += 1
                if vistos > limite:
                    self.orcamento -= vistos
                    return self.palavra_do_vapt
                try:
                    if e.name.lower() == ESTADO_DO_JOB and e.is_file():
                        self.orcamento -= vistos
                        return True
                    if e.is_dir(follow_symlinks=False) and nivel + 1 < BUSCA_PROFUNDIDADE and \
                            e.name.lower() not in PASTAS_PULADAS:
                        pilha.append((e.path, nivel + 1))
                except OSError:
                    continue
        self.orcamento -= vistos
        return False

    # -------------------------------------------------------------- as leituras de cada pedaco do texto
    def _do_ambiente(self, nome):
        n = nome.lower()
        if n == 'pwd':
            return self.cwd
        valor = os.environ.get(nome)
        if valor is None and n == 'home':
            valor = os.path.expanduser('~')
        return valor

    def _literais(self):
        """{nome em minusculas: [valores, sem repetir]} de todas as atribuicoes literais do texto; lido uma vez, so
        quando um pedaco tem variavel (o texto grande sem $ nem % nao paga a busca)."""
        if self._lit is None:
            self._lit = self._ler_literais()
        return self._lit

    def _ler_literais(self):
        saida = {}
        for m in ATRIBUICAO_LITERAL.finditer(self.texto):
            nome = next(g for g in (m.group('b'), m.group('p'), m.group('sv'), m.group('si'), m.group('pf')) if g)
            valor = m.group('v')
            if valor[:1] in ('"', "'") and valor[-1:] == valor[:1] and len(valor) > 1:
                valor = valor[1:-1]
            valores = saida.setdefault(nome.lower(), [])
            if valor not in valores:
                valores.append(valor)
        return saida

    def _expandir(self, texto, valor_de):
        def troca(m):
            nome = next(g for g in m.groups() if g)
            v = valor_de(nome)
            return m.group(0) if v is None else v
        for _ in range(2):
            novo = USO_AMPLO_DE_VARIAVEL.sub(troca, texto)
            if novo == texto:
                break
            texto = novo
        return texto

    def _com_variaveis(self, t):
        """As expansoes de t: com cada combinacao dos valores literais (todos os valores de cada variavel, inclusive os
        redefinidos), com as do ambiente e com as duas. Acima de LIMITE_DE_COMBINACOES, o pedaco sem espaco conta como
        evidencia (estouro) e o com espaco varia uma variavel de cada vez."""
        literais = self._literais()
        nomes = []
        for m in USO_AMPLO_DE_VARIAVEL.finditer(t):
            n = next(g for g in m.groups() if g).lower()
            if n in literais and n not in nomes:
                nomes.append(n)
        primeiro = lambda n: (literais.get(n.lower()) or [None])[0]
        combinacoes = [{}]
        total = 1
        for n in nomes:
            total *= len(literais[n])
        if total <= LIMITE_DE_COMBINACOES:
            for n in nomes:
                combinacoes = [dict(c, **{n: v}) for c in combinacoes for v in literais[n]]
        elif re.search(r'\s', t):
            combinacoes = [{n: v} for n in nomes for v in literais[n]] + [{n: literais[n][-1] for n in nomes}]
        else:
            self.estouro = True
            combinacoes = [{n: literais[n][-1] for n in nomes}]
        saida = {self._expandir(t, self._do_ambiente)}
        for c in combinacoes:
            valor_de = lambda n, c=c: c.get(n.lower(), primeiro(n))
            com_literais = self._expandir(t, valor_de)
            saida.add(com_literais)
            saida.add(self._expandir(com_literais, self._do_ambiente))
        return saida

    def _leituras(self, pedaco):
        """As leituras de um pedaco: cru; com ${NOME:-valor} trocado pelo valor; sem o escape do shell (j\\ob) e com o
        escape de codigo decodificado (\\157, \\x6f, ate duas vezes); com as variaveis literais do texto (cada
        combinacao de valores), com as do ambiente, e com as duas; sem o prefixo \\\\?\\, \\\\?\\UNC\\ e //?/; sem o
        provedor do PowerShell (FileSystem::); file:// com o %XX decodificado e sem o host local (localhost,
        127.0.0.1); sem o prefixo de revisao (HEAD:caminho); e, com curinga, chaves ou variavel que sobra, a pasta mais
        funda sem eles (o caminho literal tambem fica)."""
        t = pedaco.strip().strip('\'"`')
        if not LEITURA_A_MAIS.search(t):
            return {t}
        if '$(pwd)' in t.lower() and self.cwd:
            t = re.sub(r'\$\(pwd\)', lambda m: self.cwd, t, flags=re.IGNORECASE)
        cruas = {t}
        if '${' in t:
            cruas.add(VALOR_PADRAO.sub(r'\1', t))
        if '\\' in t:
            for c in list(cruas):
                cruas.add(re.sub(r'\\(.)', r'\1', c))
                um = _sem_escape_de_codigo(c)
                cruas.update((um, _sem_escape_de_codigo(um)))
        variantes = set()
        for c in cruas:
            variantes.add(c)
            if '$' in c or '%' in c:
                variantes.update(self._com_variaveis(c))
        saida = set()
        for v in variantes:
            formas = {v}
            m = PREFIXO_UNC_LONGO.match(v)
            if m:
                formas.add('\\\\' + v[m.end():])
            elif PREFIXO_LONGO.match(v):
                formas.add(v[PREFIXO_LONGO.match(v).end():])
            m = PROVEDOR_DO_POWERSHELL.match(v)
            if m:
                formas.add(v[m.end():])
            if v[:5].lower() == 'file:':
                r = HOST_LOCAL_DO_FILE.sub('', _sem_percentual(v[5:]))
                r = re.sub(r'^//(?=/)', '', r)
                formas.add(r[1:] if re.match(r'^/[A-Za-z]:', r) else r)
            m = re.match(r'^[^\\/:\s]{2,}:(?!//)(.+)$', v)
            if m:
                formas.add(m.group(1))
            for f in formas:
                saida.add(f)
                incerto = NOME_INCERTO.search(f)
                if incerto:
                    fixo = f[:incerto.start()]
                    corte = max(fixo.rfind('/'), fixo.rfind('\\'))
                    saida.add(fixo[:corte + 1] if corte >= 0 else '')
        return saida

    def _resolver(self, leitura, bases):
        """O caminho absoluto da leitura: o absoluto direto; o relativo a unidade (C:pai) contra cada base da mesma
        unidade; o relativo contra cada base. Sem limite de tamanho: o caminho e normalizado (o /./ repetido some), e o
        que nao existe custa so o ancestral que existe (quarta rodada)."""
        c = leitura.strip()
        if '://' in c or '\n' in c or '\x00' in c:
            return []
        m = re.match(r'^([A-Za-z]):(?![\\/])(.*)$', c)
        if m:
            saida = []
            for b in bases:
                if os.path.splitdrive(b)[0].lower() == m.group(1).lower() + ':':
                    saida.append(os.path.normpath(os.path.join(b, m.group(2))))
            return saida or [os.path.normpath(m.group(1) + ':\\' + m.group(2))]
        if not c:
            return list(bases)
        if c[0] in '/\\~' or re.match(r'^[A-Za-z]:[\\/]', c) or c.lower().startswith('file:'):
            return [_absoluto(c, self.cwd)]
        return [_absoluto(c, b) for b in bases]

    def _pedacos(self, texto):
        """Os pedacos do texto que podem ser caminho: o texto inteiro, o que esta entre aspas, os literais em sequencia
        juntos (os.path.join, +, Path / 'x'), as palavras soltas (com e sem chaves e colchetes nas pontas; com o espaco
        escapado, a palavra seguinte junto; com ${NOME:-valor}, o valor) e os candidatos das regras."""
        pedacos = {texto}
        for m in re.finditer(r'"([^"\n]*)"|\'([^\'\n]*)\'', texto):
            pedacos.add(m.group(1) if m.group(1) is not None else m.group(2))
        for m in LITERAIS_EM_SEQUENCIA.finditer(texto):
            s, junto, fim = m.group(0), None, 0
            for lit in re.finditer(LITERAL, s):
                valor = re.sub(r'''^[rRbBuUfF]{0,2}["']|["']$''', '', lit.group(0))
                if junto is None:
                    junto = valor
                else:
                    sep = re.search(r'[,+/]', s[fim:lit.start()])
                    junto += ('' if sep and sep.group(0) == '+' else '/') + valor
                fim = lit.end()
            if junto:
                pedacos.add(junto)
        for parte in list(pedacos):
            partes = [parte]
            if '${' in parte:
                partes.append(VALOR_PADRAO.sub(r'\1', parte))
            for pt in partes:
                palavras = re.split(r'[\s|;&<>(),=]+', pt)
                if '\\ ' in pt:
                    palavras += re.split(r'(?:(?<!\\)\s|[|;&<>(),=])+', pt)
                for p in palavras:
                    p = p.strip('\'"`^@')
                    if p.startswith('-'):
                        p = re.sub(r'^-\w+:(?!/)', '', p)  # -Path:C:\x, como em candidatos
                    if p:
                        pedacos.add(p)
                        pedacos.add(p.strip('{}[]'))
        # os candidatos das regras; no texto grande (um conteudo gravado), as palavras acima ja os cobrem e a volta
        # dupla so gastaria tempo
        if len(texto) <= LIMITE_DOS_CANDIDATOS:
            pedacos.update(candidatos(texto))
        return [p for p in pedacos if p and not p.startswith('-') and '\n' not in p]

    def _bases(self):
        """O cwd, as pastas de TROCA_DE_PASTA, o root dado e, com o texto que leva a pasta do usuario, a pasta do
        usuario. Cada troca de pasta entra pela cadeia (contra a pasta corrente, na ordem do texto, como o shell a
        segue; o alvo absoluto tambem) e cruzada contra as bases anteriores (o gancho nao sabe qual cd roda). A cadeia
        entra sempre, ate LIMITE_DA_CADEIA (o estouro conta como evidencia); a cruzada, ate LIMITE_DE_BASES."""
        bases = [os.path.normpath(self.cwd)]
        if self.raiz_dada:
            bases.append(_absoluto(self.raiz_dada, self.cwd))
        corrente = bases[0]
        for m in TROCA_DE_PASTA.finditer(self.texto):
            leituras = self._leituras(m.group(1))
            seguidas = [p for leitura in leituras for p in self._resolver(leitura, [corrente])]
            cruzadas = [p for leitura in leituras for p in self._resolver(leitura, list(bases))]
            crua = m.group(1).strip().strip('\'"`')
            if crua and not NOME_INCERTO.search(crua):
                proxima = self._resolver(crua, [corrente])
                corrente = proxima[0] if proxima else corrente
            for p in seguidas:
                if p not in bases:
                    if len(bases) >= LIMITE_DA_CADEIA:
                        self.estouro = True
                        return bases
                    bases.append(p)
            for p in cruzadas:
                if p not in bases and len(bases) < LIMITE_DE_BASES:
                    bases.append(p)
        if CASA.search(self.texto):
            casa = os.path.normpath(os.path.expanduser('~'))
            # a pasta do usuario que entra so por CASA (nem cwd nem troca de pasta): conferida so para cima
            if os.path.normcase(casa) not in {os.path.normcase(b) for b in bases}:
                self.casa = casa
                bases.append(casa)
        return bases

    def _casa_ou_acima(self, pasta):
        """True para a pasta do usuario e as pastas acima dela: o ancestral de um caminho que nao existe que cai nelas
        nao entra na busca de cima para baixo (quinta rodada, 01/12/2026: '~/lib/x', o alias do Vite, levava a casa
        inteira para a busca). A casa citada como tal (~, $HOME) existe e entra como pasta citada."""
        try:
            return _dentro_de(os.path.expanduser('~'), pasta)
        except (OSError, ValueError):
            return True

    def _ancestral_pela_lista(self, base, leitura):
        """O ancestral mais fundo que existe da leitura relativa contra a base, achado pelas listas das pastas (lidas
        uma vez cada), quando um nome dela falta; None quando o caminho existe inteiro ou quando a lista nao decide
        (entao o caminho vai ao disco, como antes). Quinta rodada (01/12/2026): o conteudo com milhares de caminhos
        relativos de pastas que ainda nao existem (saida/N/peca.png) nao vai ao disco caminho a caminho. O nome com
        ponto ou espaco no fim, til ou dois-pontos (que o Windows normaliza ou le como unidade), o . e o .., a lista
        grande demais ou ilegivel e a biblioteca configurada abaixo da base deixam a decisao com o disco."""
        c = leitura.strip().strip('\'"').replace('\\', '/')
        if not c or c[0] == '/' or ':' in c or '~' in c:
            return None
        nomes = [n for n in c.split('/') if n]
        if not nomes or any(n in ('.', '..') or n[-1] in '. \t' for n in nomes):
            return None
        if any(_dentro_de(b, base) for b in self.biblioteca()):
            return None
        pasta = base
        for i, nome in enumerate(nomes):
            if os.name == 'nt' and re.search(r'[<>"|?*\x00-\x1f]', nome):
                return pasta  # nome que o Windows nao aceita: nao existe
            filhos = self._ler_filhos(pasta)
            if filhos is None:
                return None
            # no Windows, a lista guarda tambem o nome em minusculas (o lower e mais barato que o normcase)
            tipo = filhos.get(nome.lower() if os.name == 'nt' else nome)
            if not tipo:
                return pasta
            pasta = os.path.join(pasta, nome)
            if tipo != 2 and i + 1 < len(nomes):
                return pasta  # um arquivo no meio do caminho e o ancestral (nada existe abaixo dele)
        return None

    def _cansou(self, peso):
        """Soma o peso de uma conferencia de caminho (1 pela lista, 4 pelo disco); True acima de LIMITE_DE_TRABALHO
        (quinta rodada, 01/12/2026)."""
        self.trabalho += peso
        if self.trabalho > LIMITE_DE_TRABALHO:
            self.cansado = True
        return self.cansado

    # -------------------------------------------------------------- a decisao
    def tem_evidencia(self):
        if not self.cwd:
            return True
        try:
            return self._tem_evidencia()
        except (OSError, ValueError, RecursionError, MemoryError):
            return True  # duvida: a evidencia que nao se confere conta

    def _tem_evidencia(self):
        cwd = os.path.normpath(self.cwd)
        if self.no_territorio(cwd):
            return True
        bases = self._bases()
        # as bases (a pasta do cd, o root, a do usuario) tambem sao conferidas; a busca de cima para baixo e so no cwd e
        # nas pastas citadas
        if self.estouro or any(self.no_territorio(b) for b in bases):
            return True
        pedacos = set()
        for s in self.textos:
            pedacos.update(self._pedacos(s))
        if len(pedacos) > LIMITE_DE_PEDACOS:
            pedacos = {p for p in pedacos if CARA_DE_CAMINHO.search(p)}
            if len(pedacos) > LIMITE_DE_PEDACOS:
                return True
        # quinta rodada (01/12/2026): os pedacos com cara de caminho absoluto primeiro, para o orcamento de trabalho, se
        # estourar, cortar so os relativos
        pedacos = sorted(pedacos, key=lambda p: (not ABSOLUTO_NO_COMECO.match(p.strip().strip('\'"`')), p))
        pastas, vistos, soltos, citadas = [cwd], set(), [], set()
        muitos = len(pedacos) > CONSULTAS_ANTES_DA_LISTA
        # com muitos pedacos, a lista de cada base (lida uma vez) separa o nome solto que nao existe em nenhuma: o
        # ancestral dele e a propria base, ja conferida (o conteudo grande, como um SVG, nao vai ao disco palavra a
        # palavra). Uma base sem lista (grande demais, ilegivel) desliga o atalho
        listas = [self._ler_filhos(b) for b in bases] if muitos else [None]
        if any(lista is None for lista in listas):
            listas = None
        # quinta rodada (01/12/2026): o caminho relativo cujo primeiro nome nao e entrada de nenhuma base tem, contra
        # cada uma, a propria base como ancestral mais fundo que existe (ja conferida); com a biblioteca configurada
        # abaixo de uma base (talvez ainda sem existir), o atalho fica desligado
        if listas is not None and any(_dentro_de(b, base) for b in self.biblioteca() for base in bases):
            listas_dos_primeiros = None
        else:
            listas_dos_primeiros = listas
        casa = os.path.normcase(self.casa) if self.casa else None

        def cita(pasta):
            kp = os.path.normcase(pasta)
            if kp not in citadas:
                pastas.append(pasta)
                citadas.add(kp)

        for pedaco in pedacos:
            if self.cansado:
                break
            if listas is not None and not NOME_COM_ALGO_A_MAIS.search(pedaco) and pedaco not in ('.', '..'):
                nome = pedaco.lower()
                if not any(nome in lista for lista in listas):
                    continue
            for leitura in self._leituras(pedaco):
                if self.estouro:
                    return True
                if self.cansado:
                    break
                leitura = leitura.strip()
                if not leitura:
                    continue  # a parte fixa vazia e a propria base, ja conferida
                com_barra = bool(re.search(r'[\\/]', leitura))
                # a barra solta (a divisao, o fim de uma tag) nao cita a raiz
                so_barra = not leitura.strip('\\/')
                relativa = not (leitura[0] in '/\\~' or re.match(r'^[A-Za-z]:[\\/]', leitura) or
                                leitura.lower().startswith('file:'))
                if relativa and listas_dos_primeiros is not None:
                    primeiro = _primeiro_nome(leitura)
                    if primeiro is not None and not any(primeiro in lista for lista in listas_dos_primeiros):
                        continue
                # o nome solto (sem barra) que nao e entrada da base nao existe, e o ancestral dele e a propria base,
                # ja conferida: com muitos pedacos, a lista da base (lida uma vez) poupa o disco e o resto do caminho
                simples = muitos and relativa and not com_barra and leitura not in ('.', '..') and \
                    not re.search(r'[.\s]$|[~:]', leitura)
                nome = os.path.normcase(leitura) if simples else None
                for base in bases if relativa else bases[:1]:
                    # quinta rodada: contra a pasta do usuario que entrou so por CASA, a leitura e conferida so para
                    # cima (no_territorio), e o . e o .. (so pontos e barras) nem isso: o cwd nao vira a casa
                    da_casa = casa is not None and os.path.normcase(base) == casa
                    if da_casa and not leitura.strip('\\/.'):
                        continue
                    if simples:
                        filhos = self._ler_filhos(base)
                        if filhos is not None and nome not in filhos:
                            continue
                    elif muitos and relativa and com_barra:
                        # quinta rodada: com muitos pedacos, o caminho relativo que nao existe tem o ancestral achado
                        # pelas listas das pastas; a decisao e a mesma do caminho pelo disco (abaixo)
                        anc = self._ancestral_pela_lista(base, leitura)
                        if anc is not None:
                            ka = os.path.normcase(anc)
                            if ka == os.path.normcase(base):
                                continue  # a propria base, ja conferida
                            if self._cansou(1):
                                break
                            if self.no_territorio(anc):
                                return True
                            if not da_casa:
                                if not _e_raiz(anc) and not self._casa_ou_acima(anc) and _dentro_de(anc, base):
                                    cita(anc)
                                soltos.append(leitura)
                            continue
                    for caminho in self._resolver(leitura, [base]):
                        k = os.path.normcase(caminho)
                        if k in vistos:
                            continue
                        if self._cansou(4):
                            break
                        if self.no_territorio(caminho):
                            return True
                        if da_casa:
                            continue
                        vistos.add(k)
                        existe = self._existente(caminho)
                        if existe is None:
                            continue
                        if os.path.normcase(existe) == k:
                            pasta = existe if self._tipo(existe) == 2 else \
                                (os.path.dirname(existe) if com_barra else None)
                            if pasta and not so_barra and (pasta == existe or not _e_raiz(pasta)):
                                cita(pasta)
                        elif com_barra:
                            # o caminho nao existe: a pasta mais funda que existe entra na busca quando o proprio
                            # pedaco a alcanca (abaixo da base do relativo; nunca a raiz, que so conta citada como
                            # tal, nem a pasta do usuario ou uma acima dela, quinta rodada); o relativo e tentado de
                            # novo contra as pastas citadas
                            if not _e_raiz(existe) and not self._casa_ou_acima(existe) and \
                                    (not relativa or _dentro_de(existe, base) and
                                     os.path.normcase(existe) != os.path.normcase(base)):
                                cita(existe)
                            if relativa:
                                soltos.append(leitura)
                    if self.cansado:
                        break
        # o relativo que nao existe contra as bases, junto de cada pasta citada (os.path.join(pasta, 'a/b/x.psd'));
        # com muitos pedacos, a lista da pasta pula o que tem o primeiro nome fora dela (quinta rodada)
        # (o arquivo citado fica de fora: abaixo dele nada existe, e ele ja foi conferido; a pasta e a de fora do laco)
        outras = [p for p in dict.fromkeys(pastas) if os.path.normcase(p) != os.path.normcase(cwd) and
                  self._tipo(p) == 2][:LIMITE_DE_BASES]
        soltos = [(leitura, _primeiro_nome(leitura)) for leitura in dict.fromkeys(soltos)]
        for pasta in outras:
            if self.cansado:
                break
            filhos = self._ler_filhos(pasta) if muitos else None
            for leitura, primeiro in soltos:
                if filhos is not None and primeiro is not None and primeiro not in filhos:
                    continue  # o primeiro nome falta: o ancestral e a propria pasta, ja conferida
                anc = self._ancestral_pela_lista(pasta, leitura) if muitos else None
                if anc is not None and os.path.normcase(anc) == os.path.normcase(pasta):
                    continue
                if self._cansou(1 if anc is not None else 4):
                    break
                if self.no_territorio(anc if anc is not None else os.path.normpath(os.path.join(pasta, leitura))):
                    return True
        # a busca de cima para baixo roda mesmo com o orcamento de trabalho estourado (o cwd primeiro)
        feitas = set()
        for pasta in pastas:
            k = os.path.normcase(pasta)
            if k in feitas:
                continue
            feitas.add(k)
            if self.contem(pasta, k in citadas):
                return True
        return self.palavra_do_vapt if self.cansado else False


def decidir(evento):
    """'deny' ou None."""
    return decidir_com_motivo(evento)[0]


def main():
    try:
        evento = json.loads(sys.stdin.buffer.read().decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return 0
    if not isinstance(evento, dict):
        return 0
    decisao, motivo = decidir_com_motivo(evento)
    if decisao == 'deny':
        saida = json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                                   'permissionDecisionReason': motivo}}, ensure_ascii=False)
        sys.stdout.buffer.write(saida.encode('utf-8') + bytes([10]))
        sys.stdout.buffer.flush()
    return 0


if __name__ == '__main__':
    sys.exit(main())
