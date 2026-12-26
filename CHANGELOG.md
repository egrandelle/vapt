# Novidades do Vapt

O que muda em cada versão, em palavras simples. O detalhe técnico de cada mudança está em `docs/historico-tecnico.md`, o que vale hoje no motor está em `docs/contrato.md`, e o resto fica no histórico do git.

## 0.48.2 (25/12/2026): Os comentários da página dizem a regra que vale

Terceira entrega do plano do C14. Nada muda para o DA.

- Os comentários do código da tela contavam em que versão, etapa ou crítica cada regra entrou. Agora dizem só a regra e o porquê dela.
- Alguns comentários diziam algo que a tela já não faz. Foram corrigidos pelo que o código faz.
- O teste que impede a volta da história no motor passa a ler também a página.
- A tela, os textos, as perguntas e os arquivos gravados ficam iguais.

## 0.48.1 (25/12/2026): Os comentários do motor dizem a regra que vale

Segunda entrega do plano do C14. Nada muda para o DA.

- Os comentários do código do motor contavam em que versão cada regra entrou, em que dia e quem pediu. Agora dizem só a regra e o porquê dela. A história continua no histórico técnico.
- As anotações de número que só repetiam o código saem. As que ficam dizem de onde o número vem.
- Dois testes novos impedem que a história e as anotações repetidas voltem.
- O Vapt, a tela, os textos, as perguntas e os arquivos gravados ficam iguais.

## 0.48.0 (24/12/2026): Os documentos de quem mexe no motor ficam em ordem

Primeira entrega do plano do C14. Nada muda para o DA.

- Os documentos de quem mexe no motor do Vapt foram reorganizados. O contrato do motor, que diz o que cada parte do Vapt faz hoje, fica num documento próprio, sem o diário das versões.
- O diário técnico de cada versão fica num histórico técnico separado, com a versão mais nova em cima.
- Um resumo das decisões entra no repositório, com uma linha de porquê para cada decisão que o código e os documentos citam, sem nome de cliente.
- O script que prova que uma mudança mexeu só nos comentários também entra no repositório, para as próximas entregas.
- O Vapt, a tela, os textos, as perguntas e os arquivos gravados ficam iguais.

## 0.47.0 (24/12/2026): Cada parte do Vapt depende só das partes de baixo

Segunda entrega do plano do C13. Nada muda para o DA.

- O Vapt é feito de partes em camadas: a base, a leitura do que vem de fora, o job, o briefing e a derivação, o render, a entrega e, no topo, a tela e a sugestão. Até aqui, 14 pontos do código chamavam uma parte de cima a partir de uma de baixo. Agora nenhum chama.
- O gravador do "Salvar e seguir" passa a morar junto da tela, que é quem monta o que ele grava. O "briefing confirmar" do terminal, que só os testes e a Trezion usam, continua com o mesmo nome.
- A peça que monta o resumo do laudo, a que grava o pacote das specs para o Claude, a regra de família confirmada e a trava de segurança dos processos que leem o arquivo do cliente mudam de lugar, sem mudar o que fazem.
- Os textos, as perguntas, os arquivos gravados e a ordem em que são gravados ficam iguais.
- Os processos que convertem a cor, leem as fontes e as specs, medem a silhueta do design system e montam os arquivos do render carregam menos coisa antes da trava de segurança.
- No registro de erros que vai para a Trezion, as falhas do "Salvar e seguir" citam a parte da tela.

## 0.46.7 (24/12/2026): A caixa do texto com quebra bate com o arquivo final

Oitava e última entrega do plano do C11. Muda para o DA a caixa de alguns textos, em dois tipos de KV.

- Nos KVs com kerning manual (o espaço entre duas letras ajustado à mão no Photoshop) ou com parágrafos de alinhamentos diferentes no mesmo texto, a caixa do texto em que a família muda as quebras de linha anda até bater com o arquivo final. Antes, o Vapt media esse texto sem o kerning manual e com o alinhamento do primeiro parágrafo em todas as linhas. A caixa errava de alguns px a dezenas de px, e em vários desses KVs o arquivo final não saía: o Vapt parava dizendo que a tinta do texto passou da caixa. Esses arquivos passam a sair.
- O mesmo vale para o texto com kerning manual cujo alinhamento o DA mudou, mesmo sem quebra.
- A confirmação das famílias em que a caixa andou cai uma vez, no "Salvar e seguir". Abra a família, confira os arquivos e confirme de novo. As outras seguem confirmadas. Se o DA pedir o arquivo final de um formato afetado antes desse clique, o Vapt pede o "Salvar e seguir" primeiro.
- Nos KVs sem kerning manual e com um alinhamento só em cada texto, nada muda. A conferência das fontes também não muda.
- Um teste novo confere, num navegador de verdade, que a caixa anda junto com o texto desenhado em cinco KVs de teste.

## 0.46.6 (23/12/2026): A linha guia do arraste mostra onde o Vapt vai deixar o elemento

Sétima entrega do plano do C11. Para o DA, muda só a linha guia que aparece enquanto ele arrasta um elemento no palco.

- Antes, a linha guia olhava só os textos e a marca e não sabia das regras do Vapt: o alinhamento que já vinha do KV ganha, o grupo anda inteiro e a linha que ficou para trás não puxa o elemento de volta. Ao soltar, o elemento podia parar numa linha que a guia não tinha mostrado. Agora a linha guia faz a mesma conta que o Vapt faz quando o DA solta.
- O elemento continua andando como antes durante o arraste, e o que a tela grava é o mesmo. Quando a guia e o elemento discordam, o elemento vai para a linha da guia ao soltar.
- Um grafismo, uma foto ou o fundo, que o Vapt não encaixa, continuam com a linha guia de antes: ela mostra onde o elemento vai ficar. O mesmo vale para o eixo em que o Vapt não encaixa: um texto arrastado de lado que a tela segura no topo de outro continua mostrando a linha do topo.
- Enquanto a prévia da família está sendo refeita, a guia volta a ser a de antes.
- Um teste novo compara a conta da tela com a do Vapt em milhares de casos, e outro arrasta um elemento num navegador de verdade.

## 0.46.5 (23/12/2026): A ordem dos passos da galeria escrita num lugar só

Sexta entrega do plano do C11. Nada muda para o DA.

- Os passos que montam a galeria (as candidatas, as regulares, a versão a mais, a volta da versão de fundo e a nota que decide se a versão a mais entra) ficam escritos em ordem, com o porquê de cada um. A regra de quando entram a versão regular e a de fundo passa para a tabela de tipos. A galeria sai igual, byte a byte.
- Os testes da versão de fundo que nunca falhavam passam a usar KVs com a foto, e um teste novo grava a galeria dos KVs com sujeito antes e depois.

## 0.46.4 (23/12/2026): As versões da galeria descritas em duas tabelas

Quinta entrega do plano do C11. Nada muda para o DA.

- O que define cada versão da galeria (onde fica a figura, a imagem livre, a faixa de borda, a lista girada, a outra estrutura e a ordem espelhada) e cada tipo de versão (a regular, a de fundo, a da chamada na base e a centralizada) fica escrito em duas tabelas do motor. O nome de cada versão, a ordem e a frase que o DA lê saem delas e continuam iguais.

## 0.46.3 (22/12/2026): O layout de cada formato montado num lugar só

Quarta entrega do plano do C11. Nada muda para o DA.

- O layout de cada formato da família nasce de uma função só do motor, com a lista dos elementos esticados sempre presente, vazia quando nada está esticado.

## 0.46.2 (22/12/2026): O fundo de cada versão contado uma vez

Terceira entrega do plano do C11. Nada muda para o DA.

- Cada versão da galeria guarda se tem a figura de fundo desde que nasce. Antes, o motor refazia essa conta em 21 lugares.
- A nota que ordena as versões antes do ajuste final fica num lugar só do motor.

## 0.46.1 (22/12/2026): Uma forma só de chamar a conferência

Segunda entrega do plano do C11. Nada muda para o DA.

- O motor passa a figura de fundo e os elementos esticados à conferência em toda chamada, vazios quando não há nada. Antes havia duas formas de chamar a mesma função, só para os testes.
- Um teste confere que toda chamada leva os dois.

## 0.46.0 (22/12/2026): Uma rede de testes para a galeria

Primeira entrega do plano do C11. Só testes: nada muda para o DA.

- A galeria de versões de dez KVs inventados, em nove formatos, fica gravada campo a campo. Os KVs passam pela figura, pela imagem livre, pela faixa de borda e pelo grafismo tirado, que a guarda antiga não cobria.
- A rede grava também a família de dois formatos, a galeria com menos versões, a cópia entre famílias, a figura de fundo esticada e a quebra de linha da família.
- Quando a galeria muda, o teste diz o KV, o formato, a versão e o campo.

## 0.45.6 (21/12/2026): Specs e fontes não importam mais o job

Sexta entrega de código do plano do C8. Nada muda para o DA: os mesmos arquivos são gravados, e os mesmos eventos saem no log, na mesma ordem.

- O job importa specs e fontes, e os dois importavam o job de volta. Esse ciclo saiu. Os atos do DA em specs e fontes recebem da tela a medida das fases e usam a trava e o log direto das unidades de base.
- A guarda de camadas põe o job numa camada só dele, acima de specs, fontes, leitor, laudo e ds. Um import de volta para o job é acusado.
- Testes novos provam que cada ato do DA recusa como ocupado quando outro processo está com a trava do job, sem gravar nada.

## 0.45.5 (21/12/2026): Uma regra só para a fase que fica em dia depois do ato

Quinta entrega de código do plano do C8. Nada muda para o DA: os mesmos arquivos são gravados, e os mesmos eventos saem no log, na mesma ordem.

- Quando o DA confirma uma spec, digita um formato ou declara um texto como imagem, o motor refaz a fase e só a deixa em dia se ela já estava em dia antes do ato. Essa regra estava copiada em cinco atos. Agora mora num lugar só, no núcleo do job.
- Os três atos de confirmar spec pela tela fazem o mesmo caminho por um ajudante só.
- Um teste novo fixa a regra sozinha, e outro confere o que o ato de escolher a leitura devolve.

## 0.45.4 (21/12/2026): Uma regra só para o que veio do modo de teste

Quarta entrega de código do plano do C8. Nada muda para o DA: o que era bloqueado como modo de teste continua bloqueado, e o que passava continua passando.

- A pergunta "este registro veio do modo de teste?" estava escrita à mão em vários lugares do portão da entrega, do contrato do render, dos digitados, da tela e do painel do aprovar. Agora todos perguntam à mesma função, no módulo que já cuida da origem.
- Cada lugar continua dizendo o que vale quando a origem não foi gravada, como antes.
- Testes novos fixam a regra, e um deles cobre a declaração de texto como imagem que perdeu a sua linha no briefing: a tela a marca como de teste.

## 0.45.3 (20/12/2026): A troca e a remoção de entrada fazem o mesmo caminho

Primeira entrega do plano do C8 que mexe no motor. Nada muda para o DA: os mesmos arquivos caem, na mesma ordem, com as mesmas mensagens e os mesmos eventos no log.

- Trocar uma entrada e remover uma fonte faziam os mesmos oito passos, cada uma com a sua cópia. Agora as duas passam por um caminho só, e uma mudança nesse caminho vale para as duas.
- Um teste novo confere que o evento só entra no log depois que o estado do job foi gravado. Se a gravação falha, o log não conta uma troca que o estado não tem.

## 0.45.2 (20/12/2026): O formato derivado respeita os bloqueios da peça original

- O render de um formato derivado para pelos mesmos motivos que param a peça original. Um smart object linkado que ninguém confirmou, uma spec ou um formato digitado no modo de teste, um texto como imagem declarado no modo de teste, uma fonte que não confere: tudo isso para também o derivado, com a mesma mensagem. O master derivado não sai mais com um linkado transparente no lugar.
- Um formato derivado que já foi renderizado com um desses problemas cai na entrega como contrato desatualizado, com o motivo nas medidas, até o problema ser resolvido.
- No texto que o DA editou num formato, a falta de um caractere na fonte do texto original não trava mais esse formato. Quem confere o texto editado é a conferência dele, que já recusa o caractere sem fonte. Os problemas da própria fonte continuam travando.
- Quando o derivado para por um motivo dele (texto editado fora da fonte, texto esticado, elemento partido), a mensagem traz junto os bloqueios da peça original.

## 0.45.1 (20/12/2026): Uma rede de testes para a regra do modo de teste

Segunda entrega do plano do C8. Nada muda para o DA, nem no motor: a entrega só acrescenta testes.

- Treze lugares do motor perguntam se um registro veio do modo de teste. Um teste novo confere, para cada combinação de origem e meio que o esquema aceita, o que cada um deles decide: o portão da entrega, o contrato do render, o painel de aprovação e a marca "Teste" da tela. Entram também as combinações que o motor nunca grava, porque é nelas que as escritas se afastam.
- Ficam fixadas as diferenças de propósito: o linkado sem origem conta como teste, e o parâmetro e a aprovação sem origem contam como do DA. A condição, a borda e a cor de achatamento confirmadas no modo de teste recusam a entrega.
- Os testes acharam um caso, que fica descrito como está e não muda nesta versão: o formato derivado não leva os bloqueios do contrato da origem. Um texto como imagem declarado no modo de teste chega ao master derivado. Fora do modo de teste, um smart object linkado que ninguém confirmou some do master derivado, que sai transparente nesse lugar, e a entrega não pede nada a mais.

## 0.45.0 (20/12/2026): Uma rede de testes para o ritual das fases e para a troca de entrada

Primeira entrega do plano do C8. Nada muda para o DA, nem no motor: a entrega só acrescenta testes.

- Um teste novo confere o que fica gravado quando o DA confirma uma spec, confirma em lote, escolhe o tipo de arquivo, digita formatos ou declara texto como imagem. A fase que estava em dia continua em dia, com o mesmo registro e o mesmo bloqueio. A fase desatualizada continua desatualizada. Os eventos entram no log sempre na mesma ordem.
- Outro teste confere a troca e a remoção de uma entrada. A fase cuja entrada mudou cai; os masters, a prévia e a aprovação somem; a entrega vai para `entrega/anteriores/`; e o log ganha um evento só.
- Os testes acharam três casos em que um arquivo aberto em outro programa deixa o job pela metade. Eles ficam descritos como estão e não mudam nesta versão:
  - um master aberto durante a troca de entrada dá um erro cru, com a entrada nova já copiada e o estado velho;
  - um master aberto durante a remoção de uma fonte dá o mesmo erro, e a cópia da fonte já foi apagada;
  - a aprovação aberta durante a troca ou a remoção dá a mensagem "nada mudou no job", mas a entrega já foi guardada e a prévia já foi apagada.

## 0.44.4 (19/12/2026): Um lançador só para o Chromium do Playwright

Quinta e última entrega do plano do C10. Nada muda para o DA.

- Os quatro jeitos de abrir o Chromium (a medida, o render, o Chromium aberto da tela e a janela da tela) passam por uma função só, `lancar`, em `vapt/chromium/navegador.py`. Uma tabela guarda as opções de cada uso, com os mesmos valores de antes: as mesmas flags, a mesma janela de página, o mesmo binário. Nenhum pixel nem medida muda.
- O resto de cada abertura fica onde estava: o ciclo do Playwright, o tempo máximo, o erro, o rastro e o fecho.
- Um teste novo prova, com um Playwright falso, que cada uso abre com as mesmas opções, na mesma ordem de chamadas, e que o Chromium que não abre dá o mesmo erro e fecha do mesmo jeito.

## 0.44.3 (18/12/2026): O modo envelope e o detector de segredos descem para a base

Quarta entrega do plano do C10. Nada muda para o DA.

- O aviso de que o comando veio do Claude (`--envelope`) passa a morar em `vapt/modo_envelope.py`, na camada de baixo do motor. A CLI liga o aviso e o painel humano o lê no mesmo módulo. O painel deixa de importar a CLI. O texto das recusas e o código de saída 3 são os mesmos.
- O detector de segredos passa de `vapt/sugestao/segredos.py` para `vapt/segredos.py`, sem mudar uma linha dele. A leitura de uma spec deixa de importar a sugestão para checar segredo.
- Nos testes, uma regra única do `conftest.py` desliga o modo envelope antes e depois de cada teste. Saem onze linhas que faziam isso à mão.
- Testes novos cobrem o modo envelope (inclusive o portão em processo novo) e o lugar do detector, e a caracterização do detector ganhou treze casos.

## 0.44.2 (18/12/2026): A invalidação da entrega sai do job

Terceira entrega do plano do C10. Nada muda para o DA.

- Quando uma entrada do job muda, a entrega atual vai para `entrega/anteriores/` e a prévia e a aprovação são apagadas. Esse trabalho passa a morar em `vapt/arquivos_da_entrega.py`, na camada de baixo do motor. Os textos e a ordem dos passos são os mesmos.
- A entrega e a aprovação continuam oferecendo os mesmos nomes, e eles apontam para os mesmos objetos.
- O job deixa de importar a entrega. Cai o último import do job para a entrega.
- Um teste novo cobre a invalidação inteira, e outro falha se o job voltar a importar a entrega.

## 0.44.1 (18/12/2026): A trava e o estado do job saem do job

Segunda entrega do plano do C10. Nada muda para o DA.

- A trava do job, o erro esperado do job e a leitura do estado passam a morar em `vapt/estado_do_job.py`, na camada de baixo do motor. O texto das mensagens é o mesmo.
- O job continua oferecendo os mesmos nomes, e eles apontam para os mesmos objetos. Quem usa `nucleo.Trava` ou `nucleo.ErroJob` não muda.
- A tela de DS e a entrega deixam de importar o job. Caem os dois ciclos de import entre o job e elas.
- Um teste novo falha se o DS ou a entrega voltarem a importar o job.

## 0.44.0 (17/12/2026): A base do motor e o protocolo do processo filho

Primeira entrega do plano do C10. Nada muda para o DA.

- Nasce o pacote `vapt/base`, a camada de baixo do motor: só a biblioteca padrão e ele mesmo.
- O protocolo do processo filho (o código de saída, a linha que libera o filho e o esquema da linha de saída) estava copiado em 7 filhos e na plataforma. Passa a existir uma vez, em `vapt/base/protocolo.py`.
- Os 7 filhos (render, pilhas, fontes, cor, silhueta, leitor e specs) e a plataforma importam de lá. O que cada filho carrega antes do gancho de auditoria é o mesmo de antes, mais os dois módulos da base.
- Um teste novo falha se aparecer uma cópia do protocolo fora da base.

## 0.43.0 (17/12/2026): A ordem das camadas do motor vira teste

Só testes. Nada muda para o DA.

- `test_camadas_do_motor.py` declara a ordem de todas as camadas do motor, de baixo para cima: a base (incluindo `texto` e `layout`), o leitor, as fontes, as specs, o laudo, o ds e o job, depois a derivação e o briefing, o render, a entrega, e por último a tela, a sugestão, o doctor, a regressão e a CLI.
- Um pacote novo sem camada declarada faz o teste falhar. Um import que aponta para uma camada mais alta também.
- Os 18 imports que já iam na direção contrária ficam numa lista fixa, com o motivo de cada um. A lista só pode encolher: import a mais ou a menos que o registrado falha.

## 0.42.0 (16/12/2026): O palco mostra a caixa alta como o arquivo final

Muda o que o DA vê, por decisão do Duda (nº257).

- O texto com caixa alta (Tudo em maiúsculas e Versalete do Photoshop) aparece no palco em maiúsculas, como sai no arquivo final. O 'ß' e o 'ﬁ' ficam como estão.
- O campo onde o DA escreve o texto continua com o texto como o Photoshop gravou. O texto salvo não troca de caixa.
- A confirmação das famílias com texto em minúscula num trecho em caixa alta cai uma vez, porque o palco mudou. Abra a família, confira os arquivos e confirme de novo. As outras seguem confirmadas.
- Os caracteres invisíveis (espaço de largura zero, hífen de quebra) deixam de contar como texto com tinta no leitor do PSD, como já eram no render. Um PSD já lido só muda quando é lido de novo. A medida das quebras passa a contá-los como o render. A peça entregue não muda.
- Dos testes da rede da 0.41.0, só os resultados do palco e da medida foram regravados, e os testes marcados como falha esperada dos dois assuntos passam a passar.

## 0.41.4 (16/12/2026): O desenho do texto sai do render

Quinta entrega do plano do C2 com o C6. Nada muda para o DA.

- `render/texto.py`, que desenha o texto em SVG, vira `vapt/texto/desenho.py`, com o corpo igual. A tela, a derivação e o render o importam de lá.
- A derivação deixa de importar o render. A lista de arestas conhecidas de `test_camadas_do_motor.py` fica vazia e some.
- `tem_tinta` e `vizinho_com_face` vão para `texto/regras.py`; `fontes/casamento.py` continua oferecendo os dois nomes.
- A rede de testes da 0.41.0 não mudou nenhum número.

## 0.41.3 (16/12/2026): As regras do texto num lugar só

Quarta entrega do plano do C2 com o C6. Nada muda para o DA.

- As regras do texto que já davam o mesmo resultado em vários lugares (o pedido de caixa alta, a âncora, as quebras de linha, o espaçamento entre letras, o nome e o `@font-face` da fonte) passam a viver em `vapt/texto/regras.py`.
- As cópias que dão outro resultado ficam como estão, porque igualar muda o que o DA vê.
- A conferência dos caracteres que faltam na fonte vai para `fontes/casamento.py`; as frases do que o render fez vão para `render/frases.py`. O render não depende mais da tela, e as fontes não dependem mais da derivação.
- A rede de testes da 0.41.0 não mudou nenhum número.

## 0.41.2 (15/12/2026): A geometria da edição no motor

Terceira entrega do plano do C2 com o C6. Nada muda para o DA.

- A geometria pura da edição (mover, alinhar, escalar, achatar e esticar, copiar entre famílias, a moldura) sai da tela e vai para `vapt/layout/edicao.py`. A tela continua com o editor, as frases ao DA e o texto.
- A derivação deixa de depender da tela. A regra de quem pode achatar e esticar também foi para o motor; as frases de recusa ficam na tela.
- A rede de testes da 0.41.0 não mudou nenhum número.

## 0.41.1 (15/12/2026): A conta da posição num núcleo só

Segunda entrega do plano do C2 com o C6. Nada muda para o DA.

- A conta que leva cada elemento da mestre ao formato estava escrita à mão em vários lugares do motor. Agora todos usam o mesmo núcleo, `vapt/layout/transformacao.py`, com o mesmo resultado de antes.
- A rede de testes da 0.41.0 não mudou nenhum número.

