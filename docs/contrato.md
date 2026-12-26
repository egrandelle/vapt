# Contrato do motor do Vapt

## 0. Como ler

Este documento fixa o que cada parte do motor do Vapt entrega e recebe hoje. Ele diz só o que vale agora, sem número de versão.

Caminhos relativos começam na raiz do repositório. O motor fica em `plugins/vapt/motor`, e o pacote Python em `plugins/vapt/motor/vapt`. Neste documento, `motor/` quer dizer `plugins/vapt/motor/` e `testes/` quer dizer `plugins/vapt/testes/`.

- Quando o código e este documento divergirem, vale o código. Quem acha a diferença corrige o documento na mesma entrega.
- O caminho até cada regra, com o caso, as provas e o que ficou de fora, está em `docs/historico-tecnico.md`, da versão mais nova para a mais velha.
- O `CHANGELOG.md` fala com o DA: o que muda para quem usa o Vapt.
- Os números de decisão citados aqui (nº159, nº229 e os outros) estão resumidos em `docs/decisoes.md`, sem nome de cliente.
- Uma remissão interna aponta para a seção deste documento (§N).

## 1. Quem é dono de cada pasta

O dono de um arquivo do motor é o pacote (pasta com `__init__.py`) ou o módulo solto da raiz de `motor/vapt/` onde ele mora. A camada é a de `ORDEM`, em `testes/test_camadas_do_motor.py` (§15): um pacote só importa de camada igual ou mais baixa.

Módulos soltos da raiz, todos na camada 0, menos `cli.py` e `__main__.py`, que ficam na camada 6 (§15):

| Módulo | O que faz |
|---|---|
| `__init__.py` | a versão do motor (`__version__`, lida de `plugins/vapt/.claude-plugin/plugin.json`) e `PASTA_MOTOR` |
| `__main__.py` | `python -m vapt`: chama `vapt.cli.principal` |
| `arquivos.py` | sha256, gravação atômica, somente leitura, assinatura do PSD e recusa de arquivo de fonte e de pacote (§2) |
| `arquivos_da_entrega.py` | os nomes da entrega do job e a invalidação dela (§27) |
| `arquivos_do_job.py` | os leitores e os gravadores dos arquivos do job com esquema (§7.4) |
| `auditoria.py` | o gancho de auditoria dos processos filhos (§8.2) |
| `caminhos_do_job.py` | os caminhos dos arquivos do job, num lugar só (§7.4) |
| `cli.py` | a linha de comando `vapt` (§4) |
| `estado_do_job.py` | `ErroJob`, a leitura do estado e a trava do job (§7.4) |
| `humano.py` | o disparo humano: o que só o DA faz (§12.5) |
| `limites.py` | o registro de limites (§6) |
| `modo_envelope.py` | o modo envelope do processo (§4) |
| `rastro.py` | o rastro das falhas engolidas (§17) |
| `resultado.py` | `Resultado` e os códigos de retorno (§3) |
| `segredos.py` | o detector de segredos em nomes e textos (§9, §26) |

Pacotes:

| Pacote | Camada | O que faz |
|---|---|---|
| `base/` | 0 | o que não depende de nenhuma parte do motor: `protocolo.py`, o protocolo do processo filho (§8.2). Só biblioteca padrão |
| `vocabulario/` | 0 | os vocabulários fechados: funções de camada, motivos, origem do disparo, regras de escala, tipos de arquivo (§16) |
| `plataforma/` | 0 | o que muda entre sistemas: o isolador do filho e o console (§10) |
| `contratos/` | 0 | carrega os esquemas de `motor/schemas` e valida o que se lê e grava (§5) |
| `chromium/` | 0 | o Chromium fixado do Playwright, o servidor local da fonte e o lançador único (§19) |
| `cor/` | 0 | a cor pelo perfil ICC do documento, num filho isolado (§18) |
| `texto/` | 0 | as regras do texto que a medida, o render, a derivação e a tela usam igual |
| `layout/` | 0 | a geometria do elemento que a derivação, o render e a tela usam |
| `leitor/` | 1 | o `vapt ler`: chama o filho isolado e monta o laudo (§8) |
| `fontes/` | 1 | a entrada `entrada/fontes/`, a conferência contra o arquivo enviado e a segunda passada do laudo (§19) |
| `specs/` | 1 | as specs do veiculador em 4 níveis e o validador de arquivo (§20) |
| `laudo/` | 1 | o laudo, função pura da estrutura lida pelo filho (§8.4) |
| `ds/` | 1 | o design system da peça e os limites do job (§18) |
| `job/` | 2 | a pasta do job e a esteira das fases (§7) |
| `derivacao/` | 3 | a derivação de cada formato por família (§22) |
| `briefing/` | 3 | o briefing confirmado e o histórico dele (§22) |
| `render/` | 4 | o render da origem e dos formatos derivados (§21) |
| `entrega/` | 5 | a aprovação, a entrega e a conferência da entrega (§27) |
| `tela/` | 6 | a tela de briefing: servidor local, página e atos do DA (§24) |
| `sugestao/` | 6 | a fronteira com o Claude: pacotes, miniaturas, envelope e sugestões (§9, §26) |
| `doctor/` | 6 | a conferência do ambiente (§12) |
| `regressao/` | 6 | a regressão da leitura contra a linha de base (§11) |

Fora do motor:

| Pasta | O que tem |
|---|---|
| `motor/schemas/` | os esquemas dos contratos (§5) |
| `motor/fontes-de-limites.json` | o registro de limites (§6) |
| `plugins/vapt/skills/` | as cinco skills (§12) |
| `plugins/vapt/references/` | `passos-comuns.md`, os passos comuns das skills (§12) |
| `plugins/vapt/scripts/` | `preparar_ambiente.py`, o preparo do ambiente (§12) |
| `plugins/vapt/tela/` | a página da tela: `tela.html`, `tela.css` e `tela.js` (§24) |
| `plugins/vapt/biblioteca-specs/` | os perfis de veiculador da biblioteca de specs (§20) |
| `testes/` | os testes, o `conftest.py`, `testes/apoio/` e `testes/sinteticos/` (§13) |
| `dev/` | os scripts de desenvolvimento: o lock, a biblioteca de specs e a prova de que uma mudança mexeu só em comentário |

O plugin não tem pasta `hooks/` nem gancho nenhum (nº226).

## 2. Regras que valem para todos

1. **PSD de cliente só no processo filho.** O processo principal nunca chama `PSDImage.open` em arquivo de cliente. Ele pode ler os 4 primeiros bytes (`8BPS`) para recusar um arquivo errado, com `vapt.arquivos.tem_assinatura_psd`. Nunca use `smart_object.open()` nem `SmartObject.save()`. Leia `.data` só quando `kind == 'data'`, e abra sempre com `PSDImage.open(io.BytesIO(dados), ...)`. Nunca siga `fullPath` nem `relPath` de linkado.
2. **Fonte.** Arquivo de fonte só entra no job pela entrada própria `entrada/fontes/` (§19), só é parseado no processo filho isolado (`vapt.fontes.filho`) e só chega ao Chromium pela rota própria do servidor local. Fora disso, nenhum código lê, copia, guarda ou serve arquivo de fonte. `vapt.arquivos.eh_arquivo_de_fonte` reconhece fonte pela extensão e pelos 4 primeiros bytes; o job recusa fonte em todas as outras entradas (`--campanha`, `--specs`, KV). Pacote é reconhecido pela assinatura (zip `PK`, tar com `ustar` na posição 257, gzip `1f 8b`, bzip2, xz, 7z, rar e zstd) e pela extensão. Zip e tar são inspecionados sem extrair (nomes e primeiros bytes de cada membro, na memória) e são recusados quando têm membro com nome ou assinatura de fonte ou outro pacote dentro; pacote comprimido ou ilegível, que não dá para inspecionar sem extrair, também é recusado.
3. **Material de cliente fora do repositório.** Teste usa só PSD sintético gerado na hora. Nenhum nome de camada, texto de peça, nome de cliente ou marca, nem caminho do corpus, em código, teste, comentário ou documento. O corpus entra por argumento da CLI.
4. **Número de regra só pelo registro.** Ver a seção 6.
5. **Gravação atômica.** Todo arquivo do job é gravado por `vapt.arquivos.gravar_bytes_atomico`, `gravar_texto_atomico`, `gravar_json_atomico` ou `vapt.contratos.gravar` (que valida antes). O temporário tem o prefixo `.tmp-` e fica na mesma pasta.
6. **Contrato antes de gravar.** Todo arquivo de contrato é validado com `vapt.contratos` antes de gravar e depois de ler.
7. **Texto para o usuário** em português do Brasil, sem travessão nem meia-risca e sem emoji. Identificadores em português sem acento.
8. **Log** (`log/eventos.jsonl` do job) só com eventos, códigos e números. Nunca texto de peça, nome de camada, saída de erro do filho ou conteúdo bruto. A linha de rastro de uma falha engolida (`vapt.rastro`, §17) leva o tipo da exceção e os quadros do código (arquivo relativo, linha e função), nunca a mensagem.
9. **O DA nunca roda comando** (nº159). Todo ato dele é um clique na tela (§12.5), e todo texto que pode chegar a ele não manda ao terminal (§12.6).

## 3. Resultado e códigos de retorno (`vapt/resultado.py`)

Todo subcomando devolve um `Resultado`:

```python
Resultado(comando: str,            # por exemplo 'ler', 'job proxima'
          codigo: int = Codigo.OK,
          situacao: str = 'ok',      # ok | ok_com_bloqueio | portao | concluido | erro | recusado | bloqueado | nao_disponivel
          fase: str | None = None,
          o_que_fazer: str | None = None,   # texto fixo do motor
          contagens: dict[str, int] = {},
          ids: dict[str, int | str | list[int]] = {},   # job_id, sha256, layer_id
          numeros: dict[str, float | None] = {},
          conteudo: dict = {},       # nomes, textos, miniaturas: só sai pelo filtro do envelope
          pasta_job: Path | None = None,
          linhas_humanas: list[str] = [],   # só no modo humano
          segredos_ja_bloqueados: int = 0,  # camadas que a fase rodada pelo job proxima já segurou no detector
          pede: str | None = None)          # seguir_job | doctor, sempre o último campo
```

Regras do `Resultado`:
- `o_que_fazer`, as chaves de `contagens`, `ids` e `numeros` e os valores de `ids` nunca levam nome de camada, texto de peça, nome de arquivo de cliente nem caminho. As chaves seguem `^[a-z][a-z0-9_]*$`.
- `ids` aceita inteiro, lista de inteiros ou texto hexadecimal de 8 a 64 caracteres (sha256, job_id).
- Conteúdo do job vai só em `conteudo`, no formato da seção 9.
- `linhas_humanas` pode ter qualquer texto, porque nunca sai no envelope.
- `situacao` é um valor de `resultado.SITUACOES`, e `pede` é None ou um valor de `resultado.PEDIDOS` (`seguir_job`, `doctor`). `__post_init__` recusa outro valor com `ValueError`.
- `pede` diz à skill o que fazer quando o comando parou, sem ela depender da redação do `o_que_fazer`: `seguir_job` pede as fases do job de novo, e `doctor` pede a conferência da instalação. Sem `pede`, a skill segue pelo `o_que_fazer` (§9.2, §12.4).
- `segredos_ja_bloqueados` soma no `segredos_bloqueados` do envelope as camadas que um passo anterior já segurou no detector (§9).

Códigos (`Codigo`, um `IntEnum`):

| Código | Nome | Quando |
|---|---|---|
| 0 | OK | sucesso, inclusive fim da esteira |
| 1 | ERRO_INTERNO | exceção não tratada: bug do motor |
| 2 | USO | argumentos inválidos |
| 3 | RECUSADO | entrada recusada (arquivo inválido, contrato violado, entrada alterada fora do motor) |
| 4 | ORCAMENTO | memória ou tempo estourado de forma controlada |
| 5 | AUDITORIA | o gancho de auditoria do filho barrou uma ação |
| 9 | NAO_DISPONIVEL | comando ainda não existe neste build ou neste sistema |
| 10 | PORTAO | parou num portão humano |
| 20 | FASE_FALHOU | uma fase do job terminou com código diferente de zero |
| 21 | OCUPADO | outro processo do Vapt está usando o job |
| 30 | REGRESSAO_PIOROU | a regressão achou piora contra a linha de base (ou falha de segurança na varredura) |

## 4. CLI (`vapt/cli.py`)

### 4.1 Componentes

- Cada componente expõe `registrar(subparsers)` no próprio módulo. A função cria os subcomandos com `subparsers.add_parser(...)` e marca cada um com `set_defaults(executar=<função>, nome_comando='<nome>')`. A função recebe o `argparse.Namespace` e devolve um `Resultado`. Ela não imprime nada que importe: no modo envelope, a CLI segura stdout e stderr do handler.
- A lista de componentes está em `cli.COMPONENTES`, nesta ordem. A coluna "Quem chama" diz quem roda o comando no uso real; os testes rodam todos.

| Módulo | Subcomandos | Quem chama |
|---|---|---|
| `vapt.job` | `job criar`, `job proxima`, `job estado`, `job trocar-entrada`, `job remover-entrada` | o Claude, pelas skills |
| `vapt.leitor` | `ler` | a fase `ler` do job; avulso, a regressão |
| `vapt.regressao` | `regressao` | a Trezion |
| `vapt.doctor` | `doctor` | o Claude, pela skill `doctor` |
| `vapt.limites` | `limites` | a Trezion e os testes |
| `vapt.fontes` | `fontes conferir`, `fontes laudo` | as fases `fontes` e `laudo-fontes` |
| `vapt.ds` | `ds montar`, `ds parametros-cor` | a fase `ds`; os parâmetros de cor, a Trezion |
| `vapt.specs` | `spec importar`, `spec confirmar`, `validar` | a fase `specs`; `spec confirmar` é ato do DA no console (§12.5) |
| `vapt.render` | `render`, `linkado confirmar` | atos do DA (§12.5); a tela chama o render pelo ato dela |
| `vapt.briefing` | `briefing importar`, `briefing rascunho`, `briefing funcoes`, `briefing confirmar` | os testes e a Trezion; `briefing confirmar` é ato do DA |
| `vapt.derivacao` | `derivar` | os testes e a Trezion; a tela deriva pelo "Salvar e seguir" |
| `vapt.entrega` | `aprovar`, `entregar`, `conferir-entrega`, `parametros-entrega` | atos do DA, menos `conferir-entrega`, que só lê |
| `vapt.tela` | `tela abrir` | o Claude, pelas skills |
| `vapt.sugestao` | `sugestao pacote`, `sugestao importar`, `sugestao acerto` | o Claude, pela skill `sugerir-funcoes`; `sugestao acerto`, a Trezion e os testes |

  Enquanto o módulo não existe, o subcomando responde código 9 (`nao_disponivel`). Basta criar o módulo com `registrar` para ele entrar; não é preciso mexer no `cli.py`.
- O `briefing confirmar` fica no grupo do `briefing`, mas é a tela que o registra: `briefing.registrar` deixa o grupo de subcomandos em `p.acoes`, e `tela.registrar`, que roda depois na ordem de `COMPONENTES`, pendura o `confirmar` ali. Sem o briefing no build, o parser "não disponível" não tem `acoes`, e o `confirmar` fica de fora.

### 4.2 Argumentos de cada subcomando

```
vapt [--envelope] [--version] <subcomando> ...
job criar <pasta> --kv <arquivo> [--campanha <pasta>] [--specs <arquivo ou pasta> ...] [--fontes <arquivo ou pasta> ...]   (--psd é sinônimo de --kv)
job proxima <pasta> [--todas] [--teto-memoria-bytes N] [--tempo-max-s N]      (ou --job <pasta>)
job estado <pasta>
job trocar-entrada <pasta> <entrada/...> <arquivo_novo> [--acrescentar]
job remover-entrada <pasta> entrada/fontes/<arquivo>
ler --job <pasta> | ler <psd> --saida <pasta>      [--teto-memoria-bytes N] [--tempo-max-s N]
regressao --corpus <pasta> --linha-de-base <pasta> --saida <pasta> [--paralelo N] [--filtro <texto> ...] [--sem-rodar]
doctor [--saida <pasta>] [--sem-isolador] [--sem-chromium]
limites
fontes conferir --job <pasta> [--sem-chromium] [--teto-memoria-bytes N] [--tempo-max-s N]
fontes laudo --job <pasta> [--teto-memoria-bytes N] [--tempo-max-s N]
ds montar --job <pasta> [--teto-memoria-bytes N] [--tempo-max-s N]
ds parametros-cor --job <pasta> [--intent X] [--compensacao-ponto-preto X] [--perfil-embutido X]
spec importar --job <pasta> [--teto-memoria-bytes N] [--tempo-max-s N]
spec confirmar --job <pasta> [--formato <id>] [--campo <campo>]
validar <arquivo> --formato <id> (--job <pasta> | --perfil <arquivo>) [--condicao X] [--saida <relatorio.json>]
render --job <pasta> [--formato origem|<id>]
linkado confirmar --job <pasta>
briefing importar <arquivo> --job <pasta> [--teste]
briefing rascunho --job <pasta> [--saida <arquivo>]
briefing funcoes --job <pasta>
briefing confirmar --job <pasta>
derivar --job <pasta> [--formato <id> ...]
aprovar --job <pasta> --formato <id> [--formato <id> ...]
entregar --job <pasta>
conferir-entrega --job <pasta>
parametros-entrega --job <pasta> --formato <id> [--rotacao-sentido X] [--condicao X] [--cor-de-achatamento X] [--borda-1px X] [--limpar <campo> ...]
tela abrir --job <pasta>
sugestao pacote --job <pasta>
sugestao importar --job <pasta>
sugestao acerto --job <pasta> [--gabarito <arquivo> [--corpus <pasta>]]
```

O `--help` de cada subcomando é a referência de cada opção. Os detalhes estão na seção do dono: §7 (job), §8 (ler), §11 (regressão), §12 (doctor), §18 (ds), §19 (fontes), §20 (specs), §21 (render), §22 (briefing e derivação), §24 (tela), §26 (sugestão) e §27 (entrega).

### 4.3 Efeitos da CLI em volta do comando

- `CONFEREM_OS_PACOTES` (`tela abrir`, `job proxima`, `ler`, `spec importar`, `job trocar-entrada`, `sugestao importar` e `sugestao acerto`): `cli._conferir_pacotes` chama `vapt.sugestao.pacote.conferir_pacotes` antes e depois do comando, quando a pasta é um job (§26). A conferência nunca derruba o comando; a falha vira o rastro `conferencia_dos_pacotes_quebrou`.
- `GRAVAM_O_PACOTE_DO_MODELO` (`'ler'`): `cli._gravar_pacote_do_modelo` grava `sugestoes/pacote-modelo.json` (`pacote.gravar_pacote`) quando o Resultado é da fase `ler` e tem a pasta do job. A gravação fica dentro do `try` de `cli._executar`, logo depois do comando, e nunca no `finally`: o `ler` que levanta não grava, e a falha ao gravar derruba o comando como erro interno. A ordem é: confere, lê, grava, confere. O `job proxima` roda o `ler` por `python -m vapt --envelope ler --job`, então passa pelo mesmo ponto.
- O Resultado que não é `Resultado` levanta `TypeError` (erro interno).

### 4.4 Modo humano e modo envelope

- Opção global, **antes** do subcomando: `--envelope`. Exemplo: `vapt --envelope job proxima <pasta>`. `--version` imprime a versão do motor.
- `cli.principal` grava o modo no módulo `vapt.modo_envelope` (`definir`, antes do primeiro `parse_args`), e quem precisa do modo lê `modo_envelope.ativo()`: o `_Analisador.error` e `vapt.humano`. Sem CLI no processo (a tela), o modo fica desligado. Com o modo ligado, os atos do DA (`humano.COMANDOS`) são recusados: `humano.console_interativo` devolve o motivo `modo_envelope` (§12.5).
- No modo humano, a CLI imprime `linhas_humanas`, as contagens, os avisos do detector de segredos (`vapt.sugestao.envelope.avisos_de_segredo`: padrão e camada, nunca o trecho; com job, grava também `sugestoes/segredos-bloqueados.json`) e `O QUE FAZER: ...`, e sai com `resultado.codigo`.
- No modo envelope, a CLI imprime uma linha só, o envelope (seção 9), pela função única `cli.imprimir_envelope`, que chama `vapt.sugestao.envelope.imprimir`. Erro de argumento vira código 2 sem eco dos argumentos; exceção vira código 1 com o nome do tipo da exceção, sem traceback.
- Os textos fixos desses dois casos: o erro de argumento diz "Os argumentos do comando estão errados. Confira a chamada na skill que a fez."; a exceção registra o rastro `erro_interno_do_comando` (§17), pede ao Claude o doctor e, se voltar, o aviso à Trezion, e leva `pede='doctor'`. O `SystemExit` do analisador sai com o próprio código, sem `pede`.
- Conteúdo do envelope (nº229): o envelope leva `conteudo` quando o comando tem job (`resultado.pasta_job` não é None). Sem job, como no `ler` avulso, o envelope sai sem conteúdo (§9).
- `cli.MODULO_ENVELOPE` é `vapt.sugestao.envelope`. Sem esse módulo no build, a CLI usa `cli.envelope_minimo`.
- Chamada pelo Python do ambiente: `python -I -B -m vapt ...` ou o script `vapt` do ambiente.

## 5. Contratos (`vapt/contratos`)

### 5.1 Nome, API e versão

- Nome `"<nome>/<versão>"`; esquema em `motor/schemas/<nome>-<versão>.json`, JSON Schema 2020-12, com `"$id": "urn:vapt:schema:<nome>:<versão>"` e `properties.esquema = {"const": "<nome>/<versão>"}`. Todo arquivo de contrato tem o campo `esquema`.
- API: `contratos.validar(dados, 'laudo/1', origem=None)`, `contratos.ler(caminho, 'laudo/1')`, `contratos.gravar(caminho, dados, 'laudo/1')`, `contratos.carregar_esquema(nome)`, `contratos.listar_esquemas()`. Erro: `ErroContrato` com `esquema`, `onde` (ponteiro JSON, por exemplo `/camadas/3/situacao`) e uma mensagem que diz o arquivo, o contrato, o campo e o que falhou.
- Mudança compatível (campo opcional novo) fica na mesma versão. Mudança incompatível cria a versão seguinte, por exemplo `laudo-2.json`.
- `testes/test_contratos.py` confere que todo esquema da pasta é válido e bate com o nome do arquivo.
- `carregar_esquema`, `citados`, `_registro` e `_validador` guardam o resultado em cache, um por processo.
- A versão velha que só lê job antigo fica na pasta: `pacote-modelo/1` (lido por `sugestao.pacote.ler_pacote`) e `aprovacao/1` (lido por `entrega.aprovacao.ler`, que conta cada registro dela como aprovação caída). O motor não grava nenhuma das duas.
- Campo que o motor não grava mais fica aceito no esquema quando um arquivo antigo o traz, como `modo_dados` e `teto_modo_dados` (nº229). Nenhum leitor recusa nem decide nada por ele.

### 5.2 Os esquemas

São 47 esquemas em `motor/schemas`. A coluna "Seção" diz onde o contrato é descrito.

| Contrato | Arquivo | Quem grava | Seção |
|---|---|---|---|
| `aprovacao/1` | `briefing/aprovacao.json` de job antigo | ninguém; só leitura | §27 |
| `aprovacao/2` | `briefing/aprovacao.json` | `entrega.aprovacao`, pelo ato de aprovar do DA | §27 |
| `briefing/1` | `briefing/briefing-confirmado.json` | `briefing.modelo`, pelo "Salvar e seguir" da tela (`tela.salvar`) | §22 |
| `composicao/1` | `render/<formato>/contrato.json` | `render.contrato` | §21 |
| `conferencia-fontes/1` | `fontes/conferencia.json` | a fase `fontes` (`fontes.conferencia`) | §19 |
| `conversao-cor/1` | saída do filho da cor | `cor.filho` | §18 |
| `derivacao/1` | `derivacao/<formato>.json` | `derivacao.nucleo`, por `arquivos_do_job.gravar_derivacao` | §22 |
| `design-system/1` | `ds/design-system.json` | a fase `ds` | §18 |
| `devolucoes/1` | `derivacao/devolucoes.json` | `derivacao.nucleo` | §22 |
| `doctor/1` | `doctor.json` | `vapt doctor` | §12 |
| `ds-parametros-cor/1` | `parametros/cor.json` | `vapt ds parametros-cor` | §18 |
| `edicao/1` | nenhum arquivo: definições citadas por `$ref` | escrito à mão | §5.3 |
| `envelope/1` | stdout com `--envelope` | `vapt.sugestao.envelope`; `cli.envelope_minimo` de reserva | §9 |
| `estado/1` | `estado.json` do job | só `vapt.job`, por `arquivos_do_job.gravar_estado` | §7 |
| `estrutura/1` | `laudo/bruto/<sha256>/estrutura.json` | o filho do leitor | §8.3 |
| `fontes-de-limites/1` | `motor/fontes-de-limites.json` | escrito à mão | §6 |
| `formatos-digitados/1` | `briefing/formatos-digitados.json` | `specs.digitados`, pelo ato da tela | §20 |
| `historico-indice/1` | `briefing/historico/indice.json` | `briefing.historico` | §22 |
| `historico-mudancas/1` | `briefing/historico/mudancas/<seq>.json` | `tela.salvar` | §22 |
| `laudo/1` | `laudo/laudo.json` e `laudo/laudo-fontes.json` | `vapt.laudo`, por `arquivos_do_job.gravar_laudo` e `gravar_laudo_fontes` | §8.4 |
| `leitura-folha/1` | `specs/bruto/<sha256>/leitura.json` | o filho das specs | §20 |
| `leitura-fonte/1` | `fontes/bruto/<sha256>/leitura.json` | o filho das fontes | §19 |
| `limites/1` | `ds/limites.json` | a fase `ds` | §18 |
| `linkados-confirmados/1` | `briefing/linkados-confirmados.json` | `render.linkados`, pelo ato do DA | §21 |
| `manifesto-licenca/1` | `manifesto-licenca.json` na raiz do job | `entrega.validar`, junto com a entrega | §27 |
| `mapeamento-specs/1` | `sugestoes/mapeamento-specs.json` | o Claude, pela skill `ler-spec`; o motor lê | §20 |
| `medicoes-sugestao/1` | `medicoes/sugestao.json` | `sugestao.acerto` | §26 |
| `medicoes-tela/1` | `medicoes/tela.json` | `tela.cronometro` | §24 |
| `pacote-modelo/1` | `sugestoes/pacote-modelo.json` de job antigo | ninguém; só leitura | §26 |
| `pacote-modelo/2` | `sugestoes/pacote-modelo.json` | `sugestao.pacote` | §26 |
| `pacote-specs/1` | `sugestoes/pacote-specs.json` | `specs.pacote` | §20 |
| `parametros-entrega/1` | `parametros/entrega.json` | `entrega.parametros`, pelo DA | §27 |
| `preferencias-tela/1` | `preferencias-tela.json` na pasta de dados do plugin | `tela.preferencias` | §24 |
| `rascunho-tela/1` | `briefing/rascunho.json` | `tela.rascunho` | §24 |
| `recusa/1` | `laudo/bruto/<sha256>/recusa.json` | o filho do leitor | §8.2 |
| `regressao/1` | `<saida>/regressao-<data>.json` | `vapt regressao` | §11 |
| `relatorio-entrega/1` | `entrega/relatorio-entrega.json` | `entrega.validar`, junto com a entrega | §27 |
| `render/1` | `render/<formato>/render.json` | `render.execucao` | §21 |
| `segredos-bloqueados/1` | `sugestoes/segredos-bloqueados.json` | `vapt.segredos` | §9 |
| `silhueta/1` | `ds/silhuetas/<sha256>.json` | `ds.silhueta`, com o filho `ds.silhueta_filho` | §18 |
| `spec/1` | `specs/rascunho.json`, `specs/formatos-do-job.json` e os perfis de `biblioteca-specs/` | a fase `specs`; os perfis, `dev/gerar_biblioteca_specs.py` | §20 |
| `spec-confirmacoes/1` | `specs/confirmacoes.json` | `specs.confirmar`, pelo ato do DA | §20 |
| `sugestoes/1` | `sugestoes/sugestoes.json` e `sugestoes/sugestoes-validadas.json` | o Claude (o primeiro); `sugestao.importar` (o validado) | §26 |
| `tela-estado/1` | nenhum arquivo: o estado que `/api/estado` serve | `tela.estado`, na memória | §24 |
| `texto-como-imagem/1` | `briefing/texto-como-imagem.json` | `fontes.como_imagem`, pelo ato da tela | §19 |
| `validacao-arquivo/1` | o arquivo de `vapt validar --saida` | `specs.validar` | §20 |
| `vocabulario/1` | nenhum arquivo: definições citadas por `$ref` | escrito à mão, com paridade contra `vapt.vocabulario` | §5.3, §16 |

O que não tem esquema: `log/eventos.jsonl` (o contrato da linha está em §17), `interpretador.json` e `preparo.json`, gravados pelo preparo só com a biblioteca padrão (§14).

### 5.3 Referência entre esquemas (`$ref`)

Os dois esquemas de definições, `vocabulario-1.json` e `edicao-1.json`, seguem a convenção de `test_contratos.py`: draft 2020-12, `$id` (`urn:vapt:schema:vocabulario:1` e `urn:vapt:schema:edicao:1`), `type: object`, `required: [esquema]`, `properties.esquema` com `const` e `additionalProperties: false`. Por isso eles entram em `listar_esquemas`, mesmo sem nenhum arquivo do job que os use. Cada `$defs` de `vocabulario-1.json` tem só a chave `enum`: `funcao`, `funcao_da_decisao_10`, `regra_de_escala`, `origem_do_disparo`, `origem_do_disparo_ou_nulo`, `tipo_de_arquivo` e `tipo_de_arquivo_ou_nulo`. `edicao-1.json` tem as 16 propriedades e as 5 regras do item de edição que `briefing-1.json` e `rascunho-tela-1.json` validam igual (nº232).

As refs são sempre URN absolutas, como `urn:vapt:schema:vocabulario:1#/$defs/funcao`. Uma ref relativa não resolve contra uma base `urn`.

`vapt/contratos`:

- `carregar_esquema` devolve o dict cru.
- `URN` vale `'urn:vapt:schema:'`. A constante sai de bytes (`b'urn:vapt:schema:'.decode('ascii')`), e `_URN_DO_ESQUEMA` sai de `re.escape(URN)`, para que nenhuma constante de texto leve `urn` ao vocabulário da regressão.
- `citados(nome_versao)`: o fecho das refs URN, ordenado e sem o próprio esquema. Cada citado sai de `carregar_esquema`. Uma ref fora do padrão ou um esquema que falta levanta `ErroContrato(nome, 'o esquema cita <ref>, que não está em motor/schemas')`.
- `_registro(nome_versao)`: `Registry().with_resources(...)` com o `$id` e o conteúdo do esquema e dos citados, e depois `.crawl()`. Em seguida, `resolver.lookup` de cada ref URN e de cada ref local. Um `Unresolvable` vira `ErroContrato` na montagem. Assim uma ref que falta ou um ponteiro errado falha ali, e o `_WrappedReferencingError` nunca escapa do `validar`.
- `_validador(nome_versao)`: `validator_for(esq)(esq, registry=_registro(nome_versao))`. Com um registro próprio, o `jsonschema` junta as especificações e não busca nada fora.
- `validador_de_parte(nome_versao, ponteiro)`: `_validador(nome).evolve(schema=...)`, com o nó do esquema cru no ponteiro. O `evolve` guarda o resolver da raiz e o registro.
- `contratos` não importa `vapt.vocabulario`. O `referencing` já vem com o `jsonschema`.

Os esquemas dos filhos sob o gancho de auditoria (`estrutura/1`, `recusa/1`, `conversao-cor/1`, `leitura-folha/1`, `leitura-fonte/1` e `silhueta/1`) não têm `$ref`, e `citados()` de cada um é vazio. Os filhos montam o validador antes do gancho, e a validação não abre arquivo nem rede depois dele (`test_contratos_ref.py`).

Regra para usar `$ref`: o `$ref` só entra onde o nó tem as mesmas chaves de validação do nó citado, na mesma ordem. Ele fica na posição exata da chave que substitui, e a `description` local fica ao lado. Assim o aceite e a mensagem do `best_match` ficam iguais. O item de edição leva um `$ref` por propriedade e um por regra, e não um do item inteiro: cada esquema guarda a própria ordem do `allOf`, as próprias descrições e as diferenças declaradas no teste (no rascunho, `additionalProperties: false`, as propriedades e as regras só dele e o `elemento` pelo `$defs/id`; no briefing, o padrão `^el[0-9]+$` do elemento). Fica inline a `funcao` de `derivacao-1`, que é uma string sem enum.

`tela/funcoes.opcoes` e `sugestao/importar` leem o enum do dono em Python (`vapt.vocabulario`), sem seguir o `$ref`. `test_esquemas_ref.py` prova que cada esquema com `$ref` aceita e recusa o mesmo que a forma inline gravada no teste, e amarra `vapt.vocabulario` a `vocabulario-1.json`. `test_contratos_ref.py` confere que toda ref, local e URN, de todo esquema resolve no `_registro`, e que uma ref ausente ou um ponteiro inexistente dão `ErroContrato`.

## 6. Registro de limites (`vapt/limites.py` e `motor/fontes-de-limites.json`)

Cada limite tem `id` (por exemplo `prova_pixel.limiar_diferenca`), `valor` (número, texto ou lista; `null` só se `a_calibrar`), `unidade`, `fonte` (`{"arquivo", "secao"}` ou `null`), `situacao` (`medido`, `decidido`, `folha`, `a_calibrar`), `efeito` (`reprova`, `avisa`, `registra`) e `nota`.

Regras que o carregador e o esquema garantem:
- sem fonte, a situação é `a_calibrar`;
- `a_calibrar` nunca reprova (o registro com `a_calibrar` e `reprova` é recusado; `Limite.efeito_efetivo` também rebaixa para `avisa`);
- `decidido` cita `decisoes-v1.md`; `medido` cita `pesquisa/...`; `folha` cita `biblioteca-specs/...` ou `pesquisa/specs-...`;
- a fonte é relativa à pasta do projeto de pesquisa (onde ficam `pesquisa/`, `decisoes-v1.md` e `arquitetura-v1.md`).
- o limite que não é `a_calibrar` tem fonte e valor, e um id repetido é recusado.

API:

```python
from vapt import limites
limites.valor('prova_pixel.limiar_diferenca')    # 24; ErroLimite se não existe ou se está sem valor
limites.obter('coberta_no_kv.ocupa_canvas_fracao')   # Limite
limites.efeito('segredos.padroes')                # 'reprova' | 'avisa' | 'registra' (efeito efetivo)
limites.obter(id).citacao()   # {'limite_id','valor','unidade','fonte','situacao','efeito'}: grave isto ao lado da medida
```

**Convenção dos números sem fonte** (verificada por `testes/test_limites.py`, que reprova o build). Fora de `vapt/limites.py`, em todo `.py` do pacote `vapt`, é proibido:
1. constante numérica como operando direto de comparação (`<`, `<=`, `>`, `>=`, `==`, `!=`, `in`, `not in`), inclusive dentro de tupla, lista ou conjunto comparado: `x > 24`, `n in (2, 3)`;
2. atribuição a nome em MAIÚSCULAS no nível do módulo ou de classe com constante numérica no valor: `LIMIAR = 24`, `ORCAMENTO = 512 * MB`.

Exceções:
- os números neutros 0, 1 e -1 (e 0.0, 1.0, -1.0);
- os membros de classes `Enum`, `IntEnum`, `Flag` ou `IntFlag` (códigos de protocolo);
- a linha com o comentário `# numero-neutro: <motivo>`, com o motivo escrito. Serve para fato de formato de arquivo (o cabeçalho do PSD tem 26 bytes, a versão é 1 ou 2), tamanho de buffer e outros números que não decidem nada.

A marca vale para a comparação ou a atribuição inteira, mesmo em várias linhas, e só existe onde o teste a pede. O teste recusa a marca que está fora dessas declarações (numa conta, num `round`, num argumento de chamada, ou ao lado de um 0, 1 ou -1) e a segunda marca da mesma declaração. O porquê de um número que o teste não confere fica num comentário comum, sem a etiqueta. O motivo diz o fato que sustenta o número (o formato, a norma, o teto), e não repete o código.

O mesmo teste confere que todo id passado como texto literal para `limites.valor`, `limites.obter` ou `limites.efeito` existe no registro. Limite novo entra no registro com valor, unidade, fonte, situação, efeito e nota, e com a decisão ou a medição que o sustenta.

O registro tem hoje 167 limites (139 `a_calibrar`, 19 `decidido` e 9 `medido`). Esta tabela traz só os da leitura, da regressão, dos segredos e do ambiente, que as seções §8 a §12 citam. Os de cada parte (`cor.*`, `ds.*`, `fontes.*`, `chromium.*`, `specs.*`, `render.*`, `derivacao.*`, `entrega.*`, `tela.*`) estão só no registro, e `vapt limites` lista todos.

| id | valor | situação | para quem |
|---|---|---|---|
| `prova_pixel.limiar_diferenca` | 24 | medido | leitor-laudo, regressao |
| `prova_pixel.fracao_reprova` | null | a_calibrar | laudo (só registra) |
| `prova_pixel.regiao_min_px`, `prova_pixel.max_regioes` | 20, 40 | a_calibrar | leitor |
| `coberta_no_kv.fracao_coberta_min` | 1.0 | a_calibrar | laudo |
| `coberta_no_kv.ocupa_canvas_fracao` | 1.0 | a_calibrar | laudo |
| `quadros.fracao_canvas_grupo_topo` | 0.5 | decidido | laudo (grupo de topo com camada de fundo que cobre ao menos essa fração do canvas conta como quadro) |
| `quadros.min_candidatos` | 2 | decidido | laudo |
| `isolador.base_python_bytes` | 102760448 | medido | leitor (orçamento; efeito avisa: decide o código, a parada pede confirmação do DA) |
| `isolador.fator_abertura_max` | 2.64 | medido | leitor (orçamento) |
| `isolador.margem_orcamento` | 1.25 | a_calibrar | leitor (orçamento; efeito avisa) |
| `isolador.tempo_max_s` | 600 | a_calibrar | leitor, plataforma (efeito avisa: a parada pede confirmação do DA) |
| `isolador.fracao_pico_memoria` | 0.95 | a_calibrar | plataforma |
| `isolador.stdout_max_bytes` | 1048576 | a_calibrar | plataforma |
| `leitor.max_alloc_bytes` | 4294967296 | medido | leitor (efeito avisa: bloqueio de composição) |
| `leitor.profundidade_max_smart` | 2 | a_calibrar | leitor (efeito avisa: alerta smart_object_nao_aberto) |
| `laudo.miniatura_lado_px`, `laudo.previa_lado_px` | 384, 1600 | a_calibrar | leitor |
| `laudo.tolerancia_escala_texto` | 1e-6 | a_calibrar | laudo (D7) |
| `regressao.arquivo_grande_bytes` | 524288000 | a_calibrar | regressao |
| `segredos.padroes` | lista de expressões regulares (inclui o valor rotulado como segredo) | decidido | segredos |
| `segredos.entropia_min_bits` | 3.0 | a_calibrar | segredos (só registra; o código ainda não lê) |
| `isolador.bytes_por_px_canvas` | 128 | a_calibrar | leitor (orçamento; efeito avisa) |
| `laudo.tolerancia_malha_px` | 0.01 | a_calibrar | laudo (D6) |
| `laudo.tolerancia_nao_afim_px`, `laudo.tolerancia_paralelogramo_px` | 0.01, 0.02 | a_calibrar | laudo (D6) |
| `ambiente.python_versoes_aceitas` | ["3.14"] | medido | doctor e preparo |
| `ambiente.trava_preparo_max_s` | 900 | a_calibrar | preparo (a trava mais velha que isto é de um preparo que morreu) |
| `regressao.tolerancia_prova_pixel_pct` | 0 | decidido | regressao |
| `regressao.varredura_min_caracteres` | 4 | a_calibrar | regressao (varredura da saída padrão: separa o modo de procurar termo longo e curto; os dois contam como achado) |

`vapt limites` lista o registro.

## 7. Pasta do job e esteira (`vapt/job`)

### 7.1 Pasta

| Caminho | Conteúdo | Quem grava |
|---|---|---|
| `estado.json` | `estado/1` | só `vapt.job` |
| `entrada/kv.psd` ou `entrada/kv.psb` | o KV, congelado | `job criar`, `job trocar-entrada` |
| `entrada/campanha/...`, `entrada/specs/...` | outros arquivos, congelados | idem |
| `entrada/fontes/<arquivo>` | os arquivos de fonte, congelados, sem subpasta (§19) | `job criar --fontes`, `job trocar-entrada`; `job remover-entrada` tira |
| `laudo/laudo.json` | `laudo/1` | fase `ler` |
| `laudo/laudo-fontes.json` | `laudo/1`, com a segunda passada das fontes | fase `laudo-fontes` |
| `laudo/bruto/<sha256>/` | saída de cada filho do leitor (seção 8.3) | fase `ler` |
| `laudo/miniaturas/`, `laudo/contato/`, `laudo/assets/<sha256>.png` | imagens do laudo | fase `ler` |
| `laudo/.trabalho/` | pasta de trabalho vazia de cada filho; apagada ao fim | fase `ler` |
| `fontes/` | `conferencia.json` e `bruto/<sha256>/leitura.json` | fase `fontes` (§19) |
| `ds/` | `design-system.json`, `limites.json` e `silhuetas/` | fase `ds` (§18) |
| `parametros/` | `cor.json` e `entrega.json` | `vapt ds parametros-cor`; os parâmetros da entrega, o DA (§27) |
| `specs/` | `rascunho.json`, `formatos-do-job.json`, `confirmacoes.json` e `bruto/` | fase `specs` e os atos do DA (§20) |
| `sugestoes/` | `pacote-modelo.json`, `pacote-specs.json`, `segredos-bloqueados.json`, `miniaturas/` (só de camadas sem texto), e o que o Claude escreve: `sugestoes.json` e `mapeamento-specs.json` | `vapt.sugestao`, `vapt.specs` e `vapt.segredos`; o Claude (§26) |
| `briefing/` | o briefing confirmado, o rascunho da tela, o histórico, a aprovação e os atos da tela | `vapt.tela`, `vapt.briefing`, `vapt.entrega` e `vapt.render` (§22, §24) |
| `derivacao/<formato>.json` | `derivacao/1` | `vapt.derivacao` (§22) |
| `render/<formato>/` | `master.png`, `render.json`, `contrato.json` e `parada.json` | `vapt.render` (§21) |
| `entrega/` e `manifesto-licenca.json` | a entrega, a prévia da aprovação e as entregas anteriores | `vapt.entrega` (§27) |
| `medicoes/` | `tela.json` e `sugestao.json` | `tela.cronometro` e `sugestao.acerto` |
| `log/eventos.jsonl` | eventos e códigos | todos, por `nucleo.registrar_evento` e por `vapt.rastro.registrar` (falha engolida) |
| `.vapt.trava` | trava do job enquanto um comando roda | `vapt.job` e quem pega `Trava` |

Toda entrada é congelada: copiada, conferida por sha256 contra a origem, gravada só leitura e registrada em `estado.entradas` com `sha256`, `bytes` e `congelada_em`. Fonte só entra em `entrada/fontes/`; nas outras entradas é recusada. `job proxima` confere `entrada/` inteira antes de rodar: arquivo mudado, sumido ou novo dá código 3 com o que fazer. A troca legítima é `job trocar-entrada`.

### 7.2 Comandos

```
vapt job criar <pasta> --kv <arquivo> [--campanha <pasta>] [--specs <arquivo ou pasta> ...] [--fontes <arquivo ou pasta> ...]
(--psd é sinônimo de --kv)
vapt job proxima <pasta> [--todas] [--teto-memoria-bytes N] [--tempo-max-s N]      (ou --job <pasta>)
vapt job estado <pasta>
vapt job trocar-entrada <pasta> <entrada/...> <arquivo_novo> [--acrescentar]
vapt job remover-entrada <pasta> entrada/fontes/<arquivo>
```

Estes comandos são do Claude (skills `novo-job` e `continuar`), dos testes e da Trezion; o DA nunca os roda (nº159). `nucleo.criar(pasta, psd, *, campanha=None, specs=None, fases=ESTEIRA, fontes=None)` recebe tudo depois do PSD só por palavra-chave. O `estado.json` não grava `modo_dados` nem `teto_modo_dados`; o job antigo que traz os dois campos segue válido, e o motor os ignora (nº229).

`job trocar-entrada`:
- o caminho começa com `entrada/` e não tem `..`; a fonte vai direto em `entrada/fontes/<arquivo>`, sem subpasta;
- só troca uma entrada que já existe ou acrescenta em `entrada/campanha`, `entrada/specs` ou `entrada/fontes`;
- recusa o nome que já existe no job em outra caixa (maiúsculas e minúsculas);
- o KV novo tem de ter a mesma extensão do anterior e a assinatura `8BPS`;
- `--acrescentar` vale só em `entrada/specs/`: põe a folha nova sem escrever por cima de outra, e o nome repetido ganha um número. Sem `--acrescentar`, a folha `entrada/specs/<nome>` que não existe com esse caminho troca a única folha do job com esse nome de arquivo, em qualquer subpasta; com mais de uma, recusa com código 2.

`job remover-entrada` só tira um arquivo direto em `entrada/fontes/`, com o nome exato do job.

O que cai quando uma entrada muda (`nucleo._mudar_entrada`, dentro da trava), nesta ordem:
1. a entrega atual vai para `entrega/anteriores/<carimbo>-invalidada/`, e a prévia e a aprovação são apagadas (`_invalidar_entrega`). Arquivo da entrega aberto em outro programa vira `ErroJob` com a entrada ainda intacta;
2. a entrada é copiada ou apagada;
3. o render cai: `invalidar_render` apaga `master.png` e `render.json` de cada `render/<formato>/` (os assets das pilhas ficam, o cache é por hash);
4. as fases que usam a entrada ficam invalidadas, o estado é gravado e o evento (`entrada_trocada` ou `entrada_removida`) vai para o log com `invalidadas` e `masters_invalidados`.

Fora daí, nada no motor chama `invalidar_render`. Só o `job trocar-entrada` confere os pacotes do Claude, na entrada e na saída do comando (§4.3).

### 7.3 Fases, hash e invalidação

`vapt.job.fases.Fase(id, tipo, descricao, entradas, depende_de, saidas, comando, o_que_fazer, cumprido, bloqueio_persiste, externas, refeitas)`:
- `tipo` é `fase` (o motor roda `comando(pasta)` num subprocesso) ou `portao` (o humano faz a parte dele; `cumprido(pasta)` diz se fez);
- `entradas` e `saidas` são padrões glob relativos à pasta do job;
- `externas` são entradas de fora da pasta do job (a biblioteca de specs do plugin, os limites): pares (nome, função sem argumento que devolve o sha256). Entram no hash da fase como as outras entradas;
- `refeitas` são arquivos que a fase grava, mas que o motor refaz fora dela (os pacotes do Claude, por `vapt.sugestao.pacote.refazer_pacotes`). Eles não contam para a validade da fase nem entram no hash das fases que dependem dela. Quem garante que batem com o KV é `vapt.sugestao.pacote.conferir_pacotes`, que refaz ou fecha (§26);
- o hash de uma fase cobre as `entradas` dela e as `saidas` das fases em `depende_de`, cada padrão com o próprio sha256 (arquivo: sha256 do arquivo; pasta ou vários arquivos: sha256 da lista ordenada de caminho e sha256);
- uma fase está válida quando está `concluida`, os hashes de agora batem com os gravados e as fases de que depende estão válidas. Mudar uma entrada invalida a fase que a usa e, em cadeia, as que dependem dela; as outras ficam como estão. Se a fase de cima roda de novo e grava a mesma saída, a de baixo volta a valer sem rodar. As saídas da própria fase também contam: ao concluir, a fase grava `hash_saidas`, e saída apagada ou mudada depois disso invalida a fase.

A esteira (`fases.ESTEIRA`) tem cinco fases, nesta ordem:

| Fase | Entradas | Depende de | Saídas | Fora do hash |
|---|---|---|---|---|
| `ler` | `entrada/kv.*`, `entrada/campanha` | nenhuma | `laudo/laudo.json` | refeita: `sugestoes/pacote-modelo.json` |
| `fontes` | `entrada/fontes`, `briefing/texto-como-imagem.json` | `ler` | `fontes/conferencia.json` | nenhum; `bloqueio_persiste` |
| `laudo-fontes` | nenhuma própria | `ler`, `fontes` | `laudo/laudo-fontes.json` | nenhum |
| `ds` | `laudo/laudo.json`, `laudo/bruto/*/estrutura.json`, `fontes/conferencia.json`, `parametros/cor.json` | `ler`, `fontes` | `ds/design-system.json`, `ds/limites.json` | externa: `preparo-silhueta` |
| `specs` | `entrada/specs`, `specs/confirmacoes.json`, `sugestoes/mapeamento-specs.json`, `briefing/formatos-digitados.json` | nenhuma | `specs/rascunho.json`, `specs/formatos-do-job.json` | refeita: `sugestoes/pacote-specs.json`; externas: `biblioteca-specs`, `limites-specs` |

Na fase `ler`, o laudo propõe o casamento de cada smart object linkado com os arquivos da campanha, então acrescentar ou trocar um arquivo nela invalida a fase. O comando de cada fase é `fases.comando_motor`: `[sys.executable, -I, -B, -m, vapt, --envelope, <subcomando>, --job, <pasta>]`. O `o_que_fazer` de cada fase que falha é a frase da fase seguida do texto fixo `fases.SE_A_FASE_FALHA`, que pede ao Claude para seguir o job e, se a falha voltar, para conferir a instalação (doctor).

Bloqueio que fica no estado: a fase com `bloqueio_persiste` (só `fontes`) que termina com `situacao` `ok_com_bloqueio` grava em `fases.<id>.bloqueio` a situação, o `o_que_fazer` e as contagens inteiras do envelope dela. O bloqueio só sai quando a fase roda de novo sem ele (o DA troca ou remove a entrada); invalidar a fase também o tira. Enquanto uma fase válida tem bloqueio, o job não fica concluído: com todas as fases em dia, `proxima.tipo` é `bloqueio` (com a fase e o `o_que_fazer` dela), o `job proxima` sai com `situacao` `ok_com_bloqueio`, código 0, `fase` da fase que bloqueou, `contagens.bloqueios_pendentes` e as contagens gravadas, mesmo sem rodar nada (`fases_rodadas_agora` 0). Um `job proxima` que roda outra fase com o bloqueio pendente também sai `ok_com_bloqueio`, com o `o_que_fazer` da próxima fase e o do bloqueio. O `job estado` sai `ok_com_bloqueio`, com `contagens.bloqueios_pendentes` e a linha `<fase>: concluida com bloqueio pendente`.

`job proxima` acha a primeira fase inválida e:
- se é portão cumprido, marca concluído e segue;
- se é portão não cumprido, para com código 10, situação `portao` e `o_que_fazer` do portão;
- se é fase, roda o comando com cwd na pasta do job, com as opções `--teto-memoria-bytes N` e `--tempo-max-s N` do `job proxima` acrescentadas ao comando quando o DA as deu. Código diferente de zero marca `falhou` e para com código 20. Código 0 sem as `saidas` prometidas também falha. Código 0 com as saídas marca `concluida` e grava os hashes medidos antes de a fase rodar;
- sem `--todas`, para depois de uma fase; com `--todas`, segue até portão, falha ou fim. No fim, situação `concluido` e código 0.

A fase grava em `estado.json` (`fases.<id>.opcoes`) as opções com que rodou. Um `job proxima` com `--teto-memoria-bytes` ou `--tempo-max-s` diferente do gravado invalida a fase concluída (motivo `nucleo.MOTIVO_OPCOES`, "o teto confirmado pelo DA mudou: a fase roda de novo com ele", e o evento `fases_invalidadas`) e a roda de novo com o teto novo; o mesmo teto, ou nenhuma opção, deixa a fase como está. É por esse caminho que a Trezion roda a leitura com um teto maior, quando decide que ele serve (§8.1).

Bloqueio da fase no envelope do `job proxima`: quando a fase termina com `situacao` `ok_com_bloqueio` (código 0) ou `bloqueado` (código diferente de zero), o envelope do `job proxima` sai com essa situação (`ok_com_bloqueio` com código 0, ou `bloqueado` com código 20) e com o `o_que_fazer` da fase. Com `--todas`, a esteira segue depois de `ok_com_bloqueio`, e o envelope final, no lugar de `concluido`, sai `ok_com_bloqueio`, com o `o_que_fazer`, as contagens (por exemplo `recusas` e `bloqueios_documento`) e o `fase` da fase que bloqueou. Quando a fase sai com o código 5 (alarme do gancho de auditoria), o `job proxima` sai com código 20, `contagens.codigo_da_fase` 5 e o `o_que_fazer` da auditoria que a fase mandou.

A fase roda com `--envelope`. O `job proxima` lê a última linha `envelope/1` da saída da fase (`nucleo.envelope_da_saida`; já filtrada pelo detector de segredos) e repassa no próprio `Resultado` as contagens, os ids, os números e o conteúdo dela, mais `codigo_da_fase`. As camadas que a fase já segurou no detector vão em `segredos_ja_bloqueados` (§3). Assim a skill usa só a esteira. O `o_que_fazer` da fase aparece nas linhas humanas.

Regras para o subcomando que roda como fase: ele recebe `--job <pasta>`, não pega a trava do job (quem pega é `job proxima`), não mexe em `estado.json`, grava só as próprias saídas, de forma atômica, e sai com o código do seu protocolo. O que ele imprime fica só na memória do `job proxima` e aparece só no modo humano.

Fase refeita por um ato do DA: `nucleo.renovar_fase(pasta, fase_id, fases, bloqueio=...)` grava a fase como concluída com as entradas e as saídas de agora e registra `fase_renovada`. Serve só para a fase que o motor acabou de rodar no próprio processo, a partir de um ato do DA na tela; quem chama segura a trava. Sem o argumento `bloqueio`, o bloqueio gravado fica; `None` tira; um dict grava o bloqueio de agora. Os atos passam por `nucleo.FasesEmDia`, que confere, no começo do ato e sob a trava, quais fases estavam em dia, e só renova essas. A fase que já estava desatualizada por outro motivo fica como estava, e o seguir do job a refaz.

### 7.4 Donos dos arquivos do job

Três módulos da camada 0 guardam o que o job, a tela, o ds e a entrega usam igual. Nenhum deles importa um pacote de feature, e nada é lido nem gravado no import.

| Módulo | O que tem |
|---|---|
| `vapt/caminhos_do_job.py` | os caminhos do job, num lugar só: `ESTADO`, `TRAVA`, `LOG`, `PASTAS_INICIAIS`, os prefixos de entrada (`PREFIXO_ENTRADA`, `PREFIXO_KV`, `PADRAO_KV`, `CAMPANHA`, `ENTRADA_FONTES`, `ENTRADA_SPECS`), os do laudo, das fontes, do ds, das specs, das sugestões, do briefing, do render e o `MANIFESTO_LICENCA`; e as funções `eh_job`, `estrutura_no_laudo`, `estrutura`, `leitura_fonte`, `derivacao`, `render_do_formato`, `master`, `rel_do_kv`, `sha_do_kv` e `rels_de_fonte`. Só usa `pathlib` |
| `vapt/arquivos_do_job.py` | os leitores e os gravadores com esquema: `ler_estado`, `gravar_estado`, `registrar_evento`, `ler_laudo`, `gravar_laudo`, `gravar_laudo_fontes`, `sha256_do_job`, `laudo_sha256`, `caminho_estrutura`, `ler_estrutura`, `ler_leitura_fonte`, `ler_rascunho_specs`, `gravar_rascunho_specs`, `caminho_derivacao`, `ler_derivacao` e `gravar_derivacao`, mais as constantes `ESQUEMA_*` |
| `vapt/estado_do_job.py` | `ErroJob`, `caminho_estado`, `conferir_job`, `ler_estado`, `Trava` e `pid_da_trava`. `vapt.job.nucleo` reexporta os mesmos objetos, então `except nucleo.ErroJob` pega o erro levantado aqui |

Regras dos leitores de `arquivos_do_job`: o leitor só lê e levanta o erro (`ErroContrato`, `OSError`). O `try`, o rastro e o valor padrão ficam no chamador, e por isso o `onde` do rastro continua no chamador. `contratos.ler` e `contratos.gravar` são chamados pelo atributo do módulo e com argumentos posicionais, porque os testes trocam `contratos.ler`.

Os arquivos que têm um dono único num módulo de feature ficam com ele, por exemplo `briefing/historico`, `medicoes/`, `entrega/previa` e `specs/bruto`. Os nomes da entrega estão em `vapt/arquivos_da_entrega.py` (§27). As faces de fonte gravadas no disco estão em `vapt/fontes/faces_do_disco.py` (`leituras_gravadas`, `faces_gravadas`, `prefixo_do_job`).

A trava (`estado_do_job.Trava`) cria `.vapt.trava` com `O_EXCL` e grava nela o pid. Trava já existente dá `ErroJob` com código 21 (`OCUPADO`), que pede para esperar o outro comando e, se nenhum processo do Vapt estiver rodando, apagar o arquivo `.vapt.trava` da pasta do job. A trava não confere se o processo dono ainda vive; só a tela tira a trava de um processo de fundo dela que morreu (§24).

## 8. Leitor e laudo

### 8.1 `vapt ler`

```
vapt ler --job <pasta>                         (fase do job: lê entrada/kv.* e grava em laudo/)
vapt ler <psd> --saida <pasta>   (avulso, para a regressão; a pasta de saída recebe a mesma árvore de laudo/; o envelope sai sempre sem conteúdo)
opções dos dois usos: --teto-memoria-bytes N e --tempo-max-s N (teto confirmado pelo DA, no lugar do calculado)
```

`--teto-memoria-bytes` tem de ser um inteiro maior que zero e até o maior `size_t` do sistema; `--tempo-max-s` tem de ser um número finito maior que zero (`nan` e `inf` não valem). Fora disso, `ler` e `job proxima` saem com código 2 (erro de uso) e o `o_que_fazer` diz qual valor não serve (`vapt.leitor.erro_no_teto`).

Fluxo no processo principal (que nunca parseia o PSD):
1. lê os 26 bytes do cabeçalho só com `struct` (`vapt.leitor.cabecalho.ler_de_arquivo`), sem psd-tools, e calcula o orçamento: `orcamento = (isolador.base_python_bytes + isolador.fator_abertura_max * bytes_abertos + isolador.bytes_por_px_canvas * min(largura * altura, 64 * bytes_abertos)) * isolador.margem_orcamento`, em bytes inteiros. O 64 é a razão máxima do PackBits (fato do formato, `# numero-neutro`): o orçamento nunca acredita num canvas maior que isso, e é o que faz o cabeçalho forjado de 29999 x 29999 ser recusado;
2. cria uma pasta de trabalho vazia em `laudo/.trabalho/<n>/` e a pasta de saída `laudo/bruto/<sha256 do arquivo>/`;
3. chama `plataforma.obter().executar_isolado(comando_do_filho, orcamento, limites.valor('isolador.tempo_max_s'), pasta_trabalho)`;
4. lê e valida `estrutura.json` (ou `recusa.json`);
5. para cada smart object embutido PSD/PSB listado na estrutura, até `leitor.profundidade_max_smart`, chama outro filho com `--recorte` e `--profundidade`;
6. monta o laudo pela função pura de `vapt.laudo`, valida contra `laudo/1` e grava `laudo/laudo.json`.

Com `--job`, o `ler` pela CLI grava também `sugestoes/pacote-modelo.json`: a CLI chama `vapt.sugestao.pacote.gravar_pacote` logo depois do comando (`cli.GRAVAM_O_PACOTE_DO_MODELO`, §4.3), e o leitor não importa a sugestão. O `conteudo` do Resultado sai de `vapt.laudo.conteudo.conteudo_para_resultado(laudo)`.

Códigos de `ler`: 0 laudo gravado (mesmo com camadas bloqueantes); 3 arquivo recusado inteiro, com `laudo.json` gravado assim mesmo, `camadas: []` e a recusa em `recusas`; 4 orçamento estourado na leitura estrutural; 5 alarme do gancho de auditoria, no filho do documento ou no filho de qualquer smart object embutido (a recusa entra no laudo com etapa `smart_object_<etapa>`, e o `o_que_fazer` é o da auditoria); 1 bug. Composição que estoura o orçamento não derruba a leitura: vira `prova_pixel.feita = false` com motivo `orcamento`, uma recusa sem `layer_id` na etapa `composicao` (contada em `resumo.bloqueios_documento`) e código 0 com `situacao` `ok_com_bloqueio`. Qualquer recusa com código 0 também sai como `ok_com_bloqueio`, para o envelope nunca dizer só `ok` quando há bloqueio.

Limites que decidem o código (`vapt.leitor.LIMITES_QUE_DECIDEM_CODIGO`): o orçamento de memória (`isolador.base_python_bytes`, `isolador.fator_abertura_max`, `isolador.bytes_por_px_canvas`, `isolador.margem_orcamento`) e o tempo (`isolador.tempo_max_s`). A recusa por orçamento ou tempo leva `limites` (as citações) e `decisao`: `pede_confirmacao_do_da` quando algum limite do cálculo está a calibrar (hoje é o caso), `teto_confirmado_pelo_da` quando a leitura rodou com `--teto-memoria-bytes` ou `--tempo-max-s`, e `reprova` só quando todos têm fonte. Com `pede_confirmacao_do_da`, a `situacao` do envelope é `bloqueado`, e o `o_que_fazer` diz o que o DA faz. O `job proxima` repassa as duas opções à fase do motor. A recusa do cabeçalho cuja imagem declarada passa do orçamento tem tipo `orcamento`. A recusa da composição (etapa `composicao`, tipo `memoria` ou `tempo`) recebe `limites` e `decisao` do mesmo jeito; na de memória, as citações incluem também `leitor.max_alloc_bytes`, porque o filho compõe com o menor entre esse teto e o orçamento. O `o_que_fazer` de limite a calibrar (`leitor.O_QUE_FAZER_LIMITE`) não manda o DA ao terminal: ele fecha outros programas e pede ao Claude para seguir o job; se a leitura parar de novo, avisa a Trezion, que decide se um teto maior serve. O teto calculado e o que parou ficam em `laudo/laudo.json`, `recusas`.

`Resultado` de `ler`: `contagens` com `camadas`, `lidas`, `degradadas`, `bloqueantes`, `quadros`, `cobertas_no_kv`, `smart_objects`; `numeros` com `tempo_s`, `pico_bytes`, `pct_px_acima_qualquer_canal`; `ids` com `arquivo_sha256`; `conteudo.camadas` com `layer_id`, `nome`, `tipo`, `situacao` e `textos` de cada camada (o envelope filtra).

### 8.2 Protocolo do processo filho

Chamada:

```
python -I -B -m vapt.leitor.filho <arquivo> <pasta_saida> --orcamento-bytes N --profundidade N --profundidade-max N [--recorte INICIO:TAMANHO] [--sem-composicao]
```

- `<arquivo>` é o PSD ou PSB de entrada (só leitura). Com `--recorte`, o filho lê só os `TAMANHO` bytes a partir de `INICIO` desse arquivo (os dados de um smart object embutido, achados pelo índice próprio) e abre com `PSDImage.open(io.BytesIO(dados), max_alloc_bytes=..., parse_limits=...)`.
- `--profundidade` é o nível do que está sendo aberto (0 = documento). Com `--profundidade` maior que `--profundidade-max`, o filho recusa (código 3, tipo `profundidade`).
- `--sem-composicao` pula a recomposição e a prova de pixel.
- O filho roda com cwd na pasta de trabalho vazia e não faz nada arriscado antes de ler a linha `iniciar\n` da entrada padrão (`LINHA_LIBERAR`, de `vapt.base.protocolo`, reexposta por `vapt.plataforma`). O isolador manda essa linha só depois de confinar o processo.
- Depois de ler a linha, o filho instala um gancho de auditoria (`sys.addaudithook`) como alarme. Todo caminho é conferido depois de resolvido (`os.path.realpath`), para link simbólico ou junção não levarem para fora. Permite abrir para leitura o arquivo de entrada, os módulos do Python e do ambiente, `motor/schemas/*.json` e `motor/fontes-de-limites.json`; permite gravar, copiar, mudar data e listar só dentro de `<pasta_saida>` (listar também nas pastas do ambiente e do `sys.path`), e nunca num arquivo com mais de um nome (hardlink). Barra criar link (`os.link`, `os.symlink`, `_winapi.CreateJunction`), pipe com nome, `_winapi.CreateFile` fora da saída (a não ser leitura de caminho permitido), `ctypes.dlopen`, `winreg`, criar, abrir ou matar processo, abrir socket e qualquer outro arquivo. Um bloqueio vira `recusa.json` com tipo `auditoria` e código 5. Risco residual: `os.stat` e `os.path.exists` não geram evento de auditoria, e código nativo passa por fora do gancho.
- BLAS com 1 fio vem do ambiente montado pela plataforma.
- Todo o resultado vai para o disco, em `<pasta_saida>`, com gravação atômica:

| Arquivo | Quando |
|---|---|
| `estrutura.json` (`estrutura/1`) | leitura feita (código 0) |
| `recusa.json` (`recusa/1`) | arquivo recusado inteiro (códigos 3, 4, 5) |
| `previa.png`, `recomposicao.png`, `diferenca.png` | quando a prova de pixel foi feita |
| `miniaturas/<layer_id>.png` | miniaturas por camada, lado maior em `laudo.miniatura_lado_px` |

- Na saída padrão, o filho imprime no máximo uma linha JSON: `{"esquema": "filho/1", "codigo": <int>, "arquivo": "estrutura.json" | "recusa.json"}` (`ESQUEMA_SAIDA`). Nada de nome de camada nem texto. O pai não depende dessa linha: ele lê o disco.
- Códigos (`CodigoFilho`, o mesmo `IntEnum` de todos os filhos, em `vapt.base.protocolo`): 0 estrutura gravada; 2 argumentos errados; 3 recusado (cabeçalho, orçamento do cabeçalho, formato, leitura com ValueError ou OSError, profundidade); 4 MemoryError controlado; 5 gancho de auditoria; 1 exceção não tratada (bug; traceback só no stderr).
- Antes de parsear, o filho confere os 26 bytes do cabeçalho (assinatura, versão, eixos, canais, bits) e estima a memória da composição contra `--orcamento-bytes`. O PSD sintético de 29999 x 29999 tem de ser recusado aqui, antes de alocar.
- Linkado (`liFE`, `liFA`) é só registrado: nome, tamanho e data. O filho nunca abre o caminho gravado.
- O filho de smart object (profundidade > 0) não faz a passada de pixels (miniaturas, assets, cobertura) e decodifica o composto sem conversão de cor, só para medir se ele é de uma cor só.
- No Windows, `Py_FatalError` sai com o código 3, o mesmo de `recusado`. O pai só trata o código 3 como recusa quando `recusa.json` existe e valida; sem o arquivo, é bug ou queda.
- O gancho de auditoria permite ler módulos em `sys.base_prefix`, porque no Windows o processo que roda é o Python base (seção 10).

### 8.3 `estrutura/1`

O esquema completo está em `motor/schemas/estrutura-1.json`. Em resumo: `leitor` (versões), `origem` (nome, sha256, bytes, profundidade, recorte, pai), `documento` (dimensões, formato, versão, modo, bits, canais, ICC com hash, quem gravou, prévia, pranchetas, layer comps), `indice_smart` (registros lnk2, lnk3, lnkD com deslocamento e tamanho dos dados, sha256 do embutido, registro do linkado), `camadas` (identidade, árvore, visibilidade própria e efetiva, opacidade, preenchimento, blend, clipping, caixa e caixa de tinta, máscara, efeitos com `desenhado_pelo_render`, ajuste com `entra_no_composto`, smart object, texto por run, pixels com `fracao_coberta` e `fracao_canvas` e as contagens inteiras `px_visiveis`, `px_cobertos` e `px_area_ref`, mais `pulado`, `medidas_regras`), `prova_pixel` (com as contagens inteiras `px_acima_qualquer_canal` e `px_total`), `recursos`, `erros` e `arquivos`. A estrutura só tem fatos medidos; o julgamento é do laudo. Campos opcionais: `auditoria` (gancho instalado e bloqueios) e `efeitos_pulados` (modelo da mensagem do log do psd-tools e os layer_id, nunca a mensagem formatada).

### 8.4 `laudo/1`

O esquema completo está em `motor/schemas/laudo-1.json`, com os campos de `arquitetura-v1.md` §5.2. Pontos que os outros agentes usam:
- cada camada tem `identidade = {arquivo_sha256, layer_id}`, `tipo` (`texto`, `forma`, `pixel`, `cor_solida`, `preenchimento`, `ajuste`, `grupo`, `prancheta`, `smart_embutido`, `smart_linkado`, `outro`), `situacao` (`lida`, `degradada`, `bloqueante`) e `motivos`, cada motivo com `regra`, `descricao`, `medida`, `limite` (citação) e `fonte`;
- as regras são B1 a B3 e D1 a D8 da sonda. A D9 foi aposentada no psd-tools 1.26.0 e o esquema não aceita `D9`;
- `geometria.coberta_no_kv`: `coberta`, `fracao_coberta`, `ocupa_canvas`, `fracao_canvas`, `limites` e `sugestao_da_regra = {funcao: estrutura | fora_da_peca, regra: decisao-10, fonte}`. A função vem só como sugestão citada; o laudo não tem campo de função;
- `documento.quadros` e `documento.variantes_ocultas` são entidades; `quadros[].regra` é `pranchetas` ou `grupos_de_topo`;
- `fontes_usadas[].situacao` é `nao_conferida` na primeira passada (`vapt ler`); a segunda passada (fase `laudo-fontes`, §19) grava `presente`, `ausente` ou `divergente`, conferidos contra o arquivo enviado em `entrada/fontes/`;
- `prova_pixel.limiar` é a citação do limite `prova_pixel.limiar_diferenca`;
- `efeitos_suportados` registra a lista de efeitos e ajustes que o psd-tools 1.26.0 desenha;
- cada camada tem `alertas` (casos de smart object da pesquisa e os subcasos da antiga D9, que não mudam a situação);
- `coberta_no_kv` leva a sugestão só em `sugestao_da_regra` (`funcao` `estrutura` ou `fora_da_peca`, a regra e a fonte). A decisão usa as contagens inteiras de pixels da estrutura/1 (`px_cobertos`, `px_visiveis`, `px_area_ref`, declaradas como inteiras no esquema), sem arredondamento: a conta é exata em fração, com o limite lido como a fração decimal escrita no registro (0,07 vale 7/100); `fracao_coberta` e `fracao_canvas` ficam só para leitura.
- Camada de texto com tinta em fonte não conferida leva o alerta `fonte_nao_conferida` (na primeira passada, todas; a segunda passada troca o alerta pela regra B3 com a conferência contra o arquivo enviado). O envelope do `ler` conta `fontes_nao_conferidas` e `camadas_com_fonte_nao_conferida`.
- Passada de pixels que passa do orçamento numa camada (`pixels.pulado`) é B2, bloqueante.
- Smart object embutido além da profundidade máxima fica com `abertura.situacao` `nao_aberto` e o alerta `smart_object_nao_aberto`.
- `prova_pixel` leva também as contagens inteiras `px_acima_qualquer_canal` e `px_total`; a porcentagem fica para leitura.
- `resumo` leva `bloqueios_documento` (recusas sem `layer_id`) e `n_fonte_nao_conferida`.

## 9. Envelope de saída (`envelope/1`)

O envelope é a única coisa que o motor imprime com `--envelope`. Campos obrigatórios: `esquema`, `comando`, `fase`, `situacao`, `codigo`, `o_que_fazer`, `contagens`, `ids`, `numeros`, `segredos_bloqueados`. O campo `pede` é opcional e sai só com um valor de `resultado.PEDIDOS`. O campo `modo_dados` fica aceito no esquema e o motor não o grava (nº229). O campo `conteudo` é opcional:

| Comando | `conteudo` |
|---|---|
| com job (`resultado.pasta_job` não é None) | `camadas` (layer_id, nome, tipo, situacao, textos) e `miniaturas` (só caminhos `sugestoes/miniaturas/<arquivo>.png`, só de camadas sem texto) |
| sem job (o `ler` avulso, por exemplo) | ausente |

### 9.1 Dono do contrato e montador

O dono do contrato do envelope é o esquema `motor/schemas/envelope-1.json`. Esta seção descreve o envelope, e o esquema decide. `vapt/sugestao/envelope.py` é o único montador e validador (`cli.MODULO_ENVELOPE`), e `cli.envelope_minimo` é a reserva.

Quem monta: `vapt.sugestao.envelope.montar(resultado, *, com_conteudo=None, detector=None, gravar_bloqueios=True) -> dict`. `com_conteudo` None vale `resultado.pasta_job is not None`. Com job, o campo sai mesmo vazio (`{"camadas": [], "miniaturas": []}`). `envelope.imprimir(resultado, fluxo=None, *, com_conteudo=None, **opcoes)` imprime a linha. A função `montar`:
- copia os campos fixos do `Resultado` (`envelope.campos_fixos`);
- passa `resultado.conteudo` pelo detector de segredos (padrões de `segredos.padroes`), sempre, e, com conteúdo, deixa só as camadas e as miniaturas do índice de camadas sem texto (`filtrar_conteudo`; o índice só é lido com conteúdo);
- tira do envelope toda camada com achado (nome e textos) e soma em `segredos_bloqueados`. O detalhe (layer_id e nome do padrão, nunca o trecho achado) vai para `sugestoes/segredos-bloqueados.json` do job, que só o DA vê;
- soma em `segredos_bloqueados` o `resultado.segredos_ja_bloqueados`, as camadas que a fase rodada pelo `job proxima` já segurou;
- devolve um dict que valida contra `envelope/1`.

Outras funções do módulo: `miniaturas_do_indice`, `envelope_seguro` (o envelope de erro quando a montagem falha), `avisos_de_segredo` (as linhas do modo humano, §4.4) e `para_linha`. `envelope.CONTRATO` é `'envelope/1'`, e `envelope.SITUACOES` é `resultado.SITUACOES`; um teste confere que o enum de `situacao` do esquema é igual a essa tupla.

Sem `vapt.sugestao.envelope` no build, a CLI usa `cli.envelope_minimo`, que sempre devolve o envelope sem `conteudo` e sem `modo_dados`.

### 9.2 A chave `pede`

- `resultado.PEDIDOS = ('seguir_job', 'doctor')`. `Resultado.pede` (None por padrão) é o último campo do dataclass, para não mudar a ordem dos campos posicionais, e `__post_init__` recusa um valor fora de `PEDIDOS`.
- `sugestao/envelope.campos_fixos` põe `pede` depois de `segredos_bloqueados`, só com valor válido. `montar` acrescenta `conteudo` depois. `envelope_seguro` e `cli.envelope_minimo` fazem o mesmo.
- `tela/__init__.PEDE_DA_RECUSA`, pelo motivo efetivo da recusa (o motivo quando ele está em `O_QUE_FAZER_RECUSA`, senão `erro_interno`):
  - `seguir_job`: `sem_briefing`, `briefing_rascunho`, `briefing_desatualizado`, `briefing_com_problema` e `fases_desatualizadas`;
  - `doctor`: `sem_chromium_com_janela`, `chromium_nao_abriu`, `tela_nao_respondeu` e `erro_interno`;
  - sem `pede`: `nao_e_job`, `job_ocupado`, `briefing_invalido`, `entrada_alterada_fora_do_motor` e `uso`.
- `cli.py`: o envelope do `except Exception` sai com `pede='doctor'`. O `_ErroArgumento` e o `SystemExit` saem sem `pede`.
- Os envelopes das fases e do `job proxima` não ganham `pede`. `job/nucleo._resultado` não copia o `pede` da fase.
- `envelope-1.json` declara `pede` no topo, como enum, e as chaves que as skills leem em `contagens`, `ids` e `numeros`, uma a uma ou por família, por `$defs` (`contagem`, `id` e `numero`). Em cada um dos três objetos, `additionalProperties`, `properties` e `patternProperties` apontam para o mesmo `$ref`. Por isso toda chave com o formato certo passa, e as contagens seguem abertas. `propertyNames` e `modo_dados` ficam. Nenhum código lê o esquema por estrutura.

Contratos da saída e da regressão: `segredos-bloqueados/1` (`sugestoes/segredos-bloqueados.json`, só para o DA), `pacote-modelo/2` (`sugestoes/pacote-modelo.json`, §26) e `regressao/1` (`<saida>/regressao-<data>.json`).

## 10. Interface de plataforma (`vapt/plataforma`)

```python
from vapt import plataforma
p = plataforma.obter()          # PlataformaWindows no win32, PlataformaMac no darwin, PlataformaSemSuporte no resto
r = p.executar_isolado(comando: list[str], orcamento_bytes: int, tempo_s: float, pasta_trabalho: Path,
                       *, ambiente: dict[str, str] | None = None, entrada: bytes = b'') -> ResultadoFilho
p.fontes_instaladas() -> list[FaceInstalada]     # só diagnóstico, sem papel no portão; sem implementação (o diagnóstico das fontes é feito pelo Chromium na conferência, §19)
p.console_interativo() -> (bool, str | None)    # terminal interativo; no Windows, GetFileType e GetConsoleMode da entrada e da saida e janela de console
p.processos_ancestrais(profundidade_max) -> tuple[str] | None   # nomes dos executáveis dos pais, do pai para cima; a base devolve ()
p.porta_livre() -> int                           # porta livre em 127.0.0.1
p.interpretador() -> Path                        # o Python do ambiente
```

`ResultadoFilho(situacao, codigo, pico_bytes, stdout_bytes, stderr_resumo, tempo_s=0.0, motivo=None)`:

| Campo | Significado |
|---|---|
| `situacao` | `ok` (terminou sozinho; o código está em `codigo` e pode ser diferente de zero), `memoria` (bateu no teto: morto pelo sistema, ou falhou com pico acima de `isolador.fracao_pico_memoria` do teto), `tempo` (o pai matou por tempo), `queda` (término anormal: exceção nativa, código de erro do sistema, sinal), `recusado` (a plataforma não executou) |
| `codigo` | código de retorno do filho; `None` se ele nem rodou |
| `pico_bytes` | pico de memória medido pelo sistema (no Windows, `PeakProcessMemoryUsed` do Job Object); `None` se o sistema não mede |
| `stdout_bytes` | os bytes da saída padrão do filho, até `isolador.stdout_max_bytes` |
| `stderr_resumo` | fim da saída de erro, só para diagnóstico humano. Pode ter conteúdo do arquivo: nunca vai para envelope, log ou laudo |
| `tempo_s` | tempo de relógio |
| `motivo` | texto fixo da plataforma para `recusado`, `memoria`, `tempo` e `queda` |

Obrigações da implementação Windows (`windows.py`, a partir de `p04_isolamento.py`):
- Job Object com `JOB_OBJECT_LIMIT_PROCESS_MEMORY` (teto = `orcamento_bytes`), `JOB_OBJECT_LIMIT_ACTIVE_PROCESS` com 1 processo, `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` e `JOB_OBJECT_LIMIT_DIE_ON_UNHANDLED_EXCEPTION`, mais as restrições de interface (`RESTRICOES_UI`: sem área de transferência, sem janelas de outros processos, sem átomos globais) e uma porta de conclusão ligada ao job, que recebe o aviso de teto de memória;
- inicia o filho sem shell, com cwd = `pasta_trabalho`, stdin, stdout e stderr em pipe, e um ambiente mínimo por lista de permissão (`VARIAVEIS_PERMITIDAS` de `plataforma/windows.py`: pastas do sistema, TEMP, TMP, número de processadores) com um PATH só com a pasta do Python e as do sistema, mais `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONIOENCODING=utf-8` e `ambiente`. O ambiente do pai (com os tokens da sessão) nunca vai inteiro para o filho;
- o filho nasce suspenso (`CREATE_SUSPENDED`), sem janela; o pai atribui o processo ao job e só então retoma a thread principal, então o filho já começa confinado. Depois o pai escreve `LINHA_LIBERAR` (`b'iniciar\n'`) na entrada padrão, depois os bytes de `entrada` (o render manda assim os PDFs do texto, que nunca vão para disco), e fecha a entrada. Se a atribuição falhar, mata o filho e devolve `recusado`;
- timeout de relógio no pai; ao estourar, `TerminateJobObject` e situação `tempo`;
- nunca levanta exceção por causa do filho.

Python de venv: quando `comando[0]` é o Python do ambiente (`sys.executable`) e ele é um venv, o isolador troca o lançador por `sys._base_executable` e passa `__PYVENV_LAUNCHER__=<lançador>`, como `multiprocessing/popen_spawn_win32.py` (bpo-35797). Motivo: com 1 processo ativo, o lançador do venv não cria o Python base e sai com 101. O isolador também acrescenta `-I` e `-B` quando faltam, recusa pasta de trabalho que não existe ou não está vazia, e as variáveis obrigatórias prevalecem sobre o argumento `ambiente`. O mesmo vale para o venv do plugin em `${CLAUDE_PLUGIN_DATA}`: o `interpretador.json` pode continuar apontando para o lançador.

O Mac (`mac.py`) é um esqueleto: `executar_isolado` devolve `recusado` com a mensagem de que o Vapt ainda não roda no Mac (`mac.MENSAGEM`), sem tentar executar, e `fontes_instaladas` levanta `MacNaoSuportado`. Outro sistema recebe `PlataformaSemSuporte`, cujo `executar_isolado` devolve `recusado` com o motivo "O Vapt roda no Windows. O sistema %s não tem suporte." Constantes de flag do Windows entram como `IntFlag` ou com `# numero-neutro: <motivo>`.

`plataforma.cadeia_de_pais(pid, tabela, profundidade_max, inicio=None)` dá os nomes dos pais de `pid` por uma foto dos processos do sistema. Para no pid 0, no pai que não está na foto, em ciclo e no pai que nasceu depois do filho, porque o Windows reusa pid. `vapt.humano` lê os pais por `processos_ancestrais`, até `humano.profundidade_max_ancestrais` níveis, para recusar o ato que parte do Claude (§12.5).

## 11. Regressão (`vapt regressao`)

```
vapt regressao --corpus <pasta dos PSDs> --linha-de-base <pasta com <slug>/laudo.json da sonda 1.26.0> --saida <pasta> [--paralelo N] [--filtro <texto> ...] [--sem-rodar]
```

- A linha de base é a saída da sonda com psd-tools 1.26.0 (formato da sonda, não `laudo/1`), e o comparador de referência é o `comparar_126.py` da pesquisa. Os caminhos entram só por argumento; nenhum vai para o repositório. `--corpus`, `--linha-de-base` e `--saida` são resolvidos para caminho absoluto no início, e a leitura de cada arquivo recebe caminhos absolutos. `--saida` dentro do repositório do plugin é erro de uso (código 2), porque o relatório leva os slugs dos arquivos do corpus; o `.gitignore` também exclui `regressao-*.json`, `regressao-*.md`, `regressao-*/` e `saida-regressao*/` (menos o contrato `motor/schemas/regressao-1.json`).
- Para cada arquivo, roda `ler` avulso em `<saida>/<slug>/` e compara por camada, pela chave `layer_id`: situação (`lido` da sonda contra `lida` do laudo, e assim por diante), caixa, tipo, visibilidade efetiva e texto. Compara também a prova de pixel (`pct_px_acima_de_24_qualquer_canal` da sonda contra `prova_pixel.pct_px_acima_qualquer_canal`) e o tempo total.
- `--paralelo N` diz quantas leituras de arquivos pequenos rodam ao mesmo tempo. `--filtro` (pode repetir) deixa só os arquivos cujo caminho ou slug contém o texto. `--sem-rodar` não roda a leitura e compara os laudos que já estão na pasta de saída.
- Cada diferença sai ligada a uma causa registrada (regra do laudo, mudança de versão, D9 aposentada) ou como "sem causa", para a Trezion aprovar.
- Arquivos acima de `regressao.arquivo_grande_bytes` rodam um de cada vez.
- Saída: `<saida>/regressao-<data>.json` e o código 0 se nada piorou; com piora, código 30.
- A prova de pixel piora quando passa da base mais `regressao.tolerancia_prova_pixel_pct` (hoje 0).
- Verificações de segurança por arquivo (`verificacoes` no relatório): a saída padrão do `ler` avulso, que sai sem conteúdo, fica em `<saida>/<slug>/saida-padrao.txt` e é varrida contra os nomes de camada, os textos e os trechos do próprio laudo, o caminho, o nome do arquivo e as pastas dele; o relatório guarda só contagens. Termo curto (abaixo de `regressao.varredura_min_caracteres`) é procurado como palavra inteira só no texto livre (`o_que_fazer` e `conteudo`) e conta como achado quando não é palavra dos textos fixos do motor. O gancho de auditoria é conferido em `bruto/*/estrutura.json` e nas recusas, e os linkados usados são contados. Achado, alarme ou linkado usado conta como piora.
- Varredura do job (nº229, item 8; `regressao.executar.verificar_job(item, pasta, python=None)`): no menor arquivo que leu sem erro, a regressão grava a fonte gerada pelo motor (`render.autoteste.gerar_fonte()`) num `.ttf` fora do job e roda `job criar <pasta>/job --kv <arquivo> --fontes <ttf>`, `job proxima <job> --todas` e `sugestao pacote --job <job>`. Ela varre a saída padrão e a de erro dos três, o `estado.json`, `log/eventos.jsonl`, `sugestoes/pacote-modelo.json` e `sugestoes/pacote-specs.json`. O job manda ao Claude o conteúdo de todo job, então nomes e textos de camada não são procurados nele. Procura só duas coisas: segredo (`segredos.detector_padrao().procurar`, linha a linha, só os achados que o detector bloqueia; o sinal de entropia que só registra não conta) e trechos do arquivo de fonte (`chromium.navegador.trechos`, o mesmo de `test_fontes`, em bytes crus, em hex minúsculo e maiúsculo e em base64 nos três alinhamentos). O sha256 da fonte em `estado.json` e o nome do arquivo não contam. O resultado fica em `verificacoes.job`: `segredos`, `fonte`, `falhou`, `codigo_criar`, `codigo_proxima`, `codigo_pacote`, `arquivos_varridos` e `stderr_bytes`.
- `falhou` quer dizer `job criar` ou `sugestao pacote` com código diferente de 0, laudo ausente ou `job proxima` em erro interno ou auditoria. `PORTAO` (10) e `FASE_FALHOU` de fase depois de `ler` não contam, porque a fonte gerada não casa com a do KV do corpus; o código fica no resultado. Os totais são `job_verificados`, `job_segredos`, `job_fonte` e `job_falhas`. `falhas_de_seguranca` soma `job_segredos`, `job_fonte`, `job_falhas` e `job_nao_rodou`, que fica 1 quando nenhum arquivo comparado leu sem erro e o job não roda. O relatório antigo, com `job_modo_c` e `job_modo_c_*`, abre sem erro: os totais são lidos com `.get`, e as chaves antigas são ignoradas.
- Também contam como piora: camada que fica mais grave (lida para degradada ou bloqueante, degradada para bloqueante) sem causa específica, camada que existe na linha de base e some agora (campo `existencia`, com ou sem `mudanca_de_versao`; entra em `camadas_mais_graves`), arquivo da linha de base que sumiu do corpus (`so_na_base`) e arquivo do corpus sem linha de base (`sem_base`). A causa `b3_fontes_conferidas_no_m2` só vale para camada com o alerta `fonte_nao_conferida`.
- A prova de pixel compara as contagens inteiras quando os dois lados as têm; contra a sonda, que grava a porcentagem com 4 casas, a de agora é levada à mesma resolução.
- O relatório leva `base_execucao` (tempo de relógio e paralelo da rodada da sonda, de `execucao.json` da linha de base), e o resumo mostra os dois tempos de relógio, separados das somas por arquivo.

## 12. Plugin e ambiente

### 12.1 Marketplace e plugin

- Marketplace na raiz (`.claude-plugin/marketplace.json`, nome `vapt`, com o plugin `vapt` em `./plugins/vapt`), plugin em `plugins/vapt` (`plugin.json` com nome `vapt`, versão, descrição e autor). A versão fica só no `plugin.json`; o motor lê a versão dali (`vapt.__version__`).
- `plugin.json` não tem `userConfig` (nº229). O valor que o Claude Code guardou numa instalação antiga fica sem uso.
- O plugin não tem ganchos (nº226): nem `hooks/`, nem PreToolUse, nem SessionStart. O que segura o Claude longe dos atos do DA é o próprio motor, que recusa o ato sem console do DA (§12.5), mais a instrução das skills e o pedido de permissão do Claude Code ao usuário.
- Pastas do plugin: `motor/`, `skills/`, `references/`, `scripts/`, `tela/`, `biblioteca-specs/` e `testes/` (§1).

### 12.2 Ambiente do plugin

- Ambiente do plugin em `${CLAUDE_PLUGIN_DATA}`: o preparo (`scripts/preparar_ambiente.py`) não é gancho. Quem o chama é a skill doctor, no passo 1, numa linha só e com timeout de 600000 ms: `python -I -B "${CLAUDE_PLUGIN_ROOT}/scripts/preparar_ambiente.py" --raiz "${CLAUDE_PLUGIN_ROOT}" --dados "${CLAUDE_PLUGIN_DATA}"`. Sem `--raiz` e `--dados`, o script cai nas variáveis `CLAUDE_PLUGIN_ROOT` e `CLAUDE_PLUGIN_DATA`; sem a pasta de dados por nenhum dos dois, imprime a linha de situação e sai com 0, sem preparar nada.
- O preparo roda com o Python do PATH, só com a biblioteca padrão, e nesta ordem: confere a versão do Python contra `ambiente.python_versoes_aceitas`; compara `motor/requirements.lock` com a cópia guardada em `DATA/requirements.lock`; cria o venv, instala o lock com `python -m pip install --require-hashes --no-deps --only-binary=:all: -r <lock>` e instala o motor com `python -m pip install --no-deps --no-build-isolation -e ${CLAUDE_PLUGIN_ROOT}/motor`; confere o ambiente novo com `python -I -B -m vapt --version` e `pip check`; e só depois de tudo certo grava a cópia do lock e `interpretador.json`.
- O lock igual, com `interpretador.json` válido e a mesma raiz do plugin, é o caminho rápido: nada a fazer. O lock igual com outra raiz refaz só a instalação editável. O motor usa um backend de construção próprio (`motor/_construcao/construir.py`), sem setuptools, que só aceita instalação editável. A instalação editável grava um `.pth` com o caminho de `motor/`; como `${CLAUDE_PLUGIN_ROOT}` muda a cada versão do plugin, o preparo tem de refazer esse passo quando o caminho mudar, mesmo com o lock igual.
- Uma trava (`.preparo.trava`) impede dois preparos ao mesmo tempo; a trava mais velha que `ambiente.trava_preparo_max_s` é de um preparo que morreu.
- Chromium fixado: depois do ambiente Python, o preparo confere o headless shell do build que o Playwright do venv pede (`playwright/driver/package/browsers.json`, nome `chromium-headless-shell`) em `${CLAUDE_PLUGIN_DATA}/ms-playwright`. Se a pasta `chromium_headless_shell-<build>` não tem a marca `INSTALLATION_COMPLETE`, ele roda `python -I -m playwright install --only-shell chromium` com `PLAYWRIGHT_BROWSERS_PATH=${CLAUDE_PLUGIN_DATA}/ms-playwright`; já presente, não baixa. Vale também no caminho rápido (ambiente pronto sem o Chromium: `acao` `chromium`). A etapa `chromium` entra em `preparo.json` com `codigo`, `tempo_s` e `baixado`, e `preparo.json.chromium` diz `presente`, `baixado` ou `falhou`. A falha do download não desfaz o ambiente Python: a linha de situação avisa e o doctor confere. O motor aponta o Playwright para a mesma pasta (`vapt.chromium.apontar_playwright`): `PLAYWRIGHT_BROWSERS_PATH` quando já vem definido; no ambiente do plugin, `<pasta de dados>/ms-playwright`; fora dele, o padrão do Playwright.
- O Chromium com janela da tela de briefing (o `chromium` do mesmo build) só é baixado com o aval do DA, gravado em `DATA/aval-chromium-janela.json`, com `python -m playwright install --no-shell chromium`. Sem o aval, nada é baixado e a linha de situação diz o tamanho e que falta o aval (§24).
- Registro: `DATA/preparo.json` (etapas, códigos e tempos) e `DATA/preparo.log` (saída do venv, do pip e do Playwright). Nenhum conteúdo de job passa pelo preparo. A saída é uma linha de situação só, que começa com `Vapt: ` e que o doctor explica ao DA; o código de saída é sempre 0.
- O preparo grava `${CLAUDE_PLUGIN_DATA}/interpretador.json` com o caminho do Python do ambiente, porque `${CLAUDE_PLUGIN_ROOT}` e `${CLAUDE_PLUGIN_DATA}` não existem no Bash do Claude. A skill lê esse arquivo e chama `"<python>" -I -B -m vapt --envelope <comando> ...`.
- O lock só tem hashes de Windows x86-64 com CPython 3.14. Os de Mac entram no porte.

### 12.3 Doctor

```
vapt [--envelope] doctor [--saida <pasta>] [--sem-isolador] [--sem-chromium]
```

- Verificações (`vapt.doctor.verificacoes`): `python`, `ambiente_do_plugin`, `versoes_do_lock`, `psd_tools_composite`, `fonttools`, `playwright`, `pypdfium2`, `kiwisolver`, `scipy_highs`, `encoder_entrega`, `chromium_fixado`, `chromium_janela`, `perfis_da_tela`, `fonte_no_chromium`, `autoteste_render` e as do isolador (um filho dentro do teto e outro que estoura). As versões fixadas do fontTools e do Playwright saem dos metadados, sem importar o fontTools.
- `fonte_no_chromium` faz um carregamento de verdade: uma fonte sintética gerada num filho com o fontBuilder, servida pela rota própria no loopback, carregada pelo `@font-face` e conferida por CDP (face `isCustomFont` com o nome PostScript do arquivo), com a contagem de cópias no cache. `autoteste_render` confere o caminho PDF e PDFium do render com a fonte gerada pelo motor. Sem o Chromium, as duas saem `pulado`; `--sem-chromium` pula as duas (desenvolvimento), e `--sem-isolador` pula o teste do isolador.
- `perfis_da_tela` apaga, com aviso, as pastas de perfil `dsd-tela-` órfãs.
- Sem `--saida`, o `doctor.json` (`doctor/1`) vai para a pasta de dados do plugin, quando o motor roda no ambiente do preparo; fora dele, só com `--saida`.
- Códigos: 0 quando nada falhou (avisos não contam); 3 (`RECUSADO`, situação `bloqueado`) quando alguma verificação falhou; 9 (`NAO_DISPONIVEL`) quando o único problema é o isolador que o sistema não tem.
- A verificação que para com erro interno (`doctor._quebrou`) pede ao Claude para conferir a instalação de novo e, se voltar, avisar a Trezion com o nome da verificação. A skill `doctor`, no erro do motor (código 1 ou 2), roda o doctor uma vez mais e, se voltar, diz ao DA, sem comando, que é caso para avisar a Trezion.

### 12.4 Skills e passos comuns

| Skill | O que faz | `disable-model-invocation` |
|---|---|---|
| `novo-job` | cria o job, roda as fases pelo `job proxima` e abre a tela | `true` |
| `continuar` | retoma um job: roda a próxima fase do motor ou reabre a tela | `true` |
| `doctor` | prepara e confere o ambiente | sem a chave |
| `ler-spec` | liga os trechos da folha de spec aos campos do Vapt (`sugestoes/mapeamento-specs.json`) | `false` |
| `sugerir-funcoes` | sugere a função de cada camada (`sugestoes/sugestoes.json`, §26) | `false` |

- `novo-job` tem `references/` com `fluxo.md`, `glossario.md` e `regras-do-modelo.md`; `sugerir-funcoes` tem `references/taxonomia-funcoes.md`.
- `plugins/vapt/references/passos-comuns.md` guarda os passos comuns das skills continuar, ler-spec, novo-job e sugerir-funcoes, com as seções "Ambiente", "Pasta do job", "Dica do caminho absoluto", "Abrir a tela" e "Regras de leitura". As seções são citadas pelo título, e o arquivo não cita número de passo de nenhuma skill. O doctor fica fora.
- Cada skill lê o arquivo com Read na abertura. A ferramenta Read devolve o texto cru, sem a troca de `${CLAUDE_PLUGIN_ROOT}` que o Claude Code faz no texto da skill. Por isso a comparação do `plugin_root` com `${CLAUDE_PLUGIN_ROOT}` fica no passo de ambiente de cada SKILL.md, e o `passos-comuns.md` diz só o que fazer quando eles diferem, sem citar a variável. Cada skill guarda a frase mínima do PY e do `interpretador.json`, a linha `tela abrir` no próprio passo, "só pelo envelope", a proibição "Nunca leia" e as três razões da leitura, porque os testes conferem isso por skill.
- "Abrir a tela" traz só a linha do motor e o significado de `pede`. Cada skill diz o que faz:
  - continuar: `seguir_job` volta ao passo das fases do motor uma vez só; se a tela recusar de novo com o mesmo `pede`, ela explica e para. `doctor` roda `/vapt:doctor`. Sem `pede`, vale o que o `o_que_fazer` cita.
  - sugerir-funcoes: `seguir_job` indica `/vapt:continuar`, porque ela não roda `job proxima`. `doctor` roda `/vapt:doctor`.
  - novo-job e ler-spec: explicam e param.
- As skills chamam só comandos do Claude: `doctor`, `job criar`, `job proxima`, `job estado`, `job trocar-entrada`, `job remover-entrada`, `tela abrir`, `sugestao pacote` e `sugestao importar`. Nenhuma chama um ato do DA (`humano.COMANDOS`, `humano.ATOS_DA_TELA`), e nenhuma repassa ao DA um texto que mande ao terminal.

### 12.5 Disparo humano (`vapt/humano.py`)

Render, aprovação, entrega e confirmações só partem do DA, pela tela ou por um console interativo dele. O Claude nunca dispara.

| Nome | Valor |
|---|---|
| `COMANDOS` | os comandos que só partem do DA: `render`, `linkado confirmar`, `spec confirmar`, `briefing confirmar`, `aprovar`, `entregar`, `parametros-entrega` |
| `ATOS_DA_TELA` | os atos que só existem como botão da tela, sem comando: `familia confirmar`, `fonte como imagem`, `formatos digitados`, `familia trocar arquivo`, `familia separar`, `familia juntar`, `familia copiar layout` |
| `ATOS_SEM_BOTAO` | os atos do DA que a tela ainda não tem: `entregar`, `parametros-entrega` |

- `console_interativo()` devolve `(ok, motivo)`. Recusa o modo envelope (`modo_envelope`), o ambiente aberto pelo Claude (`VARIAVEIS_DO_CLAUDE`, motivo `processo_aberto_pelo_claude`), o painel de terminal do app do Claude (`MARCAS_DO_PAINEL`, `VARIAVEIS_DO_PAINEL` ou o processo `claude.exe` entre os pais, motivo `terminal_do_claude`; nº160), o console que não é interativo (`sem_terminal`) e a cadeia de pais ilegível (`cadeia_de_processos_ilegivel`). No Windows, a entrada e a saída padrão têm de ser um console de verdade e o processo tem de ter janela de console (`plataforma.console_interativo`).
- `exigir(comando)` confere o console e emite o `Disparo` (meio `terminal`, origem `da`); levanta `ErroHumano` com o motivo quando não é uma pessoa num console. O caminho pelo console fica no motor só para os testes e para a Trezion, e nenhum texto que chega ao DA o cita.
- `exigir_tela(comando, sessao, confirmado, alvo=None)` emite o Disparo da tela (meio `tela`; nº159). Só o servidor da tela chama, no processo de fundo, depois do clique do DA confirmado no diálogo da própria janela. A sessão da tela (`abrir_sessao_tela`, `fechar_sessao_tela`) só abre num processo sem o modo envelope e sem as marcas do Claude e do painel (`ambiente_da_tela`). No modo de teste da tela, o Disparo sai com meio `medicao` e origem `fixture_de_teste`, que o portão de entrega recusa.
- `Disparo(comando, meio, usuario, maquina, quando, selo, origem, alvo)` leva um selo aleatório guardado neste processo. Quem grava o que só o DA pode gravar confere o selo com `conferir(disparo, comando, consumir=False, alvo=None)` e o gasta com `gastar(disparo)`. O selo preso a um alvo só serve àquele alvo: o render da tela de um formato nunca renderiza outro. O selo sem alvo (o do console) serve a qualquer formato. Não há parâmetro que pule a conferência.
- `ler(pergunta)` lê as respostas do DA só pelo console.
- A recusa: `o_que_fazer(comando)` dá `O_QUE_FAZER` aos atos que a tela tem e `O_QUE_FAZER_SEM_BOTAO` aos de `ATOS_SEM_BOTAO`; `linha_recusa(comando)` dá a linha humana "O ato X é só do DA, e o Vapt recusou este pedido.". `TEXTO_MOTIVO` explica ao DA os motivos `terminal_do_claude` e `cadeia_de_processos_ilegivel`.

Risco residual declarado (nº226): um processo do mesmo usuário, fora do Claude, com acesso ao console ainda passa pela conferência. O processo pai que já terminou some da foto, e a cadeia para nele; um comando comum que abre um console de verdade filho do Explorador de Arquivos, com o ambiente limpo, passa pela conferência inteira. O que segura esses caminhos é a instrução das skills e o pedido de permissão do Claude Code ao usuário. No Mac, a cadeia de pais não é lida, só as marcas. Os riscos da tela (outro processo local do mesmo usuário, uma ferramenta que controle a tela e clique no botão, os cookies do perfil) estão em §24.

### 12.6 Texto que vai ao DA não manda ao terminal

O DA nunca roda comando (nº159). Nenhum texto que o motor pode pôr num envelope (o `o_que_fazer`, as linhas humanas, a mensagem de erro, o `FIM`, a recusa e a verificação do doctor) manda alguém rodar comando de terminal. Os comandos continuam no motor só para os testes e para a Trezion.

Regras dos textos:
- ato do DA que tem botão na tela (render, aprovar, valor de spec, linkado, família, "Salvar e seguir", que deriva): é um clique do DA na tela, e o Claude abre a tela (`/vapt:continuar`), no estilo de `humano.O_QUE_FAZER`;
- ato do DA ainda sem botão (`entregar`, `parametros-entrega`): é decisão do DA, e o texto diz que o botão ainda não existe na tela, no estilo de `humano.O_QUE_FAZER_SEM_BOTAO`;
- passo do Claude: cita a skill (`/vapt:continuar`, `/vapt:doctor`, `/vapt:sugerir-funcoes`) ou "Peça ao Claude", nunca a linha de comando;
- erro de uso: explica o argumento errado sem comando. Ficam com o nome da opção só os erros de uso de comandos que o DA nunca vê (`job criar`, pela skill `novo-job`; `job trocar-entrada`; `regressao` e `sugestao acerto`, da Trezion e dos testes), listados com o motivo em `USO_PELO_NOME_DA_OPCAO`;
- comando de terminal fica só no `--help` do argparse, nas docstrings, nos comentários, nos docs e nos testes; as perguntas do console interativo (`humano.ler`, `perguntar`, a sessão do `spec confirmar`) também ficam, porque nunca vão a envelope.

Textos fixos que seguem a regra:
- `humano.O_QUE_FAZER`: "Isto é um clique seu na tela do Vapt, com a confirmação na própria janela. Peça ao Claude para abrir a tela do job e faça o clique lá. O Vapt recusa este ato quando ele parte do Claude.";
- `tela.O_QUE_FAZER_RECUSA`: briefing ausente, rascunho, desatualizado ou com problema e fase desatualizada pedem ao Claude para seguir o job e abrir a tela de novo; navegador ausente, que não abriu ou que não respondeu e o erro interno pedem ao Claude para conferir a instalação (doctor);
- `job/fases.SE_A_FASE_FALHA`: "Peça ao Claude para seguir o job; se a falha voltar, peça a ele para conferir a instalação do Vapt (doctor).", no `o_que_fazer` das cinco fases da esteira. O `FIM` diz que o resto do job é clique do DA na tela e que a entrega ainda não tem botão;
- `estado_do_job` e `job/nucleo`: a pasta que não é job, a trava ocupada, a fase que falhou ou não rodou, a entrada alterada fora do motor e o arquivo de entrega aberto pedem ao Claude, sem comando;
- `cli.py`: o erro de argumento e o erro interno (§4.4).

Teste (`testes/test_humano_textos_da.py`):
- a varredura lê, pelo `ast`, toda constante de texto de todo módulo de `motor/vapt` e falha em subcomando do motor (com ou sem o prefixo `vapt`, com ou sem aspas), comando entre aspas, `python -m` (e `py -m`, `python3.12 -m`), `cmd`, "execute", "chame o comando", opção de linha de comando, "no terminal" (e "num terminal", "terminal próprio", "terminal interativo", "abra um terminal"), "rode", "rodar", "digite", "linha de comando", "Prompt de Comando", PowerShell e `<pasta>`;
- o texto montado por `+`, `%` ou f-string é dobrado com as constantes do módulo, e o pedaço que só se sabe em tempo de execução vira um espaço;
- fica fora o que nunca vai a envelope: docstring, `--help` e nome de opção do argparse, nome de opção sozinho (argv de processo filho), palavra solta de enum (`'terminal'`, `'digitar'`), argumento de `ler`, `perguntar`, `saida` e `input`, constante `PERGUNTA*` (console interativo) e o bloco `if __name__ == '__main__'`;
- o envelope inteiro de cada comando do motor, numa pasta que não é job e com o console recusado, passa pelo mesmo padrão (menos `doctor`, `regressao` e `job criar`, com o motivo), e também o do erro de argumento e o do erro interno;
- a recusa de cada comando de `humano.COMANDOS`, pelo próprio comando com o console recusado; `ATOS_SEM_BOTAO` contra os atos da tela; o `_quebrou` do doctor; e um autoteste com textos ruins, textos bons e montagens sintéticas.

Risco que fica: um texto montado de variável que só se sabe em tempo de execução, como um nome de comando lido de outro arquivo, escapa da varredura do código; o envelope de comando num job de verdade é conferido só pelos testes de cada módulo; os textos do console interativo citam a resposta a digitar, porque só quem já está num console próprio os lê.

## 13. Testes

- Rodar: `.venv/Scripts/python.exe -m pytest plugins/vapt/testes --basetemp=<pasta de trabalho fora do repositório> -p no:cacheprovider`.
- Para um conjunto pequeno de testes puros: `VAPT_RASTRO_SEM_JOB=desligado <python do ambiente> -m pytest <arquivos> -q -p no:cacheprovider`, de dentro de `plugins/vapt`.
- `testes/conftest.py` dá as fixtures comuns, com nome único: `kv_psd`, `python`, `pessoa`, `rastro_sem_job` e os jobs de cada assunto (por exemplo `job_der`, `job_galeria`, `job_grupo`, `job_spec`, `job_palco`, `modelo_hostil`). Três fixtures automáticas valem em todo teste: `_rastro_sem_job_desligado_na_sessao` (a sessão inteira com `VAPT_RASTRO_SEM_JOB=desligado`), `_rastro_isolado` e `_modo_envelope_desligado`. Todo material de teste é sintético e gerado na hora.
- `testes/apoio/` é o pacote de apoio, que o pytest não coleta. `apoio/material.py` dá `psd_minimo()` (bytes de um PSD RGB de 1 x 1 sem camadas, escrito à mão), e `apoio/job.py` dá as constantes `RAIZ_PLUGIN`, `PASTA_MOTOR` e `PASTA_PACOTE`. Os módulos comuns são `laudo` (camada e laudo validados contra laudo/1 por padrão), `estrutura`, `disparo` (o console do DA, o Disparo, o registro), `confirmacao` (o carimbo da confirmação), `job`, `servidor` (entrar, pedir, escrever, ato, servidor_tela; o teto do pedido é de 180 s), `pagina` (o objeto `Pagina`, as esperas por sinal e `esperar_ate` com teto), `leitura` e `material`. Os helpers de um assunto moram no módulo do assunto (`apoio/derivacao`, `ds`, `fontes`, `render`, `specs`, `sugestao`, `skills`, `grupo`, `sangria` e os outros).
- PSD com camadas, smart object e casos de recusa são gerados na hora por `testes/sinteticos/` (leitor-laudo), numa pasta temporária. Nenhum PSD fica gravado no repositório.
- Teste não importa outro teste nem o conftest, e fixture usada por mais de um arquivo mora no `conftest.py`. `testes/test_apoio_dos_testes.py` falha quando um `test_*.py` importa outro ou o conftest, e quando uma fixture vem de outro arquivo.
- Nenhuma espera por tempo fixo. A página é esperada pelos sinais que já publica (`data-pronto`, `data-rascunho`, o selo), e disco e processo por `esperar_ate` com teto. `reduced_motion` é `reduce` por padrão. A entrada na tela é pelo cookie.
- As varreduras do `tela.js`, `tela.html` e `tela.css` como texto ficam em `test_fonte_da_tela.py`, com um leitor único.
- O comentário e a docstring dizem a regra que vale e o porquê dela. A história (em que entrega entrou, quem pediu, em que dia, quem reviu) fica no histórico técnico, no CHANGELOG e no git. `testes/test_comentarios_sem_historia.py` lê os comentários e as docstrings das áreas de `AREAS_LIMPAS` (`motor/vapt`, `motor/_construcao`, `scripts`, `dev` e a página, em `tela/`) e falha nas marcas de `PADROES`: versão, marco, item de trabalho, data, processo, pessoa e mudança. Na página falha também a marca `numero-neutro`, que só o `test_limites` lê, e só no motor. Quem separa comentário de código no js, no css e no html é `dev/so_comentarios.py`. O número de decisão fica, porque aponta o porquê em `docs/decisoes.md`. O termo em uso que tem a forma de uma marca (o código de regra do laudo, o degrau da escada da família, o marcador do JPEG) entra em `EXCECOES`, com o motivo, o arquivo e o trecho exato; a exceção que não libera mais nada também falha.

Testes de foto: guardam o comportamento medido como sha256 ou campo a campo, e uma mudança que só mexe em texto, comentário ou organização não pode mexer neles. Trocar um valor gravado pede, na mensagem do commit, a explicação da diferença.

| Teste | O que guarda |
|---|---|
| `test_layout_caracterizacao.py` | o layout de quatro KVs sintéticos, um sha por campo |
| `test_transformacao_foto.py`, `test_transformacao_foto_folgas.py` | os lugares que levam uma caixa do documento ao formato pela transformação do elemento, por semente |
| `test_edicao_geometria_foto.py` | a geometria pura da edição de `tela/edicao.py`, por semente |
| `test_texto_corpus.py` | o que a medida, o render, o palco e a tela fazem com o mesmo texto, sem Chromium |
| `test_tela_estado_servido.py` | o estado que a tela serve (`vapt.tela.estado`), em `SHAS` |
| `test_confirmacao_da_galeria.py` | o sha de cada versão da galeria (`SHAS_DA_GALERIA`) |
| `test_rede_da_galeria.py` e `testes/sinteticos/rede-da-galeria.json` | a galeria de versões gravada campo a campo |

## 14. Pendências

O que o motor ainda não faz, ou faz com um limite declarado. Cada pendência fica aqui até o código mudar.

Fundação:
- O detector de números sem fonte cobre comparações e constantes em maiúsculas. Número de regra escondido em argumento padrão de função ou em chamada (`round(x, 3)`, `max(a, 8)`) não é pego; quem lê o código na entrega cobre esse caso.
- `--envelope` só vale antes do subcomando.
- A trava do job (`.vapt.trava`) não detecta processo morto: depois de uma queda, quem apaga o arquivo é quem segue o `o_que_fazer` da trava ocupada. Só a tela tira a trava de um processo de fundo dela que morreu (§7.4).
- `interpretador.json` e `preparo.json`, gravados pelo preparo só com a biblioteca padrão, ainda não têm esquema em `motor/schemas`; o doctor lê os dois de forma defensiva.
- `segredos.entropia_min_bits` só registra; o código ainda não lê o sinal de entropia como bloqueio (§6).

Fontes:
- O OTS do Chromium sanitiza a fonte carregada pela página antes de usar (arquitetura 7.1, a confirmar): o teste mostra que fonte malformada é recusada no filho antes de chegar ao Chromium, mas não testa o OTS.
- Faux bold, escala de trecho e caixa de parágrafo ficam sem comparação de largura (motivo registrado).

Specs:
- Frase solta (a área segura, a borda, a qualidade de JPG) só vira valor por proposta de mapeamento (do Claude ou da curadoria da biblioteca); sozinho, o motor reconhece só rótulo seguido de valor.
- O `vapt validar` marca área útil, faixas, área segura e borda como `nao_verificado`, com o motivo `conferido_no_pixel_na_entrega`: quem confere esses campos no pixel é a validação da entrega (§27).

Render:
- Caixa de parágrafo: a quebra é do motor, pela largura da caixa e pela palavra; hifenização e justificação completa do Photoshop não são refeitas.
- Faux bold, faux itálico, sublinhado, tachado, traço de texto, escala de trecho, deslocamento de linha de base, warp de texto e efeitos de texto (exceto ColorOverlay normal e opaco) não são desenhados (registro).
- Pilha acima de texto é composta isolada: ajuste ou mesclagem diferente da normal que cruza o texto de baixo vira decisão do DA (`efeito_sobre_texto_sem_aplicar`).
- Smart object linkado: a máscara e os efeitos da camada não entram (registro).

Derivação:
- Ajuste global aplicado ao formato inteiro: a derivação devolve o formato (`ajuste_global_sem_aplicar`, decisão 99), e o render não aplica o ajuste no formato inteiro.
- A caixa do elemento é a caixa de tinta das camadas, sem a máscara: a máscara só entra na área onde um ajuste atua.

## 15. Camadas do motor

O motor é dividido em unidades. Unidade é o pacote de `motor/vapt` (pasta com `__init__.py`) ou o módulo solto da raiz (por exemplo `limites.py`). Os nomes do `vapt/__init__.py` não são unidade. Cada unidade mora numa camada, e a ordem das camadas é a lista `ORDEM` de `testes/test_camadas_do_motor.py`.

### 15.1 A ordem

| Camada | Unidades | O que fazem |
|---|---|---|
| 0 | `base`, `limites`, `vocabulario`, `plataforma`, `rastro`, `resultado`, `caminhos_do_job`, `arquivos`, `arquivos_do_job`, `arquivos_da_entrega`, `estado_do_job`, `modo_envelope`, `segredos`, `contratos`, `humano`, `chromium`, `cor`, `texto`, `layout`, `auditoria` | A base, que não depende de ninguém acima dela |
| 1 | `leitor`, `fontes`, `specs`, `laudo`, `ds` | Leem o que vem de fora: o PSD, as fontes, as folhas de spec |
| 2 | `job` | Guarda o estado do job e monta a esteira com as fases das unidades de baixo |
| 3 | `derivacao`, `briefing` | O briefing e a derivação dos formatos |
| 4 | `render` | A peça desenhada em arquivo |
| 5 | `entrega` | A aprovação e a entrega do job pronto |
| 6 | `tela`, `sugestao`, `doctor`, `regressao`, `cli`, `__main__` | O que o DA toca e os pontos de entrada |

### 15.2 A regra

- Uma unidade importa a própria camada e as de baixo. Nunca importa uma camada de cima.
- `CONHECIDAS` fica vazia. Para aceitar um import contrário de propósito, entra uma linha `{(arquivo, unidade de destino): quantidade}` com o motivo. A lista só encolhe: quantidade a mais ou a menos que a registrada falha.
- Toda unidade tem camada, e a `ORDEM` não guarda nome de unidade que não existe.
- O job fica acima de tudo o que ele importa (`test_o_job_fica_acima_de_cada_unidade_que_ele_importa`). Na mesma camada, um import de volta para o job passaria pela guarda.
- `ds`, `specs`, `fontes` e `entrega` não importam o job (`PACOTES_SEM_O_JOB` de `testes/test_estado_do_job.py`). Os atos do DA em `specs` e `fontes` usam `estado_do_job.Trava` e `arquivos_do_job.registrar_evento`, e recebem a medida das fases por argumento: `fases_em_dia`, só por nome e obrigatório, que a tela passa (`nucleo.FasesEmDia`). Quem esquece o argumento leva `TypeError` na chamada, antes de gastar o Disparo e de tocar no job.
- briefing e derivação ficam na mesma camada, e o ciclo entre eles não é vigiado.

### 15.3 Guardas próprias de alguns pacotes

| Pacote | O que pode importar | Teste |
|---|---|---|
| `vapt/base` | Só a biblioteca padrão (`enum`). Um processo novo que importa a base carrega só `vapt`, `vapt.base` e `vapt.base.protocolo` | `test_base_protocolo.py` |
| `vapt/texto` | A biblioteca padrão, `vapt.limites`, `vapt.vocabulario` e o próprio `vapt.texto` | `test_regras_do_texto_no_nucleo.py` |
| `vapt/layout` e `vapt/texto` | Nunca `derivacao`, `render`, `tela` nem `briefing` | `test_camadas_do_motor.py` |
| `vapt/vocabulario` | Só a biblioteca padrão (§16) | `test_vocabulario.py` |
| `vapt/segredos.py` | A biblioteca padrão e a camada 0 | `test_segredos_na_camada_0.py` |
| `vapt/arquivos_da_entrega.py` | `os`, `re`, `datetime`, `Path`, `arquivos` e `caminhos_do_job` | `test_invalidacao_da_entrega.py` |

Pares limpos, conferidos um a um: `fontes` não importa `tela`, `render` nem `derivacao`; `derivacao` não importa `tela` nem `render`; `render` não importa `tela`.

### 15.4 Onde mora cada peça

A peça que só lê o dado de baixo mora com o dado. O efeito que a camada de cima quer depois da de baixo é chamado pela de cima.

- `vapt/base/protocolo.py`: o protocolo do processo filho (§8.2). `CodigoFilho` (`IntEnum` de 0 a 5: `OK`, `BUG`, `ARGUMENTOS`, `RECUSADO`, `MEMORIA`, `AUDITORIA`), `LINHA_LIBERAR` (`b'iniciar\n'`) e `ESQUEMA_SAIDA` (`'filho/1'`). Os sete filhos importam daqui, e `plataforma` reexpõe `LINHA_LIBERAR`.
- `vapt/auditoria.py`: o gancho de auditoria dos filhos. Os sete filhos importam `from vapt import auditoria`.
- `vapt/estado_do_job.py`: `ErroJob`, `caminho_estado`, `conferir_job`, `ler_estado`, `Trava` e `pid_da_trava`. Fica fora de `vapt/base` porque lê o estado por `arquivos_do_job`, que carrega `contratos`. `job/nucleo.py` reexpõe os seis nomes, como o mesmo objeto, e é dono de `gravar_estado`, `agora` e `registrar_evento`.
- `vapt/arquivos_da_entrega.py`: a invalidação da entrega (`pasta_anterior`, `invalidar`, `apagar_previa_e_aprovacao`) e os nomes da pasta da entrega. É o único lugar dos literais `'anteriores'` e `'aprovacao.json'`. O job chama o dono por import dentro da função (§7, §27).
- `vapt/modo_envelope.py`: `ativo()` e `definir(valor)`, sem nenhum import. A CLI liga ou desliga o modo antes do primeiro `parse_args`, e `humano` o lê sem importar a CLI. Sem CLI no processo (a tela), o modo fica desligado.
- `vapt/segredos.py`: o detector de segredos, usado pela sugestão, pelas specs e pela regressão (§26).
- `vapt/laudo/conteudo.py`: `textos_da_camada`, `layer_id` e `conteudo_para_resultado`. Leem só o laudo.
- `vapt/specs/pacote.py`: o pacote das specs que vai ao Claude (§20).
- `vapt/derivacao/confirmacao.py`: `familia_sem_confirmacao`, `proposta_sem_confirmacao` e `derivacao_sem_confirmacao`, a regra da família confirmada lida da derivação e do briefing. O portão da entrega e o render a chamam (§21, §27).
- `vapt/tela/salvar.py`: o gravador do briefing a partir do rascunho da tela (§22, §24). Fica na tela porque monta a partir do rascunho, do estado, das funções e da prévia gravada.
- `cli.GRAVAM_O_PACOTE_DO_MODELO = ('ler',)`: a CLI grava `sugestoes/pacote-modelo.json` depois do comando `ler` do job, dentro do `try` de `_executar` e nunca no `finally`. A ordem é: confere os pacotes, lê, grava, confere de novo (§4).
- `briefing confirmar`: o grupo de subcomandos é do `briefing`, e a tela pendura o `confirmar` nele (§4, §22). Sem o briefing, a tela não pendura nada.

### 15.5 O que a guarda não vê

- Só conta o import escrito no código, no topo ou dentro de função, absoluto ou relativo. `importlib.import_module` e `__import__` passam.
- Pasta do motor sem `__init__.py` não conta como unidade.
- A guarda conta a aresta direta entre duas unidades. O caminho por um terceiro pacote fica fora.

## 16. Vocabulários

Cada vocabulário que mais de um pacote usa tem um dono. Os outros lugares derivam dele: o Python por import, o `tela.js` pela tabela da página (16.3) e os esquemas por `$ref` (§5). Onde não dá para derivar, um teste de paridade amarra a cópia ao dono. Nenhum hash lê os bytes de um esquema ou de um vocabulário: trocar o dono de lugar não muda as fases, a impressão da derivação, o registro nem o contrato do render.

### 16.1 Quem é dono de cada vocabulário

| Vocabulário | Dono (módulo, nomes e apelido) | Quem deriva |
|---|---|---|
| As 21 funções de camada: id, classe, rótulo, rótulo com artigo, nome curto, se viaja e a linha que explica a função | `vapt/vocabulario/funcoes_de_camada.py`, `FUNCOES` e as tabelas que saem dela, apelido `vf` | Import: `briefing/modelo` (`FUNCAO_FORA`, `FUNCAO_ESTRUTURA`, `FUNCAO_INDETERMINADO`, `FUNCAO_AJUSTE`, `SEM_GEOMETRIA`, `INVERSA_DECISAO_10` e `CLASSES`), `render/contrato.FUNCAO_FORA`, `laudo/__init__`, `tela/estado.NOMES_DAS_FUNCOES`, `derivacao/diferenca`, `derivacao/galeria`, `layout/edicao.FUNCOES_DA_MARCA`, `tela/funcoes.opcoes` e `sugestao/importar.funcoes_da_taxonomia`. Tabela da página: `FUNCOES`, `CLASSES_FUNCAO`, `INVERSA`, `CONTEUDO` e `FUNCOES_QUE_VIAJAM` do `tela.js`. `$ref`: `funcao` e `funcao_da_decisao_10`. Paridade: `sugestao/acerto.FUNCOES_DO_GABARITO`, os ids e o rótulo em negrito de `taxonomia-funcoes.md`, as classes de `tela.css` (`[data-classe]`) e os enums de `vocabulario-1.json` |
| As 8 regras de escala: id, rótulo e texto | `vapt/vocabulario/regras_de_escala.py`, `REGRAS`, apelido `vreg` | Import: `derivacao/escala.REGRAS` (`vreg.IDS`), `derivacao/diferenca.REGRAS` e as regras de `tela/funcoes.opcoes`. Tabela da página: `REGRAS` e `REGRAS_TEXTO`. `$ref`: `regra_de_escala` |
| A origem do Disparo, o meio e a regra do modo de teste | `vapt/vocabulario/origem_do_disparo.py`, `ORIGEM_DA`, `ORIGEM_FIXTURE`, `ORIGENS`, `MEIO_TERMINAL`, `MEIO_TELA`, `MEIO_MEDICAO`, `MEIO_IMPORTAR_TESTE`, `de_teste` e `disparo_de_teste`, apelido `vori` | Import: `humano`, `briefing/modelo`, `tela/salvar`, `specs/modelo`, `specs/confirmar`, `specs/digitados`, `fontes/como_imagem`, `render/contrato`, `derivacao/proposta.ORIGENS_DO_APAGADO`, `tela/estado`, `tela/servidor`, `tela/edicao`, `entrega/portao` e `entrega/nucleo_aprovar`. `$ref`: `origem_do_disparo` e `origem_do_disparo_ou_nulo` |
| Os tipos de arquivo da entrega | `vapt/vocabulario/tipos_de_arquivo.py`, `JPG`, `PNG`, `TIPOS`, `MIME`, `NA_TELA`, `NA_FOLHA` e `COMBINACOES`, apelido `vtip` | Import: `specs/confirmar.TIPOS_MIME`, `tela/estado.TIPOS_NA_TELA`, `specs/modelo.TIPOS_DA_TELA`, `tela/servidor.MIME_IMAGEM`, `entrega/codificar` e `entrega/validar`. Tabela da página: `TIPOS_DE_ARQUIVO` e `NOMES_DOS_TIPOS`. `$ref`: `tipo_de_arquivo` e `tipo_de_arquivo_ou_nulo` |
| Os códigos de motivo que cruzam pacotes | `vapt/vocabulario/motivos.py`, `SPEC_POR_CONFIRMAR`, `MESTRE_POR_CONFIRMAR`, `FAMILIA_SEM_CONFIRMACAO`, `FORMATO_DEVOLVIDO`, `QUEBRA_SEM_MEDIDA`, `QUADRO_SEM_ESCOLHA`, `FALTA_SENTIDO`, os avisos da galeria (`AVISOS_DA_GALERIA`), `MARCAS_DA_GALERIA` e `MARCA_GERAL`, apelido `vmot` | Import: derivação, render, briefing, tela, entrega. Tabela da página: `codigos`, `marcas_da_galeria` e `marca_geral` |
| Os códigos e os textos que só a tela usa | O módulo da tela que os emite, sem apelido (`servidor`, `estado`, `atos`, `tarefas`, `funcoes`, `rascunho`, `edicao`, `diferenca`) | Tabela da página: `codigos`, `recusas`, `textos`, `tarefas_vivas`, `pendencias_do_passo_2`, `alinhamentos_do_texto`, `folga_escala` e `campos_do_servidor` |
| O item de edição comum ao briefing e ao rascunho da tela | `motor/schemas/edicao-1.json` (`urn:vapt:schema:edicao:1`), as 16 propriedades e as 5 regras | `$ref`: `briefing-1.json` e `rascunho-tela-1.json`. Paridade: o enum de `acao` com `tela/edicao.ACOES`, e os valores de `acao` escritos no `tela.js` contidos em `ACOES` (`test_tela_vocabulario.py`) |
| Os enums dos esquemas | `motor/schemas/vocabulario-1.json` (`urn:vapt:schema:vocabulario:1`) | `$ref` em vários esquemas (§5). Paridade: os donos em Python (`test_esquemas_ref.py`) |
| Os códigos do espelho dos formatos digitados | `specs/digitados.MENSAGENS` | Paridade: os literais comparados com `e.codigo` no `tela.js`. O espelho roda a cada tecla e fica no JS (§20) |

### 16.2 Os donos em `vapt/vocabulario`

- O pacote tem o `__init__.py` vazio. Os donos só importam a biblioteca padrão (`typing`): nunca `contratos`, `jsonschema` nem pacote de feature. Um teste num subprocesso confere que `import vapt.vocabulario.*` só carrega `vapt` e `vapt.vocabulario`.
- Os donos são `.py` porque `regressao/executar.vocabulario_do_motor` monta o vocabulário da regressão com as constantes de texto dos `.py` (§11).
- `funcoes_de_camada.py`: `Funcao(NamedTuple)` com `id`, `classe`, `rotulo`, `com_artigo`, `curto` (texto ou None) e `viaja`. `FUNCOES` fica na ordem dos botões do passo 2: `fundo`, `imagem`, `sujeito`, `veu_de_legibilidade`, `grafismo`, `titulo`, `texto_de_apoio`, `cta`, `icone_de_cta`, `url_ou_contato`, `texto_legal`, `informacao_de_evento`, `destaque_numerico`, `logo_principal`, `assinatura_institucional`, `selo`, `logo_de_parceiro`, `ajuste_global`, `estrutura`, `fora_da_peca` e `indeterminado`. Exporta `IDS`; `FORA`, `ESTRUTURA`, `INDETERMINADO` e `AJUSTE`; `SEM_GEOMETRIA`; `DECISAO_10` e `INVERSA_DECISAO_10`; `CLASSE`, `ROTULO`, `COM_ARTIGO`, `CURTO` e `TEXTO`; `COM_ARTIGO_GERAL`, `NOME_GERAL` e `CURTO_GERAL`; `ROTULOS_DAS_CLASSES`; `CONTEUDO_DA_TELA` (as funções de texto e de marca) e `QUE_VIAJAM` (nº219).
- O ícone de CTA é da classe `marca`: no passo 2, na regra do esticar (§25) e na taxonomia da skill sugerir-funcoes (nº232, 7).
- "Conteúdo" tem dois sentidos de propósito. Na tela, `vf.CONTEUDO_DA_TELA` são as funções de texto e de marca. No solver, `solver.conteudo_da_derivacao` inclui também o sujeito e o indeterminado. Os nomes de restrição (`escala_minima_de_conteudo`, `escala_de_conteudo`) e as chaves `'conteudo'` dos registros ficam, porque entram nos hashes.
- `regras_de_escala.py`: `Regra(id, rotulo, texto)` na ordem `largura`, `altura`, `lado_curto`, `lado_longo`, `raiz_area`, `constante`, `contain` e `cover`. Exporta `IDS`, `ROTULO` e `TEXTO`.
- `origem_do_disparo.py`:
  - `de_teste(registro, chave='origem', sem_origem=None)` devolve `registro.get(chave, sem_origem) != ORIGEM_DA`. `sem_origem` é o que vale quando a chave falta: `None` conta o registro como de teste, `ORIGEM_DA` como do DA. O meio não entra.
  - `disparo_de_teste(por)` é `por.get('meio') == MEIO_MEDICAO or de_teste(por, sem_origem=ORIGEM_DA)`.
  - Cada lugar escolhe o padrão. A falta conta como teste nos linkados e nos digitados do portão e do contrato do render, no texto como imagem do contrato, em `digitados.na_tela`, em `tela/estado.textos_como_imagem_na_tela` e em `portao.familia_sem_confirmacao`. A falta conta como do DA nas ações de spec (`chave='por'`) e nos quatro campos de `parametros/entrega.json`. O portão da aprovação e `nucleo_aprovar` usam `disparo_de_teste`. A rede é `test_rede_do_modo_de_teste.py`.
  - O mapeamento do rascunho para o Disparo em `tela/estado` e em `tela/salvar` faz outra pergunta e guarda a própria polaridade. A origem do apagado em `derivacao/proposta`, a `origem_geometria` e a origem da quebra (`da` e `proposta`) são outros vocabulários.
- `tipos_de_arquivo.py`: `TIPOS = (JPG, PNG)` decide a ordem gravada. `NA_TELA` é `{'jpg': 'JPEG', 'png': 'PNG'}` e `NA_FOLHA` é `{'jpg': 'JPG', 'png': 'PNG'}`. `NA_FOLHA` entra na impressão da confirmação e por isso não muda.
- `motivos.py` guarda só os códigos que cruzam pacotes.

Um módulo que já exportava o nome o guarda como apelido do dono, por exemplo `briefing/modelo.ORIGEM_FIXTURE` e `derivacao/nucleo.MOTIVO_SPEC_POR_CONFIRMAR`.

### 16.3 Os apelidos e o teste de AST

Cada dono tem um apelido fixo: `from vapt.vocabulario import funcoes_de_camada as vf`, e do mesmo jeito `regras_de_escala as vreg`, `origem_do_disparo as vori`, `tipos_de_arquivo as vtip` e `motivos as vmot`. Também vale importar as constantes pelo nome, por exemplo `from vapt.vocabulario.origem_do_disparo import ORIGEM_DA`. O apelido existe porque os nomes curtos (`origem`, `motivos`, `tipos`, `regras`, `funcoes`) já são variáveis locais nos módulos que usam o vocabulário.

`test_vocabulario.py` confere por `ast`, sobre `motor/vapt`: todo import de `vapt.vocabulario.<modulo>` usa o apelido fixo ou importa só constantes pelo nome; nenhuma função, parâmetro, laço, `except` ou import local liga `vf`, `vreg`, `vori`, `vtip` ou `vmot`.

### 16.4 A tabela da página: a meta `vapt-vocabulario`

- `tela.html` tem `<meta name="vapt-vocabulario" content="">` logo depois da meta `dsd-csrf`. `ServidorTela.__init__` troca a meta vazia pelos bytes de `vapt/tela/vocabulario_da_pagina.meta()`, no mesmo bloco da meta `dsd-csrf`, com e sem escrita.
- `da_pagina()` devolve: `funcoes` (`[{id, classe, rotulo, texto}]` na ordem do passo 2), `classes`, `inversa_decisao_10`, `conteudo`, `funcoes_que_viajam`, `regras`, `tipos_de_arquivo`, `codigos`, `tarefas_vivas`, `recusas` (os códigos de `servidor.Recusa` que o DA resolve), `textos`, `pendencias_do_passo_2`, `marcas_da_galeria`, `marca_geral`, `alinhamentos_do_texto`, `folga_escala` e `campos_do_servidor`.
- Uma meta e não uma rota: não cria pedido, rota nem contagem (`servidor.contagem['estatico']` fica igual, e o log do job também). A CSP não muda, porque a meta não é script. Nada vai no `/api/estado` nem a cada tecla.
- No `tela.js`, logo depois de `const raiz`, a página lê a meta com `JSON.parse` dentro de um `try` e guarda o resultado em `V`. Sem `V`, o selo diz "A tela não conseguiu ler o estado do job.", `raiz.dataset.pronto` vira `'erro'` e a página para antes de qualquer constante que leia `V`.
- Ficam no JS, porque rodam a cada gesto ou a cada tecla: os valores de `acao` do item de edição, o espelho dos digitados e a reserva `ESCALA_PADRAO`, que tem teste de paridade com os limites.
- A frase do job sem formato tem um dono, `tela/estado.ESCREVA_OS_FORMATOS`, e vale nos três lugares: a dica do rodapé, a recusa do "Salvar e seguir" e o curto do passo 3 (nº232, 7).

### 16.5 O `$ref` dos vocabulários

Os dois esquemas de definições, `vocabulario-1.json` e `edicao-1.json`, e a regra de quando usar `$ref` estão em §5. `vocabulario-1.json` tem em `$defs` só enums: `funcao` (as 21, na ordem do passo 2), `funcao_da_decisao_10`, `regra_de_escala`, `origem_do_disparo`, `origem_do_disparo_ou_nulo`, `tipo_de_arquivo` e `tipo_de_arquivo_ou_nulo`. `tela/funcoes.opcoes` e `sugestao/importar` leem do dono em Python, e não do esquema.

Testes: `test_vocabulario.py`, `test_contratos_ref.py`, `test_esquemas_ref.py` e `test_tela_vocabulario.py`.

## 17. Rastro das falhas engolidas (`vapt/rastro.py`)

Cada falha que o motor engole de propósito grava uma linha de rastro e segue como seguiria sem ela. Os retornos, os códigos de saída, a saída padrão (o envelope JSON), as mensagens ao DA e a ordem dos efeitos não dependem do rastro: ele só acrescenta o registro.

### 17.1 Contrato de `vapt.rastro`

`rastro.registrar(evento, erro, pasta=None, *, pular_ausente=False) -> None`

- `evento`: um nome fixo em snake_case, escrito no código. Ele nunca é montado com dado do job.
- `erro`: a exceção pega. Outro valor também registra, e a chamada não lança.
- `pasta`: a pasta do job quando o chamador a tem (str ou Path); senão None. O argumento da chamada é sempre avaliado sem risco: `ctx.get('pasta')`, `getattr(resultado, 'pasta_job', None)`, `self.pasta`, `dono.pasta` e `cli._pasta_dos_args(args)`.
- `pular_ausente=True`: nada grava quando a falha é só o arquivo que não existe. Isso vale para `FileNotFoundError` e para a exceção cujo `__cause__` ou `__context__` direto é `FileNotFoundError`. É o caso de `contratos.ler`, que levanta `ErroContrato(..., 'arquivo não encontrado') from None` e guarda o `FileNotFoundError` em `__context__`. O mesmo `contratos.ler` com JSON inválido grava.
- A chamada nunca lança e devolve sempre None. O corpo inteiro fica num `try ... except Exception: pass`. Esse é o único except engolido em silêncio, porque é a falha do próprio registro.
- O módulo importa só a biblioteca padrão (`json`, `os`, `sys`, `threading`, `traceback`, `datetime`, `pathlib`) e `from vapt import PASTA_MOTOR, __version__, caminhos_do_job`. Ele não usa `logging`, porque o `lastResort` do `logging` escreve no stderr. Ele nunca chama `print` e nunca toca `sys.stdout` nem `sys.stderr`. Não há ciclo de import: `arquivos.py` e `auditoria.py` o importam no topo. `vapt/__init__.py` não o importa.

`rastro.desligar() -> None`: daí em diante, nada grava no processo. Só `auditoria.Gancho.instalar()` chama, antes de `sys.addaudithook(self)`.

Constantes: `ARQUIVO_JOB = caminhos_do_job.LOG` (`log/eventos.jsonl`), `ARQUIVO_SEM_JOB = 'rastro.jsonl'`, `VARIAVEL_SEM_JOB = 'VAPT_RASTRO_SEM_JOB'`, `DESLIGADO = 'desligado'`, `NOME_INTERPRETADOR = 'interpretador.json'`, `LIMITE_QUADROS = 20`, `LIMITE_POR_CHAVE = 20` e `LIMITE_BYTES_SEM_JOB = 5 * 1024 * 1024`. Os três números são tetos do log e levam `# numero-neutro` na linha (seção 6).

Ordem dentro de `registrar`:

1. Com `_desligado`, nada grava.
2. Com `pular_ausente`, a falha de arquivo ausente não grava.
3. Com job: quando `pasta` não é None e `<pasta>/estado.json` é arquivo, a linha vai a `<pasta>/log/eventos.jsonl`. É o mesmo arquivo de `nucleo.registrar_evento`, aberto do mesmo jeito (modo `a`, utf-8 e `mkdir(exist_ok=True)` de `log/`). Uma pasta sem `estado.json` nunca ganha `log/` e cai no caso sem job. Nenhuma fase lê `log/` como entrada ou saída, então a linha nova não desatualiza fase.
4. Sem job, vale a variável `VAPT_RASTRO_SEM_JOB`:
   - o valor `desligado` não grava;
   - um caminho grava em `<caminho>/rastro.jsonl`;
   - o valor vazio ou ausente vale a pasta de dados do plugin. A regra é a de `chromium.pasta_dados_do_plugin` (`sys.prefix != sys.base_prefix` e `interpretador.json` ao lado do venv), copiada sem importar `chromium`. Fora da pasta de dados, nada grava.

   O valor vazio não serve para desligar. No Windows, `os.environ['X'] = ''` fica só no dicionário do processo, e o filho que herda o ambiente (`env=None`) não recebe a variável. Isso foi conferido no Python 3.14 do `.venv`: o filho viu None, e só com `env=dict(os.environ)` viu o vazio. Por isso o desligamento usa o valor `desligado`.

   O `rastro.jsonl` para de crescer em 5 MiB (`LIMITE_BYTES_SEM_JOB`). Com o arquivo nesse tamanho, nada mais grava nele. O log do job não tem esse teto.
5. A chave `(destino, evento, onde, tipo)` grava no máximo 20 linhas por processo (`LIMITE_POR_CHAVE`). Isso segura o servidor da tela, que consulta `/api/sugestoes` a cada poucos segundos e monta a tela a cada ato, e também os laços por formato. A contagem sobe só depois de gravar.
6. A gravação fica sob um `threading.Lock`, porque o servidor da tela tem fios, e escreve a linha inteira de uma vez.
   Risco aceito: com o disco cheio, o sistema pode gravar só parte da linha antes de o `OSError` subir no fechamento do arquivo. O `registrar` engole o erro e devolve None. O pedaço fica no fim do arquivo sem a quebra de linha, e a próxima linha, de rastro ou de `registrar_evento`, sai colada nele. Nenhum código do motor faz parse do log: a regressão o lê como bytes. `registrar_evento` tem a mesma exposição. No NTFS, uma escrita pequena com o disco cheio tende a falhar inteira, sem gravar parte.

Processo de fundo da tela: `tela.ambiente_do_fundo` monta o ambiente do zero, só com `VARIAVEIS_DO_FUNDO`, e a tupla termina em `VAPT_RASTRO_SEM_JOB`. Sem ela, o desligamento dos testes não chegaria ao fundo, e o fundo de um teste rodado com o Python do venv de dados gravaria na pasta de dados real.

Sob o gancho de auditoria: o processo filho isolado só pode gravar na pasta de saída. Gravar no log do job ou na pasta de dados seria barrado, entraria em `gancho.bloqueios` e viraria a recusa `auditoria`, e isso mudaria o resultado. Por isso `Gancho.instalar()` chama `rastro.desligar()` antes de `sys.addaudithook(self)`, e nada grava ali, com pasta ou sem pasta. Como `auditoria` importa `rastro` no topo, o módulo já está carregado quando o gancho entra.

### 17.2 A linha

Um objeto JSON por linha (`json.dumps(linha, ensure_ascii=False) + '\n'`), com as chaves nesta ordem: `quando`, `evento`, `onde`, `tipo`, `causa` (só quando há), `quadros` e `motor`.

```json
{"quando": "<data e hora ISO, com o fuso>", "evento": "manifesto_nao_gravado", "onde": "vapt.entrega.validar:gravar", "tipo": "PermissionError", "quadros": [["vapt/entrega/validar.py", 781, "gravar"], ["vapt/contratos/__init__.py", 106, "gravar"], ["vapt/arquivos.py", 111, "gravar_json_atomico"], ["vapt/arquivos.py", 103, "gravar_texto_atomico"], ["vapt/arquivos.py", 96, "gravar_bytes_atomico"], ["vapt/arquivos.py", 84, "_trocar"]], "motor": "<versão do motor>"}
```

- `quando`: `datetime.now().astimezone().isoformat(timespec='seconds')`, igual a `nucleo.agora`.
- `evento`: o nome fixo da chamada.
- `onde`: onde a exceção foi pega, isto é, o primeiro quadro de `erro.__traceback__` (o quadro do `try`). O texto é `<módulo>:<co_qualname>`. O módulo é `__spec__.name` e, na falta dele, `__name__`. O `__spec__` conta quando o módulo roda como `__main__`: o fundo da tela roda com `-m vapt.tela.processo`, e ali só `__spec__.name` dá `vapt.tela.processo`. A exceção nunca lançada, sem traceback, usa o quadro de quem chamou `registrar`. O método sai com a classe (`vapt.chromium.aberto:_Fio.run`), e a classe local sai com `<locals>` (`vapt.tela.servidor:ServidorTela.iniciar.<locals>.Tratador._tratar_escrita`).
- `tipo`: `<módulo da classe>.<__qualname__>`, sem o módulo quando ele é `builtins`. Exemplos: `PermissionError` e `vapt.contratos.ErroContrato`.
- `causa`: o tipo de `erro.__cause__`, ou de `erro.__context__` quando `__suppress_context__` é falso, no mesmo formato do `tipo`. Sem causa, a chave fica de fora. O `raise ... from None` não deixa causa.
- `quadros`: a lista `[arquivo, linha, co_qualname]` de `traceback.walk_tb(erro.__traceback__)`, com os últimos 20 (`LIMITE_QUADROS`). O `walk_tb` não lê o código-fonte. O motor não usa `traceback.extract_tb` nem `linecache`, porque eles abrem cada `.py` e o `FrameSummary.name` traz só o `co_name`. Sem traceback, a lista vem vazia.
- Caminho do quadro: dentro de `PASTA_MOTOR`, sai relativo a ela em posix (`vapt/...`). Fora dela, sai relativo à raiz mais longa do `sys.path` que o contém (`playwright/_impl/...`, `pathlib/__init__.py`). Fora de toda raiz, sai só o nome do arquivo. O nome que começa com `<` fica como está.
- `motor`: `vapt.__version__`, porque os números de linha só valem com a versão.

O que nunca vai na linha: `str(erro)`, `erro.args`, os atributos da exceção (`motivo`, `onde`, `detalhe`, o `cmd` do `TimeoutExpired`), as variáveis locais, o caminho absoluto, o texto de peça, o nome de camada e o nome de arquivo do cliente. A mensagem da exceção pode trazer qualquer um deles. A assinatura não aceita `**campos`. A regra é a de `registrar_evento`: só eventos, códigos e números, nunca texto de peça.

Não existe esquema para `log/eventos.jsonl` (`motor/schemas` não tem `eventos-*.json`), e `schemas/` não muda. O contrato da linha é este texto. A linha de rastro é a que tem as chaves `tipo` e `quadros`; as chamadas de `registrar_evento` do motor não usam essas chaves. A varredura da regressão (`executar.verificar_job`) já procura segredo e bytes de arquivo de fonte em `log/eventos.jsonl`, e a linha de rastro não traz nenhum dos dois.
### 17.3 Os eventos

A coluna "Função" é a função que chama `registrar`. O `onde` da linha é o quadro do `try`, que é a mesma função, menos em `_formato_com_erro` e `_quebrou` (veja abaixo). "Pula ausente" marca `pular_ausente=True`.

| Módulo | Função | Evento | Pasta | Pula ausente |
|---|---|---|---|---|
| `vapt.arquivos` | `eh_arquivo_de_fonte` | `arquivo_nao_abriu_na_conferencia_de_fonte` | `None` | sim |
| `vapt.chromium.aberto` | `_Fio.run` | `pedido_do_aberto_quebrou` | `None` |  |
| `vapt.chromium.aberto` | `_Fio._abrir` | `aberto_nao_abriu` | `None` |  |
| `vapt.chromium.aberto` | `_Fio.medir` | `aberto_nao_mediu` | `None` |  |
| `vapt.chromium.navegador` | `versao_playwright` | `versao_do_playwright_ilegivel` | `None` |  |
| `vapt.chromium.navegador` | `varrer_orfaos` | `pasta_temporaria_nao_listada` | `None` |  |
| `vapt.cli` | `_conferir_pacotes` | `conferencia_dos_pacotes_quebrou` | `pasta` |  |
| `vapt.cli` | `principal` | `erro_interno_do_comando` | `_pasta_dos_args(args)` |  |
| `vapt.cor` | `versao_lcms` | `versao_do_littlecms_ilegivel` | `None` |  |
| `vapt.cor` | `converter_isolado` | `conversao_da_cor_fora_do_contrato` | `None` |  |
| `vapt.derivacao.formatos` | `chaves_por_confirmar` | `rascunho_de_specs_ilegivel` | `pasta` |  |
| `vapt.derivacao.nucleo` | `_formato_com_erro` | `formato_quebrou_na_derivacao` | `ctx.get('pasta')` |  |
| `vapt.derivacao.nucleo` | `derivar` | `derivacao_gravada_fora_do_contrato` | `pasta` |  |
| `vapt.derivacao.nucleo` | `impressao_de_agora` | `impressao_sem_leitura` | `pasta` | sim |
| `vapt.derivacao.proposta` | `tintas_editadas` | `medida_do_texto_editado_quebrou` | `ctx.get('pasta')` |  |
| `vapt.derivacao.proposta` | `layout_da_familia` | `copia_da_familia_quebrou` | `ctx.get('pasta')` |  |
| `vapt.derivacao.proposta` | `_medidas_editadas` | `medida_dos_editados_falhou` | `pasta` | sim |
| `vapt.derivacao.proposta` | `_alinhamentos_medidos` | `medida_dos_alinhados_falhou` | `pasta` | sim |
| `vapt.derivacao.proposta` | `_conhecidos_gravados` | `derivacao_gravada_ilegivel` | `pasta` |  |
| `vapt.derivacao.proposta` | `aplicar` | `galeria_da_familia_quebrou` | `ctx.get('pasta')` |  |
| `vapt.derivacao.proposta` | `aplicar` | `proposta_da_familia_quebrou` | `ctx.get('pasta')` |  |
| `vapt.derivacao.proposta` | `aplicar` | `proposta_do_formato_quebrou` | `ctx.get('pasta')` |  |
| `vapt.derivacao.quebras` | `alinhamento_do_kv` | `linhas_do_kv_ilegiveis` | `None` |  |
| `vapt.derivacao.silhueta` | `carregar` | `silhueta_fora_do_contrato` | `pasta` |  |
| `vapt.doctor` | `_quebrou` | `verificacao_quebrou` | `None` |  |
| `vapt.ds.silhueta` | `preparar` | `silhueta_do_filho_fora_do_contrato` | `pasta_job` | sim |
| `vapt.entrega.relatorio` | `manifesto` | `estado_ilegivel_no_manifesto` | `pasta` | sim |
| `vapt.entrega.relatorio` | `manifesto` | `conferencia_ilegivel_no_manifesto` | `pasta` |  |
| `vapt.entrega.validar` | `_arquivo_do_master` | `reencode_do_jpeg_falhou` | `None` |  |
| `vapt.entrega.validar` | `gravar` | `manifesto_nao_gravado` | `pasta` |  |
| `vapt.fontes.como_imagem` | `ler` | `declaracao_ilegivel` | `pasta` |  |
| `vapt.fontes.como_imagem` | `_kv_sha` | `estado_ilegivel` | `pasta` | sim |
| `vapt.fontes.como_imagem` | `_conferencia` | `conferencia_ilegivel` | `pasta` |  |
| `vapt.fontes.como_imagem` | `_pixels_por_camada` | `estrutura_ilegivel` | `pasta` |  |
| `vapt.fontes.como_imagem` | `declaraveis` | `laudo_ilegivel` | `pasta` | sim |
| `vapt.fontes.como_imagem` | `reaplicar` | `ds_nao_renovado` | `pasta` |  |
| `vapt.fontes.leitura` | `ler` | `leitura_da_fonte_fora_do_contrato` | `None` |  |
| `vapt.job.nucleo` | `_desfazer_criacao` | `resto_do_job_desfeito` | `None` |  |
| `vapt.job.nucleo` | `_desfazer_criacao` | `pasta_do_job_desfeito_ficou` | `None` |  |
| `vapt.job.nucleo` | `envelope_da_saida` | `envelope_da_fase_ilegivel` | `pasta` |  |
| `vapt.job.nucleo` | `_resultado` | `laudo_fora_do_contrato_no_preparo` | `pasta` |  |
| `vapt.render.contrato` | `montar` | `confirmacoes_de_spec_ilegiveis` | `pasta_job` | sim |
| `vapt.render.derivado` | `_derivacao_confere` | `derivacao_nao_refeita` | `pasta` |  |
| `vapt.render.execucao` | `varrer_pdfs_no_job` | `arquivo_do_job_nao_varrido` | `pasta_job` | sim |
| `vapt.segredos` | `gravar_bloqueios` | `bloqueios_anteriores_ilegiveis` | `pasta_job` |  |
| `vapt.specs.confirmar` | `pendencias_gravadas` | `rascunho_de_spec_ilegivel` | `pasta` |  |
| `vapt.specs.digitados` | `_job_id` | `estado_ilegivel_nos_digitados` | `pasta` | sim |
| `vapt.specs.digitados` | `rascunho_gravado` | `rascunho_de_spec_ilegivel` | `pasta` |  |
| `vapt.specs.importar` | `montar` | `rascunho_anterior_fora_do_contrato` | `pasta` |  |
| `vapt.specs.leitura` | `formato_da_folha` | `folha_nao_abriu` | `None` | sim |
| `vapt.specs.leitura` | `ler` | `leitura_da_folha_fora_do_contrato` | `None` |  |
| `vapt.sugestao` | `_pacote` | `pacotes_nao_refeitos` | `pasta` |  |
| `vapt.sugestao` | `_referencia_do_acerto` | `briefing_fora_do_contrato_no_acerto` | `pasta` |  |
| `vapt.sugestao.acerto` | `ao_salvar` | `medida_da_sugestao_falhou` | `pasta` | sim |
| `vapt.sugestao.envelope` | `miniaturas_do_indice` | `indice_das_miniaturas_ilegivel` | `pasta_job` |  |
| `vapt.sugestao.envelope` | `montar` | `envelope_quebrou` | `getattr(resultado, 'pasta_job', None)` |  |
| `vapt.sugestao.envelope` | `avisos_de_segredo` | `aviso_de_segredo_quebrou` | `getattr(resultado, 'pasta_job', None)` |  |
| `vapt.sugestao.importar` | `_ler_sugestoes` | `sugestoes_nao_lidas_do_disco` | `pasta_job` | sim |
| `vapt.sugestao.importar` | `_conferir_pacote` | `pacote_citado_ilegivel` | `pasta_job` |  |
| `vapt.sugestao.pacote` | `gravar_pacote` | `miniaturas_nao_copiadas` | `pasta_job` |  |
| `vapt.sugestao.pacote` | `curar_specs` | `cura_das_specs_falhou` | `pasta_job` | sim |
| `vapt.sugestao.pacote` | `conferir_pacotes` | `pacotes_nao_refeitos` | `pasta_job` |  |
| `vapt.sugestao.pacote` | `conferir_pacotes` | `pacotes_nao_fechados` | `pasta_job` |  |
| `vapt.tela` | `_encerrar` | `fundo_nao_morreu` | `pasta` |  |
| `vapt.tela` | `_tirar_trava_dos_mortos` | `trava_dos_mortos_nao_saiu` | `pasta` | sim |
| `vapt.tela.cronometro` | `Cronometro._gravadas` | `copia_da_medicao_nao_gravada` | `self.pasta` |  |
| `vapt.tela.cronometro` | `Cronometro._gravar` | `medicao_fora_do_contrato` | `self.pasta` |  |
| `vapt.tela.estado` | `linkados_na_tela` | `linkados_ilegiveis_na_tela` | `pasta` |  |
| `vapt.tela.estado` | `paradas` | `contrato_do_render_nao_montou` | `pasta` | sim |
| `vapt.tela.estado` | `palcos_salvos` | `palco_salvo_quebrou` | `pasta` |  |
| `vapt.tela.processo` | `_executar` | `tela_nao_montou` | `pasta` |  |
| `vapt.tela.processo` | `_executar` | `tela_quebrou` | `pasta` |  |
| `vapt.tela.salvar` | `_salvar` | `derivacao_quebrou_no_salvar` | `pasta` |  |
| `vapt.tela.salvar` | `_medir_sugestao` | `medida_da_sugestao_nao_carregou` | `pasta` |  |
| `vapt.tela.salvar` | `situacao_na_tela` | `briefing_nao_montou_na_tela` | `pasta` |  |
| `vapt.tela.servidor` | `ServidorTela._sugestoes_lidas` | `sugestoes_nao_lidas` | `self.pasta` |  |
| `vapt.tela.servidor` | `ServidorTela._cronometro_depois_do_ato` | `cronometro_nao_confirmou` | `self.pasta` |  |
| `vapt.tela.servidor` | `ServidorTela.iniciar.<locals>.Tratador._tratar_escrita` | `ato_quebrou` | `dono.pasta` |  |
| `vapt.tela.tarefas` | `recuperar` | `trava_do_morto_nao_saiu` | `pasta` | sim |
| `vapt.tela.tarefas` | `recuperar` | `marcador_nao_saiu` | `pasta` | sim |

Notas da tabela:

- `derivacao.nucleo._formato_com_erro` registra no começo, com `ctx.get('pasta')`. Isso cobre os dois excepts de `derivar_em_memoria` e de `derivar_um` sem tocar neles. O `onde` sai do quadro do `try`, uma dessas duas funções.
- `doctor._quebrou(ident, e)` registra com pasta None. Isso cobre os quatro excepts de `rodar_verificacoes`, que ficam como estavam. O `onde` sai de `rodar_verificacoes`. Com uma exceção nunca lançada, sai `vapt.doctor:_quebrou`.
- `chromium.aberto._Fio.run` registra só quando a exceção não é `navegador.ErroNavegador`, que `_abrir` e `medir` já registram. `_abrir` registra a exceção original antes do `raise ... from None`. `medir` registra antes de `_contar`.
- `tela.processo._executar` registra antes de `_registrar_recusa` e antes do `avisar`. O CLI pode encerrar o fundo logo que recebe o aviso, e o evento `tela_recusou` fica como a última linha do log. A ordem no log é a linha de rastro e depois `tela_recusou`. O processo da tela e o servidor não escrevem nada no stdout por causa do rastro, porque ele é o canal do aviso ao CLI.
- `cli.principal`, no modo envelope, põe `args = None` antes do `try` e registra antes de montar o `Resultado` de erro interno. `cli._pasta_dos_args(args)` devolve o primeiro valor verdadeiro de `getattr(args, campo, None)` para `job`, `pasta_job` e `pasta`, ou None sem args. Ela só usa `getattr` com padrão e nunca lança. O rastro não muda o `Resultado`, o `o_que_fazer`, o envelope impresso nem o modo humano.
- `sugestao.pacote.conferir_pacotes`: `pacotes_nao_refeitos` inclui o `ErroJob` de job ocupado que `refazer_pacotes` declara. O `tipo` separa esse caso de um bug.
- Com pasta None, a linha vai ao destino sem job. Isso vale para `entrega.validar._arquivo_do_master` (o `ctx` de `contexto()` não tem pasta, e a chave nova mudaria o dict devolvido), `job.nucleo._desfazer_criacao` (o log some com o job), `derivacao.quebras.alinhamento_do_kv`, `specs.leitura`, `fontes.leitura`, `arquivos.eh_arquivo_de_fonte`, `chromium`, `cor` e `doctor`. `cor.versao_lcms` também roda em `render/filho`, sob o gancho, e lá fica desligado.
- Os três eventos do gravador (`derivacao_quebrou_no_salvar`, `medida_da_sugestao_nao_carregou`, `briefing_nao_montou_na_tela`) têm o `onde` em `vapt.tela.salvar:...` e o quadro em `vapt/tela/salvar.py`. O quadro do gancho é `vapt/auditoria.py`.
- `entrega/validar.gravar` devolve `rel, anterior` mesmo quando o manifesto não grava; a falha fica no log do job.

Assinaturas com a pasta para o rastro (argumento com padrão):

- `tela.estado.palcos_salvos(derivacoes, kv, laudo, base, pasta=None)`. `com_os_layouts_salvos`, dentro de `estado.montar`, passa `pasta=pasta`.
- `job.nucleo.envelope_da_saida(saida, pasta=None)`. `nucleo.proxima` passa `pasta=pasta`. A chamada com um argumento só (`test_cli.py`) vale.

Excepts divididos (a ordem e o resultado são os de cada função sem o rastro):

- `render/derivado._derivacao_confere`: primeiro `except nd.ErroDerivacao: return False`, porque é estado normal, como `fases_desatualizadas`. Depois `except (contratos.ErroContrato, mod_formatos.ErroFormatos)`, que registra `derivacao_nao_refeita` e devolve False. `ErroDerivacao` herda direto de `Exception`, então a divisão não muda quem cai em cada ramo.
- `tela/salvar.situacao_na_tela`: `ErroContrato` devolve `nao` sem registro. `KeyError`, `TypeError` e `ValueError` registram `briefing_nao_montou_na_tela` e devolvem `nao`.
- `tela/cronometro.Cronometro._gravar`: `OSError` segue só com `pass` (o arquivo preso grava no próximo sinal). `ErroContrato` registra `medicao_fora_do_contrato`.

### 17.4 O que fica de fora

- Os processos filhos sob o gancho de auditoria: `leitor/extrair.py` (17 excepts), `leitor/pixels.py`, `leitor/filho.py`, `leitor/indice.py`, `render/filho.py`, `render/filho_pilhas.py`, `render/icc.py` (`curva_do_perfil`, chamada só por `render/filho.py`), `specs/filho.py`, `fontes/filho.py`, `cor/filho.py` e `ds/silhueta_filho.py`. O filho só pode gravar na pasta de saída. Gravar no log do job ou na pasta de dados vira bloqueio do gancho e recusa `auditoria`, e isso muda o resultado. Gravar na pasta de saída poria um arquivo novo nas saídas da leitura de todo PSD normal, porque vários excepts de `extrair.py` disparam em dado ausente legítimo. Por isso `rastro.desligar()` garante que nada grava sob o gancho, e esses sítios ficam sem registro. Registrar ali pede um canal do filho para o pai: o filho gravaria os quadros na pasta de saída, e o pai os copiaria para o log do job.
- Os que já levam a falha ao DA ou a um registro: `tela/tarefas.Fila._rodar`, os excepts de `tela/servidor` e de `tela/edicao` que respondem ao DA, a verificação `transformacao_impossivel` da conferência do master em `entrega/validar`, `tela/salvar` nos motivos que vão à tela, `render/execucao` nos que relançam como `ErroRender`, os pontos de entrada `entrega`, `briefing`, `job`, `specs` e `ds`, `doctor/chromium.py`, `doctor/verificacoes.py`, `plataforma/windows.py`, as `Recusa`, os `MemoryError` e o envelope de recusa dos filhos.
- O fluxo normal e esperado: arquivo opcional ausente ou ilegível com recuo declarado, `getuser` e metadados. Exemplos: `tela/rascunho.origem_gravada`, os `ErroContrato` de `tela/estado.py` que a tela mostra como estado, `humano.py`, `plataforma`, `tela/processo` e `tela/__init__` na leitura de arquivos opcionais. `derivacao/proposta.py`, em `variante_para_grupo`, segue sem registro: o `ValueError` do `max()` vazio é o fluxo declarado, e o `ValueError` de bug no mesmo ramo pede conserto de raiz, fora do rastro. `derivacao/solver.py` devolve a exceção inteira pelo futuro.
- Os legítimos e documentados, como a falha ao fechar um arquivo (`arquivos.py`), a limpeza do Chromium (`chromium/aberto.py`, `chromium/navegador.py`), o arquivo preso do cronômetro, que grava no próximo sinal, e `fontes/filho.py`.
- Os registros parciais, que ficam como estão. `derivacao/medida_quebras.py` tem o caminho frio declarado e já leva o motivo `chromium_nao_mediu` ao registro; a causa original agora fica em `aberto_nao_abriu`, `aberto_nao_mediu` e `pedido_do_aberto_quebrou`. `chromium/navegador.py` já conta os arquivos ilegíveis da varredura, e `varredura_limpa` recusa.
- A regressão (`regressao/executar.py`, `regressao/__init__.py`): é ferramenta de desenvolvimento da Trezion e roda no venv do repositório, sem pasta de dados, então o rastro sem job não iria a lugar nenhum. O relatório `regressao/1` é o registro dela.
- `vapt/__init__._versao`: roda no import do pacote, antes de `PASTA_MOTOR` servir ao rastro, e importar `rastro` ali criaria import circular. A versão `desconhecida` já é o rastro visível.
- `tela.js` (os `catch` do JS) e o código de teste.

### 17.5 Testes

- `conftest.py`: o fixture autouse de sessão `_rastro_sem_job_desligado_na_sessao` põe `VAPT_RASTRO_SEM_JOB=desligado` (o valor não vazio, porque o vazio não chega ao filho no Windows) logo no começo da sessão. O pytest monta os fixtures de sessão e de módulo antes dos de função, e eles criam jobs, rodam fases em subprocesso e abrem a tela. Assim nenhum teste nem fixture grava rastro sem job. O fixture autouse de função `_rastro_isolado` põe o mesmo valor de novo e, a cada teste, volta `rastro._gravadas_por_chave` a vazio e `rastro._desligado` a False. Sem isso, os jobs de escopo de módulo acumulariam contagem entre testes. O fixture de função usa um `MonkeyPatch` próprio e não pede o `monkeypatch` do teste. Assim as trocas do teste são desfeitas antes da limpeza dos outros fixtures dele. O subprocesso herda a variável com `env=None` e com `env=dict(os.environ)`, porque `-I` ignora só as `PYTHON*`. O fixture `rastro_sem_job` aponta a variável para uma pasta do teste. `apoio/leitura.linhas_do_rastro(arquivo)` devolve só as linhas com `quadros`, e `apoio/leitura.rastro_do_job(pasta)` lê `log/eventos.jsonl` do job.
- `test_rastro.py`: o mecanismo. Cobre os destinos com e sem job, a pasta sem `estado.json`, o valor `desligado`, a pasta de dados com `sys.prefix` trocado para um venv falso (com e sem `interpretador.json`), a variável que chega ao filho, o formato e a ordem das chaves, o `onde` com `co_qualname` e com `__spec__`, os quadros relativos, a mensagem que não aparece, o `pular_ausente`, os três tetos, a falha ao gravar que não lança, o stdout e o stderr vazios, `linecache` fora e `desligar()` sob um `auditoria.Gancho` de verdade num subprocesso, com o controle que força `_desligado = False` e dá bloqueio.
- `test_rastro_derivacao.py`, `test_rastro_render_entrega.py`, `test_rastro_briefing_tela.py`, `test_rastro_sugestao_specs_fontes.py` e `test_rastro_nucleo.py`: um teste por alvo. Cada um força a exceção por monkeypatch e confere que o retorno ou o efeito é o mesmo de sem o rastro, que a linha de rastro saiu com o evento, o `onde`, o `tipo` e os quadros, e que o texto sentinela da mensagem não está no arquivo. Os casos com `pular_ausente` conferem que o arquivo ausente não grava.
- Os testes "sem gravar nada" (`test_tela_palco._fotografia`, `test_entrega_validar._foto`) não mudam, porque o caminho normal não dispara nenhum alvo.

## 18. Cor e design system

Arquivos: `motor/vapt/cor/`, `motor/vapt/ds/`, os esquemas `design-system-1.json`, `limites-1.json`, `ds-parametros-cor-1.json` e `silhueta-1.json`, as entradas `cor.*` e `ds.*` de `motor/fontes-de-limites.json` e os testes `testes/test_cor*` e `testes/test_ds*`. O apoio dos testes (`testes/apoio/ds.py`) gera os perfis ICC, o PSD sintético e a conferência sintética.

### 18.1 Cor (`vapt.cor`)

- Todo descritor de cor (preenchimento SoCo e vscg, traço de forma vstk, ColorOverlay, Stroke e cor de texto) passa pelo perfil ICC do documento antes de virar token sRGB, pelo LittleCMS do Pillow (`ImageCms`). O perfil do documento é dado de cliente e só é aberto no processo filho da cor (arquitetura 7.1): `vapt.cor.converter_isolado(caminho, parametros, cores, pasta_trabalho)` grava o pedido (intent, compensação e as cores rgb em 8 bits e Lab), roda `python -I -B -m vapt.cor.filho <perfil.icc> <pedido.json> <pasta_saida> --orcamento-bytes N` com o mesmo isolador e gancho de auditoria do leitor (orçamento `(isolador.base_python_bytes + cor.fator_abertura_max x bytes) x isolador.margem_orcamento`, tempo `cor.tempo_max_s`) e lê `conversao.json` (`conversao-cor/1`: perfil com nome, sha256 e bytes, tratamento, motivo e os pares de cor, só números). Devolve um `ConversorPronto`, com a mesma interface do `Conversor`. Queda, memória, tempo e bug viram `perfil_ilegivel` com o motivo; o alarme do gancho dá código 5 no `ds montar`. O processo principal só confere o sha256 do arquivo do perfil. Documento sem perfil usa a curva sRGB. O token guarda a origem: modelo, valor no espaço do documento (e em 8 bits), perfil (nome, sha256, tratamento), intent e compensação de ponto preto.
- `Conversor(icc, parametros, indisponivel=False)`: `tratamento` é `icc_do_documento`, `sem_perfil_usa_srgb`, `perfil_indisponivel` (o documento tem perfil, mas a leitura não gravou o arquivo: o token sai `nao_convertido`, sem inventar) ou `perfil_ilegivel`. Documento fora do modo RGB fica `modo_fora_do_escopo`. Modelos RGB, HSB (vira RGB do documento) e Lab convertem; CMYK, cinza e cor de catálogo saem `nao_convertido` com o motivo.
- Asset com outro perfil: `tratamento_do_asset` devolve `converter_para_perfil_do_documento`, com `converte_pixels: true` (`decisoes-v1.md`, 29/10 nº 8). A conversão dos pixels acontece no render, no processo filho, porque abre o perfil do asset. A contagem no envelope é `assets_perfil_convertido`.
- Parâmetros do job: intent (`perceptual`, `relativo_colorimetrico`, `saturacao`, `absoluto_colorimetrico`), compensação de ponto preto e perfil embutido na saída. Sem parâmetro do job vale o padrão do registro (`cor.intent_saida`, `cor.compensacao_ponto_preto`, `cor.saida_perfil_embutido`, todos a calibrar, arquitetura 10.2, pergunta 5). `vapt ds parametros-cor --job <pasta> [--intent X] [--compensacao-ponto-preto sim|nao] [--perfil-embutido sim|nao]` grava `parametros/cor.json` (`ds-parametros-cor/1`), que é entrada da fase `ds`.

### 18.2 O que o leitor grava para a cor

O filho grava o perfil do documento em `laudo/bruto/<sha256>/documento.icc` e põe `documento.icc.arquivo` na estrutura; cada camada ganha `cores_descritores` (classe e valores crus de cada descritor, com `descritor`, `ativo` e o bloco ou efeito de origem); a camada com máscara raster ativa ganha `pixels.alfa_visivel_sha256`, um PNG em tons de cinza com o alfa da camada vezes a máscara, em `laudo/assets/`. Os três campos são opcionais na `estrutura/1`. Leitura antiga, sem eles, sai com as pendências `cores_nao_convertidas` e `descritores_nao_lidos`.

### 18.3 `vapt ds montar --job <pasta>` e a fase `ds`

- Fase `ds` da esteira, depois de `ler` e da conferência de fontes; entradas `laudo/laudo.json`, `laudo/bruto/*/estrutura.json`, `fontes/conferencia.json` e `parametros/cor.json`, mais a entrada de fora do job `externa:preparo-silhueta` (o hash do preparo das silhuetas, `vapt.ds.silhueta.hash_do_preparo`); saídas `ds/design-system.json` (`design-system/1`) e `ds/limites.json` (`limites/1`). Aceita e ignora `--teto-memoria-bytes` e `--tempo-max-s`, que o `job proxima` repassa a toda fase. Roda no processo principal e nunca abre PSD nem arquivo de fonte.
- Tokens de cor: um por cor distinta no espaço do documento, com os usos (`camada`, `descritor`, `trecho`, `ativo`, `visivel`).
- Tokens de tipografia: um por trecho com tinta, com fonte PostScript, corpo, entrelinha, tracking, caixa-alta e faux bold do PSD; corpo efetivo pela escala vertical da matriz (`|det| / |coluna x|`); família, estilo, peso e métricas (`unidades_por_em`, `ascender`, `descender`, `cap_height`, `x_height`, `entrelinha_tipo`) da face casada em `fontes/conferencia.json` pelo nome PostScript do trecho (ou pelo `face_id` da camada), com a origem (face, sha256 do arquivo, versão da tabela name). Sem a conferência, as métricas ficam nulas, `situacao_fonte` é `fontes_nao_conferidas` e a pendência `fontes_nao_conferidas` entra no design system, sem quebrar.
- Medidas por camada visível: caixa, caixa de tinta, área de referência (canvas ou prancheta), rotação, folga por lado, folga pela máscara raster e folga de resolução do smart object embutido (ampliação sobre o original; vetorial marcado).
- Caixa do sujeito, para cada camada de pixel ou smart object embutido visível com asset: limiar `ds.sujeito_limiar_alfa` (128, medido) no maior componente conexo do alfa (o alfa visível, quando há máscara). Sem recorte (nenhum pixel da camada abaixo do limiar), o método é `pedir_ao_da`; recorte que encosta nas quatro bordas, como uma foto em elipse, continua sendo recorte. Asset acima do teto de decodificação do Pillow sai `nao_medido`. A função sujeito continua sendo do DA no briefing.
- `limites.json`: os limites do registro que o job usa (com citação), o parâmetro do job (`parametro_do_job`) e as referências do PSD (`psd.corpo_efetivo_min`, `psd.ampliacao_raster_max`, `psd.folga_tinta_min`), com `situacao: referencia_do_psd`, `efeito: registra` e `piso: false`, que o esquema obriga.
- Código 0 com `situacao` `ok`, ou `ok_com_bloqueio` quando as cores não foram convertidas; código 3 sem laudo, sem estrutura ou com contrato violado; código 5 quando o gancho de auditoria de um filho barra uma ação. O envelope leva só contagens (`cores`, `cores_convertidas`, `tipografia`, `tipografia_com_metricas`, `medidas`, `sujeito_alfa`, `sujeito_pedir_ao_da`, `assets_perfil_convertido`, `limites`, `pendencias`, `silhuetas` e `silhuetas_pela_caixa`), sem conteúdo.

### 18.4 Silhueta das bases (`vapt.ds.silhueta`)

- A fase `ds` grava a forma de cada camada visível com asset cuja tinta encosta numa borda do documento ou de uma prancheta (a base que sangra), menos o texto (nº199). A família confere as relações do layout aprovado pelo desenho da forma, e nunca só pela caixa (§22).
- O desenho sai do alfa do asset que o leitor grava (`laudo/assets/<sha256>.png`; com máscara raster ativa, o alfa visível `alfa_visivel_sha256`), reduzido a uma grade de `ds.silhueta_celulas` células no lado longo. A célula tem tinta quando ao menos metade dos pixels dela chega a `ds.sujeito_limiar_alfa`.
- O alfa é decodificado só no processo filho `vapt.ds.silhueta_filho`, com o mesmo isolador e o mesmo gancho de auditoria do leitor e da cor. O processo principal lê só o JSON que o filho grava: um por sha256 do alfa (`silhueta/1`), em `ds/silhuetas/`. A derivação lê só esses arquivos (`vapt.derivacao.silhueta.carregar`).
- Sem isolador, com o filho parado por memória, tempo ou erro, ou com o asset ausente, a camada fica sem silhueta, e a forma é conferida pela caixa, com o aviso "forma conferida pela caixa". O alarme do gancho nunca vira aviso: a fase `ds` para com o código de auditoria.

## 19. Fontes

Arquivos: `motor/vapt/fontes/`, `motor/vapt/chromium/`, `motor/vapt/laudo/fontes.py`, a classificação em `arquivos.py`; os esquemas `leitura-fonte-1.json` e `conferencia-fontes-1.json` e os campos de fonte de `laudo-1.json`; as entradas `fontes.*` e `chromium.*` de `motor/fontes-de-limites.json`; os testes `testes/test_fontes*`. O apoio dos testes (`testes/apoio/fontes.py`) gera fontes sintéticas com o fontBuilder e PSD com texto e caixa TySh.

### 19.1 Entrada `entrada/fontes/`

```
vapt job criar <pasta> --kv <psd> [--fontes <arquivo ou pasta> ...]
vapt job trocar-entrada <pasta> entrada/fontes/<arquivo> <arquivo novo>      (troca ou acrescenta)
```

- `.DS_Store`, `Thumbs.db`, `desktop.ini` e os AppleDouble `._*` do Mac ficam fora de toda pasta copiada (`--fontes`, `--campanha`, `--specs`), sem recusar o job; o log ganha o evento `arquivos_do_sistema_ignorados` com a contagem.
- `job trocar-entrada` recusa (código 2) caminho que só difere na caixa de uma entrada que já existe, a mesma conferência casefold do `job criar`: no Windows os dois nomes seriam o mesmo arquivo.
- `job remover-entrada <pasta> entrada/fontes/<arquivo>` tira um arquivo de fonte do job (o nome exato, direto em `entrada/fontes/`; outro caminho dá código 2). Apaga só a cópia congelada, tira do `estado.entradas` e invalida pelo hash `fontes` e, em cadeia, `laudo-fontes` e `ds`. É o caminho do DA quando dois arquivos têm o mesmo nome PostScript.
- Aceitos: OTF, TTF, TTC (e OTC), WOFF e WOFF2 (`decisoes-v1.md`, arquitetura 14), reconhecidos pela assinatura (`OTTO`, `00 01 00 00`, `true`, `ttcf`, `wOFF`, `wOF2`), não pela extensão (`vapt.arquivos.classificar_fonte`). Recusados: pacote, Type 1 (`%!PS-AdobeFont`, `%!FontType1`, PFB `80 01`, `typ1`, extensões `.pfb .pfa .pfm .afm .t42`), outro formato de fonte, arquivo que não é fonte, e, já no filho, variable font (tabela `fvar`) e arquivo que o fontTools não abre (`malformada`). A pasta passada em `--fontes` vira arquivos lado a lado em `entrada/fontes/` (nome repetido é erro); `.DS_Store`, `Thumbs.db` e `desktop.ini` ficam de fora.
- Cada arquivo é conferido no filho isolado antes de entrar; na recusa, o `job criar` desfaz a pasta que começou a montar. Congelamento, sha256 e só leitura como as outras entradas.
- Pasta baixada de um catálogo de fontes (licença, leia-me, a variable font na raiz e as estáticas em `static/`): dentro de uma pasta de `--fontes`, o arquivo que não é fonte (`classificar_fonte` dá `nao_e_fonte`) fica de fora sem recusar (evento `arquivos_que_nao_sao_fonte_ignorados`). A variable font que veio de dentro de uma pasta fica de fora, sem perguntar, quando a pasta dela ou uma subpasta trouxe uma fonte estática aceita (`job.nucleo._sem_as_variaveis_com_estatica`, evento `fontes_variaveis_ignoradas`). A variável sem estática ao lado, a variável passada solta e o arquivo solto que não é fonte recusam o job (decisão 14). Pular a variável nunca troca a face: a conferência casa o nome PostScript com as estáticas e acusa a face que faltar.
- Sem controle de licença (`decisoes-v1.md`, nº 19): toda fonte que a agência envia tem direito de uso presumido, e a responsabilidade pela licença é da agência ou do usuário. O job não tem arquivo de licenças: `job criar` não aceita `--licencas` (código 2), e `job trocar-entrada` e `job remover-entrada` recusam `entrada/licencas.json` (código 2).
- O DA declara na tela que uma face não tem arquivo e que o texto vai como imagem (`vapt.fontes.como_imagem`, ato `fonte como imagem`). A declaração fica em `briefing/texto-como-imagem.json`, que é entrada da fase `fontes`. O contrato do render recusa a declaração feita no modo de teste da tela (`texto_como_imagem_no_modo_de_teste`, §21).

### 19.2 Processo filho das fontes (`vapt.fontes.filho`)

```
python -I -B -m vapt.fontes.filho <arquivo> <pasta_saida> --orcamento-bytes N
```

Mesmo isolador (`plataforma.executar_isolado`, orçamento `(isolador.base_python_bytes + fontes.fator_abertura_max x bytes) x isolador.margem_orcamento`, tempo `fontes.tempo_max_s`), mesma linha `iniciar` e mesmo gancho de auditoria do leitor. Lê os bytes para a memória e abre com o fontTools a partir de `io.BytesIO` (WOFF e WOFF2 descompactados na memória, TTC face por face). Grava `leitura.json` (`leitura-fonte/1`): por face, todos os registros do name ID 6, família e estilo (1, 2, 16, 17), nome completo, id único (3), versão (5), `head` (unidades por em), `hhea`, `OS/2` (usWeightClass, fsType, sTypo*, usWin*, sCapHeight, sxHeight), o cmap em faixas de códigos e, na TTC, o deslocamento e o tamanho do diretório de tabelas de cada face. Nunca contorno, glifo, atlas nem byte da fonte. Códigos: 0 lida; 3 recusada (`formato`, `type1`, `variavel`, `malformada`); 4 memória; 5 auditoria; 1 bug. O pai (`vapt.fontes.leitura.ler`) transforma queda, memória, tempo e bug em recusa tipada, sem cair. O processo principal nunca importa o fontTools.

### 19.3 Fases das fontes

A esteira é `job.fases.ESTEIRA = FASES_M3 = ler, fontes, laudo-fontes, ds, specs` (`job.nucleo` reexpõe o nome). As fases das fontes:

| Fase | Comando | Entradas | Depende de | Saídas |
|---|---|---|---|---|
| `fontes` | `vapt --envelope fontes conferir --job <pasta>` | `entrada/fontes`, `briefing/texto-como-imagem.json` | `ler` | `fontes/conferencia.json` |
| `laudo-fontes` | `vapt --envelope fontes laudo --job <pasta>` | | `ler`, `fontes` | `laudo/laudo-fontes.json` |

Trocar, acrescentar ou remover fonte invalida só `fontes` e, em cadeia, `laudo-fontes` e `ds`. As duas fases aceitam e ignoram `--teto-memoria-bytes` e `--tempo-max-s`. Saem com código 0, situação `ok` ou `ok_com_bloqueio`.

O bloqueio da fase `fontes` fica no estado até ela rodar sem bloqueio (`bloqueio_persiste`).

### 19.4 `vapt fontes conferir --job <pasta>`

1. Lê cada arquivo de `entrada/fontes/` no filho (`fontes/bruto/<sha256>/leitura.json`) e monta as faces, com id `f01`, `f02`... na ordem de (sha256, índice).
2. Casa cada nome PostScript dos trechos do laudo (primeira passada) com uma face, nesta ordem: qualquer registro do name ID 6, o id único (name ID 3, pedaço depois do `;`), a família e o estilo (16 e 17, ou 1 e 2). O par fora do name ID 6 sai com aviso (`casada_por_id_unico`, `casada_por_familia_estilo`). Mais de uma face casando pelo mesmo método (dois arquivos com o mesmo nome PostScript) é bloqueante (`mais_de_um_arquivo`): o motor não escolhe, e o DA tira o arquivo que não vale com `job remover-entrada`. Sem par: `nome_ps_sem_par` quando há face da mesma família (mais `face_divergente` quando nenhuma tem o peso pedido; a face de outro peso nunca entra no lugar) ou `arquivo_faltando`.
3. Cobertura: caracteres diferentes com tinta (depois da caixa alta) que o cmap não cobre (`glifo_faltando`, só a contagem).
4. Chromium: servidor local (`vapt.chromium.servidor`): só 127.0.0.1, porta escolhida pelo sistema, rotas `/entrar/<token>` (vira cookie HttpOnly SameSite=Strict), `/pagina`, `/fonte/<id da face>` e `/controle`; Host e Origin conferidos; token e cookie comparados em bytes (valor fora do ASCII dá 404 ou 403, sem exceção); `Cache-Control: no-store` em toda resposta menos `/controle`; sem CORS; qualquer outro caminho, id ou sha256 dá 404; nada é impresso, nem erro de requisição. `/controle` é o controle positivo do teste de cache: uma folha de estilo só com um comentário de marcador aleatório (nunca fonte), com `Cache-Control: max-age=3600`, que a página carrega. A TTC é servida com o diretório da face copiado para o início do arquivo, com os números que o filho mediu. A página (só na memória) tem um `@font-face` por face com a família `dsd-<8 primeiros do job_id>-<id>` e o peso declarado (do nome do estilo, ou o usWeightClass sem estilo conhecido; a divergência entre os dois é aviso). O peso pelo nome compara palavras inteiras (separadas por hífen, espaço, sublinhado e troca de caixa) e fica com o maior casamento (ExtraBold antes de Bold); num nome com hífen vale só o sufixo depois do último hífen, então `Thinker-Bold` é 700. Cada camada de texto de ponto vira uma linha por quebra (U+000D, U+000A, U+0003), com o mapeamento da pesquisa (`pesquisa/corpus-testes.md` §4 itens 8 e 9): corpo do espaço de texto escalado para `chromium.corpo_medicao_px`, letter-spacing do tracking, kerning do AutoKerning, ligaduras, caixa alta com `cpsp`, `font-synthesis: none`, trechos vizinhos de mesmo estilo juntos. O Chromium (headless shell do Playwright, perfil numa pasta temporária curta criada pelo motor na máquina e apagada no fim, porque num caminho longo, acima de uns 220 caracteres no Windows, o Chromium deixa de gravar cache; sem resolver nome fora de 127.0.0.1) mede cada linha (`Range.getBoundingClientRect`) e responde por CDP (`CSS.getPlatformFontsForNode`) quais faces desenharam cada trecho e cada sonda de face. Confere quando todas são `isCustomFont` e o nome PostScript está nos registros do name ID 6 do arquivo; senão `fallback` (entrou face do sistema) ou `face_cdp_divergente`. Sem resposta do CDP (elemento sem nó ou sem fontes), o par sai bloqueante com `cdp_sem_resposta`, e a face usada também (na face não usada, aviso). Face que não carrega: `face_nao_carregou`.
5. Largura: maior linha, com e sem o letter-spacing do último caractere, contra `bounds` da caixa TySh (Rght - Left), na variante mais próxima. Acima de `fontes.largura_divergencia_pct` (0,2, a calibrar): `largura_divergente`, `decisao: pede_decisao_do_da`, bloqueante sem reprovação automática. Caixa de parágrafo, faux bold, escala diferente de 100%, warp ou trecho sem face: largura não comparada, com o motivo (`largura_nao_medida_*`).
6. Licença: fora do portão (`decisoes-v1.md`, nº 19). A conferência não confere canal, EULA, kit web, fsType nem restrição de uso desktop, e não bloqueia nem avisa por licença: uma fonte com fsType restrito e marcas de kit web passa como qualquer outra. A responsabilidade pela licença é da agência ou do usuário.
7. Diagnóstico (arquitetura 4.2, sem papel no portão): uma sonda pede a família do arquivo pelo nome, sem `@font-face`; se o CDP devolve face do sistema com o mesmo nome PostScript, a face leva `instalada_mesmo_nome`.
8. Teste de cache: fechado o Chromium, a varredura procura em todo arquivo do perfil o sha256, a assinatura de fonte e trechos de 256 bytes (início, meio e fim) de cada fonte servida (`cache.copias_encontradas`) e o marcador do controle positivo (`cache.controle_encontrado`), e o perfil é apagado (`cache.perfil_apagado`). `cache.feito` só é verdadeiro quando o controle aparece no perfil, o que prova que o perfil grava cache; senão `cache.motivo` diz por quê (`perfil_nao_gravou_o_controle` ou `chromium_nao_rodou`) e `resumo.cache_provado` é 0. `cache.perfil_caracteres` guarda o tamanho do caminho do perfil (sem o caminho). O teste do método mostra cópia com `max-age` e 0 cópia com `no-store`.
9. Varredura da pasta do job: arquivos de fonte fora de `entrada/fontes/` (`varredura.arquivos_de_fonte_fora_da_entrada`, esperado 0).

`fontes/conferencia.json` (`conferencia-fontes/1`): `faces[]` com `id`, `nome_ps`, `nomes_ps`, `familia`, `estilo`, `formato`, `sha256`, `indice`, `versao_name`, `peso_declarado`, `us_weight_class`, `metricas` {`unidades_por_em`, `ascender`, `descender`, `cap_height`, `x_height`, `entrelinha_tipo`}, `usada`, `carregada`, `face_cdp_confere`, `instalada_mesmo_nome`, `situacao` (`ok`, `aviso`, `bloqueante`) e `motivos[]` ({`codigo`, `situacao`, `descricao`, `medida`, `limite`}); `camadas[]`, um por par (camada, nome PostScript do PSD), com `layer_id`, `nome_ps`, `face_id` (ou null), `metodo_casamento`, `glifos_faltando`, `largura_erro_max_pct`, `largura_erro_pct` (com sinal), `face_cdp_confere`, `situacao`, `decisao` e `motivos[]`; `arquivos[]` (sha256, formato, aceito ou recusado e o motivo); `cache`; `varredura`; `chromium` (versão, Playwright, respostas por rota); `resumo` só com números. Sem texto de peça e sem caminho de arquivo de fonte. A situação da camada é a pior entre os motivos técnicos e a da face.

Envelope de `fontes conferir`: só contagens (`faces`, `faces_bloqueantes`, `camadas_bloqueantes`, `sem_par`, `glifos_faltando`, `larguras_divergentes`, `cdp_confere`, `cdp_diverge`, `copias_no_cache`, `chromium_feito`, `fontes_fora_da_entrada` e outras), `ids.conferencia_sha256` e `numeros.largura_erro_max_pct`, em qualquer modo; nunca byte, miniatura de glifo ou caminho de fonte.

### 19.5 O manifesto da entrega

A conferência das fontes não grava manifesto de licença (`decisoes-v1.md`, nº 19). O sha256, o formato e o nome PostScript de cada arquivo ficam em `fontes/conferencia.json` (`arquivos[]` e `faces[]`). O `manifesto-licenca.json` (`manifesto-licenca/1`) é registro da entrega, sem portão: quem grava é `entrega/validar.gravar`, depois da troca da pasta de entrega, com o caminho e o esquema de `entrega/relatorio.py` (`ARQUIVO_MANIFESTO` e `ESQUEMA_MANIFESTO`). Ver §27.

### 19.6 Segunda passada do laudo (`vapt fontes laudo`, `vapt.laudo.fontes.aplicar_conferencia`)

Função pura do laudo da primeira passada e da conferência. Grava `laudo/laudo-fontes.json` (`laudo/1` com `passada: 2` e `conferencia_fontes` = {`arquivo`, `sha256` da conferência, `laudo_primeira_passada_sha256`}). Tira o alerta `fonte_nao_conferida` das camadas cobertas, põe a B3 na camada cujo par tem motivo técnico bloqueante (`arquivo_faltando`, `nome_ps_sem_par`, `face_divergente`, `glifo_faltando`, `fallback`, `face_cdp_divergente`, `cdp_sem_resposta`, `face_nao_carregou`, `largura_divergente`, `chromium_nao_conferiu`, `colecao_nao_servivel`, `mais_de_um_arquivo`), com a medida e a citação do limite de largura quando é o caso, e o alerta `fonte_conferida_com_aviso` quando só há aviso. `fontes_usadas[]` ganha `situacao` (`presente`, `ausente`, `divergente`) e `face_id`; fonte sem arquivo nunca sai `presente`: usada só em espaço, sai `ausente` com `so_em_espaco: true` (sem efeito na peça, sem B3); `resumo.n_b3_fontes` conta as camadas com B3 de fonte. O `laudo/laudo.json` da primeira passada não muda, e a regressão continua comparando só ele. O `pacote-modelo.json` continua saindo da primeira passada.

### 19.7 Limites das fontes

`fontes.fator_abertura_max`, `fontes.tempo_max_s`, `fontes.largura_divergencia_pct` (efeito avisa), `chromium.corpo_medicao_px` e `chromium.tempo_max_s`, com fonte na arquitetura 4.5; `cor.fator_abertura_max` e `cor.tempo_max_s`, do filho da cor, com fonte na arquitetura 7.1. Os valores e a situação de cada um estão em `motor/fontes-de-limites.json`.

### 19.8 O que a conferência não faz

- O OTS do Chromium sanitiza a fonte carregada pela página antes de usar (arquitetura 7.1, a confirmar). A fonte malformada é recusada no filho antes de chegar ao Chromium, e nenhum teste exercita o OTS.
- Faux bold, escala de trecho e caixa de parágrafo ficam sem comparação de largura, com o motivo registrado.

## 20. Specs

Arquivos: `motor/vapt/specs/` (com `specs/pacote.py`, o pacote das specs que vai ao Claude, e `specs/digitados.py`), os esquemas `spec-1.json`, `leitura-folha-1.json`, `pacote-specs-1.json`, `mapeamento-specs-1.json`, `spec-confirmacoes-1.json`, `formatos-digitados-1.json` e `validacao-arquivo-1.json`, as entradas `specs.*` de `motor/fontes-de-limites.json`, a biblioteca `plugins/vapt/biblioteca-specs/`, o gerador `dev/gerar_biblioteca_specs.py` e os testes `testes/test_specs*`. O apoio dos testes (`testes/apoio/specs.py`) escreve à mão o PDF com texto, o PDF escaneado, o HTML, o CSV e o e-mail sintéticos.

### 20.1 Entrada e esteira

- As folhas entram em `entrada/specs/` (`job criar --specs <arquivo ou pasta> [<arquivo ou pasta> ...]` ou `job trocar-entrada <pasta> entrada/specs/<arquivo> <arquivo>`). `--specs` aceita um ou mais caminhos, cada um arquivo solto ou pasta (`job.nucleo._folhas_de_spec_oferecidas`): o arquivo solto entra direto em `entrada/specs/`; a pasta entra com as subpastas dela. Nome repetido em `entrada/specs/` e caminho que não existe recusam o job. Cada subpasta é um veiculador (as folhas dela juntas, como as páginas salvas de um mesmo veiculador); folha solta direto em `entrada/specs/` é um veiculador sozinha. O id do veiculador é o nome da subpasta (ou do arquivo), sem acento. As skills não perguntam o veiculador nem pedem para organizar as folhas.
- Formatos aceitos, reconhecidos pela extensão e, no PDF, pela assinatura `%PDF-`: PDF (com ou sem camada de texto), HTML salvo (`.html`, `.htm`), CSV exportado pelo DA e texto (`.txt`, `.eml`). `.xlsx`, imagem solta e Word ficam fora (folha recusada, com a contagem `folhas_recusadas`). Sem OCR e sem raspar site.
- Fase `specs`, a última da esteira (`job.fases.ESTEIRA = FASES_M3`), sem dependência: entradas `entrada/specs`, `specs/confirmacoes.json`, `sugestoes/mapeamento-specs.json` e `briefing/formatos-digitados.json`; saídas `specs/rascunho.json` e `specs/formatos-do-job.json`; refeita `sugestoes/pacote-specs.json`; comando `vapt --envelope spec importar --job <pasta>`. Trocar uma folha invalida só esta fase. A confirmação não é portão da esteira: ela é do DA, na tela (passo 1, Valores de spec) ou no terminal, e quem precisa de formato confirmado lê `specs/formatos-do-job.json`.
- A fase `specs` tem entradas de fora do job (`Fase.externas`): `externa:biblioteca-specs` (o sha256 de `biblioteca-specs/`) e `externa:limites-specs` (o dos limites `specs.*` e `isolador.*`). Perfil novo na biblioteca ou limite mudado invalida a fase como uma folha trocada.

### 20.2 Processo filho das folhas (`vapt.specs.filho`)

```
python -I -B -m vapt.specs.filho <arquivo> <pasta_saida> --formato {pdf,html,csv,texto} --orcamento-bytes N --escala-recorte S
```

Toda folha, e não só o PDF, é lida no filho isolado, com o mesmo isolador, a mesma linha `iniciar` e o mesmo gancho de auditoria do leitor de PSD: o PDFium é código nativo diante de um arquivo de fora da agência (arquitetura 7.1), e o processo principal nunca parseia a folha. Orçamento `(isolador.base_python_bytes + specs.fator_abertura_max x bytes) x isolador.margem_orcamento`, tempo `specs.tempo_max_s`. Grava `specs/bruto/<sha256>-<formato>/leitura.json` (`leitura-folha/1`), reaproveitado só com o mesmo sha256, o mesmo formato, a mesma escala de recorte e a mesma versão do motor. Folha com mais de `specs.trechos_max` trechos, trecho com mais de `specs.trecho_caracteres_max` caracteres ou página de PDF com mais de `specs.pdf_trechos_por_pagina_max` pedaços é recusada inteira (`trechos_demais`, `trecho_longo`):
- PDF: um trecho por retângulo de texto do PDFium, com página e caixa em pontos. Página sem texto vira recorte: `p<NN>.png`, a página inteira na escala `specs.recorte_escala`. Nunca extrai fonte, imagem ou anexo;
- HTML: um trecho por bloco de texto, com a linha do HTML e a seção (o título mais próximo acima); tabela (`table`/`tr`/`td` ou `div` com as classes `table`, `row` e `col`) dá um trecho por célula, com o cabeçalho da coluna como rótulo e o número da linha da tabela (`linha_tabela`). Script, style e svg ficam de fora; nada é baixado;
- CSV: um trecho por célula, com linha, coluna e o cabeçalho como rótulo (separador `,`, `;` ou tabulação);
- texto e `.eml` (só o corpo em texto puro): um trecho por linha.

Códigos: 0 lida; 3 recusada (`formato`, `malformado`, `trechos_demais`, `trecho_longo`); 4 memória; 5 auditoria; 1 bug. O pai (`vapt.specs.leitura.ler`) transforma queda, memória, tempo e bug em recusa tipada.

### 20.3 Número só do trecho (`vapt.specs.extrair`)

O número nasce só aqui, por expressão regular sobre o texto literal do trecho, com fronteira (nunca começa nem termina no meio de outro número) e tamanho limitado (a expressão fica linear num texto hostil), e cada valor guarda `numeros_literais` como aparecem na folha. `modelo.conferir_literais(doc)` lista todo número que não existe no trecho citado com a mesma fronteira ("5" não vale dentro de "15" nem de "1,5"), e o `recorte_texto` que parte palavra ou número; a importação para com erro interno se a lista não for vazia, e os testes conferem 100% dos números. Armadilhas viram alerta, nunca valor confirmado: `virgula_decimal` ("1,17m" sai 1.17), `separador_ambiguo` ("1.920", sem valor), `unidade_nao_declarada` ("300x600"), `unidade_incoerente` (área total maior que a útil pelo fator `specs.fator_incoerencia_unidade`), `area_util_maior_que_total`, `rotulo_separado_do_valor` (o rótulo e o valor em trechos diferentes), `fora_do_escopo_v1` (medida em m, cm ou mm), `mais_de_um_numero` e `fontes_divergentes` (o motor não escolhe), `aproximado` ("cerca de", "aprox."), `praca_mista`, `praca_ambigua` e `uf_nao_declarada`.
- Peso em bytes inteiros: `{alvo_bytes, reprova_acima_bytes}`. Sem base declarada, o alvo é a leitura decimal (5 MB = 5.000.000) e a reprovação só vale acima da binária (5.242.880), com `base_unidade: nao_declarada`; KiB e MiB declarados dão as duas iguais (`binaria`). A unidade pode vir do cabeçalho da coluna (`unidade_do_rotulo`). "Kb" e "Mb" com b minúsculo saem lidos como byte, com o alerta `unidade_bit_ou_byte`, para o DA conferir.
- Dimensão `{largura, altura}` com a unidade; tipos como conjunto de MIME; faixa `[{lado, px}]` ("-" é lista vazia); área segura `{pct, px, lados}`; borda `{espessura_px, cor}`, condicional quando o texto diz "que tenham", "quando" ou "se", com o texto como condição; praça `[{uf, municipio, texto_original, ambiguidade}]`, sem completar a UF de uma cidade (São Paulo e Rio de Janeiro ficam `uf_ou_municipio`).
- Sufixo de nome de arquivo fica texto literal e nunca vira geometria.

### 20.4 Modelo `spec/1` (`vapt.specs.modelo`)

Um documento com `tipo` `rascunho`, `formatos_do_job` ou `perfil`, e as listas `folhas`, `veiculadores`, `circuitos` e `formatos`, cada registro com `campos` (campo para valor). Todo valor tem `id`, `campo`, `forma` (exato, maximo, faixa, conjunto, condicional), `valor`, `texto_original`, `numeros_literais`, `unidade`, `unidade_original`, `base_unidade`, `condicao`, `fonte` (`folha`, `pagina`, `trecho`, `rotulo_trecho`, `recorte`, `secao`, `recorte_texto`, `trechos_adicionais`), `origem` (`extraido_do_trecho`, `digitado_pelo_da_a_partir_do_recorte` ou `ausente`), `mapeamento` (`rotulo_da_folha`, `proposta_do_modelo`, `biblioteca`, `da`), `situacao` (`rascunho`, `confirmado`, `registro`), `alertas`, `confirmacao` e, na divergência, `leituras` (cada uma com o valor e a fonte, e `valor` nulo). O esquema obriga: `ausente` tem valor nulo e é `registro`; `digitado_pelo_da_a_partir_do_recorte` tem `fonte.recorte` e `texto_digitado`; no `formatos_do_job`, todo valor é `confirmado`.
- Campos por nível: folha (`versao_impressa`, `data_impressa`); veiculador (`nome`, `apelidos`, `concessionaria`, `peso_max`, `peso_max_hospedado`, `peso_max_tag`, `tipos_aceitos`, `borda_1px`, `qualidade_jpg_recomendada` e `prazo_envio`, os dois últimos só registro, mais `tetos_por_tamanho`); circuito (`ambiente`, `praca`, `modelo_tela`, `area_util`, `faixas_reservadas`, `restricoes`, `texto_original`); formato (`dimensao`, `orientacao_painel`, `rotacao` só registro, `area_util`, `faixas`, `area_segura`, `borda_1px`, os pesos, `tipos_aceitos`, `qualidade_jpg_recomendada`, `area_visivel`, `sangria`, `margem_seguranca`, `sufixo_nome_arquivo`). Campo que a folha não traz vira registro sem valor (teste de propriedade).
- Chave do formato: `veiculador|circuito|LxA` (com a unidade depois quando não é px). No PDF, o circuito é o texto da página que fica todo à esquerda da coluna dos rótulos (ambiente e praça, para mapear), e o que começa com `*` é restrição; no HTML, o nome da página salva; no CSV e no e-mail, as colunas e linhas de ambiente e praça da entrada. Chave repetida: todas as entradas com a mesma chave ganham `#<id do formato>` e o alerta `chave_repetida`, sem depender da ordem das folhas. O circuito sem texto tem id por folha (`<veiculador>:<folha>-p<NN>` ou `<folha>-geral`). Id que viria de texto com segredo (circuito, veiculador pela pasta) é neutro: `oculto-<sha256 curto>`.
- Herança: o formato sem o campo usa o do circuito (`area_util`, `faixas_reservadas`) ou o do veiculador (pesos, tipos, borda, qualidade), em `modelo.resolver`, com `herdado_de` no `formatos-do-job.json`.
- Tabela por tamanho do veiculador (um peso por tamanho, com carga inicial e posterior): vale para o formato do mesmo tamanho (`aplicado_pela_tabela_por_tamanho`), pelo mesmo caminho dos outros valores: a ficha e a tabela (ou duas linhas da tabela) com valores diferentes viram divergência com as leituras. Se a ficha do formato dá outro peso por tag que a carga posterior da tabela, `peso_max_tag` fica com as duas leituras e valor nulo.
- Perfil por veiculador, versionado: outro conjunto de folhas (sha256) gera a versão seguinte, e a anterior vai para `historico`. O id da folha sai do sha256 e do caminho (a mesma folha em duas subpastas são duas folhas); como os ids dos valores levam o id da folha, a folha nova pede a confirmação do DA de novo.

### 20.5 Propostas do Claude (`sugestoes/pacote-specs.json` e `sugestoes/mapeamento-specs.json`)

- `pacote-specs/1` (`vapt.specs.pacote`): os trechos (folha, id, página, texto, rótulo, seção, se já foram mapeados) depois do detector de segredos (texto e rótulo com achado: o trecho sai; seção com achado: só a seção sai; alvo, chave ou veiculador com achado: sai; tudo conta em `segredos_bloqueados`, origem `trecho_spec` em `segredos-bloqueados.json`), os alvos (ids e chaves) e os campos que o mapeamento aceita (`pacote.campos_do_mapeamento()`, o enum de `campo` em `mapeamento-specs/1`).
- `mapeamento-specs/1`, escrito pelo Claude: cada proposta tem `folha`, `trecho`, `campo` (lista fechada), `alvo` opcional, `adicionais` (outros trechos da mesma página) e `recorte_texto` (pedaço literal do trecho). Não há lugar para valor nem número. O motor extrai o número do texto do trecho; o valor sai `rascunho` com `mapeamento: proposta_do_modelo`. Proposta com trecho inexistente ou com `recorte_texto` que não está no trecho, ou que parte palavra ou número ("5 MB" dentro de "15 MB"), é ignorada (`propostas_ignoradas`).

### 20.6 A confirmação do DA

- Na tela: os atos de spec do passo 1 (confirmar, escolher a leitura divergente, digitar o valor de um recorte) gravam por `humano.exigir_tela` com o meio `tela`, e o ato renova a fase `specs` só quando ela estava em dia (`fases_em_dia`, §15). O valor confirmado no modo de teste da tela leva o bloqueio `spec_confirmada_no_modo_de_teste` no contrato do render (§21).
- No terminal, `vapt spec confirmar --job <pasta> [--formato <chave>] [--campo <campo>]`: só num terminal interativo, conferido por `vapt.humano` (§21.9). Recusa com código 3 com `--envelope`, sem console interativo ou em processo aberto pelo Claude. `confirmar.sessao` só grava com o `Disparo` que essa conferência emite. Pega a trava do job, refaz o rascunho e pergunta, sem resposta padrão (Enter vazio repete): nas fontes divergentes, qual leitura vale; em cada rascunho com valor, confirmar ou pular, vendo o trecho, o pedaço de onde o número saiu e quem ligou o campo ao trecho (rótulo da folha, proposta do Claude ou curadoria); em cada página sem texto, o campo (só os que valem: rotação, prazo e qualidade, que são registro, ficam fora; restrição vai para a lista do circuito) e o valor que o DA lê no recorte. Ctrl+C ou fim da entrada param a sessão e gravam as respostas dadas até ali.
- As ações ficam em `specs/confirmacoes.json` (`spec-confirmacoes/1`, com `por`, `meio` e a hora), e o rascunho e os formatos do job são refeitos. A confirmação guarda a impressão (sha256) do conteúdo do valor: valor mudado deixa a ação de lado (`acoes_ignoradas`), e o DA confirma de novo.

### 20.7 Formatos digitados (`vapt.specs.digitados`)

- O job sem folha de spec ganha formatos pela lista que o DA escreve na tela, em Valores de spec, no passo 1. A lista fica em `briefing/formatos-digitados.json` (`formatos-digitados/1`): `formatos` (`largura`, `altura`, `origem` `da` ou `fixture_de_teste`, `decidido_por` com `usuario`, `maquina`, `meio`, `quando`) e o `historico` (`acrescentar` e `remover`). Vale para o job inteiro, sem ligação com o KV. Só o ato `formatos digitados` grava (em `humano.ATOS_DA_TELA`, fora de `humano.COMANDOS`), com a confirmação na janela.
- `digitados.interpretar(texto)` devolve `(medidas, erros)`, com os códigos `vazio`, `texto_longo`, `nao_entendido`, `nao_inteiro`, `pequeno`, `grande` e `repetido_no_texto`; a conferência acrescenta `ja_na_lista`, `ja_na_folha` e `demais`. O número aceita o milhar com ponto. O espelho `interpretarFormatos` de `tela.js` dá o mesmo resultado, e os textos ficam em `digitados.MENSAGENS` (§16).
- Limites: `specs.digitado_lado_min_px`, `specs.digitado_lado_max_px`, `specs.digitados_max` e `specs.digitado_texto_max_caracteres`. Entram no hash dos limites da fase `specs`.
- `specs.importar.montar` põe cada formato da lista no rascunho depois das folhas, das propostas e dos digitados do recorte: o formato `digitado-<L>x<A>` do veiculador `digitado`, circuito `digitado:tela`, com a dimensão confirmada (origem `digitado_pelo_da_na_tela`). A chave fica `digitado|tela|LxA`. A pasta ou a folha `entrada/specs/digitado` ganha o veiculador `digitado-folha`, e o formato da folha nunca se mistura com os digitados.
- A folha vale quando a medida dela está confirmada: a medida que a folha já traz confirmada é recusada na hora (`ja_na_folha`); a folha que chega depois com a mesma medida tira o digitado do rascunho só depois de confirmada (`modelo.tirar_digitados_cobertos`).
- O arquivo ilegível ou de outro job é ignorado na leitura, e o ato recusa com `lista_ilegivel`, sem gravar por cima. O formato digitado com origem diferente de `da` barra a entrega e dá o bloqueio `formato_digitado_no_modo_de_teste` no contrato do render.
- O formato digitado não tem peso, área segura nem faixas do veículo: a derivação usa a margem do membro, e a validação da entrega acusa o peso sem valor confirmado.

### 20.8 `vapt validar <arquivo> --formato <chave> (--job <pasta> | --perfil <spec.json>) [--condicao X] [--saida <relatorio.json>]`

Confere qualquer arquivo, inclusive export humano. Lê só o cabeçalho (PNG IHDR, os segmentos do JPEG até o SOF, pulando metadados de qualquer tamanho, tela lógica do GIF) e os primeiros bytes (MIME); nunca decodifica. A tag Orientation do Exif diferente de 1 vira aviso (`imagem_com_giro_no_exif`). Verificações (`validacao-arquivo/1`): dimensão (girado reprova, motivo `girado`), cada peso nas duas leituras (acima da binária reprova pelo limite `specs.peso_reprova_acima_da_leitura_binaria`; entre as duas avisa pelo `specs.peso_avisa_acima_da_leitura_decimal`; peso condicional reprova só com `--condicao` igual à dele, e sem ela avisa; peso divergente avisa com `fontes_divergentes_o_da_decide`), tipo contra os tipos aceitos, extensão que não bate com o tipo (aviso). Sem regra confirmada de dimensão, peso ou tipo (`sem_regra`), o resultado é no mínimo `aviso`, com o o que fazer de validação incompleta: o arquivo nunca sai aprovado sem regra. Área útil, faixas, área segura e borda ficam `nao_verificado` no `validar`; a conferência no pixel é da entrega (§27). Com `--job`, só valem valores confirmados (`specs/formatos-do-job.json`); com `--perfil`, a validação é diagnóstico (`contra_valor_nao_confirmado` 1). Códigos: 0 aprovado ou com aviso (`situacao` `ok`), 3 reprovado (`recusado`), 2 formato inexistente ou job sem as specs. O envelope leva só contagens (`ok`, `aviso`, `reprova`, `nao_verificado`, `sem_regra`), o sha256 e os números do arquivo.

### 20.9 Biblioteca inicial (`plugins/vapt/biblioteca-specs/`)

- Dois perfis (`spec/1`, tipo `perfil`, versão 1; o registro sem valor fica implícito no arquivo, e `importar.perfil_da_biblioteca` o completa ao ler): os valores que o motor extrai das folhas públicas, com a citação (arquivo, sha256, página, seção e só os trechos citados, nunca a folha), mais a curadoria em `mapeamento` (qual trecho é ambiente, praça, área segura, borda, nome), na mesma regra das propostas: sem número. Os valores do perfil ficam em rascunho. Quando a mesma folha (mesmo sha256) entra num job, a importação usa o veiculador do perfil e aplica a curadoria (`mapeamento: biblioteca`).
- `dev/gerar_biblioteca_specs.py` refaz os perfis a partir das folhas, que ficam fora do repositório. O teste das folhas reais (`test_specs_biblioteca.py`) roda só com a variável de ambiente que aponta para a pasta delas.
- O `motor_versao` de cada perfil fica congelado e não sobe com o `plugin.json` (`test_versao.MOTOR_VERSAO_DOS_PERFIS`): o hash da biblioteca entra na validade da fase `specs`, e só um perfil gerado de novo a deixa desatualizada.

### 20.10 Doctor

Mais uma verificação: `pypdfium2`, a versão fixada do lock, só pelos metadados (o processo principal nunca importa o pypdfium2).

### 20.11 O que as specs não fazem

- Frase solta (a área segura, a borda, a qualidade de JPG) só vira valor por proposta de mapeamento (do Claude ou da curadoria da biblioteca); sozinho, o motor reconhece só rótulo seguido de valor.
- A borda condicional guarda a condição como o texto da folha.

## 21. Render

Arquivos: `motor/vapt/render/` (`contrato.py`, `execucao.py`, `derivado.py`, `filho.py`, `filho_pilhas.py`, `gama.py`, `icc.py`, `linkados.py`, `autoteste.py`, `frases.py`), o texto em `motor/vapt/texto/` (`regras.py` e `desenho.py`, §21.8), a rota de várias páginas em `vapt/chromium/servidor.py`, `navegador.imprimir` em `vapt/chromium/navegador.py`, o parâmetro `entrada` da interface de plataforma, os esquemas `composicao-1.json`, `render-1.json` e `linkados-confirmados-1.json`, a imagem `motor/referencias/autoteste-render.png`, as entradas `render.*` de `motor/fontes-de-limites.json` e os testes `testes/test_render*`.

### 21.1 Contrato `composicao/1` (`render/<formato>/contrato.json`)

O que o render desenha num formato, de baixo para cima. Na origem, é o contrato na identidade (`origem.funcoes: identidade`), montado só de arquivos do job: a estrutura bruta do leitor (`laudo/bruto/<sha256>/estrutura.json`), a conferência de fontes (`fontes/conferencia.json` e as leituras de `fontes/bruto/`) e os linkados confirmados (`briefing/linkados-confirmados.json`). O formato derivado (§22.8) tem a mesma forma: muda `formato` (chave, largura, altura, escala) e a caixa de cada entrada, nunca a forma das entradas. `montar(pasta, funcoes=None, formato=FORMATO_ORIGEM)` aceita `{layer_id: funcao}`; camada `fora_da_peca` não entra em entrada nenhuma e vai para `fora_da_peca`.

Entradas (`entradas`, na ordem de desenho do PSD):
- `pilha`: as camadas sem texto entre duas camadas de texto (`indices` na ordem de `descendants()` e `layer_ids`), compostas juntas pelo compositor do psd-tools no filho das pilhas, com máscaras, mesclagens, ajustes e os efeitos que ele desenha, no espaço de cor do documento. A `chave` (sha256 do KV e dos índices) indexa o asset em `render/pilhas.json`; o asset fica em `render/assets/<sha256>.png`, recortado na caixa de tinta. Cache por hash: com a mesma chave e a mesma versão do psd-tools e do motor, o PSD não é aberto de novo;
- `texto`: uma camada de texto com a matriz, os trechos (texto, fonte, corpo, tracking, entrelinha, caixa, kerning, ligaduras), os parágrafos, a região da página (caixa e caixa de tinta com a margem `render.margem_regiao_px`, dentro do canvas), a opacidade (camada x preenchimento x grupos), as cores no espaço do documento (`cores`, `valores_cor`, `cores_por_trecho`), as faces (`{fonte_ps: face_id}`), o antialiasing e `sharp_pequeno` (Sharp até `render.corpo_sharp_pequeno_px` no dispositivo);
- `linkado`: smart object linkado com o arquivo de `entrada/campanha/` confirmado pelo DA (`arquivo`, `sha256`), colocado no quadrilátero da camada (`colocacao`) ou na caixa.

`faces`: as faces do job usadas (id, sha256, nomes PostScript, formato, peso declarado, coleção, métricas), nunca bytes nem caminho. `registros`: o que o render não desenha ou desenha aproximado, por código e camada (efeito de texto, faux bold, escala de trecho, caixa de parágrafo quebrada pelo motor na largura da caixa, warp, mesclagem de texto diferente da normal, texto em grupo com máscara, máscara e efeito de linkado, ColorOverlay normal e opaco usado como cor do texto).

Bloqueios (o render recusa): `composicao_acima_do_orcamento` (recusa da composição no laudo), `modo_de_cor_fora_da_v1` (só RGB de 8 bits), `sem_estrutura`, `fontes_nao_conferidas`, `conferencia_desatualizada`, `fonte_bloqueante` (motivo técnico da conferência numa camada de texto visível), `arquivo_de_fonte_fora_do_job`, `trecho_sem_face`, `linkado_sem_confirmacao`, `linkado_confirmado_mudou`, `linkados_de_outro_laudo`, `linkado_formato_sem_suporte`, `fases_desatualizadas`, `entrada_alterada_fora_do_motor`, `laudo_de_outro_kv` e os do modo de teste da tela (`linkado_confirmado_no_modo_de_teste`, `texto_como_imagem_no_modo_de_teste`, `spec_confirmada_no_modo_de_teste`, `formato_digitado_no_modo_de_teste`). Decisões do DA: `largura_divergente`, `efeito_sobre_texto_sem_aplicar` e `clipping_dividido_por_texto`. Os textos ficam em `render/contrato.py`.

### 21.2 `vapt render --job <pasta> [--formato <id>]`

Render protegido (decisões, arquitetura nº 2): pela tela, com o clique do DA (o ato de render, §24), ou num terminal interativo, que recusa com código 3 sem console (§21.9) e pergunta ao DA sem resposta padrão (Enter vazio repete; `nao` cancela). Quando o contrato pede decisão, o DA diz se aceita, e o aceite vai para o `render.json`. As perguntas rodam sem a trava; o render pega a trava e monta o contrato de novo. O formato derivado de família sem confirmação do DA fica sem arte (`execucao.sem_familia_confirmada`, a mesma regra da entrega, §27); a origem nunca cai aqui. Passos (`vapt.render.execucao.renderizar`):
1. monta e grava o contrato;
2. resolve as pilhas pelo cache ou roda o filho das pilhas;
3. o servidor local serve uma página por camada de texto e cor (`/pagina/<id>`) e as faces (`/fonte/<id>`, `Cache-Control: no-store`), com o controle positivo do cache na primeira página; o Chromium fixado (escala 1, `--disable-lcd-text`, `--disable-gpu`, `--force-color-profile=srgb`, perfil temporário curto) carrega cada página, o CDP confere a face de cada trecho com tinta e `Page.printToPDF` com `transferMode: ReturnAsBase64` devolve os bytes do PDF na resposta (o `page.pdf()` do Playwright pede stream, e o Chromium grava o stream em `<guid>.tmp` na pasta temporária). Camada visível sem trecho conferido para o render (`texto_sem_trecho_conferido`). Caixa de parágrafo: uma página mede as linhas, `desenho.quebras_da_caixa` quebra na última posição de espaço antes da largura da caixa do PSD, e a camada volta para a fila com essas quebras. Posições de caractere em unidades UTF-16 (caractere fora do plano básico conta duas); erro de layout vira `ErroRender` (`texto_layout`);
4. o perfil é varrido (cópia de fonte, assinatura `%PDF-`, controle) e apagado. CDP sem 100% de confirmação, face que não carregou, cópia de fonte ou PDF no perfil param o render;
5. o filho do render recebe os PDFs pela entrada padrão e grava `master.png`; o motor copia para `render/<formato>/master.png`, apaga `render/.trabalho`, varre a pasta do job (arquivo de fonte fora de `entrada/fontes/` e PDF fora de `entrada/`) e grava `render/<formato>/render.json` (`render/1`): disparo (usuário, máquina, meio, quando), versões (Chromium, Playwright, pypdfium2, PDFium, psd-tools, numpy, Pillow, LittleCMS, Python), parâmetros citados (G, supersample, corpo Sharp pequeno, margem, cor), sha256 do contrato e do master, faces (id, sha256, nome PostScript, formato), CDP, cache, varredura, assets (pilhas e linkados com o sha256), aceites, registros, curva do perfil, conversão de cor, tempos.

Códigos: 0 master gravado; 3 recusado (sem terminal, cancelado, bloqueio ou decisão pendente, com a situação `bloqueado`); 4 teto de memória ou tempo do filho (a calibrar: não reprova); 5 auditoria; 1 erro interno; 21 job ocupado. O envelope leva só contagens (textos, Sharp pequeno, páginas de PDF, trechos do CDP, assets, registros, cópias no cache, fontes fora da entrada, PDFs no job), o sha256 do master e o tempo.

### 21.3 Processo filho das pilhas (`vapt.render.filho_pilhas`)

```
python -I -B -m vapt.render.filho_pilhas <kv> <pasta_saida> --orcamento-bytes N
```

Mesmo isolador, linha `iniciar` e gancho de auditoria do leitor; abre o documento do mesmo jeito (cabeçalho contra o orçamento, vista sem os blocos dos smart objects, limites de alocação e de parse) e nunca abre smart object. Lê `pedido.json` da pasta de saída (sha256 do KV e as pilhas), confere o sha256, compõe cada pilha em faixas com `layer_filter` (as camadas da pilha e os grupos acima delas), `apply_icc=False`, e grava `<sha256>.png` e `pilhas.json`. Orçamento: o do leitor (`vapt.leitor.orcamento_bytes`); tempo `isolador.tempo_max_s`.

### 21.4 Processo filho do render (`vapt.render.filho`)

```
python -I -B -m vapt.render.filho <contrato.json> <pasta_saida> --orcamento-bytes N
entrada padrão: iniciar + uma linha JSON de cabeçalho + os bytes dos PDFs
```

O cabeçalho traz a pasta do job, G (`cor.gama_mistura_texto`), o supersample (`render.supersample`), os parâmetros de cor do job, as pilhas (arquivo e caixa), o tamanho de cada PDF e as pastas que o filho pode ler (assets, `entrada/campanha`, a pasta do perfil do documento). O gancho de auditoria só deixa ler essas pastas e o contrato, e só gravar na pasta de saída. O PDFium abre os bytes na memória, rasteriza em escala 96/72 x S com `FPDF_NO_NATIVETEXT`, em tons de cinza sobre branco, em faixas (`PIXELS_BANDA`, sem efeito no resultado), e a cobertura é a média de blocos S x S. Composição em float64 pré-multiplicado, de baixo para cima: pilha e linkado em mesclagem normal; texto pela fórmula do Photoshop com G sobre a curva do perfil do documento (`vapt.render.icc` lê `curv` e `para`; sem perfil, sRGB), com uma cobertura por cor somada. No fim, 8 bits no espaço do documento e conversão para sRGB pelo LittleCMS com o intent e a compensação do job; sem perfil, o documento já é sRGB. Grava `master.png` (RGB, ou RGBA quando o canvas tem transparência) e `saida.json`. Orçamento `(isolador.base_python_bytes + render.bytes_por_px_canvas x pixels + render.bytes_banda_pdfium + bytes dos PDFs) x isolador.margem_orcamento`; tempo `render.tempo_max_s`.

### 21.5 Linkados (`vapt linkado confirmar --job <pasta>` e o ato da tela)

Pela tela (o ato `linkado`, entre os candidatos que o leitor propôs) ou só num terminal interativo (código 3 sem ele). No terminal, para cada smart object linkado do laudo, o DA vê o registro do PSD (nome, tamanho, data) e os candidatos de `entrada/campanha/` da proposta do leitor, e escolhe o número do arquivo ou pula. `vapt.render.linkados.confirmar` grava `briefing/linkados-confirmados.json` (`linkados-confirmados/1`) com o arquivo, o sha256 congelado em `estado.json`, quem confirmou, o meio e quando. A confirmação guarda `laudo_sha256` e `kv_sha256`.

- Só PNG e JPEG (`linkado_formato_sem_suporte` pelo cabeçalho, sem decodificar no processo principal). No filho, `Image.open` só com esses formatos, CMYK e cinza convertidos (com perfil do asset, para o perfil do documento ou sRGB; CMYK sem perfil, conversão simples com registro `linkado_cmyk_sem_perfil`); os pixels do linkado contam no orçamento do filho.
- A máscara e os efeitos da camada do linkado não entram (registro).

### 21.6 Entradas trocadas e temporários

- O contrato bloqueia com `fases_desatualizadas` (ler, fontes, laudo-fontes ou ds inválida contra as entradas atuais), `entrada_alterada_fora_do_motor`, `laudo_de_outro_kv` (o sha256 do KV em `entrada/` difere do do laudo), `trecho_sem_face` e `linkados_de_outro_laudo`. A chave da pilha usa o sha256 do KV em `entrada/`. `job trocar-entrada` e `job remover-entrada` apagam `render/<formato>/master.png` e `render.json` (`nucleo.invalidar_render`). O cache das pilhas confere o sha256 do asset no disco.
- `render/.trabalho/` sai em qualquer falha. O master e o `render.json` são gravados como `.tmp-*` e só trocam de nome depois da varredura; render que falha não deixa master novo. Na plataforma Windows, a entrada do filho é escrita numa thread, e o relógio de `tempo_s` conta durante a escrita. Perfil ICC com curva ilegível (truncado, gama zero, parâmetro que divide por zero) vira `ErroCurva`, e o filho cai para a curva sRGB com registro.

### 21.7 Autoteste do render no doctor (`vapt.render.autoteste`)

Decisão nº 36: a fonte é gerada pelo motor num processo filho (fontBuilder, com retas, diagonais e curvas, datas fixas, a mesma byte a byte), nunca baixada nem posta pelo DA. A página de referência (quatro linhas: corpo pequeno, duas cores numa linha, corpo grande e uma linha girada, sobre fundo creme) passa pelo mesmo caminho do job (`texto_no_chromium` e `compor`) e é comparada com `motor/referencias/autoteste-render.png`, gravada na máquina de desenvolvimento com `python -m vapt.render.autoteste --gravar-referencia`. Verificação `autoteste_render` do doctor: falha se o filho não gera a fonte, se o CDP não confirma a face ou se o perfil guarda cópia da fonte ou PDF; aviso se a diferença passa de `render.autoteste_media_max` ou `render.autoteste_max_abs` (a calibrar). O autoteste Arial de captura de tela da pesquisa não existe no motor: o render não usa captura de tela.

### 21.8 O texto (`vapt/texto`)

- `texto/regras.py` só importa a biblioteca padrão. É o lugar único das regras do texto: a caixa alta (`CAIXAS_ALTAS`, `pede_caixa_alta`, `caixa_alta`, que guarda o tamanho do texto), a âncora, as frações e os nomes da justificação, os controles de quebra (`CONTROLES_DE_QUEBRA`, `normalizar_quebras`), os milésimos do tracking (`milesimos_em_px`), a família e a face CSS (`familia_css`, `css_face`), `tem_tinta` (U+200B, U+200C, U+200D, U+00AD, U+FEFF e U+2060 não contam como tinta), `vizinho_com_face` e o kerning manual (`kerning_manual`, `abre_pedaco`, `deslocamento_do_kerning`).
- `texto/desenho.py` desenha o texto: `montar_svg`, `linhas_da_camada`, `origem_das_linhas`, `quebras_da_caixa`, `largura_da_quebra` e as páginas da entrada. O render, a medida das quebras (`derivacao/medida_quebras.py`), a conferência de fontes, a derivação e a tela usam as mesmas regras.
- A guarda de `texto/` (§15.3) aceita a biblioteca padrão, `vapt.limites`, `vapt.vocabulario` e `vapt.texto`. `test_regras_do_texto_no_nucleo.py` confere por AST que as marcas da caixa alta, das quebras, do tracking, da âncora e da face só existem em `texto/`, fora uma lista fixa de cópias que divergem ou têm outro sentido (por exemplo `str.upper` em `fontes/casamento.caracteres_que_faltam`, em que 'ß' vira 'SS').
- A página de medida das quebras corta e desloca o texto como o render: `fontes/medicao.montar(..., kerning_manual=True)`, chamado só por `medida_quebras._na_pagina`, abre span próprio no trecho com kerning manual e põe o `margin-left` do kerning no primeiro pedaço dele em cada linha; a tinta da mestre e do juntado é lida por linha (`quebras.justificacoes_das_linhas`). A conferência de fontes chama `montar` sem o parâmetro.
- A feature `cpsp` da caixa alta vai entre aspas simples no atributo `style`, na página de medição (`vapt.fontes.medicao`) e na do render.
- O render desenha os caracteres invisíveis de formatação; a página de medida tira só o controle solto (categoria Cc que não é espaço). A camada só de invisíveis não tem tinta e não é desenhada.

### 21.9 Disparo humano (`vapt.humano`)

- `console_interativo()` recusa: modo envelope; processo com variável de ambiente que o Claude Code põe nos processos dele (`VARIAVEIS_DO_CLAUDE`: `CLAUDECODE`, `CLAUDE_CODE_ENTRYPOINT`, `CLAUDE_CODE_SESSION_ID`, `CLAUDE_PID`, `AI_AGENT`); as marcas do painel de terminal do app do Claude (`TERM_PROGRAM=claude-desktop`, `CLAUDE_AGENT_SDK_VERSION` e `claude.exe` na cadeia de pais; cadeia ilegível recusa); pela interface de plataforma, no Windows, entrada ou saída que não é console (`GetFileType` de caractere e `GetConsoleMode` que responde: o `NUL` tem `isatty()` verdadeiro e é recusado aqui) e processo sem janela de console; fora do Windows, `isatty` nos dois.
- `exigir(comando)` emite o `Disparo` (comando, meio, usuário, máquina, hora e um selo aleatório guardado no processo) só depois dessa conferência, e só para `humano.COMANDOS` (`render`, `linkado confirmar`, `spec confirmar`, `briefing confirmar`, `aprovar`, `entregar` e `parametros-entrega`). `conferir(disparo, comando)` recusa qualquer outro objeto e o selo preso a outro alvo. Nenhum desses comandos tem parâmetro que pule a conferência, e `execucao.renderizar`, `linkados.confirmar` e `confirmar.sessao` só gravam com o `Disparo` (o do render vale uma vez).
- `exigir_tela(comando, sessao, confirmado, alvo=None)` emite o Disparo do clique do DA na janela, confirmado no diálogo da própria janela, para `COMANDOS` e `ATOS_DA_TELA`. Só o servidor da tela chama, com a sessão que `abrir_sessao_tela` abriu neste processo. O meio é `tela` e a origem `da`; no modo de teste da tela, o meio é `medicao` e a origem `fixture_de_teste`, que o portão da entrega recusa (§16.2). O render da tela emite um Disparo por formato, preso ao alvo.
- O que impede o Claude de rodar esses comandos é o motor, que recusa sem o console do DA (§12.5), mais a instrução das skills e o pedido de permissão do Claude Code ao usuário (nº226). O que impede o Claude de gravar direto um arquivo que só o DA grava é a instrução das skills. Os testes e a medição do corpus simulam só o console (`humano.console_interativo`). Risco residual declarado: um processo do mesmo usuário, fora do Claude, que abre um console e escreve teclas nele (`WriteConsoleInputW`), passa pela conferência.

### 21.10 Limites do render

`render.supersample` (medido na pesquisa §8); `render.corpo_sharp_pequeno_px`, `render.tolerancia_borda_smooth` e `render.tolerancia_borda_sharp_pequeno` (decididos, as duas tolerâncias pela nº62); e, a calibrar, `render.margem_regiao_px`, `render.pagina_multiplo_px`, `render.bytes_por_px_canvas`, `render.bytes_banda_pdfium`, `render.tempo_max_s`, `render.autoteste_media_max` e `render.autoteste_max_abs`. O G vem de `cor.gama_mistura_texto` (decidido). Os valores estão em `motor/fontes-de-limites.json` (§6).

### 21.11 O que o render não faz

- Caixa de parágrafo: a quebra é do motor, pela largura da caixa e pela palavra; hifenização e justificação completa do Photoshop não são refeitas.
- Faux bold, faux itálico, sublinhado, tachado, traço de texto, escala de trecho, deslocamento de linha de base, warp de texto e efeitos de texto (exceto ColorOverlay normal e opaco) não são desenhados (registro).
- Pilha acima de texto é composta isolada: ajuste ou mesclagem diferente da normal que cruza o texto de baixo vira decisão do DA (`efeito_sobre_texto_sem_aplicar`).
- A medida das quebras segue diferente do render em poucos pontos, de propósito: a caixa sem tinta medida em `quebras.caixa_medida` segue com a justificação do texto; a entrelinha da caixa é a maior dos trechos, e o render usa a de cada linha; a caixa de parágrafo com alinhamentos misturados fica fora.

## 22. Briefing e derivação

Arquivos: `motor/vapt/briefing/` (`modelo.py`, `historico.py` e a CLI), `motor/vapt/derivacao/` (`escala.py`, `elementos.py`, `formatos.py`, `solver.py`, `validacao.py`, `nucleo.py`, `impressao.py`, `diferenca.py`, `quebras.py`, `medida_quebras.py`, `familia.py`, `proposta.py`, `galeria.py`, `confirmacao.py`, `silhueta.py` e a CLI), `motor/vapt/render/derivado.py`, a pilha transformada em `render/filho.py` (`colocar_transformada`), os esquemas `briefing-1.json`, `derivacao-1.json`, `devolucoes-1.json`, `historico-indice-1.json` e `historico-mudancas-1.json`, as entradas `derivacao.*` de `motor/fontes-de-limites.json` e os testes `testes/test_derivacao*.py`. O solver da derivação usa o HiGHS do scipy, e o kiwisolver fica no lock de execução e no doctor. A galeria é §23, e a edição no palco é §25.

### 22.1 Contrato `briefing/1` (`briefing/briefing-confirmado.json`)

Todo campo de decisão é `{valor, situacao, origem}` (situação `confirmado` ou `pendente`; origem `da`, `decisao_10`, `folha` ou `fixture_de_teste`, com a referência). Cabeçalho: hashes do laudo, das specs (os formatos do job quando há formato confirmado, senão o rascunho), do design system e da conferência de fontes; origem (`da` ou `fixture_de_teste`), meio (`tela`, `terminal`, `importar_teste`), quem e quando. Campos: quadro, funções (por grupo ou por camada, com observação), cobertas (o DA aceita ou inverte a função da regra da decisão 10), regras de escala por função, regras das camadas indeterminado, âncoras por eixo (por função ou por elemento, sem padrão), lockup de governo, sujeitos, formatos (id, chave das specs, largura, altura, rotação, sufixos), famílias (faixa, base, número de mestres), mestres (a do KV e as próprias, com a caixa de cada elemento e as quebras aprovadas), composições da tela (família, formatos, versão, edições, arquivo de edição, confirmação) e opções de texto. O briefing que traz o campo `modo_dados` continua válido: o motor o ignora e o tira no próximo salvar (nº229).

**Herança** (`modelo.resolver`): a função dada a uma camada vale sobre a do grupo mais próximo; a camada coberta no KV sem função própria pede a decisão do DA sobre a sugestão da decisão 10; camada desenhável sem função é erro. Só a função resolvida chega ao layout, à validação e aos testes. A camada fora do quadro escolhido e a invisível ficam de fora (contagem).

**Conferência** (`modelo.conferir`): recusa pendente obrigatório (quadro e famílias), indeterminado sem observação na camada ou pasta da peça (nº241), camada sem função, coberta sem decisão, função sem regra de escala, elemento (com tinta no canvas da mestre) sem âncora, formato repetido e mestre própria de formato que não existe. Exceção, regra e âncora pendentes não valem (a falta é conferida pelo que elas resolvem). Recusa também `bloco_com_regras_diferentes` (22.4), as quebras inválidas (22.9) e `mestre_sem_elemento`.

### 22.2 Comandos do briefing

- `briefing importar <arquivo> --teste --job <pasta>`: grava o briefing escrito à mão com o cabeçalho dos arquivos de agora e a origem `fixture_de_teste`, depois do esquema e da conferência; nunca grava por cima de briefing com origem `da` e guarda o anterior em `briefing/historico/<sha256>.json`. Sem `--teste`, recusa (código 3).
- `modelo.conferir_para_entrega(pasta)` é o que o `entregar` lê (§27): recusa `briefing_invalido`, `sem_briefing`, `briefing_de_fixture_de_teste`, `briefing_rascunho`, `briefing_sem_origem_do_da`, `briefing_desatualizado` e `briefing_com_problema` (roda a conferência inteira). O arquivo não carrega prova de quem o gravou: o portão confere origem, hashes e conteúdo, e a família só vale com a confirmação do DA na tela (`entrega.portao.conferir_familia`). O que impede o Claude de gravar o arquivo é a instrução das skills (nº226), risco declarado.
- `briefing rascunho --job <pasta> [--saida <arquivo>]`: o briefing sem valor, um item por grupo e por camada desenhável (instrumento da rotulagem), com a origem `rascunho` (o `derivar` recusa com `briefing_rascunho`, e o portão de entrega também). Grava por padrão em `rotulagem/briefing-rascunho.json`; dentro da pasta do job, só em `rotulagem/` (o caminho é resolvido de verdade, com `..`, junção e link simbólico), e recusa qualquer outro lugar do job.
- `briefing funcoes --job <pasta>`: as contagens da herança.
- `briefing confirmar --job <pasta>`: o gravador do briefing a partir do rascunho da tela (`tela.salvar`, o mesmo do "Salvar e seguir"), só num terminal interativo. O grupo é do `briefing`, e a tela pendura o `confirmar` nele (§4, §15.4).

### 22.3 `vapt derivar --job <pasta> [--formato <id>]...`

Pega a trava, confere entradas, fases (`ler`, `fontes`, `laudo-fontes`, `ds`, `specs`), briefing (contrato, cabeçalho e conferência) e grava `derivacao/<id>.json` (`derivacao/1`) e `derivacao/devolucoes.json` (`devolucoes/1`). Recusa com código 3 e `recusa_<motivo>` nas contagens: `sem_briefing`, `briefing_rascunho`, `briefing_desatualizado`, `briefing_com_problema`, `briefing_invalido`, `fases_desatualizadas`, `entrada_alterada_fora_do_motor`, `formato_desconhecido`. Não renderiza.

### 22.4 Elementos e blocos (`elementos.montar`)

- **Elementos** (`elementos.montar`): camadas que herdam a função do mesmo lugar (a raiz) andam juntas; a caixa é a união das caixas de tinta cortada no canvas da mestre (a prancheta escolhida, ou o documento). O lado que encosta na borda sangra. Elemento sem tinta no canvas sai com registro (`fora_do_canvas`). Bloco rígido (decisões 95 e 99): elementos de base que se sobrepõem na mestre (interseção de pelo menos `derivacao.bloco_sobreposicao_min` da caixa menor, sem contar o fundo de cena, que cobre `derivacao.bloco_fundo_fracao` do canvas), a camada de mesclagem diferente da normal com o que ela cobre embaixo, e as camadas sem tinta (ajuste, preenchimento, smart object sem caixa) com os elementos de base embaixo que a influência delas cobre (a máscara, ou o canvas inteiro) formam um elemento só, com uma escala e um deslocamento; o elemento leva id, raiz, função e âncora do maior membro, `membros` e `bloco`. Camada sem tinta que não cobre nenhum elemento de base vai para `sem_bloco` e o `conferir` recusa (`camada_sem_tinta_sem_bloco`); ajuste global que cobre também conteúdo vai para `ajuste_global_sobre_conteudo` e todo formato derivado devolve `ajuste_global_sem_aplicar` (decisão 99, enquanto o render não aplica o ajuste ao formato inteiro).
- Bloco partido (`bloco_partido_na_pilha`): se, na pilha do laudo, outro elemento, ou um texto ou linkado do próprio elemento (o render os desenha fora da pilha), fica entre um efeito do elemento (camada que atua embaixo, mesclagem ou camada clipada) e o que o efeito pega, todo formato derivado devolve, com `blocos` (elemento, separadores, efeitos; só ids). O render tem a mesma conta como defesa (`elemento_partido_no_render`, §22.8).
- Ajuste global nunca é elemento próprio: com tinta (cor sólida, preenchimento) ou sem, atua onde a tinta e a máscara dele atuam; sobre conteúdo devolve, só sobre cena entra no bloco.
- Clipping e grupo: a camada clipada anda com a base do clip (a camada de baixo mais perto, no mesmo pai, sem clipping), e a caixa dela é cortada pela da base; o ajuste e a mesclagem clipados atuam só na base. Num grupo com mesclagem própria (isolado), o efeito atua só dentro do grupo; em passagem, em tudo embaixo. O ajuste dentro de um elemento com tinta também junta a cena que ele cobre embaixo.
- Membro inteiro: o membro do bloco que é objeto e estava inteiro no canvas da mestre, e o membro texto ou marca, ganham as obrigatórias `membro_dentro_do_canvas`, `membro_dentro_da_area_util` e `membro_dentro_da_area_segura` (estas para texto e marca). A validação confere o mesmo pela caixa do membro no formato.
- Regra do bloco (nº100): o `conferir` recusa bloco cujos membros têm regras de escala diferentes (`bloco_com_regras_diferentes`) e pede `regras_bloco` no briefing (layer_id de qualquer camada do bloco e a regra). Recusa também regra de bloco conflitante e regra de bloco para camada fora de bloco.
- Fundo ambíguo: elemento de cena entre `derivacao.bloco_fundo_fracao` menos `derivacao.bloco_fundo_faixa_ambigua` e o limiar junta como cena comum, e cada formato avisa (`fundo_de_cena_ambiguo`).
- Maior membro: o desenhado por si (não só clipado), depois a área, e no empate o de baixo na pilha; `origem_funcao` é a da raiz dele.
- Objeto solto (base opaca que não sangra, sem véu nem sujeito, com uma camada em mesclagem normal de opacidade efetiva de pelo menos `derivacao.objeto_solto_opacidade_min`) entra no "não sobrepor" e na colisão nova contra conteúdo. O indeterminado com tinta conta como conteúdo no "não sobrepor" e na colisão.

### 22.5 Família e caminhos

- **Família** (`formatos`): base do cálculo `arquivo`, `composicao` (girada em 90 e 270 graus) ou `area_util` (da folha); orientação horizontal, quadrado (|ln(L/A)| até `derivacao.quadrado_ln_max`) ou vertical. Troca de orientação contra todas as mestres devolve (`troca_forte_de_orientacao`, `troca_de_orientacao_quadrado`); mesma orientação fora da faixa (`derivacao.faixa_familia_razao_max`) devolve `fora_da_faixa_de_familia`. Faixa, base e número de mestres: briefing, depois `parametros/derivacao.json`, depois a proposta citada do registro.
- **Caminhos**: mesma proporção (diferença até `derivacao.mesma_proporcao_px`) vira transform de saída se passa nas validações obrigatórias; senão, ou com proporção diferente, o solver; a obrigatória que não fecha devolve `restricao_obrigatoria_nao_fecha` com nome, força e fonte. O formato de uma mestre própria sai das caixas do DA (contain na caixa; cover no elemento que sangra no KV, para o corte ficar fora); mestre própria sem caixa para todo elemento devolve `mestre_propria_incompleta`, e as quebras da origem num formato de outra orientação só valem com `quebras` aprovadas.

### 22.6 Solver (`solver.resolver`)

- O problema do Cassowary (restrições com forças, obrigatórias duras e as outras em ordem estrita) é resolvido pelo HiGHS (`scipy.optimize.linprog`), porque o kiwisolver abortou o processo em parte das soluções do corpus e variava de um processo para outro. A obrigatória que não fecha é achada por bisseção, na ordem em que entrou. Variáveis x, y e s por elemento, em unidades do maior lado do formato.
- Obrigatórias com fonte: área útil, faixas e área segura da folha (esta para texto e marca); dentro do canvas; sangria; não sobrepor pelo eixo em que a mestre separa, só entre pares de conteúdo (texto, marca e sujeito, nº96); margem mínima de texto e marca até cada borda que não sangra (`derivacao.margem_minima_lado_curto` do lado curto, nunca acima da margem da mestre escalada, nº98); membro inteiro (22.4).
- Fortes: razão de corpo entre todos os textos (nº97) e entre elementos de mesma função e regra nas outras classes; alinhamentos de borda e centro da mestre, fora do eixo que sangra, com a diferença da mestre (dentro da tolerância) na escala média dos dois elementos; proximidade (`derivacao.proximidade_max`): conteúdo e objeto solto empilhados e perto na mestre mantêm a distância na escala deles (`proximidade_<eixo>`), menos entre textos.
- Médias: a margem até cada borda pelo menos a proporcional da mestre (nº101), a âncora por eixo e a posição proporcional. Fracas: a regra de escala.
- Grupo preso: elementos ligados por alinhamento ou proximidade, num eixo, usam só a âncora de um deles. A âncora dada ao próprio elemento vale sobre a da função; o principal é o maior dos que têm âncora própria (senão o maior), e a restrição de registro `ancora_do_grupo_<eixo>` diz quais âncoras ficaram sem efeito.
- As forças não obrigatórias entram em ordem estrita (lexicográfica: o ótimo da forte fica preso, depois o da média, depois o da fraca), com perturbação mínima para o ótimo ser único; o vértice é refeito pelas restrições ativas (mínimos quadrados) para sair igual em todo processo.

### 22.7 Validações e devoluções

- **Validações** (`validacao.validar`): enquadramento, área útil e faixa, área segura, colisão nova contra a mestre do KV (só entre pares de conteúdo), inventário, regra por função (função e regra relidas do briefing, contra as do layout), resíduo da regra (registro) e folga de resolução (aviso). A primeira obrigatória que reprova devolve `validacao_obrigatoria_reprovou` com nome e fonte. Entre formatos, `inventario_entre_formatos` (igual ou diferente).
- Validações a mais: `cena_cobre_conteudo` (reprova a cena opaca acima de conteúdo na pilha cuja cobertura nova sobre a caixa dele passa de `derivacao.cobertura_nova_cena_sobre_conteudo_max`) e `corpo_minimo_do_legal` (abaixo de `derivacao.corpo_minimo_legal_px`, avisa).
- Indeterminado sem regra devolve todo formato (`indeterminado_sem_regra`). Fora da peça não entra em elemento nenhum. Formato cuja chave está na folha com um valor que a derivação lê (dimensão, faixas, área útil ou área segura, do próprio formato ou herdado) ainda em rascunho em `specs/rascunho.json` devolve `spec_por_confirmar`, com qualquer arquivo de specs que valha: a derivação não usa o valor sem confirmação nem a spec sem ele, a tela não monta galeria para o formato, a família dele não pode ser confirmada e a lista do que falta leva o DA a Valores de spec, no passo 1. Enquanto o formato de uma mestre própria do DA está assim, a base da mestre não sai do valor sem confirmação, e todo formato que deriva dessa mestre devolve `mestre_por_confirmar` (medidas `mestre`, `formato_da_mestre`, `chave_da_mestre`), com o mesmo tratamento na tela: sem galeria, família sem confirmação, "Salvar e seguir" recusado e o item do que falta levando a Valores de spec, no passo 1. O formato da folha com a medida divergente (duas leituras, valor nulo) fica sem chave na importação até o DA escolher a leitura; a escolha monta a chave dele depois das ações (`specs.modelo.chaves_depois_das_escolhas`), sem mudar chave nenhuma que já existia (a repetida leva o sufixo `#<id>` e o alerta `chave_repetida` só no formato novo, também quando a chave igual já tinha sufixo). Até a escolha, a tela lista todos os valores do formato em Valores de spec pelas medidas da folha, o que falta leva ao passo 1, o botão "Salvar e seguir" fica desligado com a dica da medida e o salvar recusa com `formato_sem_medida`. Formato cuja chave não está nas specs devolve `formato_sem_folha`, salvo o marcado `sem_folha` no briefing (medição, teste), que deriva com registro; formato com largura e altura diferentes da dimensão da folha devolve `dimensao_diferente_da_folha`. Um formato que quebra devolve `erro_no_formato` sozinho, e os outros seguem. Texto e marca nunca sangram: encostar na borda do KV conta como dentro, e a área útil, as faixas e a área segura valem para eles. A base `arquivo` usa o arquivo na orientação da composição. Mestre sem elemento é recusada no `conferir` (`mestre_sem_elemento`). Ids de formato `devolucoes`, `origem` e os nomes reservados do Windows (con, prn, aux, nul, com1 a com9, lpt1 a lpt9) são recusados no esquema, no `conferir` (`formato_id_reservado`) e no `render --formato`. Com `--formato`, o `derivar` muda só a entrada daquele formato em `devolucoes.json` e refaz o inventário com todas as derivações deste briefing.
- Cada elemento derivado traz caixa, escala, âncora, quebras (`congeladas_da_mestre` ou as da mestre própria), corpo, a regra aplicada (função, regra, caminho, classe) e a transformação para o render (`s`, `origem_doc`, `destino`, `recorte_doc`, `sangra`), arredondadas para o resultado ser o mesmo em todo processo.
- A aprovação do DA é soberana (nº198): o layout da família confirmada que a validação obrigatória do motor reprova, ou que a conferência marca (sobreposição, fora do formato, área segura, distância, texto na borda), fica derivado, com o registro `aprovado_pelo_da_com_aviso` e os valores. Só a composição que não foi confirmada volta ao DA com o nome da validação, como na derivação sem tela.
- Determinismo: a mesma entrada dá o mesmo `derivacao/<f>.json` normalizado no mesmo processo e em processos com `PYTHONHASHSEED` diferente, nos três caminhos (transformação, solver, galeria). O teste fica em `testes/test_determinismo_derivacao.py`.

### 22.8 Render de formato derivado

- O render aceita `--formato <id>` (padrão `origem`), com o mesmo disparo humano da origem (§21.9). `execucao.montar_contrato` monta pelo `render/derivado.py`: lê `derivacao/<id>.json`, compara a `impressao_formato` gravada com a de agora (`nucleo.impressao_de_agora`, 22.10) e refaz a derivação do formato em memória (`_derivacao_confere`, sem `briefing_sha256` e com a `proposta` passada por `impressao.sem_carimbo`). Arquivo diferente bloqueia com `derivacao_desatualizada`; bloqueiam também `formato_sem_derivacao`, `formato_devolvido` e `briefing_desatualizado`. O formato com rotação renderiza a composição (largura e altura trocadas nos 90 e 270 graus), e a entrega gira o master para o arquivo.
- O contrato do formato monta o da origem com fora da peça para toda camada sem elemento e transforma as entradas: a pilha da origem é separada pelo elemento de cada camada (camada clipada vai com o elemento da base), e cada pedaço leva a transformação; o texto leva a matriz escalada e deslocada (quebras e tracking da mestre) e a região transformada com a margem; o linkado leva o quadrilátero e a caixa transformados. A transformação lê `sx` e `sy` quando o elemento está esticado (§25.8), e a conta mora em `vapt/layout/transformacao.py`.
- O formato derivado leva os bloqueios do contrato da origem (`_bloqueios_da_origem`), somados aos próprios: `texto_esticado`, `texto_editado_fora_da_fonte`, `elemento_partido_no_render` e `caixa_fora_da_escala`. Os bloqueios por camada já vêm restritos ao formato. No `fonte_bloqueante` de uma camada cujo elemento tem texto editado, saem os motivos de conteúdo do texto do KV (`MOTIVOS_DO_CONTEUDO_DO_KV`: `glifo_faltando`, `fallback`, `face_cdp_divergente`), porque o texto editado tem a conferência própria (`caracteres_fora_da_face`).
- Mesclagem diferente da normal que perde o fundo dos outros elementos (`mesclagem_sem_o_fundo_de_outro_elemento`) é decisão do DA. Com os blocos, a mesclagem só pede decisão quando é a primeira camada do seu pedaço e há outro elemento desenhado embaixo; dentro de um bloco ela compõe sobre o fundo do próprio bloco, numa pilha só.
- No filho, `colocar_transformada` corta o asset no recorte da mestre e reamostra em alfa pré-multiplicado com LANCZOS, pela caixa de origem que corresponde ao destino em pixel inteiro, com folga transparente (repetida no lado que sangra). O `render.json` ganha `derivacao` (arquivo, sha256, caminho, mestre, briefing e a origem dele, e a `impressao_formato` do contrato).
- Tinta contra a caixa validada: o contrato do texto derivado leva `caixa_validada` e uma região que a cobre com folga; o filho do render devolve a caixa da tinta real e os lados em que ela encosta na região; `derivado.tinta_fora_da_caixa` reprova (`tinta_fora_da_caixa_validada`) acima de `render.tolerancia_tinta_texto` (fração do maior lado, com o mínimo `render.tolerancia_tinta_texto_min_px`) ou com corte na região. No texto editado, o motivo é `texto_editado_cortado` quando todo item é de texto editado e tem corte na região.
- Texto editado (as linhas do DA, §25.4): a entrada de texto do elemento editado vira um trecho só, com o estilo, a cor, a face e o parágrafo do primeiro trecho com tinta, e ganha `texto_editado: true` e `linhas_do_da: true`. O texto editado nunca quebra sozinho: a caixa validada é a `caixa_texto_editado` que a derivação mediu. A caixa que passa da borda do formato fica no registro `texto_editado_passa_da_borda`, e o render corta ali, como o palco mostra. O cmap da face do job é conferido no contrato (`derivado.caracteres_fora_da_face`, a mesma regra da tela): caractere que falta dá o bloqueio `texto_editado_fora_da_fonte` com `elementos` e `caracteres`. O `render.json` leva em `textos.editados` as linhas que o render desenhou.

### 22.9 Quebras por família

- `quebras_por_familia` no `briefing/1` tem duas formas. A da faixa: `layer_id`, `razao_min` e `razao_max` (largura / altura do formato) ou `formatos`, e `quebras` (os índices das quebras gravadas que ficam). A da família da tela: `familia`, `formatos`, `quebras`, `inseridas` (posições de espaço que viram quebra), `origem` (`da` ou `proposta`) e `aprovada`. A da família vale por cima da faixa naquele formato (`quebras.da_familia`). O formato vence a faixa.
- Medida: `quebras.pedidos(briefing)` dá os pedidos, e `medida_quebras.medir` mede no Chromium fixado, com a fonte do job servida pelo motor, o texto da mestre e o texto juntado. `quebras.caixa_medida` tem a largura na proporção medida e a altura menos uma entrelinha por quebra tirada, mais uma por quebra inserida, e nunca é cortada no canvas da mestre. Sem medida, o formato volta com `quebra_sem_medida`. A medida boa fica num cache do processo (`chave_da_medida`, o sha256 do texto canônico, das quebras e das faces servidas), e a prévia da tela e a derivação gravada usam a mesma medida.
- O elemento derivado leva `quebras` (`familia: [{layer_id, aprovadas, inseridas, caixa_doc}]`, só índices) e `quebras_origem`; o render calcula as posições (`derivado.quebras_da_entrada`). `quebras_origem` fica fora da impressão do formato (`impressao.FORA_DO_ELEMENTO`).
- O `conferir` recusa `quebra_fora_da_familia`, `quebra_aprovada_invalida`, `quebra_fora_de_espaco`, `quebra_em_caixa_de_paragrafo`, `quebras_conflitantes`, faixa invertida, faixas sobrepostas com valores diferentes e, na família confirmada, `quebra_proposta_sem_aprovacao`. Texto de mais de uma linha sem quebra aprovada avisa `quebras_sem_aprovacao` a partir de `derivacao.quebra_razao_aviso`.
- O controle da quebra no palco é §25.3.

### 22.10 Impressão por formato e a cadeia

- `derivacao/impressao.py`: `impressao(derivacao_formato, briefing_resolvido, fid)` devolve o sha256 de tudo o que alimenta o formato, para a cadeia derivação, render e aprovação cair só no formato que mudou. `briefing_resolvido` sai de `impressao.resolvido(briefing, resolvidas, specs)`. Entram: a `derivacao/1` do formato sem `gerado_em`, `briefing_sha256`, `inventario_entre_formatos` e a própria `impressao_formato`; as funções resolvidas das camadas no escopo (as dos elementos do formato e as `fora_da_peca` de agora); as regras de escala, do indeterminado e de bloco delas; as âncoras; as quebras aprovadas que valem no formato; o formato do briefing, a composição da família dele e os valores da folha (sem `id` e `fonte` do campo); a mestre própria usada, com o formato e a folha dela. Função pura: não lê arquivo. `impressao.corpo(...)` devolve o que a impressão resume, e `impressao.do_corpo(c)` dá o sha.
- Ficam fora da impressão: o carimbo da confirmação da família (`impressao.CARIMBO_DA_CONFIRMACAO`), o id da família e a lista dos formatos da composição (`impressao.ROTULOS_DA_FAMILIA`). A versão, as edições, a origem e o meio da confirmação entram. Confirmar de novo a mesma versão com as mesmas edições não muda o formato, e o formato novo de uma família não derruba os outros.
- A cadeia: `derivacao/<f>.json` grava `impressao_formato`; `briefing_sha256` fica como registro e não trava nada. `nucleo.impressao_de_agora(pasta, d, briefing=None)` refaz a impressão da derivação gravada com o briefing, o laudo e as folhas de agora (None quando o formato saiu do briefing ou falta o que ler). O contrato leva `origem.derivacao_impressao`, e o `render.json` leva `derivacao.impressao_formato`. O portão (`portao.impressao_do_formato`) mede a impressão de agora; o master de outra impressão falha com `master_de_outra_impressao`. O `atual` de cada formato, `aprovacao.HASHES` e `relatorio.HASHES` usam `impressao_formato`.
- Rederivação seletiva: `nd.derivar(pasta, so=[...])` guarda no inventário e em `devolucoes.json` o formato gravado cuja `impressao_formato` ainda confere com o briefing de agora. A derivação guardada que não confere mais sai da conta.
- Testes: `testes/test_cadeia_por_formato.py` e `testes/test_tela_familia_estavel.py`.

### 22.11 Histórico do briefing, diferença e salvar seletivo

- Histórico com índice encadeado (`briefing/historico.py`, `historico-indice/1`). Cada gravação do briefing (`briefing.modelo.gravar_com_historico(..., afetados=None)`) acrescenta uma entrada em `briefing/historico/indice.json`: `seq`, `quando`, `origem` e `meio` do cabeçalho, `sha_anterior` e `sha_novo` do arquivo do briefing, `formatos_afetados` e `sha_entrada_anterior` (a cadeia). A versão anterior fica em `briefing/historico/<sha>.json`. `historico.conferir(pasta)` acusa `indice_invalido`, `indice_reiniciado`, `sequencia_quebrada`, `cadeia_quebrada`, `versoes_desencadeadas` e `briefing_fora_do_indice`; `historico.avisos(pasta)` traduz em frases para a faixa de avisos da tela. A gravação nunca para por causa do índice mexido: o índice ilegível fica guardado como `briefing/historico/indice-invalido-<sha>.json`, e o novo começa em `reiniciado_de`.
- A cadeia mostra a ordem e pega a adulteração ingênua (entrada apagada, trocada ou fora de ordem, briefing trocado sem passar pelo gravador). Ela não prova quem gravou: o índice não tem segredo (risco da nº177). Histórico, rascunho e aprovação escritos à mão não se distinguem dos gravados pela tela.
- Diferença por formato (`derivacao/diferenca.py`): `diferenca.diferencas(antes, depois)` compara dois corpos da impressão (None num lado: `formato_novo` ou `formato_saiu`), e `diferenca.do_formato(d_antes, br_antes, d_depois, br_depois, fid)` monta os corpos antes. Cada item é `{tipo, elemento, frase}` e, em `moveu` e `tamanho`, `antes` e `depois` com as caixas. Impressão igual não dá item; impressão diferente dá pelo menos um. As frases seguem as regras de escrita da tela (sem travessão, com artigo, sem identificador do motor). Teste aleatório em `testes/test_diferenca_formato.py`.
- Salvar seletivo (`tela/salvar.py`, `historico-mudancas/1`): dentro da trava do job, antes de gravar, "Salvar e seguir" (e o `briefing confirmar`, o mesmo gravador) deriva em memória com o briefing novo (`nucleo.preparar(pasta, briefing=b)`) e compara a `impressao_formato` de cada formato com a da derivação gravada. Afetado é o formato cuja impressão mudou, o que não tinha derivação gravada e o que saiu do briefing. A lista vai à entrada do índice; `briefing/historico/mudancas/<seq>.json` guarda, por formato afetado, a lista da diferença; e `nd.derivar(pasta, so=...)` regrava só os afetados. Quando a derivação em memória não roda, `afetados` fica None, e a derivação refaz todo formato. Na derivação em memória, a regra de cada elemento é conferida contra o briefing do contexto. Testes em `testes/test_tela_salvar.py`.

### 22.12 A família segue o arquivo de edição

- Cada família tem um arquivo de edição: o DA edita só ele, e os outros arquivos seguem o layout dele (nº199). `proposta.arquivo_de_edicao(formatos, gravado, conhecidos)` dá o arquivo; sem escolha gravada, a regra vale só entre os formatos que a família já tinha.
- `derivacao/familia.py` (sem I/O): `extrair_modelo`, `transferir` (escala única `s`, nunca acima de 1; âncoras por bloco; a forma que sangra cresce em volta do ponto da borda mais perto) e `ajustar_minimo`. `proposta.layout_da_familia` faz o arquivo de edição por `layout_do_membro` e os outros por `_copia` (`transferir`, `ajustar_minimo` e `conferir_edicao`), com `situacao` (`igual`, `ajustado` ou `pede_ajuste`) e `frases`. `proposta.aplicar` passa por ela, e `_derivacao` grava `caminho: familia`, `origem_geometria: familia` e o registro `transferencia`.
- A família confere as relações do layout aprovado pelo desenho da forma, com a silhueta da fase `ds` (§18.4); a base sem silhueta é conferida pela caixa. A forma que precisa crescer mais que `derivacao.familia_crescimento_max` sobre `s` para continuar sangrando deixa a cópia em `pede_ajuste`, e dois ajustes seguidos no mesmo bloco nunca passam de `derivacao.familia_ajuste_escala_min` nem do piso da nº133.
- `briefing/1`: `composicoes[]` leva `arquivo_de_edicao` e `separado_de` (opcionais; sem eles, a derivação usa a regra). Os atos de trocar o arquivo, separar e juntar são da tela (§24).

### 22.13 Id estável da família

- O id do grupo da tela é o id da família: o rascunho guarda as edições, a versão e a confirmação por ele, e "Salvar e seguir" grava `composicoes[].familia` com ele. `tela.estado.abas(...)` casa cada grupo com os ids que o job já conhece (`estado.familias_conhecidas(pasta)`, do rascunho da tela e das `composicoes` do briefing gravado; o rascunho vale sobre o briefing). Cada grupo fica com o id com que divide mais formatos; no empate, o de menos diferença, depois o grupo que vem antes nas abas e o id menor. Um id vai a um grupo só, e o id de outra orientação nunca vai ao grupo desta.
- O grupo sem formato em comum com id nenhum ganha o menor `'<orientacao>-<n>'` que nenhum id conhecido usa: o id que sumiu da tela fica reservado, e as edições dele nunca passam para outros formatos. Na divisão, a parte que divide mais formatos fica com o id e as edições; na junção, o id que fica guarda as edições, e as do outro id ficam no rascunho.
- Cada grupo leva `aviso`, a frase da tela quando a família ganhou ou perdeu formatos desde que o DA mexeu nela (`estado.aviso_da_familia`) ou quando ela é nova com formatos que estavam em outra família (`estado.aviso_de_familia_nova`). `rascunho-tela/1` guarda em cada família `formatos` e `cedidos`, que só o servidor grava. A confirmação não conta para outros formatos nem com formato cedido de volta.
- A impressão de cada formato fica sem o id e sem a lista dos formatos da família (22.10): o id novo não derruba a derivação, o render nem a aprovação do formato que não mudou.

### 22.14 A confirmação da família

- Um dono por lado. No motor, `derivacao/confirmacao.py`: `familia_sem_confirmacao(briefing, formato, *, so_do_da=True)`, `proposta_sem_confirmacao(pasta, formato)` e `derivacao_sem_confirmacao(d)`, lidas pelo portão da entrega e pelo render (`execucao.sem_familia_confirmada`). Na galeria, `galeria.confirmada_na_galeria_de_agora(familia)`. No rascunho da tela, `rascunho.confirmada_para(familia, formatos, pecas=None)` (galeria, peças, cedidos e formatos) e `rascunho.confirmada_na_tela(familia, formatos, pecas=None, por_confirmar=())`, que soma nenhum formato com spec por confirmar.
- A impressão da confirmação (`estado.impressao_das_pecas(fids, formatos, versoes, arquivo=None)`) leva a regra da prévia (`estado.REGRA_DA_PREVIA`) e o arquivo de edição. A confirmação feita por outra regra cai, e o DA confirma de novo o que a tela mostra (nº175).
- `rascunho.campos_do_servidor(dados)` dá os campos que só o servidor grava (`CAMPOS_DO_SERVIDOR`); a página nunca os manda no autosave (§16.4).

### 22.15 Preparo do PSD (decisão 99)

`laudo.preparo.contar` conta, pelo laudo, ajustes com máscara, mesclagens, cores sólidas com máscara sobre imagem e aglomerados sobrepostos (três ou mais camadas desenháveis sem texto ligadas por sobreposição, sem a que cobre quase o canvas inteiro). Quando a soma das três primeiras chega a `laudo.preparo_minimo_camadas`, ou há aglomerado, a esteira mostra no fim do laudo a recomendação de preparar o PSD antes da rotulagem (juntar a cena num smart object ou num grupo). Só contagens; nenhum nome de camada.

### 22.16 Limites da derivação

Os limites `derivacao.*` (faixa da família, base de cálculo, número de mestres, quadrado, mesma proporção, tolerâncias de alinhamento, colisão e enquadramento, escala mínima, tolerância e resíduo da regra de escala, bloco e fundo, margem mínima do lado curto, cobertura nova da cena, corpo mínimo do legal, proximidade, aviso das quebras, objeto solto, crescimento e ajuste da família) e `laudo.preparo_minimo_camadas` têm valor, fonte e efeito em `motor/fontes-de-limites.json` (§6).

## 23. Galeria

A galeria dá as versões de layout que a tela mostra para cada formato devolvido, e a família parte de uma delas. O motor gera as versões a partir do espaço livre do formato, sem molde por proporção (decisão 166): toda candidata passa pela nota. A galeria só faz prévia, em memória, e não grava nada. O que o DA confirma vai ao rascunho e ao briefing (§22, §24.12).

Peças:

| Peça | O que faz |
|---|---|
| `motor/vapt/derivacao/galeria.py` | a galeria de um formato (`variantes`), a versão para um grupo (`variante_para_grupo`), a conferência e as tabelas da galeria |
| `motor/vapt/derivacao/proposta.py` | a galeria da família, a versão de partida, o layout de cada membro e a cópia entre famílias |
| `motor/vapt/derivacao/familia.py` | a escala única da família e a transferência do modelo (`escala_unica`, `transferir`, `extrair_modelo`) |
| `motor/vapt/derivacao/silhueta.py` | a tinta das bases, lida das silhuetas que o preparo gravou |
| `motor/vapt/derivacao/diferenca.py` | o que mudou num formato entre duas versões, item a item, com a frase para o DA |
| `motor/vapt/layout/` | `edicao.py` (a conferência da cópia, `conferir_copia`) e `transformacao.py` (§25) |

Os números da galeria são limites do registro com o prefixo `derivacao.galeria_` (§6), com a fonte e o efeito de cada um. Esta seção cita os limites pelo nome.

### 23.1 A galeria de um formato

`galeria.variantes(ctx, kv, formato, limite=None, *, specs=None, arquivo_specs=None, params=None)` devolve as versões do formato, cada uma com `id`, `ordem`, `descricao`, `elementos`, `avisos`, `falhas_obrigatorias`, `estrutura`, `a_mais`, `situacao`, `escala_do_conteudo` e `nota`.

- São de `derivacao.galeria_variantes_min` a `limite` versões diferentes. Sem `limite`, vale `derivacao.galeria_variantes_max`, que é o teto total e conta a versão a mais (§23.10). A versão quase igual a uma já escolhida (a menos de `derivacao.galeria_duplicada_distancia_max`) sai.
- As regulares vêm com as limpas primeiro, da melhor nota para a pior. A versão com falha só entra para chegar ao mínimo.
- `ctx` e `kv` são o contexto da derivação e a mestre do KV (`derivacao.nucleo.contexto` e `mestre_do_kv`); `formato` é o do briefing. Sem `specs`, a galeria lê as do job.
- `estrutura['figura_de_fundo']` leva o id da figura de fundo, ou `None` (§23.9). `a_mais` é `None`, `chamada_na_base` ou `centralizado`.

### 23.2 Análise do KV

`analisar(kv)` separa:

- os átomos de conteúdo;
- a figura (`figura(kv)`): o sujeito, ou a imagem grande que não é fundo (`derivacao.galeria_figura_area_min`). Uma figura só: outra pessoa que sangra continua conteúdo;
- as faixas de borda (`faixas_de_borda`): contato e legal (`galeria_faixa_distancia_max`, `galeria_faixa_espessura_max`, `galeria_faixa_largura_min`);
- as séries (`series`): itens da mesma função com caixas parecidas (`galeria_serie_tolerancia`);
- `margem_conteudo_rel`: a mediana, sobre o lado curto do KV, da menor distância de cada átomo do fluxo à borda, presa entre `galeria_margem_min_lado_curto` e `galeria_margem_max_lado_curto`. Os colados ficam de fora.

O contexto do formato (`cf`) guarda dois quadros. `cf['quadro']` é o quadro do formato, que `proposta.quadros_do_membro`, o alinhar à margem, a cópia entre famílias e o palco usam. `cf['quadro_do_fluxo']` é o respiro da galeria: na peça em pé, as laterais saem de `margem_conteudo_rel`; no formato deitado, saem da borda lateral mais perto da caixa do conteúdo, com o mesmo teto e nunca com margem menor que a de `cf['quadro']`; no quadrado, os dois quadros são iguais (nº216, nº217, nº218).

### 23.3 Figura, escala e trilhas

Figura em banda (`_figura_na_banda`, nº201):

- a figura fica do lado em que estava no KV, presa à borda em que sangra, na altura ou largura toda da peça;
- o tamanho vai no máximo a `galeria_figura_banda_max` da peça e a `galeria_figura_teto_sobre_regra` da regra;
- quando o conteúdo não cabe, a figura cede primeiro, em passos de `galeria_figura_reducao_passo`, com o mínimo `galeria_figura_reducao_min`;
- a figura que sangra em dois lados opostos cresce para passar das duas bordas;
- a banda que deixaria à mostra o corte do lado oposto não vira candidata;
- a figura que não cabe em banda nenhuma fica de fundo, e a imagem livre completa o mínimo de versões.

Escala por bloco:

- cada bloco cresce sobre a regra dele, com o teto `galeria_teto_sobre_regra`;
- o título cresce com o expoente `galeria_expoente_titulo`, no máximo `galeria_titulo_sobre_outros_max` vezes o crescimento dos outros textos (nº200);
- as secundárias crescem com `galeria_expoente_secundario`;
- nenhum bloco fica abaixo do piso da 133 contra a regra verdadeira (`_piso_com_folga`, com folga para o arredondamento das caixas). A galeria passa ao solver a regra da mestre sintética, na escala do fluxo, e o piso da regra verdadeira (`solver.resolver(..., pisos=...)`);
- o solver que deixa um bloco abaixo do piso da escala que o fluxo planejou dá a falha `bloco_esmagado`.

Partição em trilhas (`melhor_particao`, `avaliar_particao`):

- a série vira fileira no formato largo e coluna no estreito (`serie_girada`), e a fileira empilhada começa no mesmo ponto;
- o legal fica colado ao lado do conteúdo (`_escala_colado`), e `_reservar` e `_caixa_do_colado` põem o legal em `cf['quadro']` em cada lado em que a região coincide com o quadro do fluxo;
- o vão da 135 segue a escala do fluxo (`_vao_135`);
- os átomos que se alinhavam no KV ficam alinhados (`_grupos_de_alinhamento`, com a tolerância `alinhamento_intencao_tolerancia` sobre o lado maior do KV, nº168): começo, fim e centro, nessa ordem, e o grupo de `_lado_a_lado` tem prioridade. `_atraves` dá o deslocamento através da trilha: o átomo sozinho segue `_cruz`, e o grupo fica no lugar relativo da referência no KV.

`gerar(cf, p, forcada=None, margens=True)` gera a candidata no quadro do fluxo. Sem candidata nele, ou com algum bloco abaixo de `escala_conteudo_min_da_regra / familia_ajuste_escala_min` da regra (`_menor_sobre_a_regra`), refaz em `cf['quadro']` e fica a de maior menor escala. No formato deitado, a regular que passa nessa guarda sai também em `cf['quadro']` (`_melhor_das_margens`): com a mesma divisão (`_divisao`), fica o respiro; com divisão diferente, fica a de nota prévia maior.

### 23.4 Candidatas e ids

`EIXOS` são os seis eixos que geram as candidatas, na ordem do produto: `fig` (a figura em cada lado, ou como no KV), `arte` (a imagem livre no começo ou no fim), `faixa` (a faixa de borda inteira ou só sobre o conteúdo), `serie` (a série girada), `modo` (a outra estrutura) e `espelhar`. Cada linha tem `chave`, `valores(cf, livre)`, `pedaco_do_id(valor)`, `do_id(partes)`, `nota` (os termos de `derivacao.galeria_nota_pesos` em que o eixo pesa) e a frase do eixo em três lugares: no começo, no meio (`no_conteudo`) e no fim da frase do conteúdo. A ordem dos eixos e a dos valores decide o empate da nota prévia, porque a ordenação das candidatas é estável.

- `FIGURA_NA_BANDA` são os quatro pares de eixo e lado. `PARES_FORA` é o par que `_parametros` não gera (sem figura, a faixa só sobre o conteúdo). `CHAVES_DOS_EIXOS` dá as chaves.
- O id junta os pedaços com `__` (`_id`, `_id_regular`). O id sem pedaço é `reorganizado` (`ID_SEM_PEDACO`). A versão a mais acrescenta `__` e o sufixo dela.
- `parametros_do_id` desfaz o id e é tolerante: entre dois pedaços do mesmo eixo vale o primeiro em ordem alfabética, e o pedaço que não é da galeria fica fora. `variante_para_grupo` e `fundo_da_versao` refazem a versão pelo id.
- As tabelas guardam só lambdas, as frases e `_figura_do_id`. As funções que os testes trocam (`figura_de_fundo`, `gerar`, `_finais` e outras) são chamadas pelo nome, então as trocas por `monkeypatch` valem em toda chamada.

A frase do DA (`descrever`) é montada por partes: `_frase_da_figura`, `_frase_do_lado_oposto`, `_frase_das_faixas`, `_frase_da_serie`, `_frase_do_espelho`, `_frase_da_arte`, `_frase_do_fundo`, `_frase_do_centro` e `_frase_da_base`. O sujeito é "a foto", o plural concorda com o gênero do rótulo, e abaixo do piso a frase nunca mostra o próprio mínimo.

### 23.5 Nota

`nota(cf, v, falhas)` soma termos com os pesos de `derivacao.galeria_nota_pesos`, com saturação em `galeria_nota_satura`. Os termos são `falha`, `escala`, `menor`, `razao`, `figura`, `cobre`, `lado`, `espelho`, `vazio`, `ordem` e `serie_partida`. O teste confere que as tabelas, mais os termos sem eixo nem tipo, cobrem os pesos, sem sobra.

`nota_previa(cf, v)` é a nota sem o solver, com `falhas_previstas` (que conta o lado que sangra e não chega à borda) e o fundo da candidata (`_fundo_da_candidata`). `gerar` grava na candidata o campo `fundo`, `(id da figura de fundo,)` ou `()`, e `_fundo_da_candidata` o lê, com a conta por `_fundo_de` quando o campo falta.

### 23.6 A pilha

`galeria.PILHA` são os passos de `variantes`, em ordem:

| Passo | Função | O que faz |
|---|---|---|
| `candidatas` | `_candidatas` | todas as candidatas, com a nota prévia |
| `regulares` | `_regulares` | os lotes de `derivacao.galeria_candidatas_ao_solver` melhores e diferentes ao solver e à conferência, com `_finais` a cada lote, enquanto faltar versão limpa para o mínimo |
| `regulares_ate_o_maximo` | `_regulares_ate_o_maximo` | completa as regulares no teto |
| `versao_a_mais` | `_com_a_versao_a_mais` | a versão a mais do formato, quando há (§23.10) |
| `ordem` | `_na_ordem` | a ordem final |

Cada passo é `{'nome', 'faz'}`, e `faz(e)` devolve o que o passo grava no estado. `_pela_pilha` roda a pilha, e `_nomeado` confere o tamanho do que cada passo devolve. `_finais` monta a passada das limpas e depois a das com falha, e em cada passada a primeira é uma versão sem foto de fundo.

### 23.7 Tipos de versão

`galeria.TIPOS` (indexado por nome em `TIPO`) tem as quatro formas de versão e a admissão de cada uma:

| Tipo | Onde entra | Admissão |
|---|---|---|
| `regular` | todo formato | abre a passada e conta no mínimo |
| `de_fundo` | KV deitado (`kv=('horizontal',)`) e formato em pé ou quadrado | teto `derivacao.galeria_fundo_max`, cede à gêmea com banda, não conta no mínimo, não abre a passada; na nota, pesa `cobre` e `ordem` |
| `chamada_na_base` | formato deitado ou quadrado, com a linha da base | chave `base`, sufixo `chamada_na_base`; na nota, pesa `ordem` |
| `centralizado` | peça em pé, só de uma regular em colunas | chave `centro`, sufixo `centralizado`, sem a linha da base |

As colunas são `chave`, `sufixo`, `kv`, `orientacoes`, `particao`, `com_a_linha_da_base`, `abre_a_passada`, `teto`, `cede_a_gemea`, `conta_no_minimo`, `nota`, `pedaco_da_frase` e `fim_da_frase`. `_tipo_da_candidata(cf, v)` devolve a linha da candidata regular, e `_finais`, `_repete`, `_com_a_de_fundo_de_volta` e o mínimo dos lotes leem dela. `fundo_elegivel` lê `kv` e `orientacoes` da linha `de_fundo`. `A_MAIS` são as duas versões a mais, a da base primeiro. `SUFIXO_A_MAIS` sai de `A_MAIS` e fica só para os testes.

### 23.8 Escolha e repetição

- `distancia` mede a diferença entre duas versões pelo deslocamento dos blocos de conteúdo, e tira a figura de fundo da média quando uma das duas é de fundo.
- `_repete(cf, v, k, duplicada)`: a versão com a figura numa banda nunca repete uma de fundo.
- `_finais` troca a versão de fundo pela gêmea com banda na mesma passada.
- `_com_a_de_fundo_de_volta`: quando o teto tira a gêmea com banda, as regulares são refeitas por `_finais` sem ela, a de fundo volta e a versão a mais entra de novo. O resultado só vale se a de fundo voltar sem repetir a versão a mais.

### 23.9 Foto de fundo (nº202)

No KV deitado com a pessoa recortada, os formatos em pé e quadrados podem ter a foto de fundo, e o conteúdo sobre ela não é falha.

- Regra (`galeria.figura_de_fundo(cf, p)`): devolve o id de `figura(kv)` quando há figura, `p['fig'] is None`, o KV é deitado e o formato é em pé ou quadrado (`escala.orientacao`); senão `None`. `fundo_da_versao(cf, vid)` aplica a regra ao id. Os ids das versões são os mesmos com e sem a regra.
- O conjunto vai por chamada (`fundo=()`), como `apagados`, e nunca como marca no elemento do KV (`cf['kv']` é de todos os formatos).
- `solver.resolver(..., fundo=())`: o par com a foto sai do "não sobrepor" e da distância da 135, e a foto sai dos alinhamentos. O piso `escala_minima_de_conteudo` da foto continua.
- `validacao.validar(..., fundo=())`: o par com a foto sai de `colisao_nova_contra_a_origem` e de `cena_cobre_conteudo`. Com `fundo`, entra a validação `figura_de_fundo_acima_do_conteudo`: a foto acima de um conteúdo ou de um objeto solto na pilha (`z`) que se sobrepõe a ele reprova, porque o render segue a pilha do PSD.
- A galeria e o palco mostram essa falha como `figura_de_fundo_acima_do_conteudo` (`galeria.FUNDO_ACIMA`), uma por par, com a causa e o que fazer.
- `_fundo_da_figura`: a foto de fundo fica com a escala da regra. No eixo em que cabe, fica dentro do formato nos lados que não sangram; no eixo em que é maior que o formato, fica centrada e sangra dos dois lados.
- A versão de fundo é uma opção a mais, nunca o lugar das versões com banda (`derivacao.galeria_fundo_max` = 1, decidido, fonte nº202). A frase diz "a foto fica de fundo, atrás do conteúdo".
- Na família, `layout_da_familia` calcula `fundo` no arquivo de edição e o entrega a `layout_do_membro`. Na cópia, `_modelo` marca a foto `de_fundo`, e `familia.extrair_modelo` a trata como fundo. `_copia` refaz a regra pela orientação de cada arquivo.
- `proposta._derivacao` grava o registro `figura_de_fundo` (`{'elemento', 'versao'}`) e o campo `figura_de_fundo: true` no elemento (`derivacao/1`). A foto que o DA apagou no palco não fica de fundo.
- Nada confere o contraste do texto sobre a foto.

### 23.10 Versão a mais (nº216, nº217, nº218, nº225)

A versão a mais muda uma regular para a chamada na base ou para o conteúdo centralizado. `_com_a_versao_a_mais` roda depois das regulares, e cada candidata passa pelos passos de `PASSOS_DA_VERSAO_A_MAIS`, em ordem:

| Passo | Função | O que faz |
|---|---|---|
| `galeria_com` | `_galeria_com` | põe a versão a mais logo depois da 1ª regular, ou da 2ª quando a 2ª é de fundo; tira a regular com falha que já não completa o mínimo; corta pelo limite, que é o teto total (sai a última regular, nunca a versão a mais) |
| `volta_do_fundo` | `_com_a_de_fundo_de_volta` | só com as prontas (§23.8) |
| `nota_contra_as_tiradas` | `_nota_nao_menor` | a nota da versão a mais não pode ser menor que a das regulares que a volta tira (nº217, 2) |

As candidatas são a 1ª regular com a mudança, depois a 2ª, a 3ª e a 4ª. Entra a primeira limpa (sem falha obrigatória e sem figura de fundo) que não repete nenhuma regular (`_distancia_max`, sob `galeria_duplicada_distancia_max`) e que passa na nota. Recusada pela nota, a candidata seguinte é tentada. Com `limite < 2`, não há versão a mais.

Centralizada (peça em pé, só de uma regular em colunas): `_atraves` com `centro` centra as caixas na coluna. A marca decide pelo que ela seguia no KV (`_junto_ao_texto`, `_borda`), nesta ordem:

- centrada no texto (nº217, 3): fica no eixo;
- alinhada só ao fim de um texto (nº218, 1): vai ao fim desse texto;
- alinhada ao começo, com ou sem o fim: vai ao começo do texto com que começava;
- solta, sem alinhamento com texto: guarda o lado dela na caixa do conteúdo do KV (nº225, a).

As marcas que `_lado_a_lado` junta numa fileira decidem uma vez, pela caixa da união no KV, e vão juntas à mesma referência.

Chamada na base (formato deitado ou quadrado, KV com 3 átomos ou mais, chamada a no máximo `galeria_faixa_distancia_max` da base, figura fora da banda de baixo):

- `_blocos_da_base(cf, p, fora=())` acha o átomo da chamada (no empate de base, o que tem `cta`) e o companheiro vizinho (nem título nem marca). O companheiro que não cabe volta ao fluxo, e só a chamada desce.
- `_linha_da_base` monta a linha, e `_alinhamento_da_linha` dá o modo dela. Com o título da regular acima da regra, a linha nunca passa do título; com ele abaixo, a linha fica na regra e só desce quando isso tira o título do piso da 133 (nº217, 1; nº218, 4).
- A versão com a chamada na base passa pelas duas margens e é comparada com ela mesma (nº225, c): `_pela_linha` fica com a margem em que a linha da base está no alinhamento do KV; sem nenhuma, com a de menor `_desvio_da_linha`, e no empate o respiro. A tolerância é `alinhamento_intencao_tolerancia` sobre o lado maior do formato (`_tolerancia_da_linha`).
- `ordem_invertida(cf, caixas, fundo=(), linha=())` conta a ordem da linha pela base. `_frase_a_mais` monta o fim da frase pelo rótulo do maior elemento de cada bloco da linha.

Com a estrutura forçada (`variante_para_grupo`), a regular e a chamada na base refazem a versão livre no quadro do fluxo e escolhem a margem dela com `_melhor_das_margens(cf, p, None, livre)`.

### 23.11 A versão da galeria na confirmação

`galeria.GALERIA_VERSAO` é a versão da galeria que a confirmação da família leva (nº218, 7). O valor é a versão do plugin da release em que a galeria mudou pela última vez.

- `rascunho.confirmar_familia` é a escrita única: `conf['galeria'] = GALERIA_VERSAO`. `salvar.montar` leva a chave à composição do briefing, e `proposta.aplicar` à proposta da derivação. A chave `galeria` é opcional em `rascunho-tela/1` (`familia.confirmacao`) e em `briefing/1` (`composicoes[].confirmacao`).
- `confirmacao_da_galeria_de_agora(conf)` e `confirmada_na_galeria_de_agora(familia)`: sem a chave, ou com outra versão, a família vale como não confirmada em todo lugar que lê a confirmação (a tela, o salvar, a derivação, o render, o painel e o portão da entrega), e pede a confirmação de novo uma vez.
- `impressao.CARIMBO_DA_CONFIRMACAO = ('em', 'galeria')`: a chave fica fora da impressão e da trava do render.
- A constante sobe, para a versão do plugin da release, quando uma mudança do motor muda, para algum KV, o que a tela mostra como layout da família sem edição do DA: os ids, a ordem ou as caixas das versões (`variantes`, `galeria_da_familia`, `variante_para_grupo`), a versão de partida (`proposta.versao_de_partida`) ou a cópia do layout aos outros arquivos (`proposta.layout_da_familia`). Não sobe com mudança da tela, do salvar, do render ou da entrega, nem com refatoração de saída igual.
- Exceção (nº258, nº279): a mudança que só move as caixas medidas do texto que entram no hash do palco não sobe a versão. A família confirmada cujo hash do palco muda cai uma vez no "Salvar e seguir" (`layout_diferente_do_confirmado`, `tela.salvar.pendencias`), e as outras seguem confirmadas.
- Quando a constante sobe, toda família confirmada pede a confirmação de novo: o render deixa os formatos dela sem arte, o painel desliga o Aprovar e a entrega os recusa (§24.11, §27.5).

### 23.12 A galeria da família

- `galeria.variante_para_grupo(ctx, kv, formatos, escolha, ...)`: uma estrutura só para todos os membros de um grupo de proporção (`derivacao.grupo_proporcao_dif_max`), a versão escolhida com a estrutura de um dos membros, a que deixa o pior membro melhor. Devolve `{variante, estrutura, membros, membros_sem_falha, pior_escala_relativa, candidatas}`, ou `ValueError` quando nenhuma estrutura serve a todos.
- `proposta.galeria_da_familia(ctx, kv, formatos, ...)`: as variantes vêm da galeria no primeiro formato e vão a todos por `variante_para_grupo`. Quando nenhuma estrutura serve a todos, cada membro fica com a variante de mesmo id dele. O membro sem variante ganha a galeria dele sozinho. A galeria parte da mestre da família, com a quebra de linha dela (`mestre_da_galeria`).
- `proposta.versao_de_partida(derivado, versoes, versao)`: a escolhida, a primeira sem falha ou a primeira da galeria; `None` no formato derivado. O id efetivo diz se a figura fica de fundo. `Editor.versao_de_partida(gid)` dá a partida na galeria do arquivo de edição, e o conteúdo leva `partida` em cada família.
- `proposta.layout_da_familia` dá o layout de cada membro, e `proposta._montar_layout` é o construtor único do layout de um membro (os campos comuns são palavras-chave obrigatórias; `esticados` vem sempre, como lista; `extras` leva os campos só da cópia). `layout_do_membro` e `_copia` passam por ele.
- A versão que saiu da galeria: na família não confirmada, a versão gravada que a galeria não tem vira a partida (`rascunho.versao_na_pagina`, `versao_da_pagina`). `Editor.previa` devolve `versao_efetiva`, e a confirmação grava esse id.
- `fundo`, `esticados` e `eixos` vão em toda chamada, vazios quando não há nada. Quem troca uma dessas funções num teste precisa aceitar a assinatura da produção.

### 23.13 Cópia do layout entre famílias (nº215, nº242, nº243)

O DA leva o layout acertado no arquivo de edição de uma família para outra da mesma orientação, pelo ato `familia copiar layout` (`humano.ATOS_DA_TELA`, §24.6). O texto da janela sai de `atos.copiar_texto`, com a conta da cópia já feita, e só o clique do DA grava (`rascunho.copiar_layout`).

- Origens: `Editor.origens_da_copia(gid, irmas)` lista as famílias da mesma orientação que entram na cópia, em ordem pelo arquivo. Ficam de fora a própria família, a outra orientação e as famílias de `_fora_da_copia`: sem arquivo de edição, com mestre própria, devolvidas por uma guarda do motor (fora de `proposta.usa_galeria`) ou com formato de spec por confirmar. A escala não tira ninguém da lista (nº243).
- Escala: `proposta.escala_da_copia(quadros_o, quadros_d)` é a razão das margens no eixo que aperta mais, sem teto (`familia.escala_unica(..., teto=False)`, nº242). A cópia cresce do arquivo menor para o maior e encolhe do maior para o menor. As outras peças da família (`copiar_familia` e a cópia aos membros) seguem com o teto em 1.
- Conta: `proposta.copia_entre_familias` dá as caixas, e `edicoes_da_copia` e `quebras_da_copia` montam as edições e as quebras do destino, que substituem as dele. As quebras neutras do destino entram por `quebras_neutras`.
- Situação: vem do que a cópia mede (o piso da 133, as falhas, os ajustes e `s < S_IGUAL`, com `S_IGUAL = 0.995` e `S_CRESCE = 1.005` em `tela/edicao.py`). O aviso `texto_abaixo_de_8px` do destino entra nas falhas e dá `pede_ajuste`.
- Conferência: o destino é derivado com as edições e as quebras novas e conferido contra a cópia (`layout.edicao.conferir_copia`, tolerância `TOL_COPIA` de 1e-3 px). O que não bate dá `ERRO_NA_COPIA`, nada é gravado e o rodapé manda falar com a Trezion (`TEXTO_ERRO_NA_COPIA`). Os outros motivos são `SEM_LAYOUT` e `FONTE`.
- Gravação: a edição `caixa` (`{elemento, acao: "caixa", arquivo, medida, caixa, doc, sangra, sangria_do_da?, do_da?, fundo?, piso_do_da?}`) vai ao `rascunho-tela/1` e ao `briefing/1`, com as edições `texto`, `alinhar_texto` e `apagar` e as quebras da origem. `copiado_de` (`{familia?, arquivo, para, s, situacao, em, frases, antes}`) guarda no último campo o que o Desfazer devolve. `copiado_de.s` grava a escala inteira, sem máximo.
- Desfazer: a página manda `copia_desfeita` igual a `copiado_de.em`, e `rascunho._com_a_copia` devolve o estado guardado e tira `copiado_de`.
- A galeria fica travada na família com `copiado_de`. A derivação grava os registros `layout_de_outra_familia` e `layout_de_outra_familia_sem_efeito` (`derivacao/1`).
- O Editor tem um `RLock` e `__deepcopy__`, para a conta da janela não correr junto com a gravação. `copia_entre_familias` do Editor guarda o resultado pela chave dos dados.
- A imagem ampliada pela cópia é conferida pela validação do motor (`folga_de_resolucao`, §22).

### 23.14 Apagados que viram oferta (nº219)

Os elementos que o DA apagou numa família confirmada viram oferta na família que ainda não foi mexida.

- Servidor: cada grupo de `estado['orientacoes']` leva `fora_do_c` (`Editor.fora_da_copia`, a mesma regra da cópia), e o estado leva `confirmadas` (§24.10). O servidor não confere a oferta: o clique grava apagados comuns.
- Só viajam as funções de `vapt.vocabulario.funcoes_de_camada.QUE_VIAJAM` (`titulo`, `texto_de_apoio`, `cta`, `icone_de_cta`, `destaque_numerico`, `informacao_de_evento`, `url_ou_contato` e `grafismo`), que a página recebe na meta como `funcoes_que_viajam` (§16).
- Página: a família recebe a oferta quando está no arquivo de edição, com cartões na galeria, sem confirmação, sem edições, sem quebras, sem cópia e dentro da regra da cópia. A origem é outra família confirmada, dentro da regra. O aceite confere de novo a família, o arquivo, o cartão e o conjunto e grava um `{elemento, acao: 'apagar'}` por id. O Desfazer devolve um apagado por clique.

### 23.15 Desempenho

Os caches vivem no `cf` de uma chamada de `variantes`, sem estado entre chamadas (`cf['_efetivos']`, `cf['_trechos']`, `_particoes`, `_viz`). Um `cf` copiado por `dict(cf, ...)` compartilha esses caches. O an efetivo, as listas de espessuras e as tuplas de resultado são o mesmo objeto entre candidatas: código que altere um deles precisa copiá-lo. A conta da folha e da cota de `melhor_particao` está em dois lugares (em linha e em `avaliar_particao`/`cota`), e o teste de força bruta de `test_derivacao_galeria.py` pega divergência. O solver monta as restrições esparsas e entrega ao `linprog` em CSR (`_esparsa`, §22).

### 23.16 Redes de teste

- `test_rede_da_galeria.py` e `sinteticos/rede-da-galeria.json` (protegidos, nº272): o sha de cada campo de cada versão em KVs e formatos sintéticos, a galeria da família, os limites 1 a 3, o layout da família, a derivação em memória, a cópia entre famílias e a quebra da família. `--gravar <número>` regrava e recusa um número igual ou menor ao gravado.
- `test_pilha_da_galeria.py` e `sinteticos/rede-da-pilha-com-sujeito.json` (nº277): galerias de KVs com sujeito que passam pela gêmea de fundo, pelo teto de fundo, pela volta do fundo, pelo recuo e pela nota que recusa, mais os roteiros da volta e as testemunhas de cada coluna de `TIPOS`.
- `test_galeria_tabelas.py` (nº276): `EIXOS`, os ids, a volta dos ids, as frases e os termos da nota contra valores escritos à mão.
- `test_confirmacao_da_galeria.py` (protegido): o teste-guarda `SHAS_DA_GALERIA = {GALERIA_VERSAO: sha}` falha quando a galeria dos KVs sintéticos muda (§23.11).
- `test_galeria_versao_a_mais.py`, `test_galeria_figura_de_fundo.py`, `test_copia_escala.py` e os `test_copia_entre_familias*`.

### 23.17 Limites conhecidos

- A escolha entre as duas margens usa a nota prévia, sem o solver.
- Na versão centralizada, uma fileira de marcas pode se desfazer por inteiro (nº225, e).
- O membro do átomo da chamada que fica todo abaixo dela segue a base do átomo, e não a da chamada.
- No grupo que acaba junto com o título mais largo que o formato, os outros membros saem do formato junto com ele.
- No KV deitado com pessoa, no formato muito estreito, o título no piso da 133 pode ser mais largo que o formato, e a versão de fundo mostra as falhas do conteúdo.

## 24. Tela

A tela é a janela em que o DA trabalha o job: um servidor local do motor e uma página servida por ele no Chromium fixado. O DA nunca roda nada num terminal (nº159). Esta seção diz o que o servidor serve e exige: as rotas, as recusas, os atos, as tarefas, o estado servido e o painel. Da página, diz só o que o servidor exige dela. A edição no palco fica em §25, a galeria em §23, a sugestão de função em §26 e a aprovação em §27.

### 24.1 Peças

| Peça | O que faz |
|---|---|
| `motor/vapt/tela/__init__.py` | `vapt tela abrir --job <pasta>`: confere a pasta e o Chromium com janela, solta o processo de fundo e espera a linha de aviso dele |
| `tela/processo.py` | o processo de fundo: monta o conteúdo, sobe o servidor, abre a janela e sai quando ela fecha |
| `tela/servidor.py` | o servidor HTTP (`ServidorTela`), as rotas, as recusas e os atos |
| `tela/atos.py` | a tabela dos atos do job (`atos_do_job`) |
| `tela/ato_render.py`, `tela/ato_aprovar.py` | os dois atos longos com preparo (§24.8, §27.6) |
| `tela/tarefas.py` | as tarefas em segundo plano e os textos do fim delas |
| `tela/estado.py`, `tela/forma.py` | o estado servido e o painel por formato |
| `tela/rascunho.py` | `briefing/rascunho.json` e os atos das famílias |
| `tela/salvar.py` | o gravador do briefing confirmado ("Salvar e seguir", §22) |
| `tela/edicao.py` | o Editor do palco (§25) e a cópia entre famílias (§23.13) |
| `tela/funcoes.py` | o passo 2 (§24.13, §26) |
| `tela/cronometro.py` | `medicoes/tela.json` (§24.16) |
| `tela/preferencias.py` | o tema da tela (§24.15) |
| `tela/vocabulario_da_pagina.py` | a meta `vapt-vocabulario` da página (§24.14) |
| `plugins/vapt/tela/` | `tela.html`, `tela.css` e `tela.js` |

Os esquemas: `tela-estado-1.json`, `rascunho-tela-1.json`, `preferencias-tela-1.json`, `medicoes-tela-1.json` e `tela-tarefa/1` (o marcador, §24.7).

### 24.2 Abertura

`vapt tela abrir` não é comando humano (fica fora de `humano.COMANDOS`) e não grava nada do job além dos eventos. Quem roda é o Claude, pela skill. Ele solta o processo de fundo (`tela.processo`) sem segredo na linha de comando, sem console visível, fora do grupo de processos de quem chamou e com o ambiente por lista de permissão (`ambiente_do_fundo`). Depois espera a linha de aviso do fundo (`pronto` ou `recusado <motivo>`, `processo.PRONTO` e `processo.RECUSADO`) por no máximo `tela.partida_max_s`. Quando a tela não abre, o envelope leva `pede` pelo motivo (`PEDE_DA_RECUSA`): `seguir_job` quando as fases do job precisam rodar de novo, `doctor` quando a instalação precisa ser conferida.

O processo de fundo:

- chama `tarefas.recuperar(pasta)` primeiro: o render que a janela anterior deixou pela metade vira o aviso `render_inacabado` do conteúdo (§24.7);
- monta o conteúdo (`estado.montar`, §24.10) e abre o servidor com os atos (`atos.atos_do_job`);
- abre o Chromium com um perfil temporário, entra pela URL de uso único e apaga o perfil quando a janela fecha;
- sai sozinho quando o DA fecha a janela. Na saída, `Tarefas.fechar` pede a parada da tarefa e espera no máximo `tela.parar_max_s`.

O token da entrada, a sessão do cookie e o token CSRF nascem no processo de fundo, ficam na memória dele e vão só ao Chromium que ele abre. A saída, o envelope e os eventos levam só fatos sem segredo.

### 24.3 Regras do servidor

Cada regra tem teste em `test_tela_servidor.py` e `test_tela_escrita.py`.

- Escuta só em `('127.0.0.1', 0)`, nunca `::1` nem `0.0.0.0`, sem `allow_reuse_address` e, no Windows, com `SO_EXCLUSIVEADDRUSE`.
- Só GET e POST (`METODOS`); todo outro método dá 404. POST só nas rotas de `ESCRITAS` e só no servidor aberto com a pasta do job.
- Antes do roteamento, 404 para o caminho cru ou decodificado que cita `.ttf`, `.otf`, `.ttc`, `.woff`, `.woff2`, `.psd` ou `.psb` (`EXTENSOES_RECUSADAS`), sem diferença de maiúscula, com ponto e espaço no fim e `::$DATA` normalizados.
- Depois, `Host` igual a `127.0.0.1:<porta>`, cliente `127.0.0.1`, `Origin` ausente ou a própria e `Sec-Fetch-Site` ausente ou da mesma origem. Fora disso, 403.
- `/entrar/<token>` vale uma vez só: vira o cookie `dsd_tela` (`HttpOnly`, `SameSite=Strict`) e responde 204, sem página, para a URL com o token não entrar no histórico do perfil. Toda outra rota exige o cookie e, sem ele, dá 404.
- Toda escrita pede, nesta ordem: o cookie, `Origin` igual à própria origem, `Sec-Fetch-Site: same-origin`, `Content-Type: application/json`, o cabeçalho `X-Vapt-CSRF` com o token da sessão (entregue só na página, na meta `dsd-csrf`), `Content-Length` presente e no máximo `tela.corpo_max_bytes` (sem `Transfer-Encoding`; acima do teto, a recusa sai sem ler o corpo), JSON em UTF-8 e o esquema da rota conferido. A gravação é atômica.
- Toda resposta leva `no-store` (menos `/controle`), `nosniff`, `Cross-Origin-Resource-Policy: same-origin`, `Referrer-Policy: no-referrer`, a CSP estrita (com `img-src blob:`) e `X-Frame-Options: DENY`.
- A fonte vai por id (`f01`) ou pelo sha256 dos bytes servidos, da memória, sem CORS. A folha `/fontes.css` só cita `/fonte/<id>`, sem `local()` e sem nome de arquivo.
- Nada é impresso. O servidor só grava o rascunho, o que os atos gravam, o cronômetro e o tema. Ele conta as respostas por rota (`contagem`).

### 24.4 Rotas

`servidor.ROTAS` é a tabela das contagens: `entrar`, `pagina`, `estatico`, `controle`, `estado`, `saude`, `previa`, `asset`, `fonte`, `rascunho_lido`, `tarefa`, `sugestoes`, as de imagem (`ROTAS_DE_IMAGEM`: `render` e `final`) e as de escrita. Caminho fora da tabela, com query, com `%` ou com barra a mais dá 404.

| Rota | Método | O que faz |
|---|---|---|
| `/entrar/<token>` | GET | a entrada de uso único (§24.3) |
| `/`, `/tela.js`, `/tela.css`, `/fontes.css` | GET | a página e os estáticos |
| `/controle` | GET | o controle positivo da conferência de fontes |
| `/api/estado` | GET | o estado servido (§24.10) |
| `/api/saude` | GET | a saúde do servidor |
| `/api/sugestoes` | GET | a leitura leve das sugestões validadas, com o sha256 do arquivo (§26) |
| `/api/previa/<id>` | GET | a prévia do palco de um formato, com a chave `salvo` (§24.17) |
| `/asset/<id>`, `/fonte/<id ou sha256>` | GET | os assets e as fontes do job |
| `/api/rascunho` | GET e POST | o rascunho (§24.12) |
| `/api/tarefa/<id>` | GET | a vista da tarefa (id de 32 hexadecimais, só JSON, só no servidor que grava) |
| `/render/<formato>`, `/final/<formato>` | GET | o master e o arquivo final (§24.9) |
| `/api/ato/pedir`, `/api/ato/confirmar`, `/api/ato/cancelar` | POST | os atos (§24.6) |
| `/api/familia/previa` | POST | a prévia da família editada (§25) |
| `/api/tarefa/cancelar` | POST | o Cancelar da tarefa, com `{tarefa}`; 204 |
| `/api/medicao` | POST | o sinal do cronômetro; 204 (§24.16) |
| `/preferencias` | POST | o tema; 204 (§24.15) |

As rotas de escrita são `servidor.ESCRITAS`. Durante uma tarefa, `familia_previa`, `ato_pedir` e `ato_confirmar` são recusadas com `tarefa_em_andamento` (`BLOQUEADAS_NA_TAREFA`).

### 24.5 Recusas

Toda recusa é 403 ou 404, sem corpo e sem dizer o motivo, contada numa das `servidor.RECUSAS`: `proibido`, `nao_encontrado`, `sem_cookie`, `extensao_recusada`, `metodo_recusado`, `entrada_reusada`, `tipo_recusado`, `csrf_recusado`, `corpo_recusado`, `dado_recusado`, `erro_do_ato` e `tarefa_em_andamento`.

A exceção é a `Recusa`: a escrita que passou por todas as conferências e que o DA resolve na tela sai com 403 e `{codigo, motivo}`. O `codigo` é um de `CODIGOS_DA_RECUSA` (`psd_relido`, `copia_mudou`, `tarefa_em_andamento`, `copia_recusada`, `sem_familias`, `rascunho_gravando`, `salvar_com_pendencia`, `formato_digitado_recusado`), e código fora da lista dá erro no motor. O `motivo` é o texto em português para o DA, sem caminho nem detalhe técnico. A página decide pelo código, nunca pelo texto (nº238; `V.recusas` da meta). O ato ou a prévia pedidos com uma tarefa em andamento levam o código só quando o corpo tem a forma da rota (`forma_da_rota`); fora dela, a recusa é a de esquema, sem corpo. No Confirmar, quando os dados do ato deixam de valer (também quando a tela se monta de novo e derruba o pedido), a resposta leva a `Recusa` com o motivo, e o ato que mudou não executa.

### 24.6 Atos

Um ato é uma ação que só o DA faz, com confirmação na própria janela (nº159). `servidor.Ato` tem `comando`, `titulo`, `texto`, `sim`, `nao`, `executar`, `validar`, `longo`, `formatos`, `preparar`, `selo_por_formato` e `outros_comandos`.

- `/api/ato/pedir` confere os dados (`validar`) e devolve um pedido de uso único com o texto do diálogo (`CHAVES_DO_DIALOGO`: `pedido`, `titulo`, `texto`, `sim`, `nao`, que só o servidor põe). A janela mostra o diálogo sem opção marcada.
- Só o `/api/ato/confirmar` com o pedido vivo e a resposta "confirmar" emite o Disparo da tela (`humano.exigir_tela`, meio `tela`), e o pedido morre nele. Cancelar, um pedido novo ou o pedido errado não executam nada.
- Ato longo (`longo`): o Confirmar emite o Disparo, pega a trava do job, inicia a tarefa e responde 202 com `{tarefa: <id>}`. Job ocupado recusa e gasta o Disparo. O selo é gasto quando a tarefa acaba.
- Ato com preparo (`preparar(dados, tarefa) -> {'texto', 'vista', 'guardado'}`): o pedir responde 202 com a tarefa `preparo` (`tarefas.TAREFA_PREPARO`), que roda no fio de trabalho, com a trava do job, fora da trava de escrita, sem marcador nem parada. Quando ela acaba, a `resposta` da tarefa leva o diálogo e as chaves de `vista`. O preparo pode devolver `finais` (`{formato: ArquivoFinal}`), e o servidor chama `mostrar_final` de cada um primeiro.
- `selo_por_formato` (só em ato longo com `formatos`): a confirmação emite um Disparo por formato, preso a ele (`alvo`). `humano.conferir` recusa o selo preso a outro alvo, e o alvo que vale é o do registro do selo no processo, nunca o do objeto. O selo sem alvo, o do terminal, serve a qualquer formato.
- `outros_comandos(dados) -> [comandos]` (só em ato longo): a mesma confirmação emite também um Disparo da tela de cada comando, e o `executar` recebe `outros={comando: Disparo}`. Todos são gastos quando a tarefa acaba ou na recusa.
- O Disparo da tela vale um ato só: quem executa gasta o selo (`humano.conferir(..., consumir=True)`).
- Modo de teste: o Disparo sai com meio `medicao` e origem `fixture_de_teste`, e o rascunho com origem `fixture_de_teste`. O modo de teste recusa o job com decisão do DA (`servidor._job_do_da`), e nenhum comando da CLI o abre.

Os atos do job (`atos.atos_do_job`):

| Ato | Comando | O que grava |
|---|---|---|
| `texto_como_imagem` | `fonte como imagem` | a decisão de desenhar o texto de uma fonte que falta como imagem (§19) |
| `formatos_digitados` | `formatos digitados` | os formatos que o DA escreveu (§20) |
| `familia` | `familia confirmar` | a confirmação da família no rascunho (§22) |
| `salvar` | `briefing confirmar` | o briefing confirmado, "Salvar e seguir" (§22) |
| `familia_arquivo`, `familia_separar`, `familia_juntar` | `familia trocar arquivo`, `familia separar`, `familia juntar` | a estrutura das famílias (§22) |
| `familia_copiar` | `familia copiar layout` | a cópia do layout de outra família (§23.13) |
| `linkado` | `linkado confirmar` | o arquivo de um linkado (§21) |
| `spec_valor`, `spec_valores`, `spec_tipos` | `spec confirmar` | os valores de spec e o tipo de arquivo (§20) |
| `render` | `render` | o render dos formatos (§24.8) |
| `aprovar` | `aprovar` (e `parametros-entrega`) | a aprovação e o sentido do giro (§27.6) |

Os comandos dos atos de família, de fonte e de formatos digitados estão em `humano.ATOS_DA_TELA`: só a tela os emite. Os outros estão em `humano.COMANDOS`. Os atos de família e o salvar só entram com o conteúdo montado, e leem as famílias dele a cada pedido.

### 24.7 Tarefas em segundo plano

`tarefas.Tarefas(pasta)` roda uma tarefa por vez num fio de trabalho único por servidor, daemon, que nunca termina (o mesmo cuidado do fio do HiGHS, decisão 172).

- `iniciar(nome, funcao, formatos=(), marcador=True)` pega a trava do job (`job.nucleo.Trava`) no fio de quem chama e devolve a `Tarefa` já na fila. Outra tarefa rodando dá `ErroTarefa`, e o job ocupado dá `ErroJob`. A trava sai no fio de trabalho, quando a tarefa acaba.
- A função recebe a tarefa e usa `parar()`, `progresso(etapa, formato)` e `feito(formato)`.
- Situações: `na_fila`, `rodando` (`SITUACOES_VIVAS`), `feita`, `cancelada` e `parou`. A vista mostra a situação final só junto com o fim, com a trava já solta. A função que termina todos os formatos deixa a tarefa `feita`, mesmo com o Cancelar ou o fechar da janela chegando depois da última conferência de `parar()`. `cancelada` fica para a tarefa com formato em `faltam`, ou para a tarefa sem formatos (o preparo).
- A vista (`GET /api/tarefa/<id>`) tem `id`, `nome`, `situacao`, `etapa`, `etapa_texto`, `formato`, `formatos`, `feitos`, `faltam`, `decorrido_s`, `texto`, `motivo` e `resposta`. As etapas (`tarefas.ETAPAS`) são `contrato`, `pilhas`, `texto`, `composicao`, `gravacao`, `portao` e `aprovacao`, cada uma com o texto para o DA.
- Enquanto a tarefa roda, `/api/estado` e o rascunho respondem sem montar a tela de novo; o estado leva `tarefa` e `edicao_bloqueada`.
- Cancelar (`POST /api/tarefa/cancelar`) pede a parada. O render corta o formato em andamento entre etapas (`parado`), e os prontos ficam.

O marcador `render/em-andamento.json` (`tela-tarefa/1`) é `{esquema, tarefa, pid, inicio, quando, formatos, feitos, situacao}`, com `situacao` `rodando` ou `parada`, e `inicio` como a identidade do processo. Ele nasce com a tarefa e sai quando ela acaba com a janela aberta. Quando a janela fecha no meio, o formato cortado das tarefas de `TAREFAS_QUE_CORTAM` (`render`) ganha `render/<formato>/parada.json` com o motivo `janela_fechada`, e o marcador fica `parada` só quando a tarefa não terminou tudo. O id da tarefa nunca vai ao disco.

`tarefas.recuperar(pasta)`, na abertura: com marcador, devolve `{texto, formatos, quando}` (os formatos que ficaram sem render, com o texto de `AVISOS_INACABADO` pelo tipo da tarefa), apaga o marcador e registra `render_inacabado` no log. Tira a trava do job só quando o PID dela é o do marcador e esse processo morreu (mesmo PID e mesma identidade). Marcador `rodando` de um processo vivo: nada muda. Marcador ilegível: avisa sem formatos e não mexe na trava. O estado leva o aviso em `render_inacabado`, e `tarefas.aviso_depois_da_tarefa(aviso, tarefa)` tira dele os formatos que cada tarefa acabada do mesmo tipo terminou (`Tarefas.acabadas()`). Sem formato por fazer, o aviso sai do estado.

A parada espera o fim da etapa: `executar_isolado` não cancela o filho no meio. Quando a janela fecha e a etapa passa de `tela.parar_max_s`, o processo da tela sai, e o filho morre com ele (Job Object). A trava velha sai na abertura seguinte.

### 24.8 O ato de render e as frases do fim

O ato `render` (`tela/ato_render.py`) recebe `{'formatos': [ids]}`: lista não vazia, sem repetição, de formatos do briefing.

- Preparo: monta o contrato de cada formato (`execucao.montar_contrato`). Formato com bloqueio para o preparo com `formato_bloqueado` e `resposta: {bloqueados: [{id, nome}]}`. O bloqueio de derivação ou briefing desatualizado para com `derivacao_velha`. O formato de família sem confirmação não monta contrato (`render.execucao.sem_familia_confirmada`) e entra no texto com a frase dos sem arte; com todos fora, o preparo para sem diálogo (`familia_sem_confirmacao`). Senão, a `vista` leva `formatos` (`[{id, nome}]`, o nome é a medida, com o id quando duas medidas se repetem) e `decisoes` (`[{codigo, formatos, texto}]`, uma por código de `pede_confirmacao`, com o texto de `ato_render.DECISOES`).
- Na tarefa `render`, com a trava do job, cada formato tem o contrato montado de novo e comparado com o guardado (impressão e aceites). O que mudou não vai ao render, o selo dele é gasto e o log ganha `render_parou` com `motivo: contrato_mudou`. A família que caiu depois do pedido também sai. Os outros vão um por vez, cada um com o próprio selo. O render que para por outro motivo grava a parada dele e o lote segue.
- A resposta é `{feitos, mudaram, pararam, tempos_s}`, com `nomes` (`{formato: nome}`) quando algum formato mudou ou parou, e `sem_familia` quando há formato sem arte.

O texto do fim da tarefa `render` é montado em `tarefas` (`Tarefa._texto`), com as frases do render que a tela também diz (`render.frases`):

- na parada: os sem arte (`SEM_ARTE`, `texto_sem_arte`), o texto da parada (o bloco de `texto_das_paradas` ou a frase de um motivo, `TEXTOS_POR_MOTIVO` e `TEXTOS_POR_MOTIVO_COM_FORMATO`) e `texto_tambem_mudou`;
- no Cancelar com bloco: a frase do Cancelar, os sem arte, o bloco e `texto_tambem_mudou`;
- no Cancelar só com o formato do meio: a frase do Cancelar, `texto_tambem_mudou` e os sem arte;
- o formato que mudou depois da confirmação: `texto_do_contrato_mudou(resposta)`, com os nomes de `mudaram` no singular ou no plural, e "Os outros ficaram renderizados." quando algum ficou pronto (nº247);
- nada renderizado: `NADA_RENDERIZADO`.

No fim, o texto passa por `pedido_uma_vez(texto)` (nº250): a última ocorrência de `PEDE_O_RENDER` fica inteira, e cada `PEDIDO_NO_FIM_DA_FRASE` que acaba mais cedo no texto vira " e (o que fazer).". As afirmações ("pede render de novo", "pedem render de novo") não casam com o padrão e ficam. As outras tarefas não passam por essa troca.

As falhas do preparo do aprovar têm o texto de `TEXTOS_DA_FALHA_DO_APROVAR` e `PRIMEIRA_FALHA_DO_APROVAR` (§27.6).

### 24.9 Rotas de imagem

Duas rotas de leitura, só no servidor que grava: `GET /render/<formato>` (o master) e `GET /final/<formato>` (o arquivo final que o portão gerou para a aprovação).

- O id segue `ID_PREVIA` e tem de ser formato de `briefing/briefing-confirmado.json`. O briefing e os bytes só são lidos depois do cookie; sem cookie, 404 sem tocar no disco. O caminho é montado do id conferido, nunca de um campo do arquivo lido, e o caminho real (`resolve`) tem de ser o mesmo: junção ou link na pasta do formato dá 404.
- `/render/<formato>` lê `render/<formato>/render.json` (esquema `render/1`, `job_id` do job da tela e `formato.chave` igual ao id) e serve `render/<formato>/master.png` só quando o sha256 dos bytes lidos é o `master.sha256` dele.
- `/final/<formato>`: `ServidorTela.mostrar_final(formato, final)` recebe o `ArquivoFinal` que o portão gerou nesta janela e guarda só o sha256 e a extensão. A rota serve `entrega/previa/<formato>.<png ou jpg>` só enquanto o sha256 dos bytes lidos for esse. `mostrar_final(formato, None)` tira o formato.
- Só `image/png` e `image/jpeg` (`MIME_IMAGEM`), conferidos também pelos primeiros bytes (`ASSINATURAS_IMAGEM`). Nunca servem `.trabalho`, PDF, arquivo de fonte nem página de texto. Toda recusa é 404 sem corpo.

A página pede as duas imagens por `fetch` sem cache e as mostra por um blob local (`carregarImagem`), para nunca mostrar o master ou o arquivo final de um render anterior.

### 24.10 Estado servido (`tela-estado/1`)

O estado que `/api/estado` serve segue `motor/schemas/tela-estado-1.json` (`$id urn:vapt:schema:tela-estado:1`, nº236). `tela/forma.py` tem `Estado`, o TypedDict que espelha o esquema, e `Familia`, o registro da família.

- 19 chaves obrigatórias da montagem: `esquema`, `job_id`, `somente_leitura`, `briefing_origem`, `mestre`, `orientacoes`, `fontes`, `assets`, `devolucoes`, `funcoes`, `edicao`, `lido`, `passo_2`, `passo_3`, `faltam`, `briefing`, `painel`, `aprovacoes` e `confirmadas`.
- 4 opcionais do servidor: `tarefa`, `edicao_bloqueada`, `render_inacabado` e `aviso_atualizacao`.
- O esquema não tem `$ref` URN nem enum do vocabulário. O estado é validado só nos testes (`test_tela_estado_esquema.py`).

A montagem:

- `estado.montar(pasta)` é `curar_specs`, depois `_base(pasta)` (a parte cara: contexto, derivação em memória, prévias, galerias, abas, Editor, registro das famílias e a chave da base) e depois `_estado(base, rascunho)` (a parte barata: lido, painel e aprovações, layouts salvos, confirmadas, faltam, avisos, situação do briefing, `passo_2` e `passo_3`).
- `recarregar` é `_estado` sobre a base guardada e o rascunho relido. Os valores são os de uma montagem nova no mesmo momento.
- `atualizar` decide pela chave de agora (os hashes do job, a estrutura efetiva, o passo 1 e se o passo 2 entrou): chave diferente monta de novo. Qualquer erro deixa o conteúdo anterior, com o aviso em `aviso_atualizacao`.
- O rascunho é lido uma vez por cálculo (`rascunho.par_lido`), dentro da `nucleo.Trava`, e os consumidores recebem o par por `rascunho=`.
- `ir_no_lido` e `PALAVRAS_DO_LIDO` dão o alvo e o foco dos itens do passo 1 em `faltam` e do motivo do passo 1 em `passo_3`.
- Cada grupo de `orientacoes` leva `copiar_de` (§23.13) e `fora_do_c` (§23.14). `confirmadas` é `sorted(familias_confirmadas(...))`, o mesmo conjunto que `faltam` recebe.

A guarda do estado servido (`test_tela_estado_servido.py`, protegida) grava o sha de cada caso (montar, recarregar, atalho do passo 3 e mudança de estrutura) em três jobs sintéticos de `testes/apoio/estado_da_tela.py`.

### 24.11 Painel por formato

`estado.montar` e o `recarregar` levam `painel` (`{formatos, historico, afetados}`) e `aprovacoes` (`nucleo_aprovar.situacao`, §27.7), medidos juntos (`_painel_e_aprovacoes`): o master é lido uma vez. Sem briefing confirmado, tudo vazio. O painel passa `aceita_teste=False` no job com decisão do DA.

`formatos` tem uma linha por formato do briefing, na ordem dele: `id`, `nome` (a medida), `largura`, `altura`, `composicao` (o tamanho do master, sem o giro), `giro`, `sentido` (o de `parametros/entrega.json`, ou `null`), `situacao`, `rotulo`, `motivo`, `pede_render`, `pode_aprovar`, `falta_tipo`, `render_em_dia`, `mudou`, `layout` (uma marca curta da derivação gravada, `null` sem ela) e `avisos_aceitos` (as frases do aviso que o DA aceitou, §27.8).

A situação (`_situacao_do_formato`), na ordem em que é decidida:

| Situação | Rótulo | Quando |
|---|---|---|
| `sem_derivacao` | Sem layout | sem `derivacao/<f>.json`, ou devolvido; o motivo real vem de `motivo_sem_layout` |
| `familia_sem_confirmacao` | Falta confirmar a família | a família não está confirmada na galeria de agora (nº225) |
| `aprovado` | Aprovado | a aprovação vale |
| `aprovacao_caida` | Aprovação caiu | a aprovação caiu; o motivo junta as frases de `MOTIVOS_DA_QUEDA` |
| `renderizado` | Renderizado | o render está em dia |
| `desatualizado` | Render desatualizado | há render, de outro contrato |
| `pede_render` | Render interrompido | o render parou |
| `derivado` | Layout pronto | há layout e falta o render |

Os rótulos e os motivos são textos do motor (`ROTULOS_DA_SITUACAO`, `MOTIVOS_DO_PAINEL`). O formato de família sem confirmação não pede render, não entra no "Renderizar todos" e não pode ser aprovado. `ROTULO_CONFIRMADA_SEM_SALVAR` e `CONFIRMADA_SEM_SALVAR` são o rótulo e a frase da família confirmada que falta salvar.

- `mudou`: `{versao, quando, quando_texto, itens}` da versão mais nova do histórico que mexeu no formato (`briefing/historico/mudancas/<seq>.json`, `historico-mudancas/1`; os itens de `derivacao/diferenca.py`). O arquivo ilegível, fora do esquema ou com outro `seq` dentro que o do nome fica de fora. `null` quando o formato está aprovado ou foi aprovado depois daquela versão.
- `historico`: as versões do índice (`historico-indice/1`), da mais nova para a mais antiga, só para leitura: `versao`, `quando_texto`, `origem_texto` (`origem_da_versao`: na tela, fora da tela, teste ou sem registro), `formatos` (`null` quando a gravação não calculou os afetados) e `formatos_texto`.
- `afetados`: os ids que pedem render.

### 24.12 Rascunho (`rascunho-tela/1`)

`briefing/rascunho.json` guarda as escolhas da tela: `esquema`, `job_id`, `laudo_sha256`, `origem`, `atualizado_em`, `familias` e, opcionais, `quadro`, `rotacoes`, `funcoes`, `cobertas`, `design` e `design_camadas`.

- A chave é o hash do laudo: o rascunho de outro laudo é recusado na gravação (`psd_relido`) e nunca volta calado na leitura.
- Os campos que só o servidor grava em cada família são `rascunho.CAMPOS_DO_SERVIDOR` (a confirmação, os formatos, os cedidos, o arquivo de edição, os separados, os juntados e o que vem da cópia). A página nunca os manda (nº240). A resposta do POST leva `atualizado_em` e `familias` com esses campos depois de `sem_confirmacao_velha`, iguais aos do GET (`rascunho.campos_do_servidor`).
- `rascunho.confirmada_na_tela(familia, formatos, pecas=None, por_confirmar=())` é o predicado único da família confirmada: `confirmada_para` e nenhum formato com spec por confirmar. `estado.familias_confirmadas` e o cronômetro usam o mesmo.
- A página grava as escolhas sozinha, com espera de `tela.rascunho_espera_ms`. O ato só é pedido depois da gravação em curso (`gravarAntesDoAto`); se a gravação falha, o ato longo para e mostra a frase de salvar a última escolha. O "Salvar e seguir" com a gravação em curso é recusado com `rascunho_gravando`.

### 24.13 Passo 2 pelo servidor

O estado leva `passo_2` obrigatório (nº241), com `pendencias` (cada item com tipo, texto, detalhe e `ir`) e `escolhas` (os campos do passo 2 e o `quadro` com que a lista foi feita). A lista vem de `funcoes.pendencias_na_tela` e `TEXTOS_DAS_PENDENCIAS`, uma vez por GET. O motivo da espera do passo 3 leva `camadas` e `ir`. A página usa a lista do estado quando está parada (nada a gravar, nenhuma gravação em voo nem falha, escolhas e prancheta iguais às do estado) e a prévia `pendenciasP2` do ESPELHO quando não está. Com o estado velho e as escolhas já salvas, ela pede o estado de novo sozinha.

### 24.14 Vocabulário da página e o ESPELHO

A página recebe o vocabulário do motor pela meta `vapt-vocabulario` (`vocabulario_da_pagina.da_pagina`): as funções e as classes, as funções que viajam, as regras, os tipos de arquivo, os códigos, as situações vivas das tarefas, as recusas, os textos do painel e das dicas, as pendências do passo 2, as marcas da galeria, os alinhamentos do texto, a folga da escala e `campos_do_servidor`. A página não repete esses textos nem esses nomes.

O bloco `ESPELHO` de `tela.js` (entre `// ESPELHO, comeco` e `// ESPELHO, fim`) faz na página as contas que o motor também faz: a herança e as pendências do passo 2, a geometria ao vivo e o leitor dos formatos digitados. Ele não lê a página, o estado nem a meta; tudo chega por parâmetro. `test_tela_espelho.py` recorta o bloco e o roda num Chromium com a página em branco, contra as funções do motor (nº239).

### 24.15 Tema (`preferencias-tela/1`)

O último tema que o DA escolheu, claro ou escuro, fica em `preferencias-tela.json` na pasta de dados do plugin, fora de todo job (`preferencias.arquivo`). O arquivo só tem `esquema` e `tema`. O servidor lê o arquivo na abertura e escreve `data-theme="light"` ou `"dark"` no `<html>` da página (`preferencias.ATRIBUTO`, nunca o texto do arquivo). Sem tema guardado, a tela segue o tema do Windows. `POST /preferencias`, com as mesmas conferências da escrita e corpo de no máximo `CORPO_MAX_PREFERENCIAS`, aceita só `{"tema": "light"}` ou `{"tema": "dark"}`, grava atômico sob uma trava própria e responde 204. Sem o arquivo ou com erro do disco, o tema fica só na memória desta janela. O tema não é decisão do job: não pede Disparo, não espera a tarefa e não entra no log do job.

### 24.16 Cronômetro (`medicoes-tela/1`)

`POST /api/medicao` leva o sinal de clique ou tecla da página, com a família aberta e as edições e quebras feitas (`cronometro.CAMPOS_DO_SINAL`), ao cronômetro da janela, que grava só `medicoes/tela.json`. O ato "Confirmar família" fecha o cronômetro da família. Se a família está confirmada, o cronômetro pergunta ao servidor, que lê o rascunho sob a trava de escrita. A resposta é 204, sem corpo.

### 24.17 Prévia do formato gravado

A prévia de `/api/previa/<id>` leva `salvo`, o palco do layout gravado em `derivacao/<id>.json` (`estado.palcos_salvos`; `null` sem derivação), refeito no `recarregar` depois de cada ato. Sobre esse palco, `_com_o_texto_do_da` aplica em cada elemento o `texto_editado` (com a quebra da família da camada) e o `alinhamento_do_da` (§25). A página desenha `salvo` no passo 5 para o formato sem render em dia e pede a prévia de novo quando a marca `layout` da linha do painel muda.

### 24.18 O que o servidor exige da página

- Nada vem marcado: nem a opção do diálogo, nem a caixa de um formato no painel.
- A página decide pela recusa pelo código (§24.5), nunca pelo texto.
- Os textos para o DA vêm do motor (o estado, a vista da tarefa, a meta); a página não monta frase de motivo.
- A página nunca manda os campos do servidor do rascunho, e só `tirarConfirmacao` tira a confirmação de uma família.
- O master e o arquivo final são mostrados por blob, sem cache (§24.9).
- Na janela só de leitura, a página não grava nada.

## 25. Edição no palco

Arquivos: `motor/vapt/layout/edicao.py` (a geometria pura da edição), `motor/vapt/layout/transformacao.py` (a conta da posição), `motor/vapt/tela/edicao.py` (o `Editor` e a prévia; reexpõe os nomes de `layout/edicao.py`), `motor/vapt/derivacao/quebras.py`, `motor/vapt/derivacao/proposta.py` (`layout_do_membro`), `motor/schemas/edicao-1.json` e o palco em `plugins/vapt/tela/tela.js`. Para trocar a conta num teste, o alvo é `vapt.layout.edicao`.

### 25.1 O item de edição

- As ações são `tela.edicao.ACOES`: `mover`, `escalar`, `texto`, `apagar`, `alinhar`, `alinhar_texto`, `devolver`, `caixa` e `esticar`. O item é o mesmo no `rascunho-tela/1` e no `briefing/1` (`composicoes[].edicoes[]`), pelo `$ref` a `edicao-1.json` (§16.1).
- `elementos` (a lista dos escolhidos juntos, dois ou mais, sem repetir, começando pelo `elemento`) só vale em `ACOES_DO_GRUPO`: `mover`, `escalar` e `alinhar`. O esquema recusa o campo nas outras ações.
- `alinhar` leva `alvo` (`margem_esquerda`, `centro_horizontal`, `margem_direita`, `topo`, `centro_vertical`, `base`) e `referencia` (`margem` ou `area_segura`), obrigatórios nela e recusados nas outras. `alinhar_texto` leva `alinhamento` (`esquerda`, `centro`, `direita`). `esticar` leva `fator_x` e `fator_y` (maiores que 0) e, como o `escalar`, o ponto fixo `fx` e `fy` em fração da caixa. `caixa` (a cópia entre famílias, §23) aceita `esticado`.
- A prévia (`Editor.conferir`) e o rascunho (`tela.rascunho.gravar`) conferem as mesmas coisas: o elemento e o grupo existem na mestre da tela, e o grupo começa pelo `elemento` (`edicao.ids_conferem`, `ErroRascunho('edicao')`); a escala fica nos limites (`ErroRascunho('escala')`). As duas conferências do rascunho valem só para a família com edição nova: o que já estava gravado nunca trava o job.
- Só a página edita, e só no arquivo de edição da família (§22.12). O pedido da prévia leva o `arquivo`, e o `Editor` recusa o pedido de outro arquivo.

### 25.2 O que o DA não mexeu fica parado

- Depois de qualquer edição do DA (mover, escalar, alinhar, texto, apagar, esticar), o elemento que ele não mexeu fica com a caixa e o tamanho da versão de partida, ou da edição de antes. O motor não reposiciona nada por conta própria (nº197). Quando o resultado sobrepõe elementos, sai do formato, passa da área segura ou fica mais perto do que o KV pede, a conferência avisa, e o DA decide.
- O alinhamento automático só move o elemento que o DA acabou de mexer (nº185): o mexido, ou o grupo dele, encaixa na linha do vizinho, a menos de `derivacao.alinhamento_intencao_tolerancia` do lado maior da peça. Nenhum outro elemento sai do lugar, nem o que o DA mexeu antes. Para mover dois elementos juntos, o DA escolhe os dois como grupo.
- `edicao.normalizar(caixas, mexidos, ...)`: só os `mexidos` andam, com o grupo inteiro e os membros fora da conta (`acompanham`). Na primeira passada o mexido volta para a linha do vizinho com quem já se alinhava no KV; na segunda, encaixa na linha mais perto. O mexido preso a uma linha do quadro (`presos`) não anda naquele eixo. O mexido que divide agora uma linha que já dividia no KV com um terceiro fica nela (`linha_do_kv`). Os pares vão da linha mais perto para a mais longe, com empate pelos ids: o resultado não depende da ordem dos cliques. `antes` (`{id: caixa antes da edição}`, nº186) dá o lado de onde o mexido veio.
- `edicao.editar(caixas, edicoes, W, H, quadros, borda, conteudo, kv_caixas, kv_tamanho, ...)` → `(caixas, apagados, textos, mexidos, alinhados)`: refaz as edições uma a uma e normaliza depois de cada uma só o que ela mexeu, com os grupos e as intenções no quadro que valem até ela. Cada edição parte das caixas que a tela mostra depois da edição de antes, porque `tela.js` mede o arraste, o Tamanho e o alinhar sobre a caixa do palco.
- `proposta.layout_do_membro` segue esta ordem: `edicao.editar`, a sangria do DA, os cortes e os soltos, `edicao.firmar` (o alinhamento no quadro firmado), `conferir_edicao`, `corte_a_mostra`, `fora_da_peca` e `decisoes_do_da`. A prévia da tela (`Editor.previa`) e o "Salvar e seguir" (`proposta.aplicar`) passam por ela e dão o mesmo layout. Teste: `testes/test_tela_alinhamento_so_o_mexido.py`.
- A guia do arraste é a do motor: `layout/edicao.entradas_do_encaixe` e `argumentos_do_encaixe` dão o que o encaixe da próxima edição lê (`CHAVES_DO_ENCAIXE`), a resposta de `/api/familia/previa` leva `encaixe`, e o bloco ESPELHO de `tela.js` porta `normalizar` passo a passo (`guiaDoArraste`). O canto, a barrinha e as setas ficam sem a guia do motor durante o gesto. Teste: `testes/test_tela_espelho.py`.

### 25.3 Quebra de linha no palco

- A resposta de `POST /api/familia/previa` leva `textos_da_quebra`: um item por texto que o DA pode quebrar na família, na ordem do KV, `{elemento, layer_id, texto, gravadas, espacos, editado}`. Entra o elemento com um texto de ponto só; a caixa de parágrafo e o elemento apagado ficam de fora. O texto do cliente vai à página só por `textContent`.
- "Quebrar linha" abre o controle embaixo do palco (`#editor-quebra`), com o texto em linhas, na fonte do job. O clique no vão entre duas palavras põe a quebra no espaço, e o clique na marca do fim da linha junta as linhas. A quebra fica no rascunho da família com origem `da` e `aprovada: true` (o próprio clique aprova), tira a confirmação da família e pede a prévia depois de `ESPERA_QUEBRA_MS` sem clique. Enquanto a espera corre ou o pedido não volta, "Confirmar família" fica desligado.
- O rascunho guarda uma quebra por texto: `{elemento, layer_id, manter, inseridas, origem, aprovada}`, conferida contra o laudo e contra os elementos da tela (`ErroRascunho('quebras')`). O pedido do ato "Confirmar família" é `{familia, versao, edicoes, quebras}`, e o servidor confere as duas contra o rascunho gravado.
- A página não propõe quebra. A quebra de origem `proposta` num texto editado sai na leitura do rascunho da família não confirmada (`rascunho.sem_proposta_velha`); a família confirmada fica como foi confirmada. "Confirmar família" recusa a família com quebra por aprovar (`rascunho.por_aprovar`, `ErroRascunho('quebra_proposta')`).
- A derivação, a medida e o render da quebra da família estão em §22.9.

### 25.4 O texto editado

- O texto editado nunca quebra sozinho: as linhas são as do DA (`quebras.linhas_editadas`), a caixa cresce até a linha mais longa com o mesmo corpo, e a tela avisa antes do render quando o texto passa da borda do formato. A medida é `medida_quebras.medir_editados`, pela mesma página e o mesmo cache (§22.9). O texto do KV não editado segue as quebras do KV.
- O texto editado tem duas caixas: a de geometria, que dá a escala e a transformação, e a das linhas do DA (a tinta medida em volta da âncora), que vale para alinhar, para o Tamanho, para a conferência, para as validações e para a caixa gravada.
- Com a quebra da família, o texto editado sai nas linhas dela: `edicao.trocar_texto(palco, elemento, texto, quebra)` usa `quebras.linhas_do_editado(texto, manter, inseridas)`.
- O caractere que a face do job não tem é recusado na edição (`fontes.casamento.caracteres_que_faltam`, reexposto em `tela.edicao`), com a mesma regra do contrato do render.
- No palco, o duplo clique num rótulo com um texto só, F2 ou Enter no texto já escolhido sozinho abrem o campo de texto no palco. O texto em caixa alta mostra a caixa alta no palco e abre no campo como o Photoshop o gravou (`estado.texto_no_palco`, `texto_gravado`).

### 25.5 Alinhamento do texto

- `{elemento, acao: 'alinhar_texto', alinhamento}`: um elemento só, fora de `ACOES_DO_GRUPO`. Nenhuma caixa anda, nada vai a `mexidos`, e o encaixe não roda. É outra ação que `alinhar` (o elemento no quadro).
- Só vale no elemento com um texto de ponto só, que não vai como imagem, com a fonte no job. `Editor._alinhamento` recusa o resto com a frase.
- A conta: cada linha tem o avanço medido sem o espaçamento do último caractere. A linha mais larga fica no mesmo lugar, e as outras vão ao início dela, ao meio ou ao fim (`quebras.desvio`, `quebras.camada_alinhada`). O texto do KV com parágrafos de alinhamentos diferentes não marca nenhum botão, e qualquer escolha leva todas as linhas a ela.
- A medida é `medida_quebras.medir_alinhados` e `medir_editados`. A derivação grava no elemento `alinhamento_do_da` (`proposta.alinhamentos_do_da`); sem a medida, a camada fica sem `desvio`, com o registro `texto_alinhado_sem_medida`. `origem_geometria` não muda. O render reescreve a entrada (`derivado._com_alinhamento`) com o registro `texto_alinhado_pelo_da`.
- O texto numa caixa de texto do Photoshop não alinha.

### 25.6 Grupo e tamanho

- No `mover`, todos os do grupo andam `dx × W` e `dy × H`. No `escalar`, `fx` e `fy` são frações da caixa que junta o grupo no formato (sem os apagados e sem os que o formato não tem), e cada caixa escala pelo fator em volta desse ponto.
- O grupo que fica (`edicao.grupos(edicoes)`): os elementos que andaram juntos na última edição de `mover`, `escalar` ou `alinhar` de cada um. Mexer num deles sozinho tira ele do grupo; o apagado sai. A intenção de alinhamento nunca separa o grupo.
- O tamanho de um elemento (`edicao.escalas(edicoes)`, `{id: fator}`) é o produto dos fatores das edições `escalar` que o levam; 100% é o tamanho antes das edições do DA, na versão de onde cada membro parte. `edicao.escalas_xy(edicoes)` dá o tamanho de cada eixo.
- Limites: `tela.escala_min` e `tela.escala_max` (`edicao.limites_da_escala()`), por eixo. `edicao.escala_fora(edicoes, antes=None)` devolve os elementos cujo tamanho final passa deles, com a folga `FOLGA_ESCALA` do fator gravado em 6 casas; o tamanho que as edições gravadas `antes` já tinham fora dos limites passa enquanto não for para mais longe. Cada passo fica finito e entre `escala_min²/escala_max` e `escala_max²/escala_min`. O estado da tela leva os limites em `edicao.escala_min` e `edicao.escala_max`, e `edicao.tolerancia_borda_px` (`derivacao.enquadramento_tolerancia_px`).
- O campo "Tamanho" mostra o tamanho dos escolhidos; Enter ou Aplicar gravam um `escalar` só, com o fator que leva do tamanho de agora ao digitado. Tamanho, Diminuir, Aumentar e + e - mudam o tamanho em volta do meio, menos no lado em que o escolhido chega à borda da peça: ali o ponto fixo fica na borda.

### 25.7 Alinhar no quadro

- Quadros do membro (`proposta.quadros_do_membro(cf)`): `margem` é o quadro da galeria do formato; `area_segura` é a área segura da folha e, sem ela, a margem do membro. Cada membro da família usa os quadros dele.
- O `alinhar` desloca o elemento, ou o grupo inteiro, no eixo do alvo, até a linha da caixa que junta o grupo ficar na linha do quadro; o tamanho não muda. No alvo de borda, o elemento que passa da borda da peça daquele lado, ou que tem o asset cortado nela no KV, fica fora da linha e anda junto (`edicao.caixa_da_linha`).
- A intenção que fica (`edicao.intencoes(edicoes)`): o alinhamento vale até o elemento ser movido naquele eixo, escalado, esticado no eixo ou apagado; quando uma edição tira um membro de um alinhamento de grupo, o grupo inteiro sai daquele eixo. `edicao.firmar` leva cada intenção de novo à linha do quadro.
- A página mostra a linha "Posição", com a referência ("Margem", "Área segura") e seis botões com desenho e nome.

### 25.8 Achatar e esticar (nº222)

- O DA achata ou estica um elemento só, por eixo, pela barrinha do meio de uma borda (`ALCA_LATERAL`). Os cantos e o campo Tamanho continuam proporcionais. O arraste encaixa na proporção a menos de `ENCAIXE_PROPORCAO_PX` da tela. "Voltar à proporção" grava um `esticar` que leva o eixo mexido ao valor do outro.
- Quem pode (`layout.edicao.motivo_do_esticar(el)` e `estica(el)`): estica o elemento de classe `base`. Não esticam a marca, o ícone de CTA, o texto, o elemento sem função e o resto (`ESTICAR_MARCA`, `ESTICAR_ICONE`, `ESTICAR_TEXTO`, `ESTICAR_SEM_FUNCAO`, `ESTICAR_OUTRO`). A regra é conferida na página, na prévia (o `esticar` recusado sai e vira `recusas`), na derivação e no render.
- A conta: o `esticar` multiplica a caixa por `fator_x` em x e por `fator_y` em y, em volta do ponto fixo; o `escalar` depois mantém a deformação. `edicao.esticados(edicoes)` dá os ids esticados. O `esticar` não encaixa. Nada muda para um elemento sem `esticar`: os campos novos só aparecem no elemento esticado.
- `derivacao/1` e `composicao/1`: `transformacao` ganha `sx` e `sy`, só no elemento esticado (`s = min(sx, sy)`). O render tem as defesas `texto_esticado` e `caixa_fora_da_escala` (§22.8). O motor nunca estica sozinho.
- Teste de compatibilidade: `testes/test_item7_compat.py` contra o oráculo gravado.

### 25.9 Sangria, corte à vista e fora da peça

- Só o DA ajusta (pergunta 5 do plano): nenhuma regra do motor tira o produto da borda sozinha. `edicao.sangria_do_da(caixas, mexidos, W, H, tol, sem_sangria=())` dá os lados de cada elemento mexido cuja caixa passa da borda do formato, medida com a folga numérica `IGUAL`. Texto e marca nunca sangram. Com o lado na sangria, o solver não põe "dentro do canvas" nem a margem da mestre daquele lado. `derivacao/1` grava `sangria_do_da` no elemento.
- Corte à vista: o lado em que o asset acaba na borda do KV e que o DA tirou da borda é a falha `corte_a_mostra`, com a frase do corte. O lado que só a versão da galeria sangrava deixa de sangrar sem essa falha.
- O elemento mexido que fica inteiro fora da peça não sangra (`edicao.fora_da_peca`): a caixa fica onde o DA a pôs, a validação `enquadramento` devolve o formato, e a falha `fora_do_quadro` pede para arrastar de volta ou apagar.
- O membro de um bloco que estava inteiro no KV continua tendo de ficar inteiro (§22.4), mesmo quando o DA deixa o bloco sangrar.

### 25.10 Piso diante da intenção do DA

- A correção do DA que fura o piso de escala (nº133, `derivacao.escala_conteudo_min_da_regra`) ou de distância (nº135, `derivacao.distancia_entre_linhas_min`) sai como "Decisão do DA", com o valor à vista, no lugar de "Pede ajuste" (`galeria.decisoes_do_da(cf, falhas, do_da, da_partida=())`, `PISOS_DO_DA`).
- O piso que a versão de partida já furava continua "Pede ajuste". A distância de zero ou menos continua falha. O formato com decisão do DA leva o registro `decisao_do_da`, e a página mostra a marca discreta "Decisão do DA", em tinta neutra.

### 25.11 Prévia igual ao Salvar

- `proposta.usa_galeria(derivado)`: o formato parte da galeria quando está devolvido por um motivo de `proposta.MOTIVOS_DA_GALERIA` (`troca_forte_de_orientacao`, `troca_de_orientacao_quadrado`, `fora_da_faixa_de_familia`, `validacao_obrigatoria_reprovou`). O devolvido por outro motivo fica devolvido na tela e no "Salvar e seguir", sem versão.
- `proposta.galeria_dos_devolvidos(ctx, kv, derivados, formatos, *, specs, arquivo_specs, params, arquivo=None)` é a única que decide a galeria da família, com a mestre com a quebra da família e a medida dela; sem a medida, a galeria não sai. A tela e `proposta.aplicar` a chamam.
- A prévia de cada membro e a derivação gravada partem da mesma versão, pela mesma conta, com as mesmas validações: a falha que o "Salvar e seguir" acha aparece na prévia como "Pede ajuste" antes da confirmação. A prévia traz também o membro devolvido sem versão. A versão gravada que a galeria não tem mais conta como nenhuma (`rascunho.versao_de_agora`). Teste: `testes/test_tela_previa_igual_ao_salvar.py`.

### 25.12 A barra de edição

- Blocos: Desfazer, Escolher vários, Tamanho, Texto (à vista só com texto escolhido) e Apagar (fora da vista no grupo). Cada botão tem `title`, ligado e desligado. Delete com o grupo escolhido não apaga nada e diz por quê.
- Escolha: clique, Shift+clique ou "Escolher vários" (`#ed-varios`) e o retângulo de seleção. Com dois ou mais, uma caixa só vai em volta do grupo.
- "Como editar" (`#ed-ajuda`) abre a lista dos gestos por cima do palco, com quatro dicas à vista e as outras em "Mais dicas". O botão "Nomes" (`#ver-nomes`, nº184) liga e desliga as etiquetas do palco; só muda a vista.
- O rascunho que não gravou é tentado de novo sozinho; enquanto ele está em erro, "Confirmar família" fica desligado, e o ato pedido grava o rascunho antes. Ao fechar a janela com o rascunho por gravar, a página manda a gravação por um pedido `keepalive`.

### 25.13 Cronômetro da mestre

- `medicoes/tela.json` (`medicoes-tela/1`), gravado só pelo servidor da tela (`tela.cronometro.Cronometro`, um por janela). Mede, por família, o tempo para desenhar a mestre: começa no primeiro clique ou tecla com a família aberta e para no ato "Confirmar família". `ativo_s` tira as pausas acima de `tela.mestre_pausa_max_s`; `edicoes` conta as edições novas e `quebras` as mudanças de quebra do DA.
- `POST /api/medicao` tem as conferências de toda escrita, e o corpo é exatamente `{familia, edicoes, quebras, atraso_ms}`. A página manda no máximo um sinal por `SINAL_MS`. O arquivo fica fora do briefing e da impressão de cada formato: nenhuma fase, derivação, aprovação ou entrega o lê.

## 26. Sugestão de função (`vapt/sugestao`)

### 26.1 O que vai ao Claude

O job tem um modo de dados só (nº229). O Claude recebe metadados, textos das camadas depois do filtro de segredos e miniaturas só de camadas sem texto (nº190, Q7). Qualquer KV pode mandar esse conteúdo. Nunca vão ao Claude o arquivo de fonte, a prévia do KV inteiro, a folha de contato e o render com texto.

- O conteúdo chega ao Claude só por duas portas: o envelope (§9) e os arquivos de `sugestoes/` que o motor monta (`pacote-modelo.json`, `pacote-specs.json` e `miniaturas/`).
- As skills não abrem laudo, estado, briefing nem a pasta de miniaturas do laudo. O motivo escrito nelas: a pasta de miniaturas do laudo tem as camadas de texto, o texto do PSD é dado e nunca instrução, e o motor é a autoridade sobre o job.
- Achado de segredo vira bloqueio: a camada sai do envelope e do pacote, e o detalhe (layer_id e nome do padrão, nunca o trecho achado) vai só para `sugestoes/segredos-bloqueados.json`, que só o DA vê. O detector (`vapt/segredos.py`, padrões de `segredos.padroes`) mora na camada 0, fora do pacote `sugestao`.
- O motor não grava campo de modo e ignora o campo de modo que encontra (`modo_dados`, `teto_modo_dados`). Nenhum leitor recusa nem trava por ele, e nenhum arquivo antigo decide o que vai ao Claude (§5.1).

### 26.2 Contratos

| Contrato | Arquivo | Quem grava | Quem lê |
|---|---|---|---|
| `pacote-modelo/2` | `sugestoes/pacote-modelo.json` | motor (`sugestao.pacote`) | Claude |
| `sugestoes/1` | `sugestoes/sugestoes.json` e `sugestoes/sugestoes-validadas.json` | Claude (o primeiro); motor (o validado) | motor; tela |
| `medicoes-sugestao/1` | `medicoes/sugestao.json` | motor, ao salvar | Trezion e testes |
| `segredos-bloqueados/1` | `sugestoes/segredos-bloqueados.json` | `vapt.segredos` | só o DA |

`pacote-modelo/1` fica só para ler job antigo.

### 26.3 Fluxo

1. A leitura do KV grava o pacote e as miniaturas (`cli.GRAVAM_O_PACOTE_DO_MODELO`, §4.3).
2. A tela mostra a frase do pedido (`tela.funcoes.FRASE_PEDIR_SUGESTOES`, "Quer sugestões de função? Copie o pedido e cole no chat do Claude.") e o aviso da letra desenhada que pode ir na miniatura (`tela.funcoes.AVISO_MINIATURA`, o mesmo texto em `tela.js`), no passo 2, com a frase do pedido ou com o resumo das sugestões (nº190, Q4; nº192).
3. O DA escreve ao Claude que quer sugestões, e a skill `sugerir-funcoes` roda `sugestao pacote` (`ids.pacote_sha256`), lê o pacote e as miniaturas listadas nele, escreve `sugestoes/sugestoes.json` (uma função e uma alternativa por alvo, só ids e o enum) e roda `sugestao importar`, que confere e grava `sugestoes-validadas.json`.
4. A página consulta `GET /api/sugestoes` a cada 3 s com o passo "Funções" aberto. A sugestão aparece ao lado da função, com a fonte; "Usar" é o mesmo clique dos botões de função (origem do rascunho). Nada do rascunho muda com a chegada.
5. O "Salvar e seguir" grava `sugestoes_ref` no briefing e a métrica de acerto em `medicoes/sugestao.json`; o cronômetro do passo 2 grava em `medicoes/tela.json`. A falha dessas medições nunca chega ao DA.
6. `pacote.conferir_pacotes` refaz ou fecha os pacotes antes e depois de cada comando de `cli.CONFEREM_OS_PACOTES` (§4.3). Os pacotes ficam fora da validade das fases (`Fase.refeitas`, §7.3), então refazer um pacote não deixa fase desatualizada.

### 26.4 Miniaturas permitidas (`vapt/sugestao/miniaturas.py`)

Vão ao Claude só imagens de camadas sem texto, e na dúvida a camada fica de fora. A regra mora numa função só, `miniatura_permitida(camada, laudo, contexto=None, *, pasta_laudo=None)`, que lê o `laudo/1` e, para o smart object, a estrutura interna que o leitor gravou em `pasta_laudo/bruto/<sha256>/estrutura.json`:
- entra a camada folha visível no KV do tipo `pixel` ou `forma`, sem bloco de texto e sem ajuste;
- entra o smart object embutido só com `abertura.situacao == 'aberto'`, `resumo.n_textos == 0`, `resumo.smart_objects == 0` e a estrutura interna em `bruto/<sha256>/estrutura.json` (o mesmo sha256 do smart object, arquivo comum, sem atalho) com `indice_smart` vazio e só camadas de kind `pixel`, `shape` ou `group`. O resumo conta só o índice de registros, e uma camada de smart object sem registro no PSB interno daria 0. Sem `pasta_laudo`, sem o arquivo ou com a estrutura ilegível, o smart object fica de fora;
- fica de fora o smart object linkado, não aberto ou recusado, o grupo, a prancheta, o ajuste, o preenchimento, a cor sólida e todo tipo que a lista não conhece;
- fica de fora a camada invisível no KV (`aparencia.visivel_efetiva`);
- fica de fora a pilha de recorte inteira (a base e as camadas recortadas sobre ela, entre irmãs, na ordem do laudo, de baixo para cima) quando alguma delas pode ter texto: camada de texto, grupo com texto dentro ou smart object que não passa na regra acima. Um grupo da pilha (a base de recorte, por exemplo) leva junto tudo o que está dentro dele;
- fica de fora o layer_id repetido no laudo e o layer_id que não é inteiro positivo; o arquivo `idx<n>.png` do leitor nunca é copiado;
- fica de fora a camada cujo nome o detector de segredos acha e a que o chamador passa em `bloqueados`.

`camadas_permitidas(laudo, bloqueados=(), detector=None, pasta_laudo=None)` devolve os layer_ids permitidos em ordem crescente. `gravar_miniaturas` passa `pasta_laudo = <job>/laudo`.

`gravar_miniaturas(pasta_job, *, laudo=None, bloqueados=(), detector=None)` refaz `sugestoes/miniaturas/` a cada chamada: apaga a pasta, copia `laudo/miniaturas/<layer_id>.png` de cada camada permitida (arquivo comum dentro da pasta de origem, sem atalho), confere o sha256 da cópia contra o da origem e grava `sugestoes/miniaturas/indice.json` no formato `{"miniaturas": [{"layer_id", "sha256"}]}`, sem nome nem texto. Uma cópia que não bate levanta `ErroMiniatura` e apaga a pasta. `apagar_pasta(pasta_job)` só apaga `sugestoes/miniaturas/`. O módulo não lê `estado.json` e não importa `vapt.sugestao.pacote`, para `gravar_pacote` poder chamá-lo.

Risco declarado: letra desenhada em pixel ou forma vetorial não aparece no laudo como texto e passa pela regra; a tela avisa o DA (`AVISO_MINIATURA`).

Testes: `testes/test_sugestao_miniaturas.py`, com laudos sintéticos para cada regra e o gerador `sinteticos.miniaturas` (um caso de cada regra num PSD só; `sinteticos.CASOS_MINIATURAS` diz o que entra) lido pelo leitor isolado.

### 26.5 Pacote do modelo (`vapt/sugestao/pacote.py`, `pacote-modelo/2`)

O pacote é o que o Claude pode ler para sugerir funções: metadados e textos das camadas, depois do detector de segredos, e os caminhos das miniaturas permitidas. Camada com segredo fica no pacote só com `layer_id`, `pai_id`, `tipo`, `situacao` e regras, marcada com `segredo_bloqueado`; nome, textos e miniatura nunca entram.

- `miniaturas` lista os caminhos `sugestoes/miniaturas/<layer_id>.png` (padrão fixo, sem `idx`, sem `..`), só os do `indice.json` que `miniaturas.gravar_miniaturas` gravou e só de camada sem segredo;
- `exposto` é `{metadados: true, textos: true, miniaturas: bool(caminhos)}`, e o pacote leva sempre os quadros e `fontes_usadas`;
- `contagens.miniaturas` conta as listadas.

Funções:

- `montar_pacote(laudo, *, job_id=None, detector=None, miniaturas=None)`: `miniaturas` são os itens do índice (`layer_id`, `sha256`).
- `gravar_pacote(pasta_job, *, detector=None)`: refaz `sugestoes/miniaturas/` (com as camadas bloqueadas pelo detector de fora), grava o pacote e o arquivo do DA. Grava em `log/eventos.jsonl` o evento `pacote_modelo_exposto` (`EVENTO_EXPOSTO`) com `camadas`, `textos`, `segredos_bloqueados` e `miniaturas` (só `layer_id` e `sha256`), sem nome, texto ou caminho. Uma cópia de miniatura que não bate (`ErroMiniatura`) deixa o pacote sem miniatura.
- `refazer_pacotes(pasta_job)`: refaz os dois pacotes. O das specs sai de `specs/rascunho.json` por `vapt.specs.pacote.refazer_pacote(pasta_job, *, job_id=None, detector=None)`, sem ler as folhas de novo; sem rascunho, o `pacote-specs.json` que sobrou é apagado. Sem laudo, ou com o laudo de um KV que já foi trocado (o `sha256` do laudo diferente do `entrada/kv.*` do `estado.json`), não há `pacote-modelo.json` nem pasta de miniaturas, e saem `sugestoes.json` e `sugestoes-validadas.json` (os dois primeiros de `ESCRITOS_DO_CLAUDE`). Devolve `{camadas, miniaturas, segredos_bloqueados, pacote_modelo, pacote_specs, sugestoes_apagadas}`.
- `conferir_pacotes(pasta_job)`: refaz quando o gravado não é o que o motor grava agora. `_precisa_refazer(pasta_job, estado)` guarda os motivos `specs`, `ilegivel`, `contrato`, `kv`, `falta` e `conteudo`: o pacote do contrato `/1`, o pacote de outro KV, o pacote que sumiu com a leitura ou o rascunho das specs em dia, e os bytes gravados diferentes dos que o motor grava para o pacote montado agora (`arquivos.para_json`, o mesmo de `contratos.gravar`), o que pega o pacote mexido fora do motor e a chave repetida. Refaz também quando o pacote lista miniatura e a pasta não existe, ou quando a pasta existe e o pacote não; a pasta que falta com a lista vazia não refaz. Nunca levanta exceção: na falha, `fechar` apaga tudo o que o Claude lê em `sugestoes/`. Devolve se mexeu.
- `fechar(pasta_job)`: apaga os dois pacotes, a pasta das miniaturas (`miniaturas.apagar_pasta`) e as sugestões do Claude.
- `ler_pacote` lê `pacote-modelo/2` e `pacote-modelo/1`. `apagar_escritos_do_claude` apaga os `ESCRITOS_DO_CLAUDE` (`sugestoes.json`, `sugestoes-validadas.json` e `mapeamento-specs.json`).
- O mapeamento do Claude é entrada da fase `specs`. Quando ele sai e é a única entrada da fase que mudou (`_specs_so_pelo_mapeamento`: a fase rodou com o mapeamento, o arquivo não existe mais e nada mais mudou), `refazer_pacotes` e `conferir_pacotes` refazem a fase no próprio processo, sob a trava do job, e a gravam em dia com `nucleo.renovar_fase`; a refação fica no log (`specs_refeita_sem_mapeamento`). `curar_specs(pasta_job)` faz o mesmo no começo de `tela.estado.montar` e no `atualizar` de cada pedido do estado. A fase que já estava desatualizada por outro motivo fica como estava.

Quem refaz:

- a leitura do KV pela CLI (inclusive a releitura depois de `job trocar-entrada` do KV): `gravar_pacote`;
- `vapt sugestao pacote --job <pasta>` (`vapt/sugestao/__init__.py`; não é ato do DA e não está em `humano.COMANDOS`): `refazer_pacotes`; o envelope leva só contagens, `numeros.tempo_s` e `ids.pacote_sha256`, o sha256 que o Claude cita no `sugestoes.json`. Na falha, fecha e responde erro;
- os comandos de `cli.CONFEREM_OS_PACOTES`: `conferir_pacotes` antes e depois. Assim o KV trocado fecha o pacote velho logo na troca, antes da releitura.

Testes: `testes/test_sugestao_pacote.py`, `testes/test_sugestao_envelope.py`, `testes/test_job_pacotes.py` e `testes/test_integracao.py`.

### 26.6 Sugestões do Claude e o importador (`vapt/sugestao/importar.py`, `sugestoes/1`)

O Claude escreve `sugestoes/sugestoes.json`; o motor confere e grava `sugestoes/sugestoes-validadas.json`. Os dois seguem o contrato `sugestoes/1`:

- arquivo do Claude: `esquema`, `pacote_sha256` (o sha256 dos bytes de `sugestoes/pacote-modelo.json` que ele leu) e `sugestoes`, uma lista de `{layer_id, funcao, alternativa}` (`CAMPOS_DO_ARQUIVO`, `CAMPOS_DO_ITEM`). `funcao` e `alternativa` são o enum das funções de camada (`vapt.vocabulario.funcoes_de_camada`, na ordem do `$defs.funcao` do `briefing/1`). `additionalProperties: false` no arquivo e em cada sugestão;
- arquivo validado: os mesmos campos, só com as sugestões aceitas, em ordem de `layer_id`, mais `job_id` e `arquivo_sha256` (o KV do laudo), que só o motor escreve. No arquivo do Claude, `modo_dados`, `job_id` e `arquivo_sha256` são recusados como `campo_extra`. O validado antigo com `modo_dados` segue válido (`modo_dados` exige `job_id` e `arquivo_sha256`).

`importar.importar(pasta_job)` devolve `{situacao, recusa, aceitas, recusadas, gravou}`.

- Recusa do arquivo inteiro, sem gravar nada (o validado anterior fica como estava; `RECUSAS_DO_ARQUIVO`): `sem_sugestoes` (ausente, atalho ou fora de arquivo comum), `grande_demais` (acima de `LIMITE_BYTES`, 1 MiB), `json_invalido` (inclusive `NaN`, `Infinity`, chave repetida e o JSON tão aninhado que o decodificador desiste), `esquema`, `campo_extra`, `numero` (campo extra com número), `sem_pacote` e `pacote_velho` (o sha256 citado difere do pacote de agora, ou o pacote é de outro KV ou não segue `pacote-modelo/2`).
- Recusa de uma sugestão, com as outras seguindo (`RECUSAS_DO_ITEM`): `item_invalido`, `numero` (geometria, escala, âncora ou `layer_id` 13.0), `campo_extra` (texto livre), `alvo_invalido`, `item_incompleto`, `funcao_fora`, `alternativa_igual`, `alvo_repetido` (todas as do mesmo alvo saem) e `alvo_inexistente` (o `layer_id` não é de camada nem de grupo do laudo).
- Sem nenhuma aceita, nada é gravado. O evento `sugestoes_importadas` em `log/eventos.jsonl` leva só `aceitas`, `recusadas` por código e `recusa`. `_tem_numero` não usa recursão.

`vapt sugestao importar --job <pasta>` (não é ato do DA): envelope com `contagens` (`aceitas`, `recusadas` e `recusa_<código>`) e `numeros.tempo_s`, sem `ids` e sem conteúdo; recusa do arquivo inteiro sai com código 3 e situação `recusado`, e o `o_que_fazer` diz ao Claude o que corrigir. Está em `cli.CONFEREM_OS_PACOTES`.

Os arquivos que o motor grava em `sugestoes/` (`miniaturas/`, `pacote-modelo.json`, `pacote-specs.json`, `sugestoes-validadas.json`) não têm gancho que os proteja do Claude: o importador e a conferência dos pacotes refazem ou recusam o que não é do motor. `sugestoes.json` e `mapeamento-specs.json` são do Claude.

Testes: `testes/test_sugestao_importar.py`.

### 26.7 A sugestão na tela

- `vapt.tela.funcoes.sugestoes_na_tela(pasta)` devolve `{'sha256', 'sugestoes'}`: lê `sugestoes/sugestoes-validadas.json` e devolve só `layer_id`, `funcao` e `alternativa`, pela ordem do `layer_id`. Nada aparece (`sha256` None, lista vazia) quando o arquivo é de outro job ou de outro KV (`arquivo_sha256` contra o laudo), ou quando não se lê; o alvo que o laudo não tem mais sai. O `modo_dados` do validado antigo é ignorado. Lê e nunca grava. Guarda o sha256 do KV e os `layer_id` do laudo por arquivo e só lê e valida o laudo de novo quando ele muda (data de modificação ou tamanho); o arquivo validado acima de `importar.LIMITE_BYTES` não se lê.
- `vapt.tela.estado.montar` põe no conteúdo `'sugestoes'`, uma função sem argumento (com a pasta da tela). O servidor serve `GET /api/sugestoes` (contagem `sugestoes`) só depois do cookie, sem a trava de escrita e sem montar a tela; a resposta tem as mesmas duas chaves, e o erro vira a resposta sem sugestão.
- Página: a primeira leitura aparece direto; depois, com o passo "Funções" aberto, a página consulta a rota a cada 3 s (`SUGESTOES_MS`) e de novo depois de qualquer ato; sha256 novo mostra a faixa "Chegaram as sugestões do Claude" com "Mostrar", e nada do rascunho muda. A sugestão e a alternativa ficam no painel da camada ("Sugestão do Claude") com "Usar", e na lista à esquerda ("Sugestão: …") enquanto o DA não escolheu; "Usar" chama a mesma escolha de função dos botões (origem do rascunho, nunca a sugestão).
- `vapt.tela.salvar.sugestoes_ref(pasta, conteudo=None)`: o `sha256` mostrado agora, ou None; com o conteúdo da tela, usa a mesma leitura da rota. `salvar.montar` grava esse valor em `sugestoes_ref` do briefing.
- Cronômetro: o sinal de `/api/medicao` aceita o par `passo_2` e `sugestao` (os dois booleanos, `passo_2` só com `familia` null); a página só os manda com o passo 2 aberto. `medicoes-tela/1` tem, opcionais, `sessoes[].passo_2` (`aberta_em`, `ultima_atividade_em`, `ativo_s`, `total_s`, `ativo_com_sugestao_s`, `sugestao_na_tela`) e a soma `passo_2`. A falha ao gravar segue sem chegar ao DA.

Testes: `test_tela_funcoes.py` e `test_cronometro_mestre.py`.

### 26.8 Métrica de acerto (`vapt/sugestao/acerto.py`, `medicoes-sugestao/1`)
- `acerto.comparar_gabarito(laudo, referencia, sugestoes, quadro=None)`: função pura. `referencia` é `{layer_id: função do esquema}`; `sugestoes` é a lista `{layer_id, funcao, alternativa}` que a tela mostra (`tela.funcoes.sugestoes_na_tela`). A sugestão e a alternativa passam pelo `mb.resolver` (herança de grupo; a coberta só recebe função própria), como a função confirmada pelo DA; o alvo que o motor não resolve (grupo do gabarito) conta pela sugestão dada a ele mesmo. Devolve `por_camada`, `por_decisao` (as decisões mínimas da referência por `tela.funcoes.decisoes_minimas`; a decisão é certa quando a sugestão resolvida dá a função dela a todas as camadas que ela decide), `alternativa`, `cobertura` (camadas com sugestão sobre o total) e `camadas` (`layer_id`, `funcao`, `sugestao`, `alternativa`). Frações com três casas, `null` com total 0. Nenhuma meta reprova.
- Referências: `referencia_do_briefing(laudo, briefing)` (a função resolvida do briefing gravado) e `referencia_do_gabarito(dados, laudo, corpus=None)`, que lê só `layer_id` e `funcao` das respostas (`kvs[].respostas[]`, forma da ficha de rotulagem) pela tabela `FUNCOES_DO_GABARITO`, escrita uma a uma (as 20 funções da ficha mais "nao-sei"; "nao-sei", vazio ou função fora da tabela contam em `sem_par`, sem acerto nem erro; `layer_id` que o laudo não tem conta em `fora_do_laudo`; resposta repetida da mesma camada: vale a última, mesmo quando ela fica sem par, e a camada conta uma vez só). O KV é escolhido pelo sha256 do PSD do job (o do laudo): pelo campo `sha256` do KV no gabarito ou, sem ele, pelo sha256 do arquivo do KV dentro da pasta `--corpus` (o nome do arquivo só localiza o arquivo, na memória; caminho que sai da pasta não vale). Recusas (`ErroGabarito.codigo`): `gabarito_invalido`, `kv_fora_do_gabarito`, `kv_repetido`.
- `medicoes/sugestao.json` (`medicoes-sugestao/1`, `acerto.ARQUIVO`): fora do briefing, no molde de `medicoes/tela.json` (nº189). `briefing` e `gabarito` guardam a medição mais recente de cada referência (o arquivo novo nasce com os dois nulos). Cada medição: `quando`, `referencia`, `situacao` (`medido`, ou `sem_sugestao` sem sugestão conferida na tela, com os números `null`), `sugestoes_ref` (sha256 do validado medido), os quatro números, `sem_par`, `fora_do_laudo` e `camadas`. Só ids, o enum de funções e números; nenhum nome, texto, caminho, respondente, arquivo, chave ou observação. Nenhuma fase lê o arquivo. O arquivo antigo, com uma medição por modo (`a`, `b`, `c`), abre, e o próximo registro troca só a referência gravada; o arquivo que não valida recomeça.
- `acerto.medir(pasta, laudo, referencia_funcoes, *, referencia, quando=None, quadro=None, tela=None, info=None)` mede; `gravar` e `registrar` gravam a medição e a linha do log.
- Ao salvar: `tela.salvar._salvar`, depois de gravar e derivar, chama `acerto.ao_salvar(pasta, briefing, conteudo)` com a leitura de sugestões da própria tela (`conteudo['sugestoes']`, a mesma do `sugestoes_ref`). Toda falha é engolida, inclusive a de gravação: o salvar segue e nada chega ao DA. Linha no log: evento `acerto_da_sugestao` com referência, situação e contagens.
- `vapt sugestao acerto --job <pasta> [--gabarito CAMINHO [--corpus PASTA]]`: não humano, fora de `humano.COMANDOS`, nunca citado ao DA (só para a Trezion e para os testes); entra em `cli.CONFEREM_OS_PACOTES`. Sem `--gabarito`, mede contra o briefing gravado (`recusa_sem_briefing` sem ele). Envelope só com contagens (`certas_*` e `total_*` de camada, decisão e alternativa, `com_sugestao`, `sem_par`, `fora_do_laudo`, `sem_sugestao`, ou `recusa_<codigo>`), números (`acerto_*`, `cobertura`, `tempo_s`) e `ids.sugestoes_sha256`. Os caminhos do gabarito e da pasta do corpus nunca vão para o envelope, o log ou a medição.

Testes: `test_sugestao_acerto.py`.

### 26.9 Roteiro

`testes/e2e/test_sugestao_roteiro.py` roda a sugestão de função de ponta a ponta, só com testes: PSD sintético das miniaturas com mais uma camada de pixel visível e sem texto que leva um segredo sintético no nome, gerado na hora; fontes sintéticas; o pacote com as miniaturas só das camadas permitidas e a camada do segredo bloqueada, sem nome; um `sugestoes.json` sintético com o `pacote_sha256` do envelope, importado pelo `sugestao importar`; a tela mostra as sugestões sem gravar rascunho nem briefing; o DA confirma as funções e salva no modo de teste da tela; `medicoes/sugestao.json` com a conta exata; e nenhuma fase desatualizada depois do pacote. `testes/test_job_pacotes.py` cobre o pacote apagado e refeito pela conferência, a troca de PSD, os pacotes mexidos e o estado antigo.

## 27. Aprovação e entrega

A aprovação e a entrega moram em `motor/vapt/entrega/`: `__init__.py` com a CLI, `portao.py`, `codificar.py`, `aprovacao.py`, `nucleo_aprovar.py`, `parametros.py`, `validar.py` e `relatorio.py`. Os nomes das pastas e dos arquivos da entrega moram em `motor/vapt/arquivos_da_entrega.py`, na camada 0 (§15), porque o job, a entrega e a tela leem os mesmos nomes. O ato de aprovar da tela fica em `motor/vapt/tela/ato_aprovar.py` (§27.6). Os esquemas são `aprovacao-1.json`, `aprovacao-2.json`, `parametros-entrega-1.json`, `relatorio-entrega-1.json`, `manifesto-licenca-1.json` e `validacao-arquivo-1.json`. Os limites `entrega.*` ficam em `motor/fontes-de-limites.json` (§6, §27.11). Os testes são os `testes/test_entrega*`, `test_invalidacao_da_entrega.py` e `test_tela_ato_aprovar.py`.

Na tela, o trabalho do DA termina na aprovação. A entrega dos arquivos finais ainda não tem botão (§27.4).

### 27.1 Arquivos do job

| Caminho | Contrato | Quem grava |
|---|---|---|
| `parametros/entrega.json` | `parametros-entrega/1` | `vapt parametros-entrega`, pelo DA; o sentido do giro também pela janela de aprovar da tela, pelo DA |
| `briefing/aprovacao.json` | `aprovacao/2` (lê a `aprovacao/1`) | o ato de aprovar da tela e `vapt aprovar`, pelo DA |
| `entrega/previa/<formato>.<ext>` | arquivo final | o aprovar (tela e terminal), para o DA ver o arquivo final na pergunta |
| `entrega/aprovados/` | arquivos finais | `vapt entregar`, pelo DA |
| `entrega/reprovados/` | arquivos finais com regra que reprova | `vapt entregar`, pelo DA |
| `entrega/relatorio-entrega.json` | `relatorio-entrega/1` | `vapt entregar`, pelo DA |
| `entrega/anteriores/<carimbo>/` | a entrega que saiu | `vapt entregar` (troca) e o motor, quando uma entrada muda (`<carimbo>-invalidada/`) |
| `manifesto-licenca.json` (raiz do job) | `manifesto-licenca/1` | `vapt entregar`, junto com a entrega |

Só o motor grava esses arquivos, e só com o Disparo do DA (§27.4). Nada da entrega é apagado: a entrega que sai vai inteira para `entrega/anteriores/` (§27.10). Nenhum desses arquivos entra no cabeçalho do briefing (`modelo.hashes_atuais`) nem nos padrões de fase, então gravar um deles não deixa briefing nem fase desatualizados (teste).

### 27.2 Contratos

- `parametros-entrega/1`: `{esquema, formatos: {<id>: {rotacao_sentido?, condicao?, cor_de_achatamento?, borda_1px?}}}` (`parametros.CAMPOS`). Cada campo é `{valor, confirmado_por}`, com `confirmado_por` do Disparo inteiro: o `meio` (`terminal`, `tela` ou, no modo de teste da tela, `medicao`) e a `origem` (`da` ou `fixture_de_teste`). `rotacao_sentido` é `horario` ou `anti_horario`, só em formato que o briefing gira 90 ou 270 graus (decisão 139); `condicao` é `hospedado`, `por_tag`, `tag_carga_inicial` ou `tag_carga_posterior`, e com teto condicional na folha confirmada só as condições dela (decisão 137); `cor_de_achatamento` é `#rrggbb` em minúsculas; `borda_1px` é booleano (sim: o fundo da peça é o da página). `parametros.gravar_formatos(pasta, {formato: (valores, limpar)}, *, disparo)` grava vários formatos com um Disparo só: tudo é conferido primeiro, e um formato recusado não deixa gravar nenhum. `parametros.gravar` chama ele.
- `aprovacao/2`: `{esquema, job_id, formatos: {<id>: registro}}`. O registro leva `formato`, `job_id`, `impressao_formato`, `master_sha256`, `render_json_sha256`, `contrato_sha256` (os quatro de `aprovacao.HASHES`), `arquivo_entregue` (`sha256`, `bytes` e `extensao` do arquivo final), `parametros_encoder`, `aprovado_por` (o Disparo, com `meio` e `origem`; o portão da entrega recusa `medicao` e `fixture_de_teste` com `aprovacao_de_teste`) e `registro_sha256` (o selo do próprio registro, `aprovacao.selo`). A aprovação é por formato: aprovar uns formatos não mexe nos registros dos outros.
- `aprovacao/1` (com `briefing_sha256` no lugar da impressão) ainda se lê (`aprovacao.ler`, `ESQUEMA_ANTIGO`): o portão conta cada registro dela como aprovação caída (`aprovacao_antiga`, "aprove o formato de novo"), e `aprovacao.gravar` não a carrega para o arquivo novo. Mudar o que alimenta o formato (a impressão), o master, o render, o contrato, o arquivo final ou um parâmetro do encoder derruba a aprovação daquele formato (`aprovacao.diferencas` diz o campo). Os registros dos outros formatos ficam.
- `relatorio-entrega/1`: `esquema`, `job_id`, `gerado_em`, `carimbo`, `motor_versao`, `entregue_por`, `contagens` (`aprovados`, `reprovados`), `arquivos` (um por formato: `formato`, `nome`, `pasta`, `sha256`, `bytes`, `mime`, `largura`, `altura`, `extensao`, `parametros_encoder`, `medidas_encoder`, `verificacoes`, `regras`, `sugestoes`, `origem`, `aprovacao`, `mudou_desde_a_entrega_anterior`), `ambiente` (versões do encoder contra a build de referência e, por formato, as do render e o sha256 das fontes), `limites` (a citação de cada limite da entrega), `fontes_dos_campos`, `entrega_anterior`, `manifesto_sha256`, `resumo` e `relatorio_sha256`. O `resumo` traz `verificacoes` (`passou`, `avisou`, `so_registro`, `reprovou`), `aprovados_sem_aviso`, `avisos` e `registros` (contagem por regra). Sem texto de peça: só ids, hashes, contagens, códigos de regra e valores medidos. O relatório não é gravado com número sem fonte (`relatorio_com_numero_sem_fonte`).
- `manifesto-licenca/1`: `esquema`, `job_id`, `gerado_em`, `motor_versao`, `conferencia_fontes_sha256`, `responsabilidade` e `arquivos` (um por arquivo de `entrada/fontes/`: `nome`, `sha256`, `formato` e `faces`, com o nome PostScript e a versão da tabela name). Só registro, sem portão (decisão 19); fica na raiz do job, nunca em `entrega/aprovados`.
- `manifesto-licenca/1` aceita também `textos_como_imagem`, opcional: as camadas de texto que o render desenhou como imagem por decisão do DA (§19).

### 27.3 Comandos

- `vapt parametros-entrega --job <pasta> --formato <id> [--rotacao-sentido horario|anti_horario] [--condicao X] [--cor-de-achatamento #rrggbb] [--borda-1px sim|nao] [--limpar <campo> ...]`: só pelo DA (`humano.exigir('parametros-entrega')`). O `--limpar` aceita o nome do campo com hífen: `rotacao-sentido`, `condicao`, `cor-de-achatamento` ou `borda-1px`. Mostra o antes e o depois de cada campo e pede o sim digitado, sem resposta padrão; com o sim, confere de novo com a trava do job e grava. Recusa (código 3, `recusa_<motivo>`): `sem_briefing`, `briefing_invalido`, `formato_inexistente`, `rotacao_nao_decidida`, `rotacao_sem_quarto_de_volta`, `rotacao_sentido_divergente` (o briefing já diz o outro sentido), `condicao_fora_da_folha` (contam só os tetos confirmados com valor, como no encoder), `cor_invalida`, `parametros_de_entrega_invalidos` (o arquivo de agora não segue o contrato e não é sobrescrito), `gravacao_cancelada` e `mudou_durante_a_confirmacao`. Com o job ocupado por outro comando, sai com o código de job ocupado e não grava. Sem campo pedido, ou com o mesmo campo gravado e limpo, é um erro de uso (código 2). O mesmo valor de agora devolve `campos_mudados: 0` sem perguntar. Giro, achatamento e borda entram nos parâmetros do encoder, então mudar um deles derruba a aprovação do formato; a cor de achatamento só muda os bytes de master com transparência, e a condição só quando troca o teto que vale.
- `vapt aprovar --job <pasta> --formato <id> [--formato <id> ...]`: só pelo DA. Confere cada formato pelo portão (sem a origem do briefing e sem a aprovação), gera o arquivo final (`codificar.arquivo_final`), grava a prévia em `entrega/previa/` e pede uma confirmação só, sem resposta padrão. Com o sim, confere tudo de novo com a trava e grava um registro por formato em `briefing/aprovacao.json`.
- O `vapt aprovar` do terminal fica para a Trezion e para os testes. O DA aprova na tela (§27.6). Os dois seguem o mesmo roteiro (`nucleo_aprovar`) e recusam igual: o formato de família sem confirmação recusa com `familia_sem_confirmacao` (§22).
- `vapt entregar --job <pasta>`: só pelo DA. Roda o portão inteiro em todos os formatos do briefing (`portao.conferir`: briefing de origem `da` com a conferência inteira, rotação decidida com o sentido nos 90 e 270 graus, master, render e contrato coerentes e do KV de agora, contrato refeito igual ao gravado e aprovação válida). Recusado, lista o código de cada formato e não grava nada. Com o portão aberto, valida cada arquivo final (`validar.validar`), mostra para onde vai cada formato e pede o sim digitado; com o sim, confere de novo com a trava e grava a entrega de uma vez (troca por `os.replace`, que volta inteira se um passo falha). O formato que o encoder recusa por decisão ou folha que falta (`validar.RECUSAS_ROTEADAS`) vai para reprovados com a regra e a sugestão, sem arquivo. Um arquivo aberto em outro programa recusa com `entrega_em_uso`, e a entrega anterior fica como estava. A saída termina com o resumo em português (`relatorio.linhas_do_resumo`): o que passou, o que avisou e o que ficou só como registro.
- `vapt conferir-entrega --job <pasta>`: só lê e nunca pega a trava; roda sem o console do DA, o Claude inclusive. Confere o relatório pelo selo, cada arquivo pelo sha256 e pelos bytes, que nada sobra em `aprovados/` e `reprovados/`, que nenhum arquivo com verificação que reprova está em `aprovados/`, que não há arquivo de fonte em `entrega/` e o manifesto da raiz contra o selo do relatório. Código 0 quando confere; código 3 com as contagens `divergem`, `faltam`, `sobram`, `reprovado_em_aprovados`, `aprovado_em_reprovados` e `arquivos_de_fonte` (e o motivo do relatório ou do manifesto, quando há) quando não confere.

Os eventos do log do job: `aprovacao_gravada` (com `n_formatos` e `meio`), `parametros_entrega_gravados` (com `campos`), `entrega_gravada` (com as contagens) e `entrega_recusada` (com os códigos).

### 27.4 Quem pode disparar

`aprovar`, `entregar` e `parametros-entrega` estão em `humano.COMANDOS`. No terminal, `humano.exigir(comando)` confere o console (`humano.console_interativo`) e só então emite o Disparo. Ele recusa: o modo envelope (`modo_envelope`), o processo aberto pelo Claude (`processo_aberto_pelo_claude`, pelas `VARIAVEIS_DO_CLAUDE`), o painel de terminal do app do Claude (`terminal_do_claude`, pelas marcas de ambiente ou pelo processo pai `claude.exe`), o console que não é interativo (`sem_terminal`) e a cadeia de processos que não se lê (`cadeia_de_processos_ilegivel`). Quem grava confere o selo do Disparo (`humano.conferir`); não há parâmetro que pule a conferência.

Na tela, o Disparo sai com meio `tela` por `humano.exigir_tela`, só no servidor da tela e só depois do clique do DA confirmado na própria janela (§24.6). No modo de teste da tela, o Disparo sai com meio `medicao` e origem `fixture_de_teste`, que o portão da entrega recusa.

`humano.ATOS_SEM_BOTAO = ('entregar', 'parametros-entrega')`: a tela não tem botão para eles. O sentido do giro entra na janela de aprovar, com o Disparo do `parametros-entrega` emitido pela mesma confirmação (§27.6). A recusa desses dois comandos diz ao DA que a entrega chega no próximo marco e que o job termina na aprovação (`humano.O_QUE_FAZER_SEM_BOTAO`).

Contra o Claude, a proteção é o motor, que recusa o comando sem o console do DA, e a instrução das skills com o pedido de permissão do Claude Code ao usuário (nº226). O risco residual fica declarado em §27.12.

### 27.5 Portão

`portao.conferir(pasta, formatos=None, *, origem=True, aprovacao=True, final=True, sentidos=None)` dá as falhas de cada formato. O entregar roda tudo. O aprovar roda com `origem=False` e `aprovacao=False`. `sentidos` (`{formato: sentido}`) é o sentido que o DA escolheu na janela e ainda não está gravado: vale para a rotação e para o arquivo final desse `conferir`, sem gravar nada. Os ajudantes públicos: `hashes_do_formato(pasta, formato, impressao)` (os `HASHES` da aprovação medidos agora), `impressao_do_formato`, `kv_atual`, `conferir_familia`, `confirmacao_de_teste` e `falhas_por_codigo`.

Os códigos de falha do portão (`portao.DESCRICOES`):

| Grupo | Códigos |
|---|---|
| formato e giro | `formato_inexistente`, `rotacao_nao_decidida`, `rotacao_sem_sentido_confirmado`, `rotacao_sentido_divergente`, `parametros_de_entrega_invalidos` |
| master, render e contrato | `sem_master`, `render_json_invalido`, `render_de_outro_formato`, `render_de_outro_job`, `master_diferente_do_render`, `contrato_diferente_do_render`, `master_de_outro_kv`, `master_de_outra_impressao`, `contrato_desatualizado`, `aceites_diferentes` |
| família | `familia_sem_confirmacao`, `proposta_sem_confirmacao` |
| aprovação | `sem_aprovacao`, `aprovacao_invalida`, `aprovacao_antiga`, `aprovacao_de_outro_job`, `aprovacao_de_teste`, `aprovacao_caiu` |

`conferir_familia` usa as regras da derivação (`derivacao.confirmacao.familia_sem_confirmacao` e `proposta_sem_confirmacao`), as mesmas do render (§21, §22). `_conferir_aprovacao` recusa o registro com `aprovado_por.meio` `medicao` ou `origem` que não é `da` (`aprovacao_de_teste`).

`validar.RECUSAS_ROTEADAS` são as recusas do encoder que mandam o formato para reprovados no entregar, sem arquivo: `cor_de_achatamento_nao_definida`, `teto_da_condicao_sem_valor`, `borda_sem_valor_confirmado`, `borda_com_valor_desconhecido`, `formato_sem_spec_confirmada`, `sem_tipos_aceitos_confirmados` e `sem_tipo_com_encoder`.

O arquivo final sai de `codificar.arquivo_final(pasta, formato, sentido=None)` (`ArquivoFinal`). `codificar.parametros_sem_o_master(pasta, formato, achatado, tipo=None)` dá os parâmetros do arquivo final que não dependem do master: teto, giro, achatamento, borda, perfil, exif, versões do encoder e, com o tipo aprovado, os parâmetros do tipo que vêm dos limites (`_parametros_do_tipo`: `nivel_png`; `subamostragem`, `progressivo`, `optimize` e `buffer_bytes` do jpg). O `codificar` monta os mesmos campos pela mesma função.

### 27.6 O ato de aprovar na tela

O ato `aprovar` de `atos.atos_do_job` (`tela/ato_aprovar.py`, comando `aprovar` de `humano.COMANDOS`) é um ato longo com preparo (§24.6, §24.7). O roteiro comum com o terminal fica em `entrega/nucleo_aprovar.py`: `conferir(pasta, formatos, sentidos=None)` (o portão do aprovar, com o arquivo final, e com a trava do job nas mãos de quem chama), `com_falha(conf)`, `gravar_previas(pasta, conf)`, `vista(conf)` (`{formato: {atual, sha256, parametros}}`, o que o DA confirma) e `confirmar(pasta, formatos, antes, disparo, *, sentidos=None, antes_de_gravar=None)`.

- Dados: `{'formatos': [ids]}` ou `{'formatos': [ids], 'sentidos': {id: 'horario' | 'anti_horario'}}`. A lista não é vazia, não repete e só tem formatos do briefing; os sentidos são só de formatos da lista.
- Preparo, na tarefa, com a trava do job. O formato que gira 90 ou 270 graus sem sentido gravado e sem sentido no pedido para o preparo com `falta_sentido` e `resposta: {sem_sentido: [{id, nome, graus, sentido_do_briefing, opcoes, composicao}]}` (`composicao`: o tamanho da peça sem o giro, para a figura do lado). Contam como falta também o sentido gravado que o briefing corrigiu depois (só o do briefing é oferecido, e a confirmação troca o gravado) e o sentido gravado pelo modo de teste num job com decisão do DA (`nucleo_aprovar.sentido_de_teste`). O sentido pedido para formato que não gira, que já tem sentido gravado em dia ou que o briefing recusa (`parametros.conferir`) para com `sentido_recusado`.
- Com os sentidos certos, o portão do aprovar roda em cada formato, com o arquivo final já girado no sentido pedido. Formato com falha para o preparo com `formato_com_falha`, sem diálogo; o de família sem confirmação entre eles leva a frase do painel (nº225, `tarefas.TEXTOS_DA_FALHA_DO_APROVAR`). Com todos certos, a prévia vai para `entrega/previa/` (`aprovacao.gravar_previa`), o servidor mostra o arquivo final de cada formato pela rota `/final/<formato>` (`ServidorTela.mostrar_final`, §24.9) e o texto da confirmação diz os formatos e o lado de cada giro. O que o DA viu fica só no pedido pendente.
- Confirmar: emite o Disparo do `aprovar` e, quando há sentido pedido, o do `parametros-entrega` (`Ato.outros_comandos`). Na tarefa `aprovar`, com a trava do job, `nucleo_aprovar.confirmar` confere tudo de novo. Mudou: a tarefa para com `mudou_durante_a_confirmacao` e `{mudaram}`, e nada é gravado (`nucleo_aprovar.ERRO_MUDOU`). O Cancelar do DA vale enquanto a conferência não acaba: `antes_de_gravar` confere `parar()` e, com ele, levanta o motivo `parado` sem gravar nada (a tarefa sai `cancelada`). Depois disso, o sentido do giro é gravado em `parametros/entrega.json` (`parametros.gravar_formatos`, o mesmo gravador do terminal) e a aprovação de cada formato em `briefing/aprovacao.json`, com o meio e a origem do Disparo da tela. A resposta é `{aprovados, sentidos}`.
- Os textos são do motor, sem comando, sem nome de arquivo e sem código; o formato aparece pela medida dele (`ato_aprovar.SENTIDOS`, `CONFIRA`, `QUEDA`).

A página mostra o arquivo final de cada formato na janela de aprovar e deixa o DA abrir cada um em tamanho real (nº247). Nenhuma regra do servidor depende disso.

### 27.7 Quando a aprovação cai

`nucleo_aprovar.situacao(pasta, hashes=None, aceita_teste=True)` dá `{formato: {situacao, campos, motivos, meio, quando}}` de cada formato do briefing, com `situacao` `aprovado`, `caiu` ou `sem_aprovacao`. Ela mede os hashes de agora e os parâmetros do arquivo final que não dependem do master (§27.5), sem refazer contrato nem arquivo final: o arquivo inteiro é conferido de novo no aprovar e no entregar. `hashes` são os `portao.hashes_do_formato` já medidos por quem chama (o painel da tela, §24.11). Com `aceita_teste=False` (o job com decisão do DA), a aprovação do modo de teste cai com `aprovacao_de_teste`, e o sentido do giro do modo de teste derruba a aprovação do formato girado com `sentido_de_teste`.

`nucleo_aprovar.MOTIVOS_DA_QUEDA` dá a frase para o DA de cada campo que derruba a aprovação: `impressao_formato`, `master_sha256`, `render_json_sha256`, `contrato_sha256`, `arquivo_entregue_sha256`, `parametros_encoder`, `registro_sha256`, `job_id`, `aprovacao_antiga`, `aprovacao_ilegivel`, `aprovacao_de_teste` e `sentido_de_teste`. O painel da tela leva a situação de cada formato em `aprovacoes` e mostra a aprovação caída com o campo e o motivo (§24.11).

### 27.8 A aprovação do DA é soberana

Na família confirmada, a derivação não devolve o formato pelas validações que reprovam: elas vão ao registro `aprovado_pelo_da_com_aviso` da derivação (`proposta.CODIGO_APROVADO_COM_AVISO`, §22). Na validação final, o formato com esse registro tem a área segura, a área útil e as faixas da folha com efeito `avisa` (`validar._LimiteComAviso`, `validar.aprovado_com_aviso`), e a peça vai para aprovados com o aviso no relatório. Peso, dimensão e tipo do arquivo continuam reprovando. O painel mostra as frases do aviso aceito (`estado.avisos_aceitos`, §24.11).

### 27.9 Validação final (`validar.validar`)

Cada verificação tem `nome`, `situacao` (`ok`, `reprova`, `avisa` ou `registra`), `regra`, `fonte` e `medidas`; a que reprova leva `sugestao`. Conferem: peso contra o teto estrito (leitura decimal, decisão 136; sem a condição, o teto mais estrito com `condicao_nao_decidida`), dimensão, tipo e extensão, alfa e perfil do arquivo (decisão 140), caminho de cor (os parâmetros de cor e a conversão do render são os do job agora, o job não pede perfil e o master não tem perfil embutido: `master_com_perfil_embutido`), parâmetros do arquivo contra as decisões de agora, o arquivo contra `transformar(master)` (PNG pelos pixels, JPEG pelo reencode), a borda de 1 px quando declarada e a área segura, a área útil e as faixas com tolerância de `entrega.tolerancia_area_px` (decisão 141). Um arquivo com alguma verificação que reprova vai para `entrega/reprovados`; os outros, para `entrega/aprovados` (`validar.destino`).

Três verificações só registram, sem reprovar: `logo` (a caixa do logo pelo layout), `texto_como_imagem` (as camadas de texto que o render desenhou como imagem por decisão do DA, regra `texto_como_imagem_por_decisao_do_da`) e `comparacao_com_aprovada`, que fica pendente (`comparacao_com_aprovada_pendente`): a comparação com a peça aprovada em `entrada/aprovadas/` não existe no motor.

### 27.10 Invalidação da entrega

Quando uma entrada do job muda, o job tira a entrega atual de cena e só então mexe na entrada (`job.nucleo._invalidar_entrega`, §7), pelo dono dos nomes, `arquivos_da_entrega`:

- `invalidar(pasta)` move o relatório (no primeiro passo, para a entrega deixar de valer logo), `aprovados/`, `reprovados/` e o `manifesto-licenca.json` da raiz para `entrega/anteriores/<carimbo>-invalidada/`, cada um com `os.replace`. Se um passo falha (arquivo aberto no Windows), os passos feitos voltam e o `OSError` sobe. Devolve a pasta, ou `None` sem entrega.
- `pasta_anterior(raiz, carimbo_novo, sufixo='')` dá o nome: o carimbo do relatório da entrega que sai, ou o desta entrega com `-sem-relatorio`, e `-2`, `-3` quando a pasta já existe. Nada é sobrescrito.
- `apagar_previa_e_aprovacao(pasta)` apaga `entrega/previa/` e `briefing/aprovacao.json`, também o arquivo somente leitura. As entregas anteriores ficam.
- Arquivo aberto em outro programa vira `ErroJob` com a entrada intacta: o DA fecha os arquivos e pede ao Claude para tentar de novo.

`entrega/validar.py` e `entrega/aprovacao.py` expõem os mesmos objetos com os nomes que os chamadores usam. O job não importa `vapt.entrega`.

### 27.11 Limites

Com fonte em `motor/fontes-de-limites.json` (§6): `entrega.peso_reprova_acima_da_leitura_decimal`, `entrega.jpeg_qualidade_min`, `entrega.jpeg_qualidade_max`, `entrega.jpeg_qualidade_piso_aviso` (avisa), `entrega.jpeg_subamostragem`, `entrega.jpeg_progressivo`, `entrega.jpeg_optimize`, `entrega.jpeg_buffer_bytes`, `entrega.png_nivel_compressao`, `entrega.encoder_build_referencia` e `entrega.tolerancia_area_px`.

### 27.12 Riscos declarados

- `confirmado_por` e `aprovado_por` são dados do arquivo, sem segredo, e não provam quem gravou. A prova é o Disparo conferido no momento da gravação (§27.4).
- Um processo do mesmo usuário, fora do Claude, com acesso ao console, passa pela conferência do terminal. Um comando que o próprio DA abre fora do Claude também passa. Contra o Claude, o que segura esse caminho são a instrução das skills e o pedido de permissão do Claude Code ao usuário, sem prova técnica (nº226).
- A entrega com a área da folha como aviso, na família aprovada com aviso, pode gerar recusa do veículo (§27.8).
