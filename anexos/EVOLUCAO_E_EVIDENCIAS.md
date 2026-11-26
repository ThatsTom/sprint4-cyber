# Evolução desde a Sprint 3 e catálogo de evidências

**Challenge Sprint 4 · Cibersegurança Cognitiva**  
**Data:** 26/11/2026 · **Curso:** Tecnologia em Inteligência Artificial

## 1. Escopo e fontes identificadas

A Sprint 3 está registrada em [ThatsTom/sprint3-cyber na revisão 23744adc5487a1314ab9cc36d4915affb6a54db2](https://github.com/ThatsTom/sprint3-cyber/tree/23744adc5487a1314ab9cc36d4915affb6a54db2). O commit é de **01/09/2026, 09:18:12 -03:00** (`2026-09-01T12:18:12Z`), mensagem `att readme`. Consulta em **26/11/2026**. A data do commit é distinta da data de entrega acadêmica, que não está documentada nas fontes.

A referência final é [ThatsTom/agrishield na revisão a88d79239f43a9f7acad8a089f18ae2b3066ec0d](https://github.com/ThatsTom/agrishield/tree/a88d79239f43a9f7acad8a089f18ae2b3066ec0d), de **28/10/2026, 18:21:22 -03:00**. O [ZIP do código](../codigo_fonte/agrishield_a88d792.zip) possui SHA-256 `e82b52e5902b5c5f423b9e9b9e0f34252b78694bfa1f96cdcfc5a060165babfa`, correspondente ao `git archive` da revisão com prefixo `agrishield/`. As fontes também estão disponíveis na [árvore extraída](../codigo_fonte/agrishield/).

Os dois históricos completos foram consultados. `git merge-base a88d79239f43a9f7acad8a089f18ae2b3066ec0d 23744adc5487a1314ab9cc36d4915affb6a54db2` retornou **código 1, sem ancestral comum**. A raiz da Sprint 3 é `a13275d3b7a933932e6f9ade72e4cedea834b702`; a raiz do AgriShield é `b73487b46f8b700a71017e916e7b9eee65c8e3cb`. A comparação abaixo trata conteúdo, arquitetura e funcionalidades entre históricos independentes; não representa uma sequência de commits ou migração comprovada.

A revisão histórica completa da Sprint 3 está em [evidencias/sprint3/](../evidencias/sprint3/README.md), com os 23 arquivos originais, ZIP, metadados e manifesto por arquivo. O commit `2624934e0ac48b99c5da57fec74dbd033a446189`, de 15/09/2026, permanece somente como informação complementar da evolução interna do AgriShield. Ele não é a base acadêmica da Sprint 3.

Não foi encontrado registro que associe inequivocamente uma revisão à apresentação para a SOMPO. A identificação da Sprint 3 estabelece a fonte da comparação acadêmica, mas não comprova qual código foi demonstrado.

## 2. Comparação técnica por conteúdo

Os links **S3** e **Final** abaixo estão fixados nas revisões completas. Na cópia entregue, os caminhos correspondem respectivamente a `evidencias/sprint3/sprint3/` e `codigo_fonte/agrishield/`.

| Aspecto | Sprint 3 comprovada | Versão final documentada | Mudança ou relação identificada | Evidência |
|---|---|---|---|---|
| Origem e geração dos dados | `cenarios_demo` e `gerar_dados_aleatorios` simulam temperatura, umidade e timestamp por equipamento | Cadastro manual/CSV, NASA POWER, Open-Meteo e contexto geoespacial; o ETL legado admite simulação identificada | Origem substituída e contexto ampliado; não há prova de migração dos dados IoT | [S3 iot_simulator.py](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/iot_simulator.py#L14); [Final README fontes](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/README.md#L138) |
| Transmissão e recebimento | `enviar_dado` faz HTTP POST local em `/dados`; `do_POST` valida e recebe | Frontend consulta API FastAPI; backend consulta fontes e persistência | API substituída; receptor IoT da Sprint 3 não identificado na API final | [S3 server_iot.py](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/server_iot.py#L55); [Final main.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/app/main.py) |
| Armazenamento | `salvar_registro_jsonl` acrescenta uma linha por leitura em arquivo local | Tabelas Supabase; alternativas CSV, JSON e memória em fluxos específicos | Persistência substituída e ampliada; JSONL IoT não integrado | [S3 storage.py](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/storage.py#L16); [Final clima.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/persistencia/clima.py); [Final schema.sql](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/supabase/schema.sql) |
| Validação e qualidade dos dados | JSON objeto, identificador textual, timestamp ISO, números/nulos; dados ausentes ou suspeitos podem seguir para pontuação | Pydantic, validação CSV/cadastro, restrições do banco e cobertura mínima de exposição | Controles ampliados em outro domínio; regras de sensor não comprovadas na versão final | [S3 validar_payload_basico](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/server_iot.py#L21); [Final maquinarios.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/app/maquinarios.py); [Final score_exposicao.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/exposicao/score_exposicao.py) |
| Análise de situações suspeitas | Regras para calor, baixa umidade, ausência, repetição e valores fora da faixa física | Condições agroclimáticas, cinco perigos ambientais/territoriais e alertas de operação | Finalidade substituída; não se comprova continuidade do detector de anomalias de leitura ou detecção de ataque | [S3 analisar_leitura](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/risk_engine.py#L35); [Final etapa3_engenharia_variaveis.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/etl/etapa3_engenharia_variaveis.py); [Final politica.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/exposicao/politica.py) |
| Cálculo e classificação de risco | Soma de pontos por última leitura; BAIXO 0–2, MÉDIO 3–5, ALTO ≥6 | Score operacional 0–100 e exposição v1 0–100, com classes e janelas próprias | Conceito de score explicável mantido; regras, escalas e unidade de análise substituídas; números não comparáveis diretamente | [S3 classificar_nivel](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/risk_engine.py#L18); [Final README modelos](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/README.md#L181); [Final score_exposicao.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/exposicao/score_exposicao.py) |
| Identificação dos equipamentos | Campo `equipamento`, texto não vazio até 80 caracteres; agrupamento por esse nome | Inventário por fazenda, ID, tipo, marca, modelo, chassi e dados declarados de uso/seguro | Cadastro ampliado; identidade física/criptográfica do dispositivo não comprovada em nenhuma etapa | [S3 server_iot.py](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/server_iot.py#L25); [Final maquinarios.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/app/maquinarios.py) |
| Autenticação e autorização | Cabeçalho `X-API-Key` compartilhado; chave local de exemplo e opção de variável de ambiente | Supabase Auth, Bearer token, email confirmado, aprovação e papel administrativo; proteção geral condicionada à configuração | Controle de acesso de usuários ampliado; não substitui autenticação individual de sensores | [S3 do_POST](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/server_iot.py#L55); [Final autenticacao.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/app/autenticacao.py); [Final main.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/app/main.py) |
| Monitoramento e rastreabilidade | JSONL com leituras e resultados; `log_message` suprime log de acesso; resultados usam últimas entradas em ordem de arquivo | Origem, datas, versões, qualidade e último estado de jobs/dashboard/briefing; logs pontuais de erros | Metadados ampliados, com limites nas duas etapas; registro de dados e último estado não equivalem a auditoria completa | [S3 log_message](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/server_iot.py#L87); [S3 analisar_por_equipamento](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/risk_engine.py#L118); [Final clima.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/persistencia/clima.py) |
| Relatórios | JSON detalhado, CSV e resumo TXT por equipamento | PDF por fazenda/apólice e apresentação de indicadores/briefing na interface | Propósito de comunicar resultados mantido; formatos e foco substituídos/ampliados | [S3 reporting.py](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/reporting.py); [Final relatorio_pdf.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/app/relatorio_pdf.py) |
| Interface | CLI, mensagens de terminal e arquivos; relatório declara ausência de GUI | React/Vite com cadastros, inventário, mapas, dashboards, insights e login | Interface gráfica acrescentada; não comprova execução histórica integrada | [S3 main.py](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/main.py#L46); [S3 RELATORIO seção 8](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/RELATORIO.md); [Final App.jsx](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/frontend/src/App.jsx) |
| Uso de inteligência artificial | Motor determinístico; relatório declara ausência de machine learning; sem chamada de LLM identificada | LLM gera briefing estruturado e explicações, com contexto selecionado, validação e cache; scores calculados no backend | Recurso interpretativo de IA acrescentado; não há migração das regras para cálculo por LLM | [S3 risk_engine.py](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/risk_engine.py); [Final servico_insights_ia.py](https://github.com/ThatsTom/agrishield/blob/a88d79239f43a9f7acad8a089f18ae2b3066ec0d/backend/app/servico_insights_ia.py) |

A Sprint 3 comprova **IoT simulado → HTTP → JSONL → regras → score → classificação → JSON/CSV/TXT**. A versão AgriShield comprova outra arquitetura: **cadastro e fontes agroclimáticas/geoespaciais → FastAPI/ETL → persistência → scores e alertas → React/PDF/briefing**. A busca documental nos diretórios de aplicação `backend/`, `frontend/src/` e `api/` não identificou `iot_simulator`, `server_iot`, `dados_iot`, `X-API-Key` nem MQTT. Não foi encontrada rota de recepção do payload IoT da Sprint 3 ou código de integração entre os módulos. Isso não elimina o IoT histórico; limita a afirmação de continuidade técnica. Uma futura integração exigiria implementação e evidência próprias, incluindo identidade de dispositivos e segurança de mensagens.

### 2.1 Cenário demo esperado e conjunto histórico salvo

O README e o guia de validação da Sprint 3 descrevem o demo com **7 leituras e 5 equipamentos**. Os valores esperados são `sensor_02` MÉDIO/4, `sensor_03` BAIXO/0, `sensor_04` MÉDIO/5, `sensor_05` ALTO/7 e `trator_01` ALTO/6. Esses valores correspondem ao cenário implementado em `cenarios_demo`, sem comprovar sua execução histórica.

A revisão preservada contém **30 leituras e 4 equipamentos**, com os seguintes resultados concordantes entre JSON, CSV e TXT:

| Equipamento | Leituras no JSONL | Score salvo | Nível salvo | Regras preservadas |
|---|---:|---:|---|---|
| bomba_04 | 9 | 6 | ALTO | temperatura alta; umidade baixa; repetição |
| sensor_02 | 5 | 0 | BAIXO | Nenhuma |
| sensor_03 | 7 | 3 | MÉDIO | Dados incompletos |
| trator_01 | 9 | 2 | BAIXO | Temperatura alta |

Fontes: [leituras históricas](../evidencias/sprint3/sprint3/data/dados_iot.jsonl), [JSON](../evidencias/sprint3/sprint3/resultados/resultado_risco.json), [CSV](../evidencias/sprint3/sprint3/resultados/resultado_risco.csv) e [TXT](../evidencias/sprint3/sprint3/resultados/resumo.txt). Os timestamps das leituras estão em 29/08/2026 UTC, anteriores ao commit. São dados simulados; não comprovam medições de equipamentos físicos, execução de um comando específico nem data da entrega acadêmica. O motor seleciona a última e a penúltima entradas por equipamento na ordem do arquivo, sem ordenar por timestamp.

O conjunto salvo tem **2 equipamentos BAIXO, 1 MÉDIO e 1 ALTO**, denominador 4. Não representa a mesma população dos maquinários cadastrados, observações diárias, dashboards ou últimos jobs do AgriShield.

### 2.2 Testes implementados e ausência de registro de execução

A Sprint 3 contém **12 métodos de teste**, sete em `tests/test_risk_engine.py` e cinco em `tests/test_server_validation.py`, além do validador e de comandos de execução. A presença desses arquivos comprova testes implementados. Não foi localizado log bruto de uma execução histórica bem-sucedida; a frase de sucesso em `VALIDACAO.md` é resultado esperado do roteiro.

## 3. Cronologia e evolução complementar do AgriShield

| Marco | Data e procedência | Interpretação |
|---|---|---|
| Sprint 3 `23744adc5487a1314ab9cc36d4915affb6a54db2` | 01/09/2026, 09:18:12 -03:00; metadados Git | Código e evidências da Sprint 3; data acadêmica não documentada |
| AgriShield `2624934e0ac48b99c5da57fec74dbd033a446189` | 15/09/2026, 15:28:06 -03:00; histórico próprio | Marco complementar de outro histórico; não substitui a Sprint 3 |
| AgriShield `a88d79239f43a9f7acad8a089f18ae2b3066ec0d` | 28/10/2026, 18:21:22 -03:00; Git e ZIP conferidos | Código final disponível; vínculo com apresentação SOMPO não comprovado |
| Consulta às fontes | 26/11/2026 | Leitura dos históricos, código e evidências existentes |

No histórico interno do AgriShield, a base de setembro já continha fontes climáticas e territoriais, exposição v1, parâmetros, briefing LLM, PDF e Supabase. Entre essa base e outubro, os registros documentam autenticação e aprovação, inventário de máquinas, confirmação de localização, correção de arquivamento (`a5bea7b`), autenticação Earth Engine por WIF/OIDC (`a0cac69`), explicações hídricas (`c414ae6`) e explicações por perigo (`6804aae`), além da documentação e galeria (`97c7bd7`). Esses são movimentos internos do AgriShield, sem atribuí-los a uma migração Git da Sprint 3. Fontes complementares: [histórico original](../evidencias/arquivos_originais/historico_git.txt) e [comparação original](../evidencias/arquivos_originais/comparacao_git.txt).

Datas de commit e presença de código não comprovam aprovação da SOMPO, execução integrada ou disponibilidade de produção. Os mecanismos de segurança implementados e suas evidências são diferenciados no [anexo de segurança](SEGURANCA_E_RASTREABILIDADE.md).
## 4. Catálogo das capturas preexistentes

As onze imagens foram produzidas em **28/10/2026**, conforme a [procedência original](../evidencias/arquivos_originais/procedencia_screenshots.md). Utilizam componentes reais React com respostas locais demonstrativas. O login não autenticou uma conta; o briefing foi escrito editorialmente, sem chamada à LLM. Todas possuem identificação de dados demonstrativos. A renderização documentada não comprova integração com o backend ou coleta real.

| ID | Material anexado | O que permite observar |
|---|---|---|
| E01 | [01-visao-geral.png](../evidencias/imagens/01-visao-geral.png) | Apresentação do score, distribuição operacional, alertas e fatores |
| E02 | [02-clientes-apolices.png](../evidencias/imagens/02-clientes-apolices.png) | Organização de propriedades, filtros e ações cadastrais |
| E03 | [03-maquinarios.png](../evidencias/imagens/03-maquinarios.png) | Inventário e situação declarada dos seguros |
| E04 | [04-cadastro-fazenda.png](../evidencias/imagens/04-cadastro-fazenda.png) | Campos e organização do formulário |
| E05 | [05-riscos-score.png](../evidencias/imagens/05-riscos-score.png) | Parâmetros do modelo de exposição |
| E06 | [06-insights.png](../evidencias/imagens/06-insights.png) | Radar de decisão e apresentação do briefing |
| E07 | [07-insights-briefing.png](../evidencias/imagens/07-insights-briefing.png) | Estrutura editorial de prioridades, ações, perguntas e limitações |
| E08 | [08-insights-mobile.png](../evidencias/imagens/08-insights-mobile.png) | Layout responsivo em cenário móvel |
| E09 | [09-operacoes-territorio.png](../evidencias/imagens/09-operacoes-territorio.png) | Indicadores territoriais e mapa |
| E10 | [10-exposicao-maquinario.png](../evidencias/imagens/10-exposicao-maquinario.png) | Apresentação da exposição e comparação histórica |
| E11 | [11-login.png](../evidencias/imagens/11-login.png) | Interface de entrada por e-mail |

Os arquivos `docs/docs_*.png` e `output/insights-production-mobile.png` do projeto são cópias sincronizadas dessas capturas. O termo “production” no nome móvel é legado, não prova de captura em produção; não se contabilizam essas cópias como evidências independentes.

## 5. Arquivos, registros e resultados locais

| ID | Arquivo preexistente anexado | Evidência e limite |
|---|---|---|
| E12 | [relatorio_agrishield_exemplo.pdf](../evidencias/arquivos_originais/relatorio_agrishield_exemplo.pdf) | Saída PDF de exemplo existente; não comprova a versão ou ocasião da apresentação |
| E13 | [frontend-local.stdout.log](../evidencias/arquivos_originais/frontend-local.stdout.log) | Inicialização do Vite 5.4.10 na porta 5173 e reinicializações; não comprova validação integrada |
| E14 | [frontend-local.stderr.log](../evidencias/arquivos_originais/frontend-local.stderr.log) | Arquivo vazio; ausência de conteúdo não equivale a ausência de falhas no sistema |
| E15 | [fazendas.csv](../evidencias/arquivos_originais/fazendas.csv) | Base local com 16 propriedades em 9 UFs; não representa automaticamente o cadastro remoto |
| E16 | [fazendas_geoespaciais.csv](../evidencias/arquivos_originais/fazendas_geoespaciais.csv) | 18 registros: 16 `sucesso` e 2 `erro`, datados de 14 a 26/08/2026, com fontes, qualidade e erros |
| E17 | [parametros_score.csv](../evidencias/arquivos_originais/parametros_score.csv) | 22 linhas de configuração; evidencia parâmetros armazenados, sem validar calibração atuarial |
| E18 | [maquinarios_exemplo_importacao.csv](../evidencias/arquivos_originais/maquinarios_exemplo_importacao.csv) | 10 equipamentos sintéticos para importação; não equivale a 10 máquinas efetivamente analisadas |

O CSV geoespacial contém registros sem correspondência no cadastro local vigente; as contagens não descrevem necessariamente a mesma população. Um erro preservado indica ausência de configuração Earth Engine. Esses registros evidenciam problemas de qualidade dos dados e dependências de configuração.

O documento original `sobre_o_projeto/README.md`, linha 47, **relata** build concluído, nove testes específicos de IA no backend e doze no frontend, com mocks. Não foi localizado log bruto correspondente. O relato é evidência documental secundária; não comprova aprovação da suíte completa ou validação dos serviços externos.

## 6. Comprovação da apresentação e pendência remanescente

Os materiais disponíveis incluem o código de referência, documentação técnica, galeria demonstrativa, PDF de exemplo, CSVs, logs locais e registros remotos previamente extraídos. Não foi localizado material que associe inequivocamente uma versão à apresentação para a SOMPO. A menção institucional nos documentos ou no nome de uma pasta não comprova a ocasião, a data, a revisão demonstrada ou aprovação da empresa.

A correspondência histórica depende de **um registro da apresentação com data e identificação da versão**, como slides com referência ao commit, ata ou publicação que estabeleça essa associação. A revisão apresentada permanece sem identificação documental. Os campos de registro e as fontes disponíveis estão em [Histórico da apresentação](HISTORICO_APRESENTACAO.md).

As onze capturas apresentam respostas de API simuladas, dados demonstrativos, login sem autenticação real e briefing editorial. Elas não constituem registro da apresentação. Dados recebidos, último estado de processamento e histórico completo de auditoria são categorias distintas de rastreabilidade.