## 0.41.0 (14/12/2026): A rede antes do núcleo da geometria e do texto

Primeira entrega do plano do C2 com o C6. Só testes. Nada muda para o DA.

- Uma rede de testes fixa o que o motor faz hoje com a geometria do layout e com o texto, para provar que nada muda quando essas regras forem para um núcleo próprio.
- As diferenças que já existem entre a medida e o render do texto ficam marcadas, uma por caso. Nenhuma foi consertada.

## 0.40.0 (14/12/2026): Pedido de render uma vez só

As respostas do Duda de 14/12 às perguntas deixadas pela 0.39.0, todas na opção recomendada, registradas como nº250. Só as frases do fim do render no servidor mudam. A página não muda. Nenhuma regra muda: o que falta, o que trava, o que conta como aprovado e quando o job termina ficam iguais.

- Pedido de render uma vez só (frase do servidor):
  - quando a mensagem tem mais de uma frase que pede o render, só a última diz "peça o render de novo". As de antes dizem só o que ajustar. Vale na parada e no Cancelar;
  - o texto na borda, antes da última: "Volte à família e ajuste o texto.". Antes "Volte à família, ajuste o texto e peça o render de novo.";
  - o texto fora do lugar, antes da última: "Volte à família e confira o texto.". Antes "Volte à família, confira o texto e peça o render de novo.";
  - o formato sem arte, antes da última: "Confirme a família e clique em Salvar e seguir." (no plural, "Confirme as famílias deles e clique em Salvar e seguir."). Antes "Confirme a família, clique em Salvar e seguir e peça o render de novo.";
  - texto na borda e texto fora do lugar no mesmo render: "O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família e ajuste o texto. O render do formato 2048x720 parou porque um texto saiu do lugar que a família mostra. Volte à família, confira o texto e peça o render de novo.". Antes: "O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família, ajuste o texto e peça o render de novo. O render do formato 2048x720 parou porque um texto saiu do lugar que a família mostra. Volte à família, confira o texto e peça o render de novo.";
  - texto na borda e formato sem arte, sem formato que mudou: "O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família e clique em Salvar e seguir. O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família, ajuste o texto e peça o render de novo.". Antes: "O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família, clique em Salvar e seguir e peça o render de novo. O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família, ajuste o texto e peça o render de novo.";
  - as frases que dizem quem pede render ficam: "O formato que estava no meio pede render de novo.", "O formato 640x320 também pede render de novo, porque mudou depois da sua confirmação.", "Ele pede render de novo." e "Os outros pedem render de novo.". Elas contam o que ficou, sem pedir nada;
  - quando a frase do sem arte é a única que pede o render, como junto do problema geral, ela fica inteira.
- Cancelar com formato parado e formato sem arte (frase do servidor):
  - a frase do sem arte vem logo depois da frase do Cancelar, antes das paradas, como já era na parada. A ordem fica: o Cancelar, quem ficou sem arte, quem parou e quem também mudou;
  - exemplo: "O render foi cancelado. O formato que estava no meio pede render de novo. O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família e clique em Salvar e seguir. O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família, ajuste o texto e peça o render de novo. O formato 640x320 também pede render de novo, porque mudou depois da sua confirmação.". Antes: "O render foi cancelado. O formato que estava no meio pede render de novo. O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família, ajuste o texto e peça o render de novo. O formato 640x320 também pede render de novo, porque mudou depois da sua confirmação. O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família, clique em Salvar e seguir e peça o render de novo.";
  - com o problema geral, a frase do sem arte fica inteira, porque é o único pedido: "O render foi cancelado. O formato que estava no meio pede render de novo. O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família, clique em Salvar e seguir e peça o render de novo. O render do formato 400x240 parou por um problema. Ele pede render de novo. Se acontecer de novo, chame a Trezion.". Antes: "O render foi cancelado. O formato que estava no meio pede render de novo. O render do formato 400x240 parou por um problema. Ele pede render de novo. Se acontecer de novo, chame a Trezion. O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família, clique em Salvar e seguir e peça o render de novo.";
  - o Cancelar sem formato parado antes do corte fica como antes, com a frase do sem arte inteira e no fim: "O render foi cancelado. O formato que estava no meio pede render de novo. O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família, clique em Salvar e seguir e peça o render de novo.".
- Ficam como estão: "Ele pede render de novo." e "Eles pedem render de novo." quando a mensagem tem mais de um motivo de parada, e a nota "A sua última escolha foi salva. ..." que sai quando o DA abre um formato da lista ou clica em "Ir até lá" na faixa.

## 0.39.0 (14/12/2026): Perguntas da F11

As respostas do Duda de 14/12 às perguntas deixadas pela 0.38.0, todas na opção recomendada, registradas como nº249. A página muda, e as frases do fim do render no servidor mudam. Nenhuma regra muda: o que falta, o que trava, o que conta como aprovado e quando o job termina ficam iguais.

- Fim do render sem nenhum formato pronto (frase do servidor):
  - a frase "Os formatos prontos ficaram renderizados." sai de toda parada, como já tinha saído do Cancelar. Exemplo: "O render do formato 400x240 parou por um problema. Os outros pedem render de novo. Se acontecer de novo, chame a Trezion.". Antes dizia "O render do formato 400x240 parou por um problema. Os formatos prontos ficaram renderizados. Os outros pedem render de novo. Se acontecer de novo, chame a Trezion.";
  - o texto que passou da borda: "O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família, ajuste o texto e peça o render de novo.". Antes terminava com "Os formatos prontos ficaram renderizados.";
  - o texto fora do lugar: "O render do formato 400x240 parou porque um texto saiu do lugar que a família mostra. Volte à família, confira o texto e peça o render de novo.". Antes também terminava com "Os formatos prontos ficaram renderizados.";
  - o problema sem resposta do render: "O render parou por um problema. Os outros pedem render de novo. Se acontecer de novo, chame a Trezion.". Antes "O render parou por um problema. Os formatos prontos ficaram renderizados. Os outros pedem render de novo. Se acontecer de novo, chame a Trezion.";
  - com formato pronto, as frases ficam como antes.
- Dois motivos de parada no mesmo lote (frase do servidor):
  - cada motivo ganha a sua frase, na ordem em que os formatos pararam. Nenhum formato parado fica fora. Antes só aparecia o primeiro motivo, e os formatos do outro sumiam;
  - o problema geral, junto de outro motivo, diz quem pede render: "O render do formato 400x240 parou por um problema. Ele pede render de novo. Se acontecer de novo, chame a Trezion." (no plural, "O render dos formatos 400x240 e 300x250 parou por um problema. Eles pedem render de novo. Se acontecer de novo, chame a Trezion."). "Os outros pedem render de novo." fica para a parada de um motivo só;
  - "Os formatos prontos ficaram renderizados." aparece uma vez só, no fim das paradas, e só com formato pronto. Exemplo: "O render do formato 400x240 parou por um problema. Ele pede render de novo. Se acontecer de novo, chame a Trezion. O render do formato 2048x720 parou porque um texto passou da borda dele. Volte à família, ajuste o texto e peça o render de novo. Os formatos prontos ficaram renderizados.";
  - como antes, quem ficou sem arte vem antes das paradas, e quem também mudou vem depois delas. Com formato que mudou, o pedido de render sai uma vez só. Sem formato que mudou, ou com texto na borda e texto fora do lugar no mesmo lote, o pedido ainda sai mais de uma vez. Isso espera o Duda.
- Cancelar depois de um formato que parou (frase do servidor):
  - depois da frase do Cancelar vem o motivo de quem parou antes do corte, como numa parada. Exemplo: "O render foi cancelado. Os formatos prontos ficaram renderizados. O formato que estava no meio pede render de novo. O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família, ajuste o texto e peça o render de novo.". Antes o motivo do 400x240 não aparecia;
  - "Os formatos prontos ficaram renderizados." não se repete;
  - o problema geral depois do Cancelar: "O render foi cancelado. O formato que estava no meio pede render de novo. O render do formato 400x240 parou por um problema. Ele pede render de novo. Se acontecer de novo, chame a Trezion.";
  - com um formato sem arte, a frase dele vem no fim e sempre inteira, como manda a nº249: "Confirme a família, clique em Salvar e seguir e peça o render de novo.". Assim o último pedido que o DA lê vale para todos.
- Sem arte, parada e mudança juntos: as frases da 0.38.0 ficam como estão. Sem formato pronto, a única diferença é que "Os formatos prontos ficaram renderizados." sai.
- Nota depois de salvar:
  - quando o pedido saiu do "Aprovar este formato", a nota diz "A sua última escolha foi salva. Clique em Aprovar este formato de novo.". Antes dizia "Clique em Aprovar de novo.", e o "Aprovar" do painel ficava desligado;
  - pelo painel, segue "A sua última escolha foi salva. Clique em Aprovar de novo." ou "A sua última escolha foi salva. Clique em Renderizar todos de novo.";
  - a nota fica até o próximo clique num botão do painel do passo 5 ou na marca de um formato. Ela não some com o tempo;
  - a nota só nomeia um botão ligado. Se o DA desmarcou o formato enquanto a escolha não era salva, a caixa fica vazia quando ela é salva.
- "Confirmar família" sem o palco:
  - com o palco montando, a dica do botão desligado diz "Espere o palco desta família abrir.";
  - com o palco que não abriu, "A prévia desta família não veio. Clique em Tentar de novo no palco.";
  - antes a dica ficava vazia.
- Palco que não abre: o desenho apagado da família de antes sai. A linha da versão acima do palco e a faixa da devolução da família de antes também saem. Fica o fundo pontilhado com "A prévia não veio." e o "Tentar de novo". O desenho volta quando o palco abre.

## 0.38.0 (13/12/2026): Sobras da F8 e perguntas da 0.37.0

As respostas do Duda de 13/12 às perguntas da F11, todas na opção recomendada, registradas como nº248. A página muda, e as frases do fim do render no servidor mudam. Nenhuma regra muda: o que falta, o que trava, o que conta como aprovado e quando o job termina ficam iguais.

- Quando a última mudança não salva:
  - o "Confirmar família" desligado diz "A sua última mudança não foi salva. A frase embaixo, à esquerda, diz o que fazer.". Antes dizia "A sua última mudança ainda não foi salva no rascunho. Espere o Vapt salvar.";
  - o painel do passo 5 diz "O trabalho não foi pedido porque a sua última escolha não foi salva. A frase embaixo, à esquerda, diz o que fazer.". Antes dizia "Salve sua última escolha antes de pedir o trabalho.";
  - quando o Vapt salva depois, a caixa do painel fica neutra e diz "A sua última escolha foi salva. Clique em Renderizar todos de novo.", ou "A sua última escolha foi salva. Clique em Aprovar de novo.".
- Prévia e palco que não vêm:
  - sem a prévia da família, a dica da Área segura diz "A prévia desta família não veio. Sem ela, a tela não sabe se há área segura.". A frase "Os arquivos desta família não têm área segura na folha." fica para a prévia que chegou sem área segura;
  - quando o palco não abre, a barra de edição, os cartões de "Como fica em cada arquivo" e a galeria saem. Eles voltam com o "Tentar de novo";
  - quando o palco não abre, a medida e os botões da vista do desenho de antes também saem até o palco voltar;
  - o "Confirmar família" fica desligado enquanto o palco da família aberta monta ou não abre. Antes ele podia ficar ligado com a família de antes, e o clique confirmava uma família que não estava na tela;
  - a prévia da família de antes que chega depois da troca de família fica de fora. Antes ela trazia de volta os cartões da família de antes embaixo do palco que não abriu.
- Topo do passo 4 em janela de menos de 1280 px:
  - o nome do arquivo sai do topo. Ele segue no cabeçalho da família;
  - o selo aparece inteiro, em até duas linhas. O palco fica com a mesma altura;
  - de 1280 px para cima, nada muda.
- Aviso nos cartões de "Como fica em cada arquivo":
  - o aviso mostra no máximo duas linhas. O texto inteiro fica na dica do mouse e no "Ver grande";
  - no "Ver grande", cada aviso aparece uma vez, sem repetir o que já está nos ajustes;
  - na janela Conferir e no "Ver grande", o aviso segue inteiro.
- Fim do render com formato que mudou e formato sem arte (frase do servidor):
  - primeiro vêm os fatos, e o pedido vem uma vez só, no fim. Exemplo: "O formato 640x320 mudou depois da sua confirmação e ficou sem render. O formato 2048x720 fica sem arte porque a família dele não está confirmada. Nada foi renderizado. Confirme a família, clique em Salvar e seguir e peça o render de novo.";
  - com outro formato renderizado, "Nada foi renderizado." dá lugar a "Os outros ficaram renderizados.";
  - antes, a frase dos sem arte vinha primeiro, com o seu pedido, e "Peça o render de novo." vinha de novo no fim;
  - sem formato sem arte, as frases da 0.37.0 ficam iguais.
- Fim do render que parou por outro motivo, ou que o Cancelar cortou (frase do servidor):
  - quem também mudou aparece no fim. Exemplo: "O render do formato 400x240 parou porque um texto passou da borda dele. Volte à família, ajuste o texto e peça o render de novo. Os formatos prontos ficaram renderizados. O formato 640x320 também pede render de novo, porque mudou depois da sua confirmação.";
  - no plural: "Os formatos 640x320 e 2048x720 também pedem render de novo, porque mudaram depois da sua confirmação.";
  - o problema geral diz qual formato parou: "O render do formato 400x240 parou por um problema. Os formatos prontos ficaram renderizados. Os outros pedem render de novo. Se acontecer de novo, chame a Trezion.". Antes dizia "O render parou por um problema.", sem o formato. Quando outro formato tinha mudado, a página juntava "Formato: X." no fim com o nome do formato que mudou. O formato que parou não aparecia;
  - o Cancelar sem formato pronto diz "O render foi cancelado. O formato que estava no meio pede render de novo.". Antes dizia também "Os formatos prontos ficaram renderizados.";
  - com formato sem arte, parada (ou Cancelar) e mudança juntos, o pedido de render vem uma vez só. Quando a frase da parada já pede o render (o texto que passou da borda, o texto fora do lugar), a frase dos sem arte fica "O formato 2048x720 fica sem arte porque a família dele não está confirmada. Confirme a família e clique em Salvar e seguir.". No problema geral e no Cancelar, que só dizem quem pede render, a frase dos sem arte fica inteira, com "Confirme a família, clique em Salvar e seguir e peça o render de novo.";
  - a página mostra a frase do render como vem, sem juntar "Formato:" no fim.
- Imagem que não abre:
  - na vista grande, a nota diz "O arquivo final não abriu. Tente de novo." ou "A imagem do render não abriu. Tente de novo.", e o botão vira "Tentar de novo". Antes a nota ficava vazia e o botão desligado;
  - na janela de aprovar, a caixa diz "O arquivo final não abriu. Cancele e peça a aprovação de novo.". O "Confirmar" fica desligado, e embaixo dos botões aparece "Um arquivo final não abriu. Cancele e peça a aprovação de novo.". Quando nenhum arquivo da janela abre, a dica "Clique num arquivo para ver em tamanho real." sai;
  - no painel, o render que não abre diz "A imagem do render não abriu.". Antes a tela mostrava a prévia do layout no lugar.

## 0.37.0 (13/12/2026): Aprovar vendo a peça

Fatia "Aprovar vendo a peça", aprovada pelo Duda em 13/12 depois da maquete. A página muda, e duas frases do servidor mudam. Nenhuma regra muda: o que falta, o que trava, o que conta como aprovado e quando o job termina ficam iguais. A forma nova fica registrada como nº247.

- Janela de aprovar:
  - a janela fica mais larga, até 1180 px. Antes tinha 760 px;
  - o arquivo final aparece grande. Um formato ocupa a janela. Vários ficam lado a lado, na mesma altura;
  - embaixo dos arquivos, a dica diz "Clique num arquivo para ver em tamanho real.";
  - o clique, ou Enter no teclado, abre o arquivo por cima da janela, em tamanho real, com rolagem;
  - o botão "Caber na janela" mostra a peça inteira e diz "A peça inteira, a N% do tamanho real.". O botão "Tamanho real" volta;
  - "Voltar" e Esc fecham só a vista grande. A janela de aprovar fica aberta, e o foco volta ao arquivo;
  - nos jobs medidos, a janela cabe na tela sem rolar em 1280 x 720, 1280 x 800, 1440 x 900 e 1920 x 1080.
- Imagem do render no painel:
  - a legenda diz "Último render, mostrado a N% do tamanho real. Clique na imagem para ver em tamanho real.";
  - a porcentagem muda junto quando a janela muda;
  - o clique na imagem abre a mesma vista grande.
- Aprovar:
  - o motivo do formato renderizado passa a "O render está em dia. Ao aprovar, a janela mostra o arquivo final para você conferir.". Antes era "O render está em dia. Confira o arquivo final e aprove.". Esta frase vem do servidor;
  - sem nada marcado, com formato para aprovar, o topo do painel diz "Marque na lista os formatos que você quer aprovar.". A frase sai quando um formato é marcado;
  - o formato aberto ganha o botão azul "Aprovar este formato". Ele abre a janela de aprovar só com esse formato.
- Durante o render:
  - cada formato do lote diz em que ponto está. "Renderizado", com a frase "O render deste formato saiu. Confira quando o lote terminar.";
  - "Renderizando", com contorno e um ponto que pisca, e a frase "O Vapt está renderizando este formato.". Com o movimento reduzido no sistema, o ponto fica parado;
  - "Na fila", em cinza, com a frase "Espera a vez dele no render.";
  - nesse tempo, a dica do mouse e o texto do leitor de tela com "Pede render" ou "Pode aprovar" saem dessas linhas.
- Formato que mudou depois da confirmação:
  - a frase do servidor diz quais formatos mudaram, no singular ou no plural, e se os outros saíram. Antes era uma frase só, "Um formato mudou depois da sua confirmação e ficou sem render. Ele pede render de novo. Os outros formatos seguiram.", e a página juntava "Formatos:" no fim;
  - um formato: "O formato 300x600 mudou depois da sua confirmação e ficou sem render. Os outros ficaram renderizados. Peça o render de novo.";
  - vários, com outros renderizados: "Os formatos 300x600 e 1920x1080 mudaram depois da sua confirmação e ficaram sem render. Os outros ficaram renderizados. Peça o render de novo.";
  - todos: "Os formatos 1080x1920, 300x600 e 1920x1080 mudaram depois da sua confirmação. Nenhum foi renderizado. Peça o render de novo.";
  - um formato, sem nenhum outro renderizado no lote: "O formato 300x600 mudou depois da sua confirmação e ficou sem render. Peça o render de novo.".
- Fim:
  - com todos os formatos aprovados, a faixa verde do topo diz "Todos os formatos estão aprovados. O trabalho na tela terminou. Pode fechar esta janela.";
  - o rodapé diz "Todos os formatos estão aprovados.";
  - a faixa "O render terminou." sai nesse caso.
- Sobras:
  - o selo "1 mudança" some quando a única mudança é a entrada do formato no job. O detalhe segue com o item;
  - a caixa de marcar do formato que não pode ser aprovado fica invisível e guarda o lugar. Os nomes da lista começam todos no mesmo ponto.
- Revisão da fatia:
  - o "Aprovar este formato" tira só a marca do formato aprovado. As marcas dos outros formatos ficam;
  - a faixa do fim e o rodapé "Todos os formatos estão aprovados." esperam o briefing salvo. Com uma mudança da tela ainda sem "Salvar e seguir", a faixa não diz que o trabalho terminou;
  - a vista grande aberta fica sempre por cima, mesmo quando a janela de aprovar abriu depois dela;
  - ao abrir a vista grande, a nota e o botão da escala da peça de antes saem. O botão liga quando a imagem chega. Se a imagem não vem, a nota fica vazia e o botão fica desligado;
  - o leitor de tela lê a escala nova depois do clique em "Caber na janela" ou "Tamanho real". O botão não diz mais "pressionado";
  - ao fechar a vista grande, o foco volta ao quadro do detalhe quando o detalhe foi refeito por baixo dela;
  - durante o render, o formato que o render já passou sem renderizar volta ao que o servidor diz dele. Ele não fica em "Renderizando" nem em "Na fila";
  - o formato aberto no meio do render já abre com "Renderizado", "Renderizando" ou "Na fila";
  - quando a tela perde o andamento do render, a lista volta ao estado do Vapt. Nenhuma linha fica presa em "Renderizando".
- Fica de fora: a imagem do detalhe, que só troca para o render no fim do lote; a falha do Chromium no meio do render; o item R9 do relatório da captura do passo 5; e os itens da F11.

## 0.36.0 (13/12/2026): Passo 5 e acabamento

Fatia F8 da crítica da tela, aprovada pelo Duda em 13/12 depois da maquete. Só a página muda. Nenhum texto do servidor muda e nenhuma regra muda. A forma nova revisa a forma da nº245 e as frases de gravação da página, e fica registrada como nº246.

- Histórico do passo 5:
  - o título passa a "Histórico de salvamentos". Antes era "Versões do briefing";
  - a nota passa a "Só para consulta. São os salvamentos do briefing, o mais novo em cima. O rascunho não entra aqui.";
  - cada item se chama "Salvamento N". Em "O que mudou", o detalhe diz "Salvamento N, data";
  - sem nenhum salvamento, a página diz "Nenhum salvamento ainda.";
  - quando o salvamento não registrou os formatos, a linha deles sai do item. "Versão de teste", que vem do servidor, fica.
- Prévia do passo 5:
  - a prévia e a imagem do render ocupam a altura útil do painel, com lugar para "O que mudou". Antes a altura parava em 300 px;
  - quando a janela muda, ou quando um aviso no topo muda a altura do painel, a caixa muda junto. A prévia muda de tamanho no lugar, sem ser montada de novo, e o leitor de tela não lê o texto dela. A rolagem e o foco ficam onde estavam;
  - nos jobs medidos, o painel não rola de lado nem para baixo em 1280 x 720, 1280 x 800, 1440 x 900 e 1920 x 1080. Com muitas mudanças em "O que mudou", ou numa janela baixa, o painel rola para baixo, como antes;
  - o quadro vazio do formato sem layout usa a mesma caixa.
- Um estado por linha:
  - cada formato tem um chip só. As etiquetas separadas "Pede render", "Pode aprovar" e "Falta o tipo de arquivo" saem;
  - o formato com o layout pronto diz "Pronto para render". Os outros seguem com o nome que vem do servidor;
  - a cor diz a ação: âmbar pede render, azul pode aprovar e verde está aprovado. O cinza fica para o formato que só a falta do tipo de arquivo segura e, no passo 5, para "Falta confirmar a família";
  - o chip leva a ação, "Pede render" ou "Pode aprovar", na dica do mouse e num texto para o leitor de tela;
  - o resumo do topo ganha o ponto âmbar antes do que pede render e o azul antes do que pode ser aprovado. Cada parte fica inteira numa linha;
  - a falta do tipo de arquivo vai para o motivo da linha: "Falta o tipo de arquivo. Escolha JPEG ou PNG em O que eu li, nos valores de spec.";
  - na linha aberta, o chip fica igual ao das outras linhas, sem contorno.
- Falha de gravação:
  - a falha fica no selo do rodapé, cada uma com a sua frase:
    - sem resposta do Vapt: "O Vapt não está respondendo. Confira se a janela do Vapt está aberta. A próxima escolha tenta de novo.". A dica do mouse junta "Se a falha continuar, feche esta janela e peça ao Claude para abrir a tela de novo.";
    - recusa sem motivo: "O Vapt não aceitou a última escolha. Feche esta janela e peça ao Claude para abrir a tela de novo.". A página deixa de tentar sozinha;
    - recusa com o motivo do servidor: "A última escolha não foi salva. O motivo está no aviso, acima dos botões.";
    - leitura do rascunho que falha ao abrir a tela: "A tela não conseguiu ler o rascunho. Feche esta janela e peça ao Claude para abrir a tela de novo.";
    - erro do Vapt depois das tentativas, e releitura do rascunho que falha: "Não foi possível salvar a última escolha. Ela continua na tela. Faça uma mudança para tentar de novo.", a frase de antes;
  - o aviso acima dos botões fica só para o clique recusado, para a cópia ou as folhas que mudaram e para a recusa com o motivo do servidor, que começa por "A sua última escolha não foi salva.";
  - quando o Vapt não responde a um clique, o aviso diz "O Vapt não está respondendo. Confira se a janela do Vapt está aberta. Se ela foi fechada, peça ao Claude para abrir a tela de novo.";
  - a espera das Famílias e a dica do rodapé dizem só "As famílias esperam a sua última escolha ser salva.". Com o motivo do servidor, a espera segue com ele;
  - a escolha nova tira a frase da falha velha, e o selo diz "Salvando no rascunho";
  - depois de um clique com a escolha sem salvar, o selo diz "O clique não foi registrado porque a sua última escolha não foi salva." enquanto o Vapt tenta de novo ou o aviso mostra o motivo. Fora disso, o selo segue com o que fazer, e a dica do mouse leva as duas frases;
  - saem do aviso "A tela perdeu a conexão com o Vapt.", "Ela continua na tela, e o Vapt tenta salvar de novo sozinho." e "Ela continua na tela. Faça uma mudança para salvar de novo.".
- Texto:
  - todo texto que o DA lê tem pelo menos 13 px. Antes havia notas, etiquetas, legendas e o selo de erro com 10, 11 e 12 px;
  - os sinais dentro de círculo e o texto da peça no palco ficam como estão;
  - para caber com a letra maior, a coluna do giro na tabela do passo 1 passa a 196 px e a do estado a 166 px. Abaixo de 1280 px, a medida acima do palco ("exibição em N%, ajustada") sai da vista e deixa o lugar para o selo;
  - com a galeria aberta em 1440 x 900, os seis nomes de Posição seguem à vista na barra do passo 4, com os botões um pouco mais justos. Nas barras mais estreitas, Margem e Área segura ficam com a folga da maquete;
  - no Design system, a explicação da regra guarda três linhas. No cartão estreito, da janela de 1280 para baixo, guarda quatro, porque a explicação mais longa pede quatro ali. A grade não pula ao passar o mouse nas regras;
  - as medidas de antes continuam: a barra do passo 4 com 149 px numa linha em 1024, o título do passo 5 numa linha em 1440, as quatro versões da galeria inteiras em 1440 x 900 com e sem a oferta, a regra do passo 3 em 3 linhas no cartão largo e o rodapé com 46 e 68 px;
  - em 1280 x 720, o palco do passo 4 pode ficar mais baixo, porque a nota dos cartões de "Como fica em cada arquivo" ganha uma linha. No job medido, são 24 px a menos (de 103 para 79 px).
- Sobras:
  - na tabela do passo 1, a medida do formato ("1080 x 1920") fica numa linha, e os quatro botões do giro também. Até 1100 px, "Fontes do job" vai para baixo da tabela;
  - a frase embaixo da barra do passo 4 sai quando a escolha muda ou quando outra família abre;
  - enquanto a prévia não chega, a dica de "Área segura" diz "Espere a prévia desta família chegar. Depois dela, a tela mostra se há área segura.", e o botão fica desligado. Quando o Desfazer da cópia não é salvo de primeira, a prévia vem depois que a próxima tentativa salvar;
  - a nota da oferta fica no singular com um elemento: "Sai de todos os arquivos desta família.";
  - no tema escuro, o texto cinza dos chips passa de 4,4:1 para 5,1:1 de contraste.
- Fica de fora: o servidor e as regras; as frases "A sua última mudança ainda não foi salva no rascunho. Espere o Vapt salvar." e "Salve sua última escolha antes de pedir o trabalho."; a dica da Área segura quando a prévia falha; o selo do topo do passo 4 cortado em 1024; o limite de linhas na nota dos cartões de "Como fica em cada arquivo"; e o aviso que cobre "Como editar" no passo 4, que fica como na 0.35.0, por decisão do Duda.

## 0.35.0 (12/12/2026): Barra de edição e ajuda

Fatia F7 da crítica da tela, aprovada pelo Duda em 12/12 depois da maquete. Só a página do passo 4 muda. Nenhum texto do servidor muda e nenhuma regra muda. A forma nova revisa a forma da nº210, da nº162 e da nº164, e fica registrada como nº245.

- Barra de edição:
  - a barra mostra só o que vale para o escolhido. O bloco Texto aparece com um elemento de texto, e também com o texto como imagem, que diz por que não se mexe. Com uma imagem, um logo ou vários escolhidos, ele sai da vista;
  - com vários escolhidos, o Apagar sai da vista e a mensagem ganha a frase "Para apagar ou mexer no texto, escolha um elemento só.";
  - sem nada escolhido, os blocos guardam o lugar, como antes;
  - a barra tem a mesma altura em todo estado: com ou sem escolha, com texto, imagem ou vários, e com a galeria aberta;
  - os nomes dos blocos ficam à vista: Tamanho, Texto e Posição. "Alinhar pela" passa a "Posição", e a palavra "pela" vem antes de Margem e Área segura;
  - Diminuir e Aumentar mostram os sinais − e +. O leitor de tela segue dizendo "Diminuir" e "Aumentar";
  - a Área segura desligada tem a borda tracejada, com cara de botão desligado;
  - na linha do escolhido, a regra do tamanho diz "tamanho pela área";
  - acima do palco, a medida diz "exibição em N%, ajustada". O tamanho em px sai da vista quando o nome do arquivo já o diz. Ele fica na dica que aparece ao passar o mouse.
- Dicas dos botões: cada botão da barra ganha uma dica, que aparece ao passar o mouse, ligado ou desligado. Por exemplo:
  - Desfazer: "Desfaz a última edição. Ctrl+Z faz o mesmo." ou "Não há edição para desfazer nesta família.";
  - Diminuir: "Diminui um pouco o tamanho. No palco, a tecla - faz o mesmo.". No limite, a frase do limite, como antes;
  - Editar texto: "Abre um campo para você escrever o texto, só nesta família. No palco, clique duas vezes no texto ou aperte F2.";
  - Quebrar linha, desligado: "Este elemento tem mais de um texto. A quebra muda aqui só no elemento com um texto.", "A quebra depende da prévia, que ainda não está pronta." ou "Este texto está numa caixa de texto do Photoshop. Por enquanto, a quebra muda aqui só no texto de ponto.";
  - Apagar: "Tira o elemento de todos os arquivos desta família. No palco, a tecla Delete faz o mesmo.";
  - Margem: "Os botões de Posição usam a margem de cada arquivo da família.". Área segura, ligada: "Os botões de Posição usam a área segura de cada arquivo da família, pela folha.";
  - os seis de Posição: "Encosta o escolhido à esquerda, em cada arquivo da família.". Com vários, "os escolhidos juntos".
- Como editar:
  - o painel mostra quatro dicas, as dos gestos sem botão: escolher e arrastar, escolher vários, Ctrl+Z e a barrinha de achatar ou esticar;
  - as outras nove ficam em "Mais dicas", fechado, dentro do painel e antes do Fechar;
  - o painel abre acima da barra e nunca passa do alto do palco. Na janela baixa, ele não fica mais preso ao alto da janela.
- Selos acima do palco:
  - "Proposta do Vapt, ainda sem a sua confirmação";
  - "Versão N de M, ainda sem a sua confirmação";
  - "Com as suas edições, ainda sem a sua confirmação";
  - cada selo leva o texto inteiro na dica do mouse;
  - a família confirmada mostra "Família confirmada" assim que abre, antes da prévia;
  - ao abrir outra família, o selo da família de antes sai na hora. Se a prévia não vem, nenhum selo fica no lugar;
  - o Desfazer que tira a última edição, ou a confirmação, volta o selo ao da proposta ou ao da versão;
  - os selos curtos do cartão da família ficam iguais.
- Galeria de versões:
  - os cartões ficam lado a lado, dois por linha. As quatro versões cabem juntas à vista em 1440 x 900, com e sem a oferta do layout confirmado. Sem a oferta, as quatro cabem também em 1280 x 800, 2048 x 720 e 1280 x 720;
  - com a oferta aberta, a peça em pé ou quadrada mostra 2 das 4 versões inteiras em 1280 x 800, 2048 x 720 e 1280 x 720. As outras duas ficam abaixo, rolando a lista. A peça deitada mostra as 4;
  - em cada cartão, a miniatura fica em cima e a frase embaixo, em até duas linhas. A frase inteira fica na dica do mouse e no nome falado;
  - a miniatura cresce: até 104 x 96 px, ou 104 x 72 na janela de até 740 px de altura. Antes era 88 x 64. Nenhuma peça é cortada;
  - o círculo de escolha fica na linha de "Versão N";
  - pelo teclado, as setas andam pela grade: esquerda e direita passam à versão ao lado, cima e baixo passam à linha de cima ou de baixo;
  - a moldura do foco pelo teclado fica inteira, também nas versões de cima;
  - a galeria segue com 300 px. A oferta fica na largura inteira, com a miniatura na mesma medida do cartão.
- Fica de fora: o servidor, o plural da nota da oferta e a mensagem que fica ao trocar a escolha ou a família.

## 0.34.0 (12/12/2026): Passo 1 em ordem

Fatia F6 da crítica da tela, aprovada pelo Duda em 12/12 depois da maquete. Só a página do passo 1 muda. Nenhum texto do servidor muda e nenhuma regra muda. A forma nova revisa a forma da nº209 e da nº198 (3), e fica registrada como nº244.

- Prancheta:
  - o DA escolhe sempre, mesmo quando o PSD tem uma prancheta só. Nada vem marcado;
  - cada prancheta é um cartão maior, com a prévia, um círculo e a frase "Usar esta prancheta". Na escolhida, o círculo fica cheio e a frase passa a "Prancheta escolhida";
  - a prancheta oculta no PSD fica mais apagada, com contorno tracejado e o selo "oculta no PSD". Ela continua clicável. Escolhida, a prévia aparece inteira e o selo fica;
  - a linha de baixo do cartão diz o nome e a medida, separados por vírgula. Sem nome, diz "Prancheta sem nome" e a medida;
  - a nota do bloco, com uma prancheta: "O PSD tem uma prancheta. Clique no cartão para a peça sair dela.". Com duas ou mais: "Cada cartão é uma prancheta do PSD ou uma pasta do topo dele. Escolha de qual a peça sai. As outras ficam de fora.";
  - na janela que só mostra, o cartão fica sem o círculo e sem a frase;
  - o leitor de tela lê o nome e a medida da prancheta, mais "oculta no PSD" na oculta. Esse nome não muda com a escolha: o leitor diz a escolha como botão pressionado;
  - um cartão só fica deitado, na largura toda. Abaixo de 1360 px de largura, a prévia fica mais baixa. Ela muda de altura quando a janela passa desse ponto.
- Valores de spec: os quatro números saem. No lugar ficam uma frase e o botão "Ver na tabela":
  - "1 valor de spec espera a sua confirmação." ou "N valores de spec esperam a sua confirmação.". O número é o mesmo do "Confirmar os N";
  - sem nada à espera do DA: "Nenhum valor de spec espera a sua confirmação.";
  - valor com mais de uma leitura: "1 valor tem mais de uma leitura. Escolha o que vale na linha do 300 x 600.", com a medida da linha. Quando o valor é da linha geral, a frase termina em "Escolha o que vale na tabela.". Com dois ou mais: "N valores têm mais de uma leitura. Escolha o que vale na tabela.". Ao lado, o botão "Ir até o valor". A medida da linha não se parte entre duas linhas da frase;
  - formato com duas medidas: "1 valor depende de um formato com duas medidas. Escolha a medida na tabela, depois confirme o valor." ou "N valores dependem de um formato com duas medidas. Escolha a medida na tabela, depois confirme os valores.". Com mais de um formato, a frase diz "de formatos com duas medidas";
  - as linhas de baixo começam com "Mais " quando há uma linha antes, para a soma bater com o Faltam;
  - "Ver na tabela" leva à tabela. Com valores à espera do "Confirmar os N", o foco chega nele. Sem eles, o foco vai ao primeiro valor de escolha da tabela, nunca aos botões do tipo e do giro para todos os formatos.
- Formatos do job:
  - a tabela vem antes da caixa dos formatos sem folha de spec;
  - os valores de cada formato ficam à vista na linha, o nome do campo em cima e o valor embaixo;
  - cada linha tem o seu "Confirmar", que abre a janela só com os valores dela. Quando a linha também tem um valor fora do lote, o botão diz "Confirmar os N" ou "Confirmar o valor";
  - em cima da tabela, "Confirmar os N" (ou "Confirmar o valor") abre a janela com todos os valores do lote;
  - saem as caixas de marcar, "Marcar todos" e "Confirmar os marcados". A confirmação continua na janela, com um item por valor;
  - depois do "Confirmar" de uma linha, o foco vai ao "Confirmar" da linha seguinte. Se a linha confirmada sai da tabela, vale a linha que vinha logo depois dela;
  - os cabeçalhos são "Formato", "Spec", "Tipo de arquivo", "Giro" e "Estado". Saem as notas "pede Confirmar" e "salvo no rascunho" e a nota sobre a janela;
  - a linha "Valores gerais da folha" ganha a nota "Valores que a folha dá para todos os formatos.";
  - a nota do valor fora do lote passa a "Este valor tem mais de uma leitura. Escolha o que vale.";
  - na coluna do tipo, "depois da spec" passa a "Confirme a spec antes.". Sem tipo a escolher, a célula diz "Nada a escolher";
  - sem folha de spec, a célula da spec fica vazia;
  - os botões do tipo de cada linha ficam um embaixo do outro;
  - abaixo de 1100 px de largura, os botões da coluna Spec quebram a linha e cabem na célula;
  - a etiqueta de estado fica numa linha só, como "Falta: spec, tipo, giro".
- Giro: cada botão tem o desenho do formato já girado, na proporção dele, com um arco do quanto gira. Os textos são "Sem giro", "90°", "180°" e "270°". O leitor de tela lê "Sem giro", "Girar 90°", "Girar 180°" e "Girar 270°". Nada vem marcado. No 90° e no 270°, a página segue pedindo o sentido, e o desenho só mostra a ponta da seta depois dele.
- Formatos sem folha de spec:
  - com formato no job, a caixa fica fechada atrás do link "Acrescentar formato sem folha de spec". "Fechar" a fecha de novo, e o texto escrito fica no campo;
  - a lista "Formatos que você escreveu" fica fora da caixa, sempre à vista;
  - sem formato nenhum, a caixa fica aberta e em destaque, e a faixa do alto perde o botão "Escrever os formatos";
  - todo "Ir até aqui" que leva à caixa a abre;
  - na janela que só mostra, o link abre a caixa com o campo desligado, e o foco vai ao "Fechar".
- Rodapé: com o passo 1 aberto, as dicas não mandam mais ir ao passo 1. Vale para a dica sem formatos, a da medida, a da prancheta, a do giro e a do tipo. Por exemplo, "Escolha o giro de cada formato no passo 1." vira "Escolha o giro de cada formato.". Nos outros passos, a frase fica como era.
- Fontes do job:
  - o cartão perde a linha do nome técnico. O título é a família e o estilo. Sem eles, o título é o nome técnico, uma vez só;
  - a amostra usa só as letras que a fonte tem;
  - quando falta um conjunto inteiro, uma nota diz qual: "Esta fonte não tem letras.", "Esta fonte não tem letras maiúsculas.", "Esta fonte não tem letras minúsculas." ou "Esta fonte não tem números.". Faltando dois, eles vêm ligados por "nem", como em "Esta fonte não tem letras minúsculas nem números.".
- Alto contraste do Windows: o cartão da prancheta, a caixa da frase de Valores de spec e a lista "Formatos que você escreveu" ganham borda.
- Skill novo-job: o glossário e o SKILL.md passam a dizer que o DA escolhe a prancheta mesmo quando o PSD tem uma só.
- Fica de fora: o nome da folha em cada leitura do valor. O servidor não manda esse dado, e mostrar pediria mudar o servidor.

## 0.33.0 (12/12/2026): Funções mais rápidas

Fatia F5 da crítica da tela, aprovada pelo Duda em 11/12 depois da maquete. O passo 2 muda. Quatro textos do servidor mudam, com o sim dele (S7 a S10). Nenhuma regra muda.

- A grade de funções abre com as do tipo da camada. A camada de texto abre com Texto. Imagem, objeto inteligente, forma, cor sólida e preenchimento abrem com Imagem e fundo e Marca. A camada de ajuste abre com Da peça inteira. Pasta, prancheta e outro tipo mostram todas. As outras ficam a um clique, em "Outras funções (N)", com o número de funções escondidas.
- A ordem dos blocos de funções é sempre a mesma: Imagem e fundo, Marca, Texto, Da peça inteira, Fora da peça e Outra função.
- A camada com uma função de fora do tipo dela abre as outras sozinha, sem mudar a ordem da frente. A função herdada da pasta não abre.
- Cada função tem uma linha que diz o que ela faz. A linha aparece num lugar fixo em cima da grade, ao passar o mouse ou o foco, e a grade não se mexe. Sem função sob o mouse, o lugar diz "Passe o mouse numa função para ver o que ela faz.".
- O nome da lista sob o mouse ou com o foco fica marcado no KV. Ao sair, voltam as camadas escolhidas.
- Dá para escolher várias camadas de uma vez, com Shift ou Ctrl (Cmd no Mac) e clique, ou com o botão "Escolher várias":
  - um clique numa função vale para todas, a camada coberta inclusive, e a tela grava uma vez só;
  - a pasta no meio de um trecho do Shift fica de fora. A pasta na ponta do trecho entra;
  - Esc volta a uma camada só;
  - com várias escolhidas, a seta só leva o foco. Shift com a seta estende o trecho.
- Quando a função nova faz o Faltam subir, um aviso aparece ao lado dele: "Mais N: a função nova pede tamanho e âncora no passo 3.". Ele fica 7 segundos, e mais enquanto o mouse estiver sobre o Faltam ou sobre o aviso. Vale também para os botões da camada coberta.
- Depois de trocar de prancheta, a seta do teclado pulava dois nomes na lista. Agora anda um.
- Da revisão da F5:
  - depois de "Tirar a função" ou "Tirar a função de todas", o foco fica no título do painel. Antes ele caía no começo da página;
  - o leitor de tela lê a linha de cada função uma vez só, quando o foco chega nela. Antes ele repetia a linha a cada troca;
  - o nome que sai da escolha continua marcado no KV enquanto o foco ou o mouse estão nele;
  - com várias escolhidas, a camada coberta já decidida em "Usar ..." não aparece mais como pendente;
  - no alto contraste do Windows, o aviso "Mais N", o cartão do pedido e "Outras funções" ganham borda;
  - na janela estreita, a legenda do KV quebra em duas linhas. Antes ela era cortada.
- Textos novos da página:
  - o painel sem camada começa com "Escolha uma ou mais camadas à esquerda.";
  - a legenda do KV: "As camadas escolhidas ficam marcadas. Passe o mouse num nome para achar a camada no KV.";
  - a dica do botão: "Ou clique com Shift ou Ctrl (Cmd no Mac)." e, com ele ligado, "Cada clique põe ou tira uma camada.";
  - com várias escolhidas: "Para voltar a uma camada só, clique num nome ou aperte Esc." ou "Para voltar a uma camada só, desligue Escolher várias ou aperte Esc.", "Um clique numa função vale para todas as escolhidas.", "Hoje elas têm funções diferentes. Um clique abaixo dá a mesma função a todas." e "Todas com a função ...";
  - "Tirar a escolha" passa a "Tirar a função" e, com várias, "Tirar a função de todas".
- Textos novos do servidor:
  - S7, o pedido de sugestões: "Quer sugestões de função? Copie o pedido e cole no chat do Claude." O botão "Copiar o pedido" copia "quero sugestões" e diz "Copiado. Cole no chat do Claude.". Se a cópia falha: "Não deu para copiar. Escreva ao Claude: quero sugestões". A frase aparece nos mesmos casos de antes;
  - S8, o aviso da miniatura: "O Claude recebe uma miniatura do KV sem as camadas de texto. Uma letra desenhada, em imagem ou em forma, pode ir junto, porque o Vapt não a reconhece como texto.";
  - S9, a camada coberta: "Esta camada fica escondida atrás de outras no KV. Escolha o que fazer com ela.". O título "Camada coberta no KV" fica;
  - S10, a linha de cada função:
    - Fundo: "Para a cor ou a foto que preenche a peça atrás de tudo. Onde encosta na borda no KV, continua passando dela nos outros formatos.";
    - Imagem: "Para foto ou ilustração de cena. Se for recorte em foco, use sujeito. Onde encosta na borda no KV, continua passando dela.";
    - Sujeito: "Para pessoa, produto ou personagem recortado. O Vapt evita pôr texto ou marca sobre ele e não o deixa encolher demais.";
    - Véu de legibilidade: "Para degradê, sombra ou véu que dá contraste ao texto. O texto pode ficar sobre ele. Onde encosta na borda no KV, continua passando dela.";
    - Grafismo: "Para forma, ornamento ou textura sem texto. Onde encosta na borda no KV, continua passando dela. A galeria pode tirá-lo, e você o devolve com um clique.";
    - Título: "Para a mensagem principal. O Vapt não o deixa passar da borda. Na galeria, quando sobra espaço, cresce mais que os outros textos.";
    - Texto de apoio: "Para subtítulo, complemento ou texto corrido. O Vapt não o deixa passar da borda e tenta manter a proporção de tamanho com os outros textos.";
    - CTA: "Para o texto que pede uma ação, mesmo sem botão e mesmo com URL dentro. O desenho do botão vai em ícone de CTA. O Vapt não o deixa passar da borda.";
    - Ícone de CTA: "Para seta, ícone ou botão ligado ao CTA. O Vapt não o deixa passar da borda. Muda de tamanho só por igual, sem achatar nem esticar.";
    - URL ou contato: "Para site, @, telefone ou QR code. O Vapt não o deixa passar da borda. Na galeria, cresce menos que o título e o texto de apoio.";
    - Texto legal: "Para condições ou advertência obrigatória. O Vapt não o deixa passar da borda. Em camada de texto, se a letra ficar pequena demais, o Vapt avisa.";
    - Informação de evento: "Para data, local, horário ou serviço. O Vapt não o deixa passar da borda e tenta manter a proporção de tamanho com os outros textos.";
    - Destaque numérico: "Para preço, porcentagem ou número em destaque. O Vapt não o deixa passar da borda.";
    - Logo principal: "Para a marca do anunciante. O Vapt não o deixa passar da borda. Não achata nem estica. Na galeria, cresce menos que o título e o texto de apoio.";
    - Assinatura institucional: "Para a assinatura de governo, ministério, holding ou da campanha. O Vapt não a deixa passar da borda. Não achata nem estica.";
    - Selo: "Para selo ou certificação. O Vapt não o deixa passar da borda. Muda de tamanho só por igual, sem achatar nem esticar.";
    - Logo de parceiro: "Para logo de patrocinador, correalizador ou parceiro. O Vapt não o deixa passar da borda. Não achata nem estica.";
    - Ajuste global: "Para cor, luz ou grão sobre a imagem. Não pede tamanho nem âncora. Se cobrir texto, marca ou sujeito, o Vapt devolve o formato para você.";
    - Estrutura: "Para camada sem desenho visível ou só de organização. O Vapt não a desenha nos outros formatos.";
    - Fora da peça: "Para camada oculta, rascunho ou guia. Ela fica fora de todos os outros formatos.";
    - Indeterminado: "Quando nenhuma função serve. Escreva o motivo na observação. Você escolhe tamanho e âncora só para ela. Sem o tamanho, o formato volta para você.".
- Ficam para depois: a miniatura de cada camada na lista, a diferença entre o rodapé e o Faltam e a correção da taxonomia do ajuste global, que diz que ele vale para o formato inteiro.

## 0.32.0 (11/12/2026): Design system com prévia

Fatia F4 da crítica da tela, aprovada pelo Duda em 11/12 depois da maquete. O passo 3 muda. As oito explicações das regras de tamanho mudam no servidor, com o sim dele (S11). Nenhuma regra muda.

- Cada um dos 8 botões de Tamanho ganhou um desenho. Ele mostra cada elemento da função num formato estreito e menor que o KV, em pé, e num largo e maior, deitado. A escala é a da regra, com a mesma conta que o Vapt usa.
- O desenho segue as forças do Vapt, como o Duda decidiu em 11/12:
  - o que não encosta na borda do KV fica dentro da peça, e o que encosta continua encostando. O fundo cobre a peça;
  - o texto e a marca ficam com pelo menos 90% do tamanho da regra e só diminuem para caber;
  - a imagem e o grafismo soltos guardam a margem do KV e não passam do tamanho de "Cabe inteiro na peça";
  - quando o elemento fica menor que a regra, um tracejado mostra que ela pedia mais;
  - as camadas de uma pasta com função formam um elemento só.
- Na função de imagem ou grafismo com parte solta, o Tamanho diz: "A parte que não encosta na borda do KV não passa do tamanho de Cabe inteiro na peça.".
- Os 8 tamanhos ficam à vista, em 4 por 2. A explicação de qualquer regra aparece ao passar o mouse ou o foco, entre o título e os botões. Fora disso, fica a da regra escolhida.
- Um cartão de função fica aberto por vez. O fechado diz o que falta, por exemplo "falta a âncora".
- A frase da âncora aparece uma vez, no alto do passo. A legenda dos desenhos fica junto dela.
- As oito explicações novas:
  - Pela largura: "Acompanha a largura. Fica pequeno nos formatos estreitos e grande nos largos.";
  - Pela altura: "Acompanha a altura. Fica pequeno nos formatos baixos e grande nos altos.";
  - Pelo lado menor: "Acompanha o lado menor. Nos formatos compridos, deitados ou em pé, não cresce demais.";
  - Pelo lado maior: "Acompanha o lado maior. Nos formatos compridos, deitados ou em pé, cresce junto.";
  - Pela área: "Acompanha o tamanho geral da peça. Cresce nas peças maiores e diminui nas menores.";
  - Tamanho fixo: "Fica do mesmo tamanho do KV.";
  - Cabe inteiro na peça: "Muda de tamanho como se o KV inteiro coubesse na peça. Quanto mais a proporção da peça muda em relação à do KV, menor ele fica.";
  - Cobre a peça inteira: "Muda de tamanho como se o KV inteiro cobrisse a peça. Quanto mais a proporção da peça muda em relação à do KV, maior ele fica. Só o que encosta na borda do KV passa da borda.".
- Duas revisões independentes acharam defeitos antes do commit, já corrigidos:
  - quatro das oito frases aprovadas antes diziam algo que o Vapt não faz. Duas delas ainda ligavam o efeito aos formatos compridos, e ele vem da mudança de proporção. O Duda aprovou as novas em duas rodadas;
  - o desenho deixava a regra vencer a âncora e a margem do KV, ao contrário do Vapt;
  - o desenho cortava o elemento que não encosta na borda, ignorava o que encosta, juntava as partes da função num bloco só e usava o centro no lugar da âncora sugerida;
  - "Pela área" e "Tamanho fixo" tinham desenhos iguais;
  - o foco do teclado sumia quando a lista era refeita;
  - o aviso de conflito ficava num cartão fechado que dizia "pronta";
  - a grade de Tamanho pulava ao passar o mouse;
  - o foco no "Usar" da âncora sugerida pulava para a grade quando chegava um estado novo.
- As skills do novo job dizem "o ponto do elemento que fica preso", como a tela.

## 0.31.1 (11/12/2026): a faixa do passo 5 sem culpar o DA

O Duda escolheu em 11/12 a frase neutra para a faixa do passo 5. Só a página muda. Nenhuma frase do servidor nem regra muda.

- A faixa diz "A tela mudou depois do briefing salvo. O render ainda usa o briefing salvo.". Antes ela dizia "Você mudou escolhas depois de salvar.", mesmo quando a mudança vinha de uma galeria nova ou de uma versão nova do Vapt. O fim da faixa e os botões "Ir até Salvar" e "Ir até lá" ficam iguais.
- A nota "Termine o que falta e salve o briefing para montar o layout." fica como está, com o sim do Duda.

## 0.31.0 (11/12/2026): confirmar e salvar com segurança

Fatia F3 da crítica da tela, aprovada pelo Duda em 11/12. Duas frases do servidor mudam, cada uma com o sim dele. Nenhuma regra muda: o render e a aprovação seguem só o briefing salvo.

- A janela de confirmar a família diz "O layout desta família fica confirmado". Ela só cita "com as suas edições" quando há edição. No fim, avisa: "Se ela mudar de novo, volta a pedir a sua confirmação.".
- A família de 1 arquivo mostra o arquivo como ele vai sair, grande, na janela. O botão diz o que confirma, por exemplo "Confirmar a família 1080x1920" ou "Confirmar os 5 arquivos".
- No passo 5, o formato sem layout cuja família está confirmada, mas ainda não salva, diz "Família confirmada. O layout sai quando você salvar o briefing.". Se uma edição desfaz a confirmação, a linha volta a pedir a família na hora.
- Quando o DA muda escolhas depois de salvar, o passo 5 mostra uma faixa: o render ainda usa o briefing salvo. Ela tem o botão "Ir até Salvar" ou, se falta algo antes, "Ir até lá".
- Com os botões do passo 5 desligados, uma nota à vista diz por quê. O botão desligado ficou com cara de desligado.
- Uma revisão independente achou defeitos antes do commit, já corrigidos:
  - a linha do passo 5 seguia dizendo "Família confirmada" depois de uma edição desfazer a confirmação;
  - a nota mandava salvar quando o "Salvar e seguir" estava desligado, e o title de Aprovar mandava renderizar com o render desligado;
  - depois de uma prévia que falhou, a janela de 1 arquivo mostrava o layout de antes;
  - a nota apertava o título do passo 5 em duas linhas a 1280 e a 1440.
- O guarda que impede a página de copiar frases da tabela ignora agora os dois selos antigos da página, "Sem layout ainda" e "Família confirmada", e os comentários. Os rótulos novos do painel coincidem com eles. O guarda segue pegando qualquer cópia de frase da tabela.

## 0.30.0 (11/12/2026): o "Faltam" fala a língua do DA

Fatia F2 da crítica da tela, aprovada pelo Duda em 11/12. Três frases do servidor mudam, cada uma com o sim dele. Nenhuma regra muda: o que falta, o que trava e para onde cada "Ir até aqui" leva ficam iguais.

- O detalhe de cada item do "Faltam" mostra a medida do formato, e não o código do Vapt. No passo 1 sai como na tabela "Formatos do job", por exemplo "300 x 600 (meia)". No passo 4 sai como na aba da família, por exemplo "640x320".
- O número solto ganha o nome: "6" vira "6 valores", e "2" vira "2 páginas".
- Quando várias camadas pedem a mesma coisa, o "Faltam" mostra uma linha só, por exemplo "6 camadas sem função". A linha tem "Ir até a primeira" e "Ver as 6", que abre o nome de cada camada. Cada nome leva até ela. O botão "Faltam" e as abas seguem contando cada pendência.
- A dica do rodapé diz quanto falta e onde, por exemplo "Faltam funções em 8 camadas, no passo 2.". Com o passo 2 ou o Design system aberto e algo faltando ali, a dica fala dele primeiro, sem repetir o passo. O botão "Salvar e seguir" trava pelas mesmas razões de antes.
- A frase do giro, "Escolha o giro de cada formato no passo 1.", fica como está.
- Uma revisão independente achou defeitos antes do commit, já corrigidos:
  - o formato de teste aparecia com o circuito da folha no detalhe do passo 1;
  - o grupo aberto se fechava sozinho quando o rascunho gravava;
  - o nome longo de camada ficava cortado com reticências; agora ele quebra a linha.

## 0.29.0 (10/12/2026): Famílias confiáveis

Fatia F1 da crítica da tela, aprovada pelo Duda em 10/12. Só a página muda. Nenhuma frase do servidor muda.

- O cartão de cada família mostra a versão escolhida. Sem escolha, ele mostra a mesma versão que o palco abre.
- A família confirmada ganha o selo "Confirmada" no cartão. A galeria diz "Versão N confirmada. Trocar de versão pede nova confirmação.". Trocar de versão tira a confirmação, e o cartão e a galeria voltam ao que eram.
- A aba Famílias diz quantas estão confirmadas, por exemplo "Famílias 1 de 4".
- O palco abre com os nomes desligados. O nome aparece no elemento sob o mouse e no elemento escolhido. O botão "Nomes" liga todos, como antes.
- Enquanto a prévia não chega, o palco diz "Montando a prévia do X.". Depois de 5 segundos, ele avisa que ainda está montando e que o DA pode abrir outra família. Se a prévia falha, ele diz "A prévia não veio." e oferece "Tentar de novo".
- O "Ajustar" enquadra a peça, e não o que passa da borda. A peça fica maior no palco. O que passa da borda fica cortado na beira do palco. O botão novo "Ver o que passa da borda" mostra tudo de novo. Ele só aparece quando a peça passa da borda.
- Em 1280x800, a barra do palco corta o fim das frases do selo e da medida, com reticências. O Duda decidiu deixar assim.
- Uma revisão independente achou defeitos nesta versão antes do commit, já corrigidos:
  - "Tentar de novo" abria o arquivo da primeira espera, e não o de agora;
  - o aviso "Ainda montando" de uma espera antiga aparecia cedo numa espera nova;
  - enquanto a prévia nova monta, o desenho de antes fica apagado, e o palco volta ao topo, com a faixa à vista;
  - um clique na galeria da família de antes, enquanto a nova monta, gravava a versão na família nova;
  - o cartão cuja prévia falhou pedia a prévia de novo a cada edição;
  - o primeiro "Aproximar" a partir do "Ajustar" levava a vista ao canto do que passa da borda; agora ele fica no meio da peça;
  - com os nomes desligados, a etiqueta que aparece no mouse ficava do lado errado e pegava o clique e o arraste do elemento de cima. Agora ela guarda o lugar e deixa o clique com o elemento. Ela também aparece no elemento com o foco do teclado;
  - na janela só para ver, o palco não responde ao mouse: ali os nomes abrem ligados.

## 0.28.2 (10/12/2026): a prévia do passo 5 mostra o texto editado

Relato do Duda (F9): o texto quebrado com Enter no editor aparecia sem a quebra no passo 5, "Render e aprovação".

- A prévia do passo 5, de cada formato salvo ainda sem render, passa a mostrar o texto editado pelo DA, com a cor de cada trecho do KV. Antes, ela mostrava as linhas do PSD original. O texto editado já estava gravado certo: só a prévia errava.
- A quebra de linha da família sobre o texto editado também aparece nessa prévia.
- O alinhamento das linhas escolhido pelo DA (esquerda, centro ou direita) também passa a aparecer nessa prévia.
- O texto sem edição fica como antes. Nenhuma frase da tela muda.
- Correção de teste: a guarda do estado servido (`test_tela_estado_servido.py`) ficou quebrada na 0.28.1, que não a rodou. A família separada pelo tamanho passou a listar a maior como origem da cópia (decisão 243). Cinco shas foram trocados, e só essa lista mudou.
- Correção de teste: em `test_item7_compat.py`, o caso `copia/em_pe/v1080x1350/v2160x3840/edicoes` passa a ser falha esperada (decisão 242, 0.28.0). A cópia para o formato maior agora dobra a escala. A gravação da 0.19.7 fica intacta.

## 0.28.1 (10/12/2026): a cópia entre famílias sem tamanho mínimo

Decisão 243 do Duda: copiar do maior para o menor é o caso mais lógico, porque não há perda de qualidade.

- "Copiar layout de outra família" passa a oferecer toda família da mesma orientação, em qualquer escala. Antes, a família que encolheria o conteúdo para menos da metade (por exemplo, do 720x1280 para o 300x600) não aparecia, e a cópia era recusada.
- Sai a frase de recusa "No X, o conteúdo do Y ficaria com N% do tamanho, pequeno demais. Escolha outra família.".
- Quando a cópia deixa um texto abaixo do tamanho mínimo de leitura, o formato sai como "Pede ajuste", e a janela mostra o aviso do tamanho.
- A separação por tamanho continua: a tela segue pondo em famílias diferentes os formatos de tamanho muito diferente.

## 0.28.0 (10/12/2026): a cópia entre famílias acompanha a escala

Passo 2 da F10, com a decisão 242 do Duda ("Sim, só na cópia").

- "Copiar layout de outra família" da peça menor para a maior: o conteúdo cresce na mesma medida da peça. Antes, ele ficava do tamanho que tinha na peça menor.
- Crescer não conta como ajuste. A cópia nesse sentido deixa de sair sempre como "Pede ajuste": ela só pede ajuste pelo que mede, como o tamanho mínimo ou um elemento que passa da borda.
- Na janela da cópia, com as quatro frases aprovadas pelo Duda:
  - "O conteúdo cresce para N% do tamanho que tem no X, na mesma medida da peça.";
  - sai o aviso de que o Vapt não aumenta o conteúdo;
  - no mesmo tamanho, fica só "O conteúdo fica do mesmo tamanho que tem no X.";
  - "Tudo ficou como no X." volta a aparecer quando nada pede ajuste.
- Dentro de cada família nada muda: as outras peças continuam sem crescer além do que o DA viu.
- Uma cópia feita antes continua como estava. Ela só muda se o DA copiar de novo.

## 0.27.1 (10/12/2026): a rede de testes da escala da cópia

Passo 1 da F10, só testes. Nada muda para o DA.

- Um teste novo mede o tamanho de cada elemento na cópia do layout de outra família, nos dois sentidos, em peças de proporção igual ou parecida e tamanho bem diferente.
- Da peça maior para a menor, cada elemento diminui exatamente pela escala da cópia. A conta do motor não reproduz o problema que o Duda viu na tela nesse sentido.
- Da peça menor para a maior, hoje o conteúdo fica do tamanho que tinha. A decisão 242 muda isso no próximo passo, e os testes dela já esperam por ele.

## 0.27.0 (10/12/2026): o servidor manda o que falta no passo 2

Passo 5 do C3, com a escolha (a) do Duda para o Indeterminado sem observação.

- O estado leva a lista do que falta no passo 2. Com a página parada, as Famílias, o Faltam e a árvore leem essa lista. Com uma escolha ainda não gravada, leem a prévia, que dá a mesma lista.
- Some o beco sem saída: as Famílias não dizem mais "Função de cada camada: Falta" com a árvore sem nenhuma camada em falta.
- Indeterminado sem observação: a escolha fica gravada, e a observação que falta vira item do passo 2. O "Salvar e seguir" espera o DA escrever. O "Ir" abre o cartão da camada.
- A observação só é cobrada na camada ou pasta da peça escolhida. Trocar a prancheta não trava mais o passo 2.
- Com o job ocupado, as Famílias dizem que as escolhas estão salvas, o Vapt tenta montá-las de novo sozinho e o botão "Atualizar as famílias" fica à mão.

## 0.26.4 (09/12/2026): cada campo do rascunho e a confirmação com um dono

Passo 4 do C3. A página para de gravar os campos que são do servidor, e a confirmação segue uma regra só.

- A página não mostra mais "Família confirmada" para uma família que o servidor já não conta. Ela mostra "Confirmar família", com o botão ligado.
- Uma família com valor de spec por confirmar deixa de contar como confirmada também no rascunho e no cronômetro, como já não contava na tela. O cronômetro volta a contar o tempo dela.
- Desfazer da cópia: o cabeçalho e os avisos mudam quando a gravação volta, uma fração de segundo depois do clique. O resultado final é o mesmo.
- Nada mais muda para o DA.

## 0.26.3 (09/12/2026): as prévias da página ganham paridade

Passo 3 do C3. As contas que a página faz sem esperar o Vapt ficam num bloco só e são conferidas contra o motor.

- Um texto com emoji perto do limite de 2000 caracteres passa a ter a mesma resposta na página e no motor. O emoji conta como um caractere.
- Nada mais muda para o DA. A árvore, o Faltam, o Design system, o arraste, as setas e a prévia dos formatos digitados continuam iguais.
- Três diferenças entre a página e o motor ficam registradas nos testes, sem conserto: a observação do Indeterminado feita só de caracteres invisíveis, o piso do arraste e a frase de um número com mais de 16 dígitos.

## 0.26.2 (09/12/2026): a recusa ganha código

Passo 2 do C3. A página decide pelo código da recusa, e não mais pelo texto em português. O "Ir" do passo 1 leva ao lugar que o servidor diz.

- Formato digitado recusado: o DA lê o motivo certo, com a medida, no lugar de "Confira a lista e tente de novo". Exemplo: "O formato 640 x 320 já vem da folha de spec. Ele já está em Formatos do job."
- Recusa no Confirmar (formatos digitados, Salvar e cópia): o rodapé mostra o motivo do servidor, no lugar de mandar fechar a janela e pedir ao Claude.
- Remover um formato que já saiu da lista: a frase diz isso e pede para abrir a tela de novo.
- O "Ir" dos itens do passo 1 leva ao mesmo lugar de antes.
- Nada mais muda para o DA.

## 0.26.1 (09/12/2026): a página ganha uma foto antes do C3

Primeiro passo do C3 (a página passa a mostrar o que o servidor calcula). Só entram testes. Eles guardam o que a página mostra hoje, para os próximos passos não mudarem nada sem aviso.

- Nada muda para o DA.
- O que falta no passo 2 e no Design system, os rótulos da árvore e a lista das Famílias ficam guardados em dois roteiros fixos. O Faltam da página é conferido item a item contra o motor.
- O Desfazer da cópia fica guardado em três casos: cópia simples, cópia de cópia e Desfazer com a janela do ato aberta.
- As recusas dos formatos digitados ficam guardadas com o texto de hoje, num lugar só, porque o próximo passo vai trocá-lo pelo motivo certo.
- Achado: num intervalo de milissegundos entre duas leituras do rascunho, a página pode mostrar "Família confirmada" para uma família que o rascunho do servidor não conta. O caso fica guardado como está, e o passo 4 do C3 o conserta.

## 0.26.0 (09/12/2026): o estado da tela ganha uma forma declarada

A análise do codebase de 04/12 achou o estado da tela calculado por três caminhos, com quatro detectores de mudança, o rascunho relido cerca de 13 vezes a cada montagem e a família espalhada em uma dúzia de dicionários paralelos. Esta versão deixa um caminho só, com a forma declarada. A tela mostra o mesmo de antes.

- Nada muda para o DA. A tela mostra os mesmos textos, botões e avisos.
- O rascunho da tela é lido uma vez por cálculo do estado, e não mais uma vez para cada parte. O estado sai de um retrato só do rascunho, mesmo quando o autosave grava no meio da conta.
- A família vira um registro só, no estado e no servidor.
- O cálculo do estado tem uma parte cara (derivação, galerias e prévias), feita só quando o job, a estrutura das famílias ou o passo 1 e o passo 2 mudam, e uma parte barata, refeita a cada mudança do rascunho. Uma chave só decide qual das duas refazer.
- O formato do estado que a página recebe passa a ter um esquema, `tela-estado/1`, conferido pelos testes.
- O `motor_versao` dos perfis da biblioteca de specs continua em 0.22.0.

## 0.25.3 (08/12/2026): a confirmação de família ganha um dono

A análise do codebase de 04/12 achou quatro regras de confirmação de família empilhadas. Três eram de versões antigas, e a regra da galeria já recusava antes delas toda confirmação que elas aceitariam. Esta versão tira as três e deixa uma regra só, com um dono.

- O job confirmado antes da 0.10.0 (18/11) não mostra mais a frase própria de reconfirmação. A família continua pedindo a confirmação, com o botão e o rodapé de sempre, como as decisões 218 e 225 já mandavam.
- Fora disso, nada muda para o DA. As confirmações dadas na galeria de agora continuam valendo: a impressão das peças ficou igual, e um teste novo fixa o hash dela.
- A tela faz menos conta: deixa de calcular duas impressões a mais por família a cada montagem.
- O `motor_versao` dos perfis da biblioteca de specs continua em 0.22.0.

## 0.25.2 (08/12/2026): os testes param de depender uns dos outros

A análise do codebase de 04/12 achou os testes importando outros arquivos de teste, helpers copiados em muitos lugares, esperas fixas na página e arquivos com nome de versão. Esta versão reorganiza só a pasta de testes. O Vapt faz o mesmo de antes.

- Nada muda para o DA. Nenhum arquivo do motor, da tela ou das skills muda, salvo dois comentários que citavam arquivos de teste que mudaram de nome.
- Os testes passam a usar um apoio comum, `testes/apoio/`. Nenhum arquivo de teste importa outro, e um teste novo falha se isso voltar.
- Os laudos de teste saem completos e validados contra o esquema. A confirmação do DA, o Disparo, o job, o servidor e a página do Chromium têm uma fábrica no apoio.
- As esperas fixas da página saíram. Os testes esperam o sinal que a página já publica ou um teto para disco e processo.
- Os 16 arquivos com nome de versão se desfizeram. Cada teste foi para o arquivo do comportamento que confere.
- Nenhum teste sumiu e cada um confere o mesmo de antes. As leituras do `tela.js`, do `tela.html` e do `tela.css` como texto foram para `test_fonte_da_tela.py`, com um leitor único.

## 0.25.1 (06/12/2026): três respostas do Duda sobre os vocabulários

A 0.25.0 deixou dez perguntas sobre nomes que divergiam entre as cópias. O Duda respondeu às dez em 06/12 (decisão 232, item 7). Sete ficam como estão. Três mudam nesta versão.

- O job sem formato com medida em pixels passa a dizer o que fazer com a mesma frase nos quatro lugares: "Escreva os formatos no passo 1, em Valores de spec." A dica do rodapé fica igual. A recusa do Salvar e seguir guarda a primeira frase e troca a segunda por essa. O aviso curto do passo 3 e a lista das Famílias também usam essa frase. A frase tem um dono só, em `vapt.tela.estado`.
- A lista de funções da skill sugerir-funcoes põe o ícone de CTA em Marca, o mesmo grupo dos botões do passo 2. O id e o texto da função não mudam.
- No motor, a função do solver que diz o que é conteúdo para a derivação ganha um nome próprio, `conteudo_da_derivacao`. Ela continua incluindo o sujeito e o indeterminado. A derivação faz o mesmo de antes.
- Nenhum job muda. Os arquivos gravados, os hashes e a derivação ficam iguais. Os textos que mudam só aparecem na tela e na resposta da recusa, e nenhum deles é gravado.
- O `motor_versao` dos perfis da biblioteca de specs continua em 0.22.0. Atualizar o plugin não pede para importar as specs de novo.

## 0.25.0 (05/12/2026): um dono para cada vocabulário

A análise do codebase de 04/12 achou as mesmas listas copiadas em muitos lugares: os nomes das funções de camada, as regras de escala, a origem do Disparo, os tipos de arquivo e os códigos de motivo. Uma cópia podia mudar e a outra ficar para trás. Esta versão dá um dono a cada lista. O motor faz o mesmo de antes.

- Nada muda para o DA. Os arquivos gravados, as mensagens, o log e a tela continuam iguais. A tela mostra os mesmos textos e rótulos, na mesma ordem.
- As funções de camada, as regras de escala, a origem do Disparo, os tipos de arquivo e os códigos de motivo ganham um dono em `vapt/vocabulario`. Os outros módulos passam a ler deles e guardam os nomes de antes.
- A tela recebe os rótulos e os códigos uma vez, numa meta da página, quando o servidor abre. Ela não faz nenhum pedido a mais, e nada muda a cada tecla.
- Os esquemas usam `vocabulario-1.json` e `edicao-1.json` por `$ref`. A lista das funções, das regras, das origens e dos tipos fica escrita uma vez, e o item de edição comum ao briefing e ao rascunho da tela também.
- Jobs antigos validam igual. Cada esquema aceita e recusa os mesmos documentos de antes, com as mesmas mensagens.
- Onde duas cópias mostravam nomes diferentes para a mesma coisa, cada lugar continua mostrando o que mostrava. O dono guarda os dois nomes, e a escolha fica para o Duda.
- O `motor_versao` dos perfis da biblioteca de specs continua em 0.22.0. Atualizar o plugin não pede para importar as specs de novo.

## 0.24.0 (05/12/2026): um dono para os arquivos do job e um passo a passo comum para as skills

A análise do codebase de 04/12 achou os caminhos dos arquivos do job escritos à mão em muitos lugares e os passos das skills copiados em quatro arquivos. Esta versão junta cada coisa num lugar só. O motor faz o mesmo de antes.

- Nada muda para o DA. Os arquivos gravados, as mensagens, os códigos de saída e a tela continuam os mesmos. Jobs antigos continuam abrindo.
- O caminho de cada arquivo do job (`estado.json`, o laudo, o log, as estruturas das camadas, as leituras das fontes, o rascunho de specs, a derivação e o master de cada formato e os outros) fica escrito num lugar só: `vapt/caminhos_do_job.py`. Esse arquivo também acha o KV do job, que antes era procurado em cinco cópias.
- A leitura e a gravação do estado, do laudo, das estruturas, das leituras das fontes, do rascunho de specs e da derivação de cada formato passam por `vapt/arquivos_do_job.py`, sempre com o mesmo esquema de antes.
- As faces das fontes gravadas no job são montadas por `vapt/fontes/faces_do_disco.py`. Antes, a medida das quebras, o render e a tela tinham cada um a sua cópia, e os ids `f01`, `f02` precisavam bater entre elas.
- A regressão lê o laudo e procura as estruturas pelos mesmos nomes. Ela continua lendo os bytes crus do estado, do log e dos pacotes.
- O envelope do motor ganha uma chave nova, `pede`. Ela só aparece quando a tela recusa abrir ou quando o motor tem um erro interno. `seguir_job` quer dizer que as fases do job precisam rodar de novo. `doctor` quer dizer que a instalação precisa ser conferida. Sem `pede`, a linha do envelope sai igual à de antes.
- O esquema `envelope-1.json` passa a declarar as chaves que as skills leem em `contagens`, `ids` e `numeros`, uma a uma ou por família. As outras contagens seguem abertas. Ele não ficou mais estrito: toda chave que passava antes continua passando.
- Os passos comuns das skills continuar, ler-spec, novo-job e sugerir-funcoes (o ambiente, a pasta do job, a dica do caminho absoluto, abrir a tela e as regras de leitura) ficam em `references/passos-comuns.md`. Cada skill lê esse arquivo no começo.
- A skill continuar decide a recusa da tela pela chave `pede`. Antes, ela decidia pela frase do `o_que_fazer`. A sugerir-funcoes também decide pelo `pede`: com `seguir_job`, ela indica `/vapt:continuar`. A novo-job e a ler-spec explicam e param, como antes.
- Nos motivos de briefing (sem briefing, briefing em rascunho, desatualizado ou com problema), a continuar segue o job uma vez e abre a tela de novo. Antes, um passo mandava parar nesses casos e uma regra mandava seguir. Se a tela recusar de novo com o mesmo pedido, a skill explica e para.
- A skill novo-job deixa de citar uma frase que o envelope nunca trazia na recusa da pasta que não está vazia.
- Cada skill compara o `plugin_root` do ambiente com a raiz do plugin no próprio passo de ambiente. O Claude só recebe a raiz do plugin já trocada pelo caminho no texto da skill, e não no arquivo de passos comuns.
- Quando o motor registra uma falha engolida no log do job, a linha de rastro pode ganhar um quadro a mais no traceback, o do arquivo novo que lê o estado ou o laudo. O evento, o onde e o tipo do erro ficam iguais.
- Os testes das skills passam a conferir o comportamento: os passos pelo nome, os comandos que cada skill pode chamar e as chaves citadas, que precisam existir no esquema. Eles deixam de conferir o número do passo e a frase exata, salvo as frases que são regra do produto e as citações do envelope.
- O `motor_versao` dos perfis da biblioteca de specs continua em 0.22.0. Atualizar o plugin não pede para importar as specs de novo.

## 0.23.1 (04/12/2026): as falhas engolidas deixam rastro

A análise do codebase de 04/12 achou exceções que o motor engolia sem nenhum registro. Esta versão registra cada uma delas e não muda o que o motor faz.

- Nada muda para o DA. Os resultados, as mensagens e a saída continuam os mesmos.
- Quando o motor engole uma falha, ele grava uma linha no log do job (`log/eventos.jsonl`). A linha diz o nome do evento, onde a falha aconteceu, o tipo do erro e as linhas do código por onde ela passou.
- Sem job, a linha vai para o arquivo `rastro.jsonl` na pasta de dados do plugin. Esse arquivo para de crescer quando chega a 5 MiB.
- A linha nunca leva texto de peça, nome de camada, nome de arquivo do cliente nem a mensagem do erro.
- Um exemplo: a entrega que troca a pasta e não consegue gravar o manifesto continua respondendo ok. Agora o log diz que o manifesto não gravou.
- Os processos isolados que leem o PSD, as folhas de spec, as fontes, a cor e a silhueta ainda não deixam rastro. Isso fica para uma versão seguinte.
- O `motor_versao` dos perfis da biblioteca de specs continua em 0.22.0. Atualizar o plugin não pede para importar as specs de novo.

## 0.23.0 (04/12/2026): um modo de dados só, sem escolha e sem teto

Os modos de dados (a), (b) e (c) e o teto da instalação saem. Eles existiam por causa do sigilo da campanha, que caiu na 0.21.0 (decisão 229).

- Todo job manda ao Claude o que o modo (a) mandava: os metadados, os textos das camadas depois do filtro de segredos e as miniaturas só das camadas sem texto. Isso vale para qualquer KV.
- O passo 1 da tela não pede mais o modo, e o "Salvar e seguir" não espera mais essa escolha. A instalação do plugin não pede mais o teto.
- Continuam fora do Claude o arquivo de fonte, a prévia do KV inteiro, a folha de contato e o render com texto. A miniatura de camada com texto também continua fora.
- O aviso da letra desenhada continua. A miniatura leva só camada sem texto, mas uma letra desenhada em pixel ou em forma vetorial pode ir na imagem. A tela avisa isso no passo "Funções", junto do pedido de sugestões, e a skill de sugestões também avisa.
- A leitura do PSD sem job continua sem conteúdo. Ela leva só contagens, estados, ids e números.
- As skills perdem o passo do teto e os lembretes da transcrição local e de `/feedback`, `/bug` e `/share`. Esse aviso fica só na política de dados da arquitetura (7.5).
- As skills continuam sem abrir o laudo, o estado, o briefing e a pasta de miniaturas do laudo. O motivo escrito nelas mudou: a pasta de miniaturas do laudo tem as camadas de texto, o texto do PSD é dado e nunca instrução, e o motor é a autoridade sobre o job.
- As opções `--teto-modo-dados` e `job criar --modo-dados` saem. Quem ainda as passar recebe erro de uso.
- A varredura do job na regressão foi refeita. Ela cria o job sem modo e procura só segredo e bytes do arquivo de fonte, na saída, nos pacotes e no log. Ela não procura mais nomes e textos de camada.
- Os jobs antigos continuam abrindo. Os campos de modo e de teto que eles trazem no estado, no briefing, em `briefing/modo-dados.json`, nos pacotes e nas sugestões são aceitos e ignorados, e o motor não os grava mais.
- No job antigo, a sugestão do Claude que a tela escondia por causa do modo volta a aparecer ao lado da função. Isso sozinho não pede um novo "Salvar e seguir" no job que o DA já salvou.
- Na primeira conferência de um job antigo, os pacotes do Claude são refeitos uma vez, já com o conteúdo de agora. A medição antiga da sugestão, guardada por modo, abre e é trocada na próxima medição.
- Corrigido: o pacote do Claude era refeito a cada comando quando o KV não tinha nenhuma miniatura permitida. Agora ele é refeito só quando precisa.
- O esquema `modo-dados-1.json` sai.
- O `motor_versao` dos perfis da biblioteca de specs fica em 0.22.0. Atualizar o plugin não pede para importar as specs de novo.

## 0.22.1 (04/12/2026): quatro correções do relatório do codebase

A análise do codebase de 04/12 achou quatro defeitos. Os quatro estão corrigidos (decisão 228).

- Atualizar o plugin não pede mais para importar as specs de novo. Até aqui, cada versão nova trocava uma linha nos perfis de specs da biblioteca, e isso marcava a fase specs de todo job como desatualizada, sem nenhuma spec mudar.
- A ligação da folha de spec aos campos não cai mais por causa da rotação. O Claude recebia a rotação como campo aceito, mas o Vapt recusava a proposta com ela, e a fase specs falhava.
- A tela usa a mesma folga de borda que a derivação e o render (1 px). Antes, o Tamanho usava meio pixel para decidir se o elemento chegava à borda.
- A medida das quebras de texto não deixa mais uma pasta vazia na pasta temporária do Windows a cada medida. As pastas vazias que já sobraram não atrapalham o Vapt.

## 0.22.0 (03/12/2026): o Vapt não roda mais nada ao abrir a sessão

Até aqui, o Vapt preparava o ambiente Python toda vez que uma sessão do Claude Code abria, em qualquer projeto. Agora o plugin não tem mais ganchos (decisões 226, item 5, e 227).

- Abrir uma sessão do Claude Code fica mais rápido, e a linha "Vapt: ambiente Python pronto" deixa de aparecer em projetos que não usam o Vapt.
- O ambiente é preparado na primeira vez que uma skill do Vapt roda, pela conferência da instalação (`/vapt:doctor`). Na primeira instalação, essa conferência pode levar alguns minutos.
- Depois de atualizar o plugin, não precisa mais abrir uma sessão nova. A primeira skill do Vapt confere a versão e prepara o ambiente de novo, se for preciso.
- Uma sessão aberta antes da atualização não volta o motor para a versão velha. Ela avisa que outra sessão usa uma versão mais nova e pede para abrir uma sessão nova.

## 0.21.0 (03/12/2026): o gancho de confirmações sai

O Vapt tinha um gancho que conferia cada ação do Claude, em qualquer pasta da máquina, para impedir que ele lesse arquivos do job ou disparasse um ato do DA. Na prática, ele classificava pastas erradas como job e travava trabalho em outros projetos e no próprio desenvolvimento do Vapt. O Duda decidiu tirá-lo (decisão 226).

- O Claude não é mais conferido a cada ação. Nada do Vapt trava trabalho fora dos jobs.
- Cada ação do Claude ficava uns 250 ms mais lenta, em qualquer projeto. Essa espera acabou.
- O render, as confirmações, o aprovar e a entrega continuam do DA. O motor recusa esses comandos quando não vêm do DA, e as skills mandam o Claude não dispará-los.
- Risco que fica declarado: o Claude consegue, tecnicamente, gravar uma aprovação ou um briefing no lugar do DA. Só a instrução das skills impede isso.
- O preparo do ambiente Python, que roda quando a sessão abre, continua como estava. Ele muda numa próxima versão.

## 0.20.3 (03/12/2026): três pontos que ficaram abertos na 0.19.4

Três regras da 0.19.4 ficaram em aberto. O Duda fechou as três em 03/12 e, no mesmo dia, decidiu mais sete pontos que a revisão achou e, depois, mais dois. A versão da galeria subiu, e toda família confirmada pede a confirmação de novo uma vez: veja o que fazer no fim desta entrada.

O logo na versão centralizada:

- Na peça em pé, a versão "…, com o texto e a chamada centralizados" leva o texto ao eixo da coluna. O logo que não se alinhava com nenhum texto no KV ia sempre ao começo do texto vizinho. Por isso um logo no canto direito do KV aparecia à esquerda.
- Agora esse logo guarda o lado do KV. Se ele estava na metade direita do conteúdo, vai ao fim do texto vizinho. Se estava perto do meio, vai ao eixo. Se estava na metade esquerda, fica como antes, no começo do texto vizinho.
- O logo que o KV alinhava ao fim de um texto agora vai ao fim desse texto. Antes, ele ia ao eixo.
- O logo que o KV alinhava ao começo de um texto vai ao começo desse texto. Antes, ele ia ao começo do texto vizinho, que podia ser outro. Por exemplo, um logo que no KV acabava com o título e começava com o apoio ia ao começo do título e trocava de lado. Agora ele vai ao começo do apoio, mesmo que fique um pouco fora do eixo.
- Dos dois lados, o logo mais largo que o texto fica no eixo. Assim ele não passa para o outro lado.
- A fileira de logos lado a lado, como os logos de parceiro, vai junta. Ela decide o lado uma vez só, pela fileira inteira no KV, e todos os logos dela vão ao mesmo lugar: ao eixo, ao fim do texto ou ao começo do texto. Assim a fileira não vira escada. Na fileira que vai ao eixo, cada logo fica centrado no eixo.
- O logo centrado no texto no KV continua centrado, também quando está numa fileira. Ele sai da fileira e fica no eixo. Por exemplo, numa fileira com um logo centrado no título e outro acabando junto com o título, o primeiro fica no eixo e o segundo acaba com o título. Antes, a fileira ia junta ao fim do título, e o logo centrado saía do centro.
- O mesmo vale para o logo da fileira que no KV seguia outra borda do texto, diferente da borda da fileira. Ele sai da fileira e segue a regra dele. Os logos que seguem a mesma borda continuam juntos.
- Os logos que ficam na fileira decidem o lado só pela posição deles no KV. Se com isso mais algum logo passa a seguir outra borda, ele também sai.

O render e o painel esperam a família confirmada:

- Antes, o render fazia a arte de um formato cuja família ainda não estava confirmada. Só a entrega recusava esse formato.
- Agora o render pula esse formato. Na janela do render, logo depois da lista dos formatos que vão, aparece: "O formato 300x250 fica sem arte porque a família dele não está confirmada. Confirme a família, clique em Salvar e seguir e peça o render de novo." Com mais de um formato, a frase cita todos.
- A mesma frase aparece no fim do render. Os formatos de família confirmada renderizam como antes.
- Se nenhum formato pedido tem a família confirmada, o render não faz nada. A tela diz quais formatos ficaram sem arte e termina com "Nada foi renderizado.".
- O painel segue a mesma regra. A linha desse formato ganha o rótulo "Falta confirmar a família" e diz "Falta confirmar a família. Depois, clique em Salvar e seguir.". Ela não pede render, e o botão "Renderizar todos" não conta mais esse formato.
- O formato que já tinha a arte final em dia também ganha esse aviso. O Aprovar fica desligado nele até você confirmar a família. Se a aprovação for pedida mesmo assim, o Vapt recusa com a mesma frase.
- O formato já aprovado fica com a aprovação suspensa. Ela não se perde. Depois que você confirma a família e clica em "Salvar e seguir", ele volta a "Aprovado" sem clique novo, se nada mais mudou nele.
- Quando todos os formatos esperam a família, os botões "Aprovar" e "Marcar todos" ficam desligados, e a dica deles manda confirmar a família, não renderizar.
- A regra é a mesma da entrega. A família confirmada no modo de teste continua renderizando, e a entrega continua recusando.

A versão com a chamada na base no formato deitado:

- No formato deitado, a versão regular já era feita no respiro e na margem de antes, e ficava a de nota melhor. A versão "…, com a chamada na base" ficava só no respiro.
- Agora ela também é feita nas duas margens. Ela é comparada só com ela mesma e não segue a margem da regular.
- Quem escolhe primeiro é a linha da base, que tem de seguir o alinhamento do KV. No KV centrado, a linha fica centrada no título. No KV alinhado à direita, a linha acaba junto com o título.
- Se a linha fica no alinhamento só numa margem, fica essa, mesmo com a nota menor. Se sai do alinhamento nas duas, fica a margem em que ela sai menos.
- Se a linha fica no alinhamento nas duas margens, decide o texto. Quando ele se divide de jeitos diferentes, fica a margem de nota melhor. Quando se divide do mesmo jeito, a versão fica no respiro, como a regular.
- A linha manda também quando o texto se divide do mesmo jeito nas duas margens. Antes, nesse caso, a versão ficava no respiro mesmo com a linha fora do centro do título, por exemplo, no 1024x768 do KV centrado. Agora ela vai à margem de antes, onde a linha fica centrada.
- Ela continua entrando só quando a nota dela não é menor que a da regular que ela tira.
- Nos KVs de teste, ela vai à margem de antes, por exemplo, no 480x160. A divisão do texto pode mudar junto. No 1200x628 do KV centrado, ela fica no respiro, porque na margem de antes a linha sairia do centro do título.
- A versão centralizada da peça em pé continua no respiro.
- A galeria continua dentro do tempo da prévia ao vivo, também no KV com muito texto.

O cartão da família no formato deitado:

- Antes, a versão regular refeita na família ficava sempre no respiro, e podia sair em outro tamanho. Por isso o cartão de um formato na família podia ser diferente do cartão do mesmo formato sozinho, até 152 px no 2560x160.
- Agora, quando a família usa a mesma divisão do texto que o formato sozinho escolheu, o cartão da família sai igual ao do formato sozinho, na mesma margem. Vale para a versão regular e para a versão com a chamada na base.
- Quando a divisão do texto vem de outro formato da família, a versão regular fica no respiro, como antes. A versão com a chamada na base segue a regra da linha, como no formato sozinho.

As famílias que você já confirmou:

- A versão da galeria subiu para 0.20.3. Toda família confirmada pede a confirmação de novo uma vez, mexida ou não, como na 0.19.4.
- Até você confirmar, o render deixa os formatos dela sem arte, o painel desliga o Aprovar e a entrega os recusa. A aprovação que você já deu fica suspensa, sem se perder.
- O que fazer, em cada job: abra a tela e vá a Famílias. Em cada família, confira a galeria e clique em "Confirmar família". Depois, clique em "Salvar e seguir". Por fim, peça o render de novo dos formatos que o painel mostrar pedindo render.
- No "Salvar e seguir", a família com o layout igual não refaz arquivo nenhum: a aprovação e a arte final ficam. A família com o layout mexido refaz os arquivos dela, e a aprovação deles cai, como em qualquer mudança.

## 0.20.2 (02/12/2026): a trava atrapalha menos e protege o mesmo

A trava do Claude tinha negado 46 ações no desenvolvimento do Vapt. Na maior parte, era trabalho que não tocava nenhum job. Esta versão tira essas negações. Dentro de um job, nada afrouxa.

O que deixa de travar:

- A pergunta do fim, o plano e o capítulo que o Claude mostra no app não travam mais. Antes, bastava um "?" na pergunta. Essas três caixas só mostram texto na tela, então ficam fora da trava sempre, também dentro de um job.
- Um script que o Claude grava pelo terminal é tratado igual ao gravado pela ferramenta de arquivo. O texto do script não é mais lido à procura dos nomes do motor.
- Buscar um nome do motor ou da tela num arquivo (por exemplo, com grep) não trava mais. Conferir se um módulo do motor importa, sem rodar nada, também não.
- A palavra "briefing", "entrega" ou "derivacao" numa mensagem de commit ou de pull request não é mais lida como pasta.
- Um script que grava um arquivo comum não é mais confundido com a gravação do pacote das sugestões.
- Uma listagem simples de pasta, ao lado de uma busca em outra pasta, não herda mais a busca.
- Quando a trava nega a leitura de um job, a mensagem agora diz que um arquivo fora da pasta do job pode ser lido à parte. Assim o Claude não repete o mesmo comando.

O que continua protegido:

- Dentro de um job, tudo como antes. O Claude só abre a pasta sugestoes/ e não vê nem os nomes dos outros arquivos do job.
- Render, confirmações, aprovação e entrega continuam só com você, por um clique na tela, em qualquer pasta.
- Rodar o motor por um script continua negado, também quando o script é gravado e rodado no mesmo comando.
- O lugar onde o script é gravado continua conferido: as pastas que são só suas, o que só o motor grava e a pasta do job.

A trava também ficou mais firme em pontos que já deixavam passar. Uma busca em todas as subpastas escrita de outro jeito, um curinga que alcançava um arquivo do job e um caminho escrito com aspas ou escape no meio agora são negados. As ferramentas de artifact (banco e comentários) e a de sincronizar design passam a ser conferidas também.

Fica para depois: as pastas de teste antigas que imitam um job, na pasta temporária da sessão, continuam lá. Enquanto existirem, uma busca nessa pasta segue travando.

## 0.20.1 (02/12/2026): a trava esquece a biblioteca de marca

A biblioteca de marca saiu na 0.19.0. O que ainda restava dela para os jobs antigos sai agora.

- A trava do Claude deixa de proteger pastas chamadas "marcas" e a pasta da biblioteca que estava configurada no plugin. O Claude pode ler, gravar e buscar nelas como em qualquer pasta. Isso tira negações que atrapalhavam trabalho comum, como um commit ou uma busca com a palavra "marcas".
- A pasta antiga da biblioteca continua no seu computador. O Vapt não a lê nem a apaga.
- Dentro de um job, nada muda: o Claude continua sem ler o PSD, as fontes e o que é só seu. Render, confirmações, aprovação e entrega continuam só com você.
- Uma conversa que ainda usa a skill antiga, com a opção da biblioteca, recebe um erro de comando. Feche a conversa e abra outra.
- Job gravado com a 0.18 ou antes que usou "Usar o padrão" e não foi salvo de novo depois: a tela não abre mais. O aviso diz que o job foi salvo num formato que esta versão não lê mais e pede para começar um job novo com o mesmo PSD.
- Se esse job tinha escolhas na tela ainda não salvas, a tela abre sem elas e avisa que as escolhas antigas ficaram de fora.

## 0.20.0 (01/12/2026): achatar e esticar imagens e grafismos

Item 7 dos pedidos de 25/11. Agora dá para achatar ou esticar um elemento, e não só mudar o tamanho por igual.

- Escolha uma imagem, um grafismo, um fundo ou uma foto. No meio de cada borda aparece uma barrinha. Puxe uma delas para achatar ou esticar só aquele lado. A borda do outro lado fica parada.
- Os cantos continuam como antes: mudam o tamanho por igual.
- O campo Tamanho continua um só e muda os dois lados por igual, mantendo o que você esticou. Na linha que mostra o elemento escolhido aparece, por exemplo, "Largura 120% · Altura 100%".
- Para desfazer só o achatado, clique em Voltar à proporção, ao lado dessa linha. No arraste, a barrinha também para sozinha no ponto em que a largura e a altura ficam iguais.
- Cada lado vai de 25% a 1000%, como o Tamanho.
- Texto, marca (logo, assinatura, selo, logo de parceiro) e ícone de CTA só mudam de tamanho por igual, para não deformar. Neles as barrinhas não aparecem.
- O elemento que ainda não tem função também fica sem barrinhas. Escolha a função dele no passo 2.
- Num elemento pequeno, as barrinhas só aparecem com o palco aproximado.
- Achatar ou esticar vale para um elemento por vez. Com vários escolhidos, só o tamanho por igual.
- Os outros arquivos da família seguem o elemento esticado, e a cópia do layout para outra família leva o esticado junto.
- Se um lado ficar abaixo do mínimo da escala prevista, o Vapt avisa e diz qual lado. Fica como decisão sua, e nada trava.
- As famílias que você já confirmou continuam confirmadas. Nada muda nelas.
- Atenção: depois de achatar ou esticar um elemento num job, não volte a uma versão anterior do Vapt. A versão anterior não entende o elemento esticado, e as escolhas das Famílias desse job se perdem.

## 0.19.7 (01/12/2026): a galeria abre mais rápido

As sugestões da galeria saem cerca de 40% mais rápido. No KV mais carregado dos testes, cada formato levava de 1,6 a 2,6 segundos e agora leva cerca de 1 segundo.

- As sugestões são as mesmas de antes, na mesma ordem e com as mesmas medidas. Comparamos 135 galerias de 9 KVs diferentes, em 15 formatos, e o resultado ficou igual ao da 0.19.6 até a última casa decimal.
- Nada muda na tela nem no que você faz.

## 0.19.6 (01/12/2026): o Vapt não atrapalha mais os seus outros projetos

O Vapt tem uma trava que impede o Claude de ler o que é só seu no job e de fazer o que só você faz. Ela vale para toda ação do Claude, em qualquer pasta, e até a 0.19.5 também barrava trabalho comum em projetos sem relação com o Vapt. Agora a trava só nega o que toca o Vapt.

- O que conta como Vapt: uma pasta de job, uma pasta que contém um job, a pasta da biblioteca que você configurou no plugin, e os comandos do próprio Vapt.
- Fora disso, o Claude trabalha sem trava: copiar ou ler uma fonte, abrir um PSD, gravar arquivos por variável ou depois de mudar de pasta, usar pastas chamadas "entrega" ou "briefing", e falar de "render" ou "entrada" num texto.
- Dentro de um job e na biblioteca, nada mudou: o Claude continua sem ler o PSD, as fontes e o que é só seu, e continua sem gravar no lugar das sugestões. Na dúvida, dentro do Vapt a trava nega.
- Render, confirmações, aprovação e entrega continuam só com você, em qualquer pasta.
- Uma pasta qualquer chamada "marcas" deixa de ser tratada como biblioteca. Só a biblioteca configurada no plugin conta.
- Ainda fica para depois: o Claude continua sem abrir endereços do próprio computador (localhost) que terminam em /api, /render, /final ou /controle, mesmo de outros projetos.

## 0.19.5 (30/11/2026): o que você apagou vira oferta nas outras famílias

Item 11 dos pedidos de 25/11, caminho C. Depois que você confirma uma família, o que você apagou nela aparece como oferta nas outras famílias. Nada muda sem o seu clique.

O bloco:

- Na galeria da família aberta, abaixo dos cartões, entra o bloco "Do que você já confirmou". Os cartões e a ordem deles ficam como antes.
- Cada oferta tem uma miniatura do cartão que está no palco, já sem os elementos que sairiam. Ao lado, a frase "No 728x90, você apagou …", com o nome que o palco já mostra para cada elemento: o nome da camada, ou a função quando a camada não tem nome. Embaixo, "Saem de todos os arquivos desta família." e o botão "Apagar aqui também".
- A oferta aparece no arquivo de edição da família. Nos outros arquivos dela, o bloco não aparece.

O que viaja:

- Só os apagados. O que você moveu, mudou de tamanho, alinhou ou reescreveu na outra família fica só nela.
- Só texto e grafismo: título, texto de apoio, CTA e o ícone de CTA, destaque numérico, informação de evento, URL ou contato e grafismo. As outras funções nunca viajam, mesmo que você as tenha apagado na outra família: texto legal, logo principal, assinatura institucional, selo, logo de parceiro, imagem, sujeito, fundo, véu de legibilidade e o elemento com função indeterminada, entre outras.
- Entra só o que o cartão do palco desta família ainda mostra. O grafismo que a galeria já tira sozinha não entra. Se nada sobra, não há oferta.

Quem dá e quem recebe:

- Dá a família que o Vapt conta como confirmada e onde você apagou alguma coisa. A confirmação que você acabou de dar já conta, sem abrir a tela de novo. Na família que recebeu a cópia de outra, os apagados que vieram com a cópia contam como seus.
- Recebe a família com galeria, sem edição, sem quebra de linha, sem confirmação e sem a cópia de outra família. Só ter escolhido um cartão não conta como edição.
- A família com o artboard que você desenhou, ou com um formato de spec ainda por confirmar, fica de fora, como quem dá e como quem recebe, como na cópia do layout.
- Vale entre famílias de qualquer orientação.

Mais de uma família confirmada:

- Uma oferta por família de origem, sem mistura. Famílias que apagaram as mesmas coisas viram uma oferta só: "No 728x90 e no 970x90, você apagou …".
- A ordem: primeiro a família da mesma orientação, depois a de proporção mais perto, depois a confirmada por último.

O clique:

- O clique vale como apagar à mão. Os elementos saem de todos os arquivos da família de uma vez, e a prévia é refeita.
- O cartão do palco fica escolhido. Se você trocar de cartão depois, os elementos continuam fora.
- O rodapé diz "Saíram …, como no 728x90. Desfazer traz de volta." Com um elemento só, "Saiu …".
- O bloco some, porque a família passou a ter edição. O Desfazer devolve um elemento por clique, como sempre. Desfeitos todos, a oferta volta.
- A família que clicou fica com uma foto. Se a família de origem mudar depois, ou perder a confirmação, nada muda na família que clicou.
- Na família que não clicou, a oferta segue a origem de agora. Se a origem perde a confirmação, a oferta some.
- Pelo teclado, depois do clique, o foco vai ao cartão escolhido da galeria.

Quando a oferta não aparece:

- Nenhuma família confirmada apagou um texto ou grafismo que o cartão desta família ainda mostra.
- A família tem edição, quebra de linha, confirmação ou a cópia de outra família.
- A família não tem galeria: o arquivo dela sai direto do KV, ou tem o artboard que você desenhou.
- A família de origem tem o artboard que você desenhou.
- A família de origem ou esta família tem um formato de spec ainda por confirmar.

A troca de família:

- Quando você abre outra família, o bloco some até a prévia dela chegar. Um clique numa oferta da família de antes, nesse meio-tempo, não grava nada.

O que não muda:

- A galeria, os cartões, os ids das versões e a versão da galeria ficam como na 0.19.4. Nenhum job pede confirmação de novo.
- Os arquivos do job não mudam de formato. O clique grava apagados comuns, os mesmos que você faria à mão.

O painel:

- Quando a sua última escolha não salva antes do render ou da aprovação, o painel agora diz "Salve sua última escolha antes de pedir o trabalho.". Antes dizia "O trabalho não foi pedido porque a sua última escolha não foi salva.". A frase do selo da janela não muda.

## 0.19.4 (29/11/2026): versões melhores quando a proporção muda muito

Quarta leva dos pedidos de 25/11 (item 11, caminho A). Nas trocas grandes de proporção, como um KV deitado numa peça em pé, as versões da galeria pareciam chutadas. A galeria agora segue mais o que o KV mostra e ganha uma versão a mais que depende do KV.

Aviso para os jobs gravados antes da 0.19.4: toda família confirmada pede a confirmação de novo uma vez, mexida ou não.

- A confirmação agora leva a versão da galeria em que você a deu. A confirmação de outra versão vale como não confirmada. Por isso o aviso vale para toda família confirmada: o Vapt não separa as que o motor mexeu das que ficaram iguais.
- Ao abrir a tela, cada família confirmada aparece pedindo a confirmação, com o botão "Confirmar família" e o rodapé "Falta confirmar N famílias para salvar." de sempre. Não há frase nova. Abrir a tela não grava nada. A família cuja versão saiu da galeria aparece na versão de partida, a 1ª sem falha; as outras ficam na versão que você escolheu.
- Basta um clique por família. Se o motor mexeu nos blocos, você confirma o layout novo, o que está vendo.
- No "Salvar e seguir", a família com o layout igual não refaz arquivo nenhum: a aprovação e a arte final ficam. A família com o layout mexido refaz os arquivos dela, e a aprovação deles cai, como em qualquer mudança. O mesmo vale quando o Claude refez a derivação do job antes da sua confirmação.
- Até você confirmar, a entrega recusa esses formatos e o render pede a derivação de novo. Depois de refeita a derivação, o render faz a arte, mas a entrega continua recusando até a confirmação. Desde a 0.20.3, o render também espera a confirmação.

O respiro e a margem:

- Na peça em pé e no formato deitado, a margem lateral do texto sai do respiro do conteúdo do KV, e não do item mais colado à borda. No deitado, o respiro vem da borda do conteúdo mais perto da lateral do KV e nunca fica abaixo da margem de antes. O topo, a base e o formato quadrado ficam como antes.
- Se o respiro deixar algum bloco pequeno demais, ou a versão não couber nele, essa versão volta à margem de antes. Ela não some da galeria.
- No formato deitado, quando o respiro troca a divisão do texto, o Vapt gera a mesma versão também na margem de antes e fica com a de nota melhor.
- Os legais colados à borda e a foto numa faixa lateral do formato deitado ficam na margem de antes, dos dois lados. O respiro vale só para o texto.

O alinhamento:

- Os blocos que começam juntos, terminam juntos ou têm o mesmo centro no KV continuam alinhados em todas as versões. Acaba a escada.
- O grupo alinhado guarda o recuo do KV. Quando o título enche a coluna, ele não leva mais o grupo todo para o começo dela: o grupo pode passar por cima da arte livre até a margem.

A versão a mais:

- Cada formato pode ganhar uma versão a mais. Ela é a sua 1ª versão com uma mudança só; quando essa não serve, ela sai da 2ª, da 3ª ou da 4ª. Ela entra em 2º lugar, ou em 3º quando a 2ª é a versão de fundo. Ela nunca é a 1ª.
- Na peça em pé, "…, com o texto e a chamada centralizados" ("…, com o texto centralizado" quando o KV não tem chamada): título, apoio e chamada vão ao eixo da coluna. Só as caixas mudam; as linhas de cada parágrafo mantêm o alinhamento do KV. O logo que o KV alinhava ao fim do texto vai ao eixo com as outras caixas. O logo que o KV já centrava no texto continua no centro. O logo que o KV alinhava ao começo do texto, ou que não se alinha com texto nenhum, vai ao começo do texto vizinho. Neste último caso, o logo do canto pode trocar de lado. Na 0.20.3, esse logo passa a guardar o lado do KV, o logo alinhado ao fim do texto passa a ir ao fim dele, e o alinhado ao começo de um texto vai ao começo desse texto.
- No formato deitado ou quadrado, quando o KV tem a chamada colada à base, "…, com o destaque e a chamada na base". O bloco ao lado da chamada entra na frase pelo nome dele; sem bloco ao lado, "…, com a chamada na base". A chamada fica na distância própria dela à base, como no KV. O destaque ao lado se alinha pela base com ela e não desce mais que ela. Se título, destaque e chamada terminam juntos à direita no KV, ou têm o mesmo centro, a linha da base acompanha o título. O destaque que não cabe na linha volta ao texto, e só a chamada desce. A linha pode passar por cima da arte livre do KV, mas não passa por cima da figura nem dos legais colados.
- Na versão com a chamada na base, quando o título da versão regular está acima do tamanho do KV, a chamada nunca passa do título. Quando ele já está abaixo do tamanho do KV, a chamada fica do tamanho do KV, mesmo maior que o título, e só diminui se isso tirar o título do piso.
- A versão a mais só entra quando a 1ª não tem falha, quando ela mesma não tem falha nem figura de fundo, quando ela não repete outra versão e quando a nota dela não é menor que a da regular que ela tira. Nas faixas muito alongadas, ela tende a não entrar.
- Continuam até 4 cartões. Quando a versão a mais entra, sai a última regular, por isso a 4ª pode sair. Se a galeria tinha uma regular com falha só para chegar ao mínimo, sai ela.

A versão de fundo:

- A versão com a figura de fundo segue a regra das repetidas. Se só a foto muda e o texto fica quase igual ao de uma versão com a foto numa faixa, ela sai. Isso só vale quando essa versão com faixa está na galeria: se o teto de 4 cartões a tirar, a versão de fundo volta.

A escolha que sai da galeria:

- A família não confirmada cuja versão escolhida saiu da galeria volta à versão de partida, a 1ª sem falha, e confirma sem clique na galeria. Sem versão de partida, a tela pede um clique na galeria antes de confirmar. Isso vale também com a cópia de outra família valendo.
- Quando as suas quebras de linha tiram da prévia o cartão que você clicou, o "Confirmar família" grava a versão de onde a prévia partiu, a janela cita essa versão e o cartão marcado passa a ser o dela.

A cópia entre famílias:

- A cópia do layout de outra família fica como era: ela usa a margem de antes, e não o respiro novo.
- O Desfazer da cópia devolve a versão de partida quando a versão de antes saiu da galeria.

A velocidade:

- A conta que acerta cada versão ficou mais rápida. A galeria com a versão a mais continua dentro do tempo da prévia ao vivo, também no KV com muito texto.

## 0.19.3 (26/11/2026): o clique espera a sua última escolha ser salva

Conserto combinado com o Duda depois da 0.19.2: um clique feito enquanto o Vapt salvava sozinho podia chegar antes da escolha que estava sendo salva.

- Os botões da tela (modo de dados, Confirmar família, copiar layout, trocar arquivo, separar e juntar família e os outros) e os do painel (render e aprovação) agora esperam a gravação que já saiu. O pedido só vai depois dela, e depois da mudança que você fez enquanto ela estava a caminho.
- Se a gravação não deu certo por falha passageira (rede, erro do servidor), o clique tenta salvar mais uma vez antes de seguir. Se de novo não salvar, ou se o Vapt recusou a escolha com um motivo, o clique não vai. Na janela, o selo diz "O clique não foi registrado porque a sua última escolha não foi salva.". No painel, a frase é "O trabalho não foi pedido porque a sua última escolha não foi salva.".
- O render e a aprovação também passam a salvar de novo a escolha que tinha falhado antes de pedir o trabalho. Antes eles seguiam sem ela.

## 0.19.2 (26/11/2026): copiar o layout de outra família

Pedido do Duda em 26/11, antes do item 11: acertar o layout num arquivo e levar para outra família da mesma orientação, sem refazer à mão.

- No cabeçalho da família, ao lado de "Trocar arquivo de edição", entra "Copiar layout de outra família", com um botão por família de onde dá para copiar ("Copiar do 1080x1920"). A janela diz, antes do clique, o que vem junto, quanto o conteúdo muda de tamanho, o que o Vapt ajustou para caber e o que pede ajuste seu. Cancelar não grava nada.
- Vem junto o layout que o arquivo de edição da outra família tem agora: posição e tamanho de cada elemento, os apagados, o texto editado, as quebras de linha e o alinhamento das linhas. Tudo vira edição da família que recebe, e você ajusta no palco como qualquer edição. As edições que ela tinha antes saem, e a família pede a confirmação de novo.
- O conteúdo nunca cresce. Do arquivo maior para o menor, ele diminui o quanto precisa para caber. Do menor para o maior, ele fica do tamanho que tinha, e a cópia sai sempre como "Pede ajuste": a janela sugere aumentar no palco ou fazer o layout no arquivo maior e copiar dele.
- A cópia é uma foto: mexer depois na família de onde veio não muda nada. O cabeçalho, o selo do palco e o resumo embaixo dele dizem de onde veio o layout. Enquanto a cópia vale, a galeria de versões fica travada nessa família.
- Um Desfazer tira a cópia inteira e devolve a família como estava antes, com a versão, as edições, as quebras e os avisos. Se você mexeu depois da cópia, o Desfazer tira primeiro o que você fez, um clique por edição.
- O arquivo de edição com mestre própria (o artboard que você desenhou) fica de fora da cópia, como origem e como destino.
- Na família que o Vapt separa pelo tamanho, o "Briefing salvo" volta a aparecer depois do Salvar e seguir.

## 0.19.1 (25/11/2026): o texto editado guarda as cores do KV

Terceira leva dos pedidos de 25/11.

- O texto que você edita continua com as cores e os estilos do KV. Cada palavra fica com a cor que tinha; a palavra trocada fica com a cor da que estava no lugar; a palavra nova pega a cor da vizinha da esquerda na mesma linha, ou a da direita no começo da linha. Mexer só na quebra de linha de um texto igual ao do KV não muda cor nenhuma.
- A prévia, a medida e a arte final usam a mesma regra, então o que você vê no palco é o que sai no PNG. Isso vale também para a entrelinha de cada linha, o respiro entre parágrafos e o lugar da primeira linha.
- O espaço numa fonte que não está no job não some mais do PNG: ele sai na fonte da palavra ao lado, na mesma linha. Na caixa de parágrafo, esse espaço não para mais o render com "O layout do texto não fechou".
- Texto de um estilo só (mesma fonte, corpo, cor e tracking em tudo) fica igual. Pode pedir um "Salvar e seguir" a mais na família confirmada: o texto com mais de uma cor, fonte ou corpo que você já editou, o texto com um espaço ou uma quebra invisível de outro estilo, e a família cuja quebra junta ou parte a primeira linha do KV. A arte já feita muda no próximo render.
- Como a fonte agora é conferida na palavra de cada fonte, um texto já confirmado com uma letra que só a primeira fonte tinha pode ser recusado. Nesse caso, troque a letra e confirme a família de novo.

## 0.19.0 (25/11/2026): a biblioteca de marca sai

Segunda leva dos pedidos de 25/11: o Vapt fica mais simples.

- A biblioteca de marca sai do Vapt. Somem a pasta da biblioteca da agência na configuração do plugin, a escolha da marca no passo 1, o "Usar o padrão" no Design system e o botão "Guardar o padrão desta marca" no fim do job. A âncora continua sugerida pelo KV.
- Job aberto continua de onde parou. O que veio do padrão da marca fica como escolha sua. Um job que usou "Usar o padrão" pode pedir um "Salvar e seguir" a mais; a aprovação não cai.
- A pasta antiga da biblioteca fica no seu computador, sem uso. O Vapt não a lê nem a apaga; pode apagá-la quando quiser.
- O doctor deixa de conferir a pasta da biblioteca.

## 0.18.0 (25/11/2026): o job começa sem parar

Primeira leva dos pedidos de 25/11: menos perguntas no começo do job.

- As folhas de spec entram como vierem: um ou mais PDF, CSV, HTML salvo, texto ou e-mail soltos, ou pastas, com ou sem subpasta por veiculador. A folha solta vira um veiculador com o nome do arquivo. Duas folhas com o mesmo nome não param o job: a segunda entra com o nome da pasta de onde veio. O Claude não pergunta mais o nome do veiculador, e acrescentar uma folha depois nunca apaga outra.
- Sem caminho dado, o job nasce na pasta `output-vapt`, dentro da pasta de trabalho da sessão, sem pergunta. Continuar, ler a spec e sugerir funções usam a mesma pasta.
- Numa pasta de fontes como a baixada do Google Fonts, o Vapt usa as estáticas e deixa de fora a variable font, a licença e o leia-me, sem perguntar. A variable font sem estática ao lado continua recusada.
- Depois de salvar o briefing, o "Salvar e seguir" fica apagado até você mudar alguma coisa. Antes, qualquer gravação do rascunho, mesmo sem mudança, religava o botão.
- O desenvolvedor do plugin passa a ser Eduardo Grandelle.
- O gancho do plugin deixa de negar alguns comandos que só gravam fora do job (variável do shell com valor fixo e curinga que não alcança arquivo do Vapt).

## 0.17.3 (24/11/2026): marcar todos no tipo e na aprovação

- Em O que eu li, a barra de lote dos Formatos do job ganha três botões com o nome inteiro: "Todos em JPEG", "Todos em PNG" e "Todos em JPEG e PNG". Um clique abre uma janela só para todos os formatos, em vez de um por um. O lote também troca o tipo dos formatos que já tinham um: a janela diz o tipo de antes de cada um e avisa que o formato já renderizado ou aprovado pede render e aprovação de novo. Só vão os formatos que mudam; o botão do tipo que todos já têm fica apagado.
- Em Render e aprovação, "Marcar todos" marca de uma vez os formatos que podem ser aprovados e vira "Desmarcar todos". Ele só marca: o Aprovar continua abrindo a janela com o arquivo final de cada formato.
- "Renderizar os afetados" passa a se chamar "Renderizar todos". O botão continua renderizando só os formatos que pedem render; os já renderizados e os aprovados ficam como estão, e o texto do botão diz isso.

## 0.17.2 (24/11/2026): o cartão do Design system respira

- No Design system, cada função mostra Tamanho no alto, numa grade de duas colunas com as regras em pares (largura e altura, lado menor e maior, área e fixo, cabe e cobre), e Âncora embaixo, com a grade de pontos à esquerda e o texto e o Usar à direita. Antes o texto da Âncora espremia os botões de Tamanho e o nome deles quebrava por cima um do outro. Nada muda no que cada clique grava.

## 0.17.1 (24/11/2026): o desenvolvedor aparece como Trezion.io

- A tela de plugins do Claude passa a mostrar Trezion.io como desenvolvedor do Vapt, com o endereço trezion.io. Nada muda no uso.

## 0.17.0 (24/11/2026): quatro melhorias na tela antes do M8

Pedidos do Duda antes dos testes finais: menos cliques no passo 1, um lugar só para a spec, o tipo e o giro, famílias que não encolhem o texto e uma barra de edição alinhada.

- Em O que eu li, quando a agência ainda não tem biblioteca de marcas, ou a biblioteca ainda não tem marca, a linha "Sem marca" já vem marcada, porque é a única escolha possível. A tela diz isso na própria linha. Nada fica gravado sem o seu clique, e com marcas na biblioteca nada vem marcado, como antes.
- A spec, o tipo de arquivo e o giro de cada formato ficam numa tabela só, "Formatos do job", uma linha por formato, com a coluna Estado dizendo o que falta ("Pronto" ou "Falta: spec, tipo, giro"). A barra de lote fica presa no alto: "Marcar todos" e "Confirmar os marcados", "Todos em JPEG, PNG ou os dois", "Sem giro nos N que faltam". A spec e o tipo continuam pedindo a confirmação na janela; o giro continua salvo no rascunho e vai ao briefing no Salvar e seguir. Os três blocos antigos (cartões de spec, Tipo de arquivo, Formatos e giro) saem.
- "Faltam" passa a avisar do tipo de arquivo que falta, e o Salvar diz quantos formatos ainda precisam dele para aprovar no passo 5.
- Nas Famílias, o formato de mesma proporção mas muito menor que o maior do grupo (menos da metade do lado) ganha família própria, com o próprio layout proposto. Antes ele copiava o layout do maior e o texto ficava minúsculo. O cabeçalho diz o motivo ("O Vapt separou este grupo do 1280x720: copiado, o conteúdo ficaria com 21% do tamanho") e "Juntar de volta" desfaz a separação; o que você junta não é separado de novo.
- A barra abaixo do palco virou uma grade: Desfazer, Escolher vários, Tamanho, Texto e Apagar na primeira linha; "Alinhar pela" com os alinhamentos na segunda, sempre no mesmo eixo; o escolhido e "Como editar" na terceira. A altura é fixa, com e sem escolha, e cabe a 1024 px.

## 0.16.0 (24/11/2026): a âncora vem sugerida pelo KV

No Design system, a âncora ficou mais clara e mais rápida de escolher.

- A âncora é o ponto do elemento que fica preso quando o formato muda. O lugar dele já vem do KV. A tela agora diz isso, e o ponto no KV "mostra onde o elemento fica preso".
- A função sem âncora escolhida mostra uma sugestão tracejada na grade, tirada do lugar do elemento no KV: fica presa a borda mais perto da borda do KV, ou o centro quando as duas margens empatam. É a mesma regra que o Vapt usa ao copiar o layout da família. "Usar" grava a sugestão, e "Usar as N âncoras sugeridas" grava todas de uma vez. Nada fica gravado sem o seu clique, e o padrão da marca vem antes da sugestão.
- A grade continua com 3 por 3. Uma grade 4 por 4 perderia o centro e não deixaria a posição mais precisa, porque a posição já vem do KV.

## 0.15.0 (23/11/2026): as versões deixam a arte do KV livre

Correção do teste com o banner do próprio Vapt. Na troca grande de proporção, a galeria espalhava o conteúdo sobre a arte e tratava as etiquetas soltas como conteúdo. O DA tinha de mover quase tudo. Tudo foi conferido num KV sintético com a geometria do banner e com o layout que o DA deixou em cada formato.

- Quando o KV tem o conteúdo de um lado e a arte do outro, a versão que deixa a arte livre desse lado vem primeiro. O conteúdo fica numa coluna do tamanho da coluna do KV.
- O número, o símbolo e o texto do destaque andam juntos, como a chamada e a linha dela.
- No formato em pé, a chamada para ação fica na base, abaixo da arte.
- As etiquetas soltas sobre a arte e o brilho atrás do texto saem das versões. A frase "O Vapt tirou desta versão" diz o que saiu, com um botão "Devolver" para cada um. O que você devolve volta preso à arte do fundo, e Desfazer o tira de novo.
- A galeria nunca tira texto, imagem, foto nem fundo. O texto que você tira num formato e mantém em outro continua sendo decisão sua.
- Na medida contra o layout do DA, a versão mais parecida ficou mais perto na posição (8% de distância, antes 13%). No tamanho, ficou um pouco mais longe (20%, antes 17%), porque o título do 1080x1920 cresce mais que o do DA. O cartaz de 19/11 não mudou.

Também do mesmo teste: a folha de spec que só traz a medida (uma planilha com a coluna do formato) não diz se o arquivo final sai em JPEG ou PNG. Sem isso, o Aprovar recusava todos os formatos com "Um dos formatos ainda não pode ser aprovado", sem dizer o motivo.

- Em O que eu li, nos valores de spec, o bloco "Tipo de arquivo" lista os formatos cuja folha não diz o tipo. Você escolhe JPEG, PNG ou os dois, para todos de uma vez ou para cada formato. Com os dois, o Vapt entrega PNG e só passa a JPEG quando o PNG fica acima do peso máximo.
- No passo 5, o formato sem tipo de arquivo mostra "Falta o tipo de arquivo" no lugar de "Pode aprovar", e diz onde escolher.
- Quando o Aprovar para, a mensagem diz cada formato, no singular ou no plural, e o motivo de cada um.

## 0.14.1 (23/11/2026): a trava do Claude erra menos

A trava que impede o Claude de fazer o que só o DA faz recusava, por engano, alguns comandos comuns. Ela continua recusando tudo o que recusava de verdade.

- Uma palavra que é também nome de pasta, num texto do Claude, não é mais tratada como pedido de abrir a pasta.
- Uma busca feita depois de entrar em outra pasta é conferida na pasta certa.
- Rodar os testes com a saída de erro junto da saída normal não conta mais como gravar arquivo.

## 0.14.0 (23/11/2026): o desdobra passa a se chamar Vapt

Pedido do Duda: já existe uma solução parecida com o nome antigo, então o produto passa a se chamar Vapt.

- O plugin, o marketplace, as skills e a tela passam a usar o nome Vapt. As skills agora são `/vapt:doctor`, `/vapt:continuar`, `/vapt:novo-job`, `/vapt:ler-spec` e `/vapt:sugerir-funcoes`.
- O topo da tela mostra o logo novo: a palavra "vapt", com o "v" azul e um rastro de velocidade. O "v" fica azul nos dois temas, e o resto da palavra acompanha a cor do texto. Os arquivos do logo ficam em `docs/marca`.
- O endereço do plugin no GitHub muda para `egrandelle/vapt`.
- Quem já tinha o plugin instalado precisa instalar o Vapt de novo. O ambiente do motor é refeito na primeira sessão, e o tema escolhido na tela volta a seguir o Windows até o próximo clique.
- Os jobs feitos com o nome antigo continuam abrindo no Vapt: os arquivos do job não levam o nome do produto.

## 0.13.0 (23/11/2026): a tela ganha o visual novo, com tema claro e escuro

Pedido do Duda: levar para a tela o visual que ele desenhou (pasta design-telas), com superfície clara e escura e um botão para escolher. Tudo foi conferido em arquivos sintéticos.

- A tela inteira segue o visual novo: topo com as abas dos passos, rodapé com a barra de progresso e o "Salvar e seguir" em azul, cartões, chips de função com a cor do grupo e a mesa pontilhada atrás da peça. Os passos 3 e 5, os diálogos e a barra de edição seguem as mesmas cores e formas.
- No canto direito do topo, o sol e a lua trocam entre o tema claro e o escuro.
- Na primeira vez, a tela segue o tema do Windows. Depois do seu clique, ela lembra a escolha nas próximas aberturas, em qualquer job. A escolha fica guardada na pasta do plugin, fora do job, e continua depois de uma atualização.
- A peça não muda com o tema: o papel continua branco e o texto sem cor própria continua escuro nos dois temas.
- A parte da peça que passa do formato aparece numa sangria lilás, com um tracejado só nos lados em que ela passa. No "Ver limpo" a sangria some.
- A tecla Enter aparece ao lado do "Salvar e seguir" e faz o mesmo que o clique. Ela só vale quando o botão está ligado e nada mais está usando o Enter: um campo de escrever, o texto aberto no palco, o editor de texto ou de quebra, uma janela aberta ou a lista do que falta. Quando não vale, a tecla some.
- A frase "Suas escolhas ficam salvas no rascunho" foi do topo para o rodapé, ao lado do passo. Em janelas estreitas ela vira um ponto colorido, e o erro do rascunho continua com a frase inteira.
- A busca de camadas ganhou a lupa. No passo 1, cada modo de dados mostra em barras quanto vai ao Claude.
- No palco, cada etiqueta tem um ponto com a cor do grupo da função. A etiqueta que não cabe no palco fica escondida em vez de sair da vista.
- O palco do passo 4 ganhou um quadro de cantos arredondados. O "Ajustar" calcula a escala pelo tamanho novo.
- As medidas da barra de edição e da galeria continuam as mesmas.

## 0.12.0 (21/11/2026): você escolhe o alinhamento do texto

Pedido do Duda: passar um texto que veio centralizado no KV para alinhado à esquerda ou à direita. Tudo foi conferido em arquivos sintéticos.

- Com um texto escolhido no palco, três botões depois de "Quebrar linha" alinham as linhas dele à esquerda, ao centro ou à direita. O botão do alinhamento de agora fica marcado.
- A caixa do texto fica onde estava. A linha mais longa não anda, e as outras vão para a borda esquerda dela, para o meio ou para a borda direita.
- Vale para o texto do KV e para o texto que você editou. O alinhamento vai para todos os arquivos da família, como as outras edições, e o render desenha o texto assim.
- Desfazer volta ao alinhamento de antes. Os cliques seguidos no alinhamento do mesmo texto contam como uma edição só.
- Escolher de novo o alinhamento do KV volta o texto ao KV, sem edição nenhuma.
- Quando os parágrafos do texto têm alinhamentos diferentes no PSD, nenhum botão fica marcado. Qualquer escolha leva todas as linhas ao mesmo alinhamento, e a linha mais longa continua no lugar.
- O texto numa caixa de texto do Photoshop, o texto que vai como imagem e o elemento com mais de um texto ficam com o alinhamento do KV por enquanto. O botão diz por quê.
- Os seis botões de "Alinhar pela" ficam só com o desenho numa faixa estreita de largura da barra de edição: quando eles cabiam com os nomes ao lado dos botões do elemento antes desta versão e agora não cabem mais. É o caso da tela de 2048 px com os arquivos da família ao lado. Assim a barra continua com duas linhas e o palco não perde altura. O nome de cada botão aparece ao parar o mouse sobre ele. Nas janelas comuns (1280, 1366, 1600 e 1920 px, por exemplo), os nomes ficam como antes.
- Na janela de 1024 px, os botões do elemento ficam um pouco mais juntos, e o Apagar continua na mesma linha deles.
- As famílias que você confirmou antes continuam confirmadas.

## 0.11.0 (19/11/2026): as versões chegam mais perto do que você faria

Correção do teste com o cartaz vertical de 19/11. As versões de cada formato saíam com os blocos do KV só escalados, pequenos demais, e a pessoa da foto cobria o texto. O DA tinha de montar cada formato do zero. Tudo foi conferido num KV sintético com a geometria do cartaz e com o layout que o DA deixou em cada formato.

- A galeria foi refeita. A foto da pessoa fica do lado em que estava no KV, presa à base e na altura toda. O conteúdo vai para o lado livre e cresce para ocupar o espaço. No KV deitado, os formatos em pé e quadrados também têm uma versão com a foto de fundo (veja abaixo).
- O título pode crescer mais que os outros textos, até 1,6 vez o crescimento deles.
- A lista de itens iguais vira uma fileira nos formatos largos e volta a ser coluna nos estreitos. Os itens de uma coluna começam no mesmo ponto.
- O contato fica no alto, e os logos e a marca ficam embaixo, como no KV.
- As versões sem falha vêm primeiro. A versão com falha só entra para completar três versões.
- Nenhum bloco fica abaixo do mínimo de 50% da escala prevista. Quando o conteúdo não cabe acima desse mínimo, a versão diz que não fecha, em vez de mostrar texto pequeno demais.
- O ajuste final que encolhe demais um bloco agora aparece como falha da versão.
- No cartaz de teste, a versão mais parecida com a do DA chega a 9% de distância na posição (antes 14%) e a 16% no tamanho (antes 44%). Ela vem em primeiro em 4 dos 5 formatos, sem nenhuma falha.
- O aviso de fundo pouco visível não aparece mais quando o fundo cobre o KV inteiro ou é só cor.
- Na frase das versões, a pessoa recortada passa a ser "a foto".
- No KV deitado com a foto de uma pessoa, nos formatos em pé e quadrados, a foto pode ficar de fundo. Nessa versão, o conteúdo fica por cima da foto, e isso não conta como falha. A frase diz "a foto fica de fundo, atrás do conteúdo". A versão com a foto ao lado do conteúdo continua em primeiro na galeria, e a versão com a foto de fundo entra como mais uma opção (no teste, em segundo). Se a foto estiver acima de um texto na ordem das camadas do PSD, a versão pede ajuste e diz isso. As versões com a foto numa faixa, os formatos deitados e o KV em pé continuam como antes. No 160x600 do teste, o título ainda não cabe na largura, e a versão mostra essa falha.
- A família confirmada continua confirmada quando você reabre o job depois de "Salvar e seguir". Antes, a quebra de linha aprovada trocava a lista das versões e a confirmação caía. Se o layout mudar de verdade, a confirmação ainda cai no "Salvar e seguir".

## 0.10.0 (18/11/2026): você edita um arquivo, e a família segue

Correção do job real com a família vertical de 1080x1920 e 300x600. Você editou só o 1080x1920, e o 300x600 saiu com a assinatura sobre o azul. Agora cada família tem um arquivo de edição, e os outros arquivos seguem o layout que você aprovou nele. Tudo foi conferido em arquivos sintéticos.

- Cada família tem um arquivo de edição: o maior dela, em pé, como o público vê. No palco, você edita só ele. O topo diz, por exemplo, "Você edita o 1080x1920. Os outros 3 arquivos seguem este layout."
- As fichas "Arquivo desta família" saíram. Os outros arquivos aparecem em "Como fica em cada arquivo", ao lado do palco, grandes o bastante para ler, cada um com um selo em palavras: "Igual ao seu", "Ajustado pelo Vapt", com o que mudou, ou "Pede ajuste", com o valor.
- O clique num arquivo da faixa abre "Ver grande", só para ver. Lá, "Mostrar o seu por cima" desenha o arquivo de edição por cima, e o contorno marca o que o Vapt ajustou.
- Os outros arquivos copiam o seu layout com uma escala só. Cada bloco fica preso à borda ou ao centro em que você o deixou, e o que estava no branco continua no branco. No caso do job real, a assinatura do 300x600 fica no branco, sem ajuste.
- Quando o layout não cabe igual num arquivo, o Vapt faz o menor ajuste que aparece menos e diz qual foi. O que ele ajusta nunca fica calado.
- A forma que sangra cresce nos outros arquivos só o necessário para continuar chegando à borda, até 1,5 vez o tamanho copiado. Quando precisa crescer mais, o arquivo fica com "Pede ajuste" e diz quanto ela cresceu e a que bordas ela chega. Isso vale também para a forma que você juntou a um texto num grupo. O fundo cresce o quanto precisar.
- "Confirmar família" abre "Conferir os N arquivos". Primeiro vêm os que pedem ajuste, depois os ajustados, e os iguais ficam recolhidos. Há um contador e um filtro.
- O arquivo girado aparece em pé, com a etiqueta "gira 90° na entrega". O giro acontece só na entrega.
- Na família sem edição, "Trocar arquivo de edição" escolhe outro arquivo para editar, com um clique e a confirmação na janela.
- Quando um arquivo pede ajuste e você prefere cuidar dele à parte, "Separar em família própria" o tira da família. Ele passa a ser editado nele mesmo. "Juntar de volta" o devolve.
- As famílias que você confirmou antes desta versão pedem a confirmação de novo, uma vez, também as sem edição. A tela diz por quê, acima do palco.
- A confirmação guarda o layout de cada arquivo como a janela mostrou. Se algum layout mudar antes do "Salvar e seguir", a tela pede que você confira e confirme de novo.

## 0.9.6 (17/11/2026): a sua aprovação vale

Correção do teste da 0.9.5 num job real. A família confirmada com "Pede ajuste" deixava os formatos "Sem layout" no passo 5, a caixa do texto editado continuava com a altura antiga, e cada valor de spec pedia dois cliques. Tudo foi conferido em arquivos sintéticos.

- Quando você confirma uma família, o layout dela vale, mesmo com "Pede ajuste". O Vapt guarda o aviso e segue. Os formatos chegam ao passo 5 com "Layout pronto".
- No passo 5, o formato que você aprovou com aviso mostra uma linha discreta "Aviso aceito por você", com o que o Vapt achou.
- Antes de confirmar, a família continua mostrando "Pede ajuste" e os motivos. Depois de confirmar, a marca vira "Aprovado por você", sem a cor de erro.
- O texto que você editou e que passa da borda de um arquivo não trava mais "Confirmar família". A tela avisa, e o render corta o texto na borda, como o palco mostra.
- O Vapt só para quando não dá para fazer a peça: falta uma letra na fonte, falta um arquivo ou há um erro do motor. Nesses casos, a tela diz o motivo.
- Se o "Salvar e seguir" grava o briefing e não consegue montar os layouts, a tela diz isso, e o botão volta ligado. O aviso fica no rodapé até os layouts serem montados. No passo 5, o formato sem layout de uma família confirmada mostra o motivo real.
- O job salvo na 0.9.5 com formatos "Sem layout": abra a tela e clique em "Salvar e seguir". O Vapt monta os layouts de novo.
- A família com texto editado que você confirmou antes da 0.9.6 pede a confirmação de novo, uma vez, porque a caixa do texto mudou. As outras continuam confirmadas.
- O arquivo que o Vapt não consegue montar, como o da quebra de linha sem medida, continua com "Pede ajuste" na família. A tela diz que ele fica sem layout, mesmo com a família confirmada.
- Depois de confirmar, a frase do aviso no palco deixa o vermelho de erro. No passo 5, o aviso aceito diz o que acontece, por exemplo "Uma parte do fundo fica fora do formato, na base."
- Quando o texto editado perde linhas, a caixa tracejada diminui junto. Ela tem a altura das linhas que você escreveu. Assim o Vapt não acusa mais sobreposição que não existe.
- Alinhar e mudar o tamanho de um texto editado usam a caixa das linhas que você escreveu.
- No passo 1, os valores de spec de cada formato ficam num cartão com caixas de marcar. "Marcar todos" marca tudo, e "Confirmar os marcados" confirma de uma vez, com uma janela que lista cada valor. Nada vem marcado.
- O valor em que as folhas discordam e o formato com duas medidas continuam pedindo a sua escolha, um por um.
- O cartão de cada formato mostra a medida, sem o código interno da folha. A janela de confirmar diz quantos valores entram, e a lista mostra cada um.
- No giro, o botão "Sem giro nos formatos que faltam" escolhe o giro de todos de uma vez. O formato em que a folha fala de giro fica para você escolher. Nada vem marcado.
- Na entrega, a peça que você aprovou com aviso e que passa da área segura da folha vai para os aprovados, com o aviso no relatório. Peso, tamanho e tipo do arquivo continuam reprovando.

## 0.9.5 (17/11/2026): o que você não mexeu fica parado

Correção do teste do KV A na 0.9.4, no passo das Famílias. No 970x250, aumentar só o texto de apoio fazia o título e a barra do fundo subirem juntos, até o título sair do formato. Tudo foi conferido em arquivos sintéticos.

- Quando você mexe num elemento, só ele anda. Os outros ficam no mesmo lugar e com o mesmo tamanho, em todos os arquivos da família.
- Isso vale para mover, mudar o tamanho, alinhar, editar o texto e apagar.
- O Vapt não reorganiza mais a peça depois da sua edição. Antes, ele refazia o encaixe e mudava elementos que você não tinha tocado.
- Se a sua edição deixa um elemento sobre outro, fora do formato, fora da área segura ou mais perto do que o KV pede, a tela avisa. Você decide o que fazer.
- A prévia e o "Salvar e seguir" continuam dando o mesmo resultado.
- O Tamanho agora vai até 1000%. O limite de 400% chegava cedo no título do 970x250. O teto de 1000% fica só para proteger de um número digitado errado.
- Se você alinha dois elementos juntos e depois mexe em um deles, o outro fica onde o alinhamento o deixou.
- Ir a 1000% e voltar a 100% pelo Tamanho devolve o elemento ao lugar de antes, mesmo quando ele passou das bordas no caminho.
- O palco fica com o mesmo zoom enquanto você edita. Os avisos que aparecem em cima dele não encolhem mais o desenho. Ajustar, o zoom e a troca de formato refazem o enquadramento.
- Mudar o tamanho pelo canto do elemento mostra a porcentagem final, como o campo Tamanho.
- Cada aviso aparece uma vez só na faixa de avisos e nas marcas dos arquivos.

## 0.9.4 (17/11/2026): as linhas do texto editado são as do DA

Correção do teste do KV A na 0.9.3, no passo das Famílias. O texto editado quebrava sozinho na largura da caixa, o "Aprovar quebra" não mudava nada, e o render do 970x250 parava com a mensagem genérica. Também ficou mais rápido escrever no texto. Tudo foi conferido em arquivos sintéticos.

- Clique duas vezes num texto do palco para escrever nele ali mesmo. O campo aparece sobre o texto, com a mesma fonte, o mesmo tamanho e a mesma cor. Enter quebra a linha. Ctrl+Enter, Tab ou um clique fora aplica, e Esc desiste.
- Pelo teclado, F2 abre o texto do elemento. Enter também abre, quando o texto já está escolhido.
- O campo cresce com a linha mais longa e nunca quebra sozinho. Se a fonte do job não tem uma letra, o aviso aparece e o texto que você escreveu continua no campo.
- Abrir o texto e sair sem mudar nada não grava edição. O botão "Editar texto" da barra continua abrindo o editor embaixo do palco.
- Um tremor da mão no clique não move mais o elemento. O arraste começa depois de 3 pixels na tela.

- O texto que você edita nunca quebra sozinho. As linhas são as que você escreve, com Enter no texto ou com o controle de quebra de linha.
- O texto fica com o mesmo corpo de letra. A caixa cresce até a linha mais longa, em volta do ponto de alinhamento do texto do KV.
- A proposta de quebra do Vapt e o botão "Aprovar quebra" saíram do texto editado. Um rascunho antigo com essa proposta numa família ainda não confirmada volta às linhas do texto e não trava a confirmação. A família já confirmada fica como você a confirmou.
- Quando o texto editado passa da borda de um arquivo da família, a miniatura dele fica marcada, uma faixa diz qual é o arquivo e leva até ele, e "Confirmar família" espera o ajuste.
- Antes do render, o Vapt confere o texto editado de novo. Se ele passa da borda de um formato, o render não começa, e a tela diz o formato e o que fazer. Nada muda no job.
- Se o render parar porque um texto passou da borda, a tela diz isso com o nome do formato. A mensagem genérica de problema fica só para o que o Vapt não sabe explicar.
- Uma família confirmada na 0.9.3 com texto editado pede "Salvar e seguir" de novo antes do render, para o Vapt medir o texto com as linhas novas. A tela diz isso com o nome do formato.
- O texto editado que encosta na borda do formato, dentro da folga que a tela aceita, também passa no render.
- A moldura do texto editado cresce com ele. O duplo clique na parte nova do texto abre a escrita.
- Na escrita no palco, a prévia fica na mesma altura do render, também com uma primeira linha vazia.
- No formato exibido pequeno, o palco aproxima antes de abrir a escrita, para as letras ficarem legíveis. A etiqueta de outro elemento não impede o duplo clique no texto.
- A faixa da borda diz "Ver o arquivo", como o resto do passo Famílias.

## 0.9.3 (16/11/2026): as famílias aparecem depois do Design system

Correção do teste do KV A na 0.9.2: com as funções e o Design system feitos, as famílias não apareciam, o "Salvar e seguir" não dava retorno e o passo das Famílias mandava de volta para Funções. Tudo foi conferido em arquivos sintéticos.

- A tela agora pergunta ao Vapt pelas famílias também depois de cada escolha do Design system. Antes, ela só perguntava depois de uma escolha de função, e quem fazia o Design system por último via a espera velha.
- Quando o Vapt ainda não consegue montar as famílias, o passo das Famílias diz o motivo concreto, com o nome das camadas, marca na lista o item que falta e leva ao lugar certo. A lista nunca fica toda verde junto com a espera.
- Todo motivo que o Vapt pode dar ganhou uma frase para o DA, com o passo onde ele se resolve.
- No KV A, o motivo mais provável é o retângulo de fundo e o grafismo, que se sobrepõem e andam juntos num bloco: as funções deles precisam da mesma regra de escala. O Design system mostra esse aviso no alto, e a contagem "Faltam" conta esse item.
- O "Salvar e seguir" fica desligado enquanto as famílias não aparecem, com o motivo ao lado. A frase "Tudo confirmado. Pode salvar." só aparece com todas as famílias confirmadas.
- Quando o Vapt recusa um clique ou uma escolha não é salva, o aviso aparece no rodapé, ao lado do "Salvar e seguir", com o motivo que o Vapt deu. O botão mostra "Conferindo" enquanto espera a resposta. A frase "Tente de novo" saiu dos casos em que tentar de novo não resolve.
- Quando uma escolha não é salva, o rodapé e o passo das Famílias dizem isso, com o motivo. Antes, a tela podia ficar dizendo "Salvando" sem salvar nada.
- O aviso de um clique recusado sai quando você muda alguma coisa ou troca de passo. O motivo aparece uma vez só, no rodapé, e o foco do teclado volta ao botão.
- A frase curta ao lado do "Salvar e seguir" diz o que fazer, como "Dê a mesma regra de tamanho às funções do bloco". As listas de camadas usam "e" no fim, e uma camada sem nome aparece como "sem nome".
- O botão "Ir para o Design system" mostra o aviso do motivo junto do cartão que resolve, também nas telas menores.
- A regra de bloco que veio de um briefing salvo fora da tela não se muda na tela. Quando ela trava as famílias, a tela diz para pedir ajuda ao Claude, em vez de mandar a um passo sem esse controle.

## 0.9.2 (16/11/2026): formatos digitados na tela

Para o job que chega sem folha de spec. Sem folha, o job não tinha formato nenhum, e as famílias nunca apareciam. Tudo foi conferido em arquivos sintéticos.

- No passo 1 da tela, em "Valores de spec", o bloco "Formatos sem folha de spec" recebe a largura e a altura de cada formato em pixels. Dá para colar vários de uma vez, separados por vírgula, como 1080x1920, 300x600.
- A tela avisa na hora o que não entendeu, o formato repetido e o tamanho fora do que o Vapt aceita.
- Uma janela de confirmação mostra os formatos, e eles entram já confirmados, com quem escreveu e quando. O Claude não escreve formatos.
- Os formatos aparecem em "Formatos e giro" e, com as funções e o Design system completos, nas famílias.

A tela também ficou mais clara para quem desenha:

- O Design system passou a ser o passo 3 e as Famílias o passo 4, porque as famílias dependem dele.
- Sem família para mostrar, o passo das Famílias explica por quê, mostra o que falta (formatos, funções, tamanho e âncora) e tem o botão para o lugar certo.
- No topo do passo 1, uma faixa diz o que trava o job e o que falta para as famílias, com o botão "Resolver aqui" ou "Escrever os formatos". Cada bloqueio também ganhou o botão que leva ao lugar onde ele se resolve.
- O motivo do "Salvar e seguir" desligado fica em destaque ao lado do botão, com "Ir até lá".
- As abas dos passos mostram o que já está feito e o que falta. A lista do que falta vem separada por passo.
- Na lista de camadas do passo 2 há busca pelo nome e o filtro "Só as sem função".
- Os nomes no palco ficaram curtos (função e camada); a regra aparece ao parar o mouse em cima e na linha do elemento escolhido. Sem elemento escolhido, a barra de edição mostra só Desfazer e Escolher vários.
- Texto maior nos passos de leitura, cinza mais escuro para ler melhor e botões desligados sem a transparência.
- Cada formato digitado tem o botão "Remover".
- Se a folha de spec trouxer o mesmo formato, vale a folha depois que a medida dela for confirmada, e a tela avisa. Antes disso, o formato que você escreveu continua no job. Se a folha sair, o formato digitado volta.
- Dá para escrever o milhar com ponto, como 1.080 x 1.920.
- Quando as funções e o Design system estão completos e as famílias ainda não aparecem, o passo das Famílias diz o motivo, com o nome das camadas, e o botão leva ao lugar certo.
- O aviso de que uma escolha não foi salva aparece em frase também nas telas menores.
- Na janela de confirmação, o botão que confirma fica em destaque, e o de remover fica na cor de aviso.
- Os botões desligados do passo 5 dizem por que estão desligados quando o mouse para em cima.
- No palco, o nome que ficaria em cima de outro sai da vista. O nome do elemento escolhido sempre aparece.
- A camada com transparência aparece sem o quadrado preto em volta.
- O formato que você escreveu aparece pela medida em "Formatos e giro", sem o código interno.
- Um formato escrito no modo de teste nunca chega ao render, à entrega nem ao padrão da marca.
- Um formato digitado só tem a medida: peso, área segura e faixas ficam sem regra do veículo.

## 0.9.1 (16/11/2026): texto como imagem

Para o KV que tem texto vivo no PSD, mas cuja fonte a agência nunca recebeu em arquivo. Tudo foi conferido em arquivos sintéticos.

- No passo 1 da tela, em "Fontes do job", cada fonte que falta ganha o botão "Não tenho esta fonte: usar o texto como imagem". A janela de confirmação mostra as camadas atingidas e o efeito, e a decisão fica gravada com quem decidiu e quando. O Claude não faz essa declaração.
- Com a decisão, o job deixa de parar nessa fonte. As camadas dela vão pelos pixels do próprio PSD e escalam como imagem, pela regra da função que o DA escolheu. Ampliar acima do tamanho do KV avisa, como em qualquer imagem.
- No palco, essas camadas aparecem com o selo "Texto como imagem": o texto não se edita e a linha não quebra ali.
- O botão também aparece quando o arquivo da fonte chegou, mas não confere com o PSD (outra versão da fonte, por exemplo).
- Se chegar depois o arquivo da fonte que confere, o texto volta a ser texto vivo, e a tela avisa. Um arquivo que não confere deixa a decisão valendo. O botão "Desfazer" (ou "Tirar a declaração") desfaz a decisão com um clique.
- Para o que vai ao Claude nada muda: a camada continua sendo texto e nunca vira miniatura no modo (a).
- O manifesto e o relatório da entrega registram a camada como texto como imagem por decisão do DA, sem recusar a entrega.

## 0.9.0 (13/11/2026): marca, sugestão de função e skills (M7c)

Com esta versão, o Claude pode sugerir a função de cada camada quando o diretor de arte pede, o Vapt guarda o padrão de cada marca da agência e as skills levam o DA da criação do job até a tela sem nenhum comando. Tudo foi conferido em arquivos sintéticos; a rodada com os KVs reais fica para quando o Duda decidir. Antes de usar, veja também "O que ainda não funciona nesta versão", no fim desta entrada.

### Sugestão de função, só quando o DA pede

- O job nasce sem modo de dados. O DA escolhe o modo no passo 1 da tela, e até a escolha nada do conteúdo do job vai ao Claude.
- Depois de gravar o modo (a) ou (b), a tela mostra a frase para escrever ao Claude: "quero sugestões". O Claude prepara as sugestões, o Vapt confere cada uma e a tela as mostra ao lado de cada função, com a alternativa e a fonte.
- A sugestão nunca vira função sozinha: só o clique do DA em "Usar" põe a função no briefing. Com a tela aberta, as sugestões novas aparecem com o aviso "Chegaram as sugestões do Claude", e o que o DA já fez não muda.
- No modo (a), vão ao Claude só as imagens de camadas sem texto. Ficam de fora o grupo, o objeto inteligente com texto dentro ou linkado, a camada escondida e a camada recortada sobre um texto; na dúvida, a camada fica de fora. A tela avisa que letra desenhada em pixel pode ir na imagem.
- Quando o modo muda, ou quando a agência baixa o teto, o Vapt refaz o que o Claude pode ler, e as sugestões do modo antigo saem da tela.
- O Vapt mede quantas sugestões batem com a função que o DA confirmou e o tempo do passo "Funções", com e sem sugestão na tela. Esses números ficam no job, fora do briefing, e o DA não vê.

### O padrão da marca

- No passo 1, o DA pode dizer de que marca é o job: uma das marcas da agência, "Marca nova" ou "Sem marca". Nenhuma vem marcada, e a escolha é opcional.
- Quando todos os formatos do job estão aprovados, a tela mostra o botão "Guardar o padrão desta marca". A janela mostra o que vai entrar no padrão (as regras de escala e as âncoras de cada função e o nome das faces) e pede a confirmação na própria janela.
- Cada registro vira uma versão nova do padrão. As versões anteriores ficam guardadas e nunca são apagadas, e registrar de novo o mesmo job sem mudança não cria versão.
- No job seguinte da mesma marca, o Design system mostra o padrão ao lado de cada função, com a versão e o job de origem. Nada fica preenchido: o DA usa o padrão com um clique em "Usar o padrão" ou escolhe outro valor.
- O padrão guarda só o nome das faces. Arquivo de fonte, edições de palco, versão da galeria e lockup de governo ficam no job.

### Biblioteca da agência

- A pasta onde o Vapt guarda o padrão de cada marca é escolhida pelo DA em `/plugin`, no plugin vapt, opção Configure, com cliques. Ela é opcional: sem ela, o job roda normal, sem marca, e a tela diz onde configurar.
- A pasta fica fora do plugin, por isso desinstalar ou atualizar o Vapt não apaga o padrão das marcas. A conferência da instalação diz se a pasta existe, se dá para gravar nela e se ela está num lugar que o Vapt apagaria.

### O Claude lê menos do job

- Dentro da pasta de um job, o Claude lê só o que o modo de dados permite: os pacotes preparados pelo Vapt, as imagens permitidas do modo (a) e as sugestões. O PSD, as fontes, o laudo, o briefing, as imagens geradas e a biblioteca da agência ficam fechados para ele, por qualquer ferramenta.
- O Claude nunca grava o padrão de uma marca nem o que o Vapt preparou para ele.

### Skills

- `novo-job` foi reescrita para quem não usa terminal: pede os caminhos completos do PSD e das fontes, com a dica de "Copiar como caminho", roda a preparação e abre a tela.
- Skills novas: `continuar` (retoma um job do ponto em que parou), `sugerir-funcoes` (as sugestões de função, só quando o DA pede, só nos modos a e b) e `ler-spec` (ajuda a ler uma folha de especificação nova; a confirmação de cada valor continua na tela).
- Nenhuma skill pede ao DA o modo, o teto, um valor ou uma regra no chat, e nenhuma manda o DA a um terminal. As recusas dos atos do DA e os textos das fases do job, que mandavam rodar comando, passaram a mandar o DA à tela.

### Para quem já usava a 0.8.0

- Configure a biblioteca da agência em `/plugin` se quiser guardar o padrão das marcas. Sem ela, nada muda no job.
- A versão do Vapt entra na impressão de cada formato. Um formato aprovado na 0.8.0 pode pedir render e aprovação de novo, uma vez, quando o job for salvo nesta versão.
- Ao abrir um job que já existia, o Vapt lê de novo as specs dele, uma vez, porque a biblioteca de specs passou a levar a versão nova. As confirmações de spec que o DA já fez entram nessa leitura.
- O pacote que o Claude lê é refeito no formato novo na primeira vez que o job é aberto.

### O que ainda não funciona nesta versão

- Entregar e trocar os parâmetros de entrega ainda não têm botão na tela. A entrega chega no próximo marco.
- Restaurar uma versão antiga do briefing ainda não existe; o histórico aparece só para leitura.
- O padrão de uma marca só aparece depois que a primeira campanha dela é registrada.
- Nos modos (a) e (b), os textos das camadas e, no (a), as imagens permitidas ficam na transcrição local da conversa até o DA apagar. A skill lembra disso ao fim de cada sugestão e ao fechar o job.

## 0.8.0 (12/11/2026): a tela corrige, renderiza e aprova (M7b)

Com esta versão, o diretor de arte corrige o briefing depois da aprovação, gera as imagens e aprova cada formato pela tela, sem comando. A entrega continua fora da tela: o botão de entregar fica para uma versão seguinte. Antes de usar, veja também "O que ainda não funciona nesta versão", no fim desta entrada.

### Corrigir sem perder o que já estava pronto

- Quando o DA muda alguma coisa depois de aprovar, o Vapt refaz só os formatos que a mudança atinge. Os outros continuam com a mesma imagem e com a aprovação que já tinham.
- Cada formato mostra, em frase simples, o que mudou desde a última versão. As versões do briefing ficam guardadas em ordem e aparecem para consulta.
- O texto que o DA editou no palco sai na imagem final com as mesmas linhas da prévia. Uma letra que a fonte do job não tem trava o render com uma mensagem clara.
- A família guarda o mesmo nome quando o DA muda os formatos dela, e a tela avisa quando uma família ganhou ou perdeu formatos e precisa ser confirmada de novo.

### Gerar as imagens e aprovar na própria tela

- O botão "Renderizar os afetados" gera as imagens de todos os formatos que pedem render, com uma confirmação só. O render nunca começa sozinho.
- A tela continua respondendo enquanto o render roda, mostra o andamento de cada formato e deixa cancelar entre uma etapa e outra.
- A aprovação é por formato: o DA marca os formatos, vê o arquivo final de cada um na janela e aprova. Quando o formato vai girado na entrega, a janela pergunta para que lado, com um desenho.
- Um painel mostra a situação de cada formato, o motivo e o histórico de versões.

### Editar a mestre da família

- O DA quebra a linha de um texto direto no palco, com as miniaturas dos outros formatos da família ao lado. A quebra vale para a família inteira.
- A quebra que o próprio DA faz já vale como aprovada. A quebra que o Vapt propõe pede um clique em "Aprovar quebra" antes de confirmar a família.
- O tempo para desenhar a mestre de cada família é medido e guardado junto do job, fora do briefing.

### Mais jeitos de mexer no palco

- Escolher vários elementos de uma vez (Shift e clique, o botão "Escolher vários" ou um retângulo) e mover ou mudar o tamanho do grupo inteiro.
- Alinhar pela margem ou pela área segura da folha, nas bordas e no centro.
- Dar o tamanho em porcentagem, de 25% a 400%.
- Passar da borda deixou de ser erro: o DA pode deixar um elemento sangrar. Um elemento que sai inteiro da peça ganha um aviso próprio.
- Quando o DA fura de propósito a distância mínima ou o tamanho mínimo, a peça mostra "Decisão do DA" e não cobra ajuste.
- O botão "Nomes" esconde as etiquetas dos elementos para facilitar o clique num palco cheio. O elemento escolhido continua com o nome.
- A ajuda "Como editar" lista todos os gestos do palco.

### A prévia mostra o que vai ser gravado

- A prévia da tela e o "Salvar e seguir" seguem a mesma regra. Um formato que o "Salvar e seguir" devolveria aparece na prévia com "Pede ajuste" antes da confirmação.
- O alinhamento automático move só o elemento que o DA acabou de mexer. Nenhum outro sai do lugar, e o elemento só encaixa numa linha que fica à frente do movimento: a seta anda 1 px nos dois sentidos.
- Por causa dessas duas correções, a família confirmada numa versão anterior pede uma nova confirmação, uma vez.

### Mais rápido

- O navegador que mede as quebras de linha fica aberto enquanto a tela estiver aberta. A prévia de uma quebra nova caiu de cerca de 1,1 s para cerca de 0,1 s.

### Para quem já usava a 0.7.0

- A aprovação feita na versão anterior pede uma nova aprovação do formato, uma vez.
- Toda família confirmada na 0.7.0 pede uma nova confirmação, uma vez, com ou sem edição.
- Ao abrir um job que já existia, o Vapt lê de novo as specs dele, uma vez, porque a biblioteca de specs passou a levar a versão nova. As confirmações de spec que o DA já fez entram nessa leitura.

### O que ainda não funciona nesta versão

- Trocar os parâmetros de entrega e entregar ainda pedem comando.
