# AgriShield Documentação Final da Solução

**CHALLENGE SPRINT 4 — Cibersegurança Cognitiva**

**Curso:** Tecnologia em Inteligência Artificial  
**Disciplina:** Cibersegurança Cognitiva  
**Projeto:** AgriShield — análise agroclimática e apoio à avaliação de exposição de maquinário agrícola  
**Data:** 26 de novembro de 2026  
**Dados do banco:** 25 de novembro de 2026

| Integrante | RM |
|---|---|
| Matheus Guerra dos Santos | 572694 |
| Luiz Henrique de Paiva Alves Pinto | 572177 |
| Victor Hugo Mielle Bernardes da Silva | 571138 |
| Thomas Ribeiro de Holanda | 570446 |
| Matheus Rodrigue de Carvalho Pedro | 571106 |

## Resumo executivo

O AgriShield reúne cadastro de propriedades, inventário de máquinas, dados meteorológicos, contexto territorial e indicadores explicáveis para apoiar a análise de operações agrícolas. A versão disponível utiliza React/Vite, FastAPI e Supabase, calcula scores determinísticos e apresenta alertas operacionais, relatórios e briefings assistidos por inteligência artificial.

O banco associado ao projeto contém 12 tabelas `agrishield_*`. Em 25/11/2026, a base reunia 17 fazendas em 9 UFs, 10 máquinas cadastradas, 504 registros climáticos, 14 resumos de dashboard e 12 briefings persistidos. Esses registros possuem datas de referência próprias e representam os estados armazenados, sem corresponder ao total histórico de operações.

A segurança combina autenticação de usuários pelo Supabase, aprovação de acesso na aplicação, validação no backend, restrições de integridade no banco e controles de formato e conteúdo para a LLM. A rastreabilidade preserva fonte, versões, estados de processamento e datas. Os registros de último estado não constituem uma trilha imutável de auditoria.

Este trabalho compara a [Sprint 3 na revisão 23744adc5487a1314ab9cc36d4915affb6a54db2](https://github.com/ThatsTom/sprint3-cyber/tree/23744adc5487a1314ab9cc36d4915affb6a54db2), de 01/09/2026, com o AgriShield `a88d79239f43a9f7acad8a089f18ae2b3066ec0d`, de 28/10/2026. As capturas do AgriShield utilizam dados demonstrativos. Os materiais disponíveis não estabelecem o vínculo entre essa revisão final e a apresentação à SOMPO.

## 1 Visão geral da solução

### 1.1 Objetivo e problema atendido

A solução organiza informações dispersas de propriedades e máquinas para ajudar o analista a reconhecer condições ambientais que exigem atenção, conferir o cadastro e discutir prioridades com o responsável local. O sistema dá visibilidade às fontes e aos fatores que sustentam cada indicador, reduzindo a dependência de uma interpretação isolada do número final.

O resultado é apoio à decisão. Os scores são índices acadêmicos de condição operacional e exposição ambiental; não estimam probabilidade atuarial de sinistro nem comprovam falha física de uma máquina. O inventário fornece contexto de frota e seguro, enquanto a exposição é calculada no contexto da fazenda.

### 1.2 Componentes e fluxo de funcionamento

O frontend concentra cadastro, consulta, mapas, inventário, alertas e relatórios. A API FastAPI valida requisições, coordena serviços e acessa os repositórios. As fontes externas incluem NASA POWER, Open-Meteo e dados SRTM/MERIT Hydro via Earth Engine. INMET e MapBiomas possuem integrações específicas, sem registros persistidos no recorte consultado.

O fluxo efetivo é: **cadastro e fontes externas → API e ETL → persistência → engenharia de variáveis → scores e alertas → interface, PDF e briefing IA**. O Supabase Auth participa do acesso dos usuários; o acesso às tabelas de negócio ocorre pelo backend.

![Arquitetura final documentada a partir do código](evidencias/diagramas/arquitetura.png)

Figura 1. Arquitetura do AgriShield e fluxo entre interface, API, fontes de dados, persistência, scores e briefing.

### 1.3 Correspondência com o contexto do desafio

O fluxo IoT simulado existe na Sprint 3: geração em Python, envio HTTP, recebimento, armazenamento JSONL e análise por regras. As leituras não são medições comprovadas de dispositivos físicos. Na versão final examinada do AgriShield, a entrada identificada é cadastro manual/CSV e consulta a fontes agroclimáticas e geoespaciais. Horímetros são informações cadastradas; não foi identificada integração do simulador ou do servidor IoT da Sprint 3, ingestão contínua de sensores ou MQTT.

O armazenamento, a análise, o cálculo de scores, a organização da frota e a geração de relatórios estão implementados nas formas descritas para cada etapa. Na Sprint 3, regras sinalizam incompletude, repetição e valores fisicamente suspeitos; no AgriShield, predominam condições ambientais e operacionais. Não foi identificado detector de intrusão ou de ataques em nenhuma das implementações. A integração IoT ao AgriShield e a autenticação criptográfica dos dispositivos permanecem futuras.

## 2 Arquitetura final e associação ao Supabase

### 2.1 Organização técnica

| Camada | Implementação e responsabilidade |
|---|---|
| Interface | React 18.3.1, Vite 5.4.10 e Leaflet; formulários, mapas, painéis e componentes explicativos |
| API | FastAPI 0.115.0, Uvicorn e Pydantic; rotas, autenticação e validação |
| Domínio e processamento | ETL operacional, motor de exposição v1 e serviços de composição e apresentação |
| Persistência | Cliente REST Supabase; alternativas CSV, JSON e memória em fluxos locais específicos |
| Identidade | Supabase Auth com OTP/magic link e perfil de aprovação da aplicação |
| IA | Serviço de briefing com contexto estruturado, JSON Schema e validação Pydantic |
| Relatórios | PDF por apólice via ReportLab e recursos de impressão da interface |
| Publicação | Entrada ASGI em `api/index.py` e configurações de publicação existentes no repositório |

O banco remoto foi associado pelo host configurado no backend: `xqlbzrqoqmgjdwpehecd.supabase.co`, projeto **Projeto Comercial**. É um ambiente compartilhado. A documentação considera apenas os objetos relacionados ao AgriShield; as demais aplicações desse ambiente não fazem parte do trabalho.

### 2.2 Tabelas e sua função no trabalho

Todas as tabelas abaixo estão no schema `public` e usam o prefixo `agrishield`. Os módulos responsáveis pelo acesso ao banco estão em `codigo_fonte/agrishield/`.

| Tabela | Registros | Associação à solução |
|---|---:|---|
| agrishield_fazendas | 17 | Cadastro central, apólices, localização e arquivamento |
| agrishield_maquinarios | 10 | Inventário manual/CSV, uso declarado e seguros |
| agrishield_coordenadas_cep | 5 | Base auxiliar de localização por CEP |
| agrishield_geoespacial | 17 | Contexto territorial, fontes, qualidade, erros e versões |
| agrishield_parametros_score | 22 | Pesos e fatores configuráveis do modelo de exposição |
| agrishield_clima_observacoes | 504 | Dados diários e variáveis derivadas, com origem identificada |
| agrishield_dashboard | 14 | Último resumo de condição operacional por fazenda |
| agrishield_jobs_climaticos | 4 | Último estado de processamento climático por fazenda |
| agrishield_inmet | 0 | Persistência prevista para a integração INMET |
| agrishield_mapbiomas | 0 | Persistência prevista para a integração MapBiomas |
| agrishield_insights_ia | 12 | Último briefing por fazenda, modelo, hash e metadados |
| agrishield_login | 7 | Perfis, papéis, aprovação e último acesso de usuários |

A chave `id_fazenda` relaciona o cadastro a oito tabelas dependentes. Máquinas e observações climáticas admitem vários registros por fazenda; dashboard, geoespacial, jobs, INMET, MapBiomas e insights mantêm no máximo um registro por fazenda. O login referencia `auth.users`; não estabelece propriedade ou segregação das fazendas por usuário.

![Relacionamentos das tabelas do AgriShield](evidencias/diagramas/relacionamentos.png)

Figura 2. Relações confirmadas no catálogo remoto. CEP e parâmetros são bases auxiliares sem FK para fazendas. O dicionário completo, as chaves e os consumidores de cada tabela estão em `anexos/MAPEAMENTO_SUPABASE.md`.

### 2.3 Separação entre scores e interpretação por IA

O score operacional do dashboard varia de 0 a 100 e combina regras de chuva, umidade, condição do dia e informações do cadastro. Sua classificação é **Ideais abaixo de 35; Atenção de 35 a 59; Restrição a partir de 60**. A distribuição operacional de 30 dias é outro indicador, calculado com classificações diárias.

O modelo de exposição `AGRISHIELD-EQUIP-v1.0` combina cinco perigos: exposição hídrica, trafegabilidade, instabilidade, incêndio e tempestades. Considera janelas de 90 dias e comparação com os 90 dias anteriores. As classes são **Normal abaixo de 25; Atenção de 25 a 49; Alerta de 50 a 74; Crítico a partir de 75**, condicionadas à disponibilidade e à qualidade das entradas. A política considera cobertura mínima de 80%; ausência de qualidade em perigo participante pode tornar o score indisponível.

No banco, os pesos vigentes são 40% hídrico, 15% trafegabilidade, 20% instabilidade, 15% incêndio e 10% tempestades. Os padrões do código são 30%, 25%, 20%, 15% e 10%. A diferença entre parâmetros vigentes e padrão precisa ser preservada para reproduzir a análise. Esses pesos pertencem à exposição v1, não ao score operacional do dashboard.

A LLM interpreta um contexto montado pelo backend e redige o briefing; não calcula os scores. O módulo hídrico v2 é experimental e não substitui automaticamente o motor v1. Fontes: `backend/etl/etapa3_engenharia_variaveis.py`, `backend/exposicao/politica.py`, `backend/exposicao/score_exposicao.py` e `backend/app/servico_insights_ia.py`.

## 3 Evolução desde a Sprint 3

### 3.1 Fontes e método de comparação

A Sprint 3 corresponde ao commit `23744adc5487a1314ab9cc36d4915affb6a54db2`, de 01/09/2026 às 09:18:12 -03:00. A referência final do AgriShield é `a88d79239f43a9f7acad8a089f18ae2b3066ec0d`, de 28/10/2026 às 18:21:22 -03:00. Os repositórios foram consultados em 26/11/2026. A data de entrega acadêmica da Sprint 3 e a associação da revisão final à apresentação SOMPO não constam dos registros disponíveis.

A consulta aos dois históricos completos confirmou ausência de ancestral comum: `git merge-base` retornou código 1, sem ancestral. A comparação é por conteúdo, arquitetura e funcionalidades. O commit `2624934` pertence ao histórico interno do AgriShield e permanece apenas complementar. A procedência e as raízes Git estão no [anexo de evolução](anexos/EVOLUCAO_E_EVIDENCIAS.md).

### 3.2 Comparação das implementações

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

A Sprint 3 segue o fluxo **IoT simulado → HTTP → JSONL → regras → score → classificação → JSON/CSV/TXT**. O AgriShield utiliza **cadastro e fontes agroclimáticas/geoespaciais → FastAPI/ETL → persistência → scores e alertas → React/PDF/briefing**. Nos diretórios `backend/`, `frontend/src/` e `api/` do AgriShield não há integração com `iot_simulator`, `server_iot`, `dados_iot` ou `X-API-Key`, nem ingestão MQTT. A integração futura do pipeline IoT exige contrato de recepção, identidade dos dispositivos e segurança das mensagens.

### 3.3 Continuidade técnica e qualidade

A continuidade entre as etapas está no fluxo de dados, nas regras explicáveis, no score, na classificação e na comunicação de resultados. O AgriShield amplia fontes, persistência, interface, autenticação de usuários e interpretação por IA, mas substitui a unidade e as regras de análise. A detecção de anomalias das leituras e a ingestão HTTP IoT da Sprint 3 não estão presentes no fluxo final. Essas mudanças alteram o domínio e a arquitetura, sem caracterizar uma migração do código IoT.

Na evolução interna do AgriShield entre setembro e outubro, autenticação/aprovação, inventário, confirmação de localização e explicações por perigo foram ampliados. Fontes climáticas, exposição v1, PDF, parâmetros, Supabase e briefing já existiam no marco interno de setembro. A validação de cadastros, as datas, origens e versões contribuem para a rastreabilidade; segregação por organização e histórico completo de ações permanecem oportunidades futuras.

## 4 Validação e evidências de funcionamento

### 4.1 Materiais preexistentes

A validação reúne 11 capturas de interface, um PDF de exemplo, logs locais do Vite, CSVs e relatos de testes do desenvolvimento. Os dados do Supabase correspondem à consulta de 25/11/2026. Os resultados apresentados utilizam esses materiais existentes, sem novas execuções funcionais.

| Evidência | O que permite observar | Limite de interpretação |
|---|---|---|
| 11 capturas de interface | Componentes, navegação visual e apresentação dos indicadores | APIs simuladas, dados demonstrativos e briefing editorial; login sem autenticação real |
| PDF de exemplo existente | Saída de relatório já produzida | Não identifica a versão ou data da apresentação à SOMPO |
| stdout/stderr do Vite | Inicialização local do frontend e reinicializações registradas | Não comprova integração completa, aprovação de testes ou produção |
| CSVs históricos | Cadastros, parâmetros, contexto territorial e exemplo de importação | População local diferente da população remota |
| Registros persistidos no Supabase | Dados climáticos, estados concluídos, datas e modelos registrados | Recorte atual, sem garantia de correspondência com a apresentação |
| Relato anterior de testes | Documento informa build, 9 testes backend IA e 12 frontend com mocks | Log bruto de execução não localizado |

### 4.2 Exemplos visuais

![Visão geral com dados demonstrativos](evidencias/imagens/01-visao-geral.png)

Figura 3. Dashboard com score, condições e alertas em cenário demonstrativo. Os valores da imagem são distintos das contagens do banco remoto.

![Inventário com dados demonstrativos](evidencias/imagens/03-maquinarios.png)

Figura 4. Inventário e seguros em cenário demonstrativo, com quantidades distintas dos agregados do banco.

![Explicação de exposição com dados demonstrativos](evidencias/imagens/10-exposicao-maquinario.png)

Figura 5. Painel de exposição e explicação dos fatores em cenário demonstrativo. Fonte: [Procedência das capturas](evidencias/PROCEDENCIA_CAPTURAS.md).

### 4.3 Exemplo de dado processado já armazenado

O registro climático da fazenda de identificador 6, com referência em **21/10/2026**, apresenta origem `nasa_power`, temperatura média de **22,52 °C**, precipitação de **30,48 mm**, umidade relativa de **66,14%**, zero dias consecutivos sem chuva e condição diária **Ideais**. A unidade de análise desse registro é a fazenda, sem avaliação individual de máquina.

As amostras reduzidas estão em `evidencias/supabase/amostras_sem_dados_pessoais.json`. Foram omitidos nomes, contatos, endereços completos, credenciais e textos de briefing da extração remota.

### 4.4 Evidências históricas da Sprint 3

A árvore original, o relatório Word, README, relatório Markdown, guia de validação, módulos Python, testes e saídas foram preservados em [evidencias/sprint3](evidencias/sprint3/README.md), com revisão, datas e hashes. A cópia foi consultada em 26/11/2026; seu commit é de **01/09/2026 às 09:18:12 -03:00**, ou 12:18:12 UTC. A data de entrega acadêmica não foi documentada pelos materiais examinados.

O README e o guia descrevem um modo demo de **7 leituras e 5 equipamentos**. O arquivo histórico `data/dados_iot.jsonl`, porém, contém **30 leituras de 4 equipamentos**. Os resultados JSON, CSV e TXT correspondem ao conjunto salvo de 30 leituras, distinto do cenário demo. Existem testes implementados, mas não há registro bruto disponível de sua execução histórica bem-sucedida.

## 5 Segurança da informação e segurança cognitiva

### 5.1 Integridade e proteção dos dados

O banco impõe chaves primárias, chaves estrangeiras, unicidade e verificações de coerência. Há unicidade de chassi por fazenda; validações relacionam existência de seguro, seguradora e vencimento; os formulários e a importação CSV passam por validações no backend. Esses controles reduzem inconsistências estruturais, mas não confirmam que uma informação declarada corresponde à realidade física.

As 12 tabelas estão com RLS ativo, sem policies e sem grants diretos a `anon`, `authenticated` ou `PUBLIC` entre os papéis consultados. O `service_role` tem permissões amplas e é utilizado pelo backend. Esse desenho impede acesso direto pelos papéis públicos nas condições catalogadas, mas depende da autorização na API porque o backend privilegiado pode contornar RLS. Não há isolamento de dados por dono de fazenda implementado nesse modelo.

As chaves secretas ficam na configuração do backend; a chave pública de autenticação no frontend tem função distinta. O código inclui templates de ambiente, sem arquivos de configuração com credenciais reais. A extração do banco contém metadados, agregados e amostras reduzidas. Não há implementação própria de criptografia em repouso; as configurações de infraestrutura do provedor ficam fora do escopo desta análise.

### 5.2 Autenticação e controle de acesso

O frontend utiliza OTP/magic link pelo Supabase Auth. Quando a proteção da API está habilitada, o backend valida o Bearer token consultando `/auth/v1/user`, exige email confirmado e verifica o perfil e o status de acesso da aplicação. A administração de usuários exige o papel administrativo e aprovação.

As rotas `/api/auth/*` são protegidas. Nas demais rotas `/api/*`, a proteção depende de `AGRISHIELD_AUTH_REQUIRED`; na Vercel ela é ativada por padrão se a variável não for informada. A execução documentada orienta configurar `AGRISHIELD_AUTH_REQUIRED=true` explicitamente. CORS é configurável por `ALLOWED_ORIGINS`; a restrição de origem não substitui autenticação.

Os usuários aprovados compartilham o conjunto de dados. A alteração de parâmetros de score não possui uma exigência adicional de administrador na rota atual. O encerramento por 15 minutos de inatividade é implementado no navegador com saída local; não comprova revogação imediata do token no servidor.

### 5.3 Autenticidade de dispositivos

Na Sprint 3, o campo textual `equipamento` distingue grupos de leituras e o cabeçalho `X-API-Key` verifica uma chave compartilhada. Essa chave não comprova a identidade individual de cada dispositivo. No AgriShield, a autenticação é de usuários e a origem das fontes meteorológicas e territoriais é lógica. Em nenhuma etapa há comprovação de certificados de sensores, assinatura de mensagem, mTLS ou proteção criptográfica contra replay. Cadastrar chassi e horímetro também não autentica um dispositivo. Esses controles seriam necessários para uma futura integração IoT ao AgriShield.

### 5.4 Segurança cognitiva da LLM

O serviço de IA recebe um contexto selecionado no backend, com modelo e versão de prompt definidos. As instruções orientam não inventar dados, não modificar scores, apoiar afirmações em dados enviados, registrar limitações e exigir confirmação local. O retorno de uma nova geração utiliza JSON Schema estrito e validação Pydantic.

A LLM não tem acesso livre ao banco nem consulta as fontes por iniciativa própria nesse fluxo. O parâmetro `store:false` é usado no pedido ao provedor, enquanto a aplicação pode persistir o briefing em sua própria tabela de cache. Respostas recuperadas desse cache não passam pela mesma revalidação de uma nova geração.

O hash SHA-256 identifica o contexto, o modelo e a versão do prompt para cache e reprodutibilidade. Ele não é assinatura digital das observações nem prova de não adulteração. Instruções e validação de formato reduzem erros, mas não comprovam resistência a prompt injection ou ausência de alucinação. A revisão humana permanece necessária antes de decisões sobre operação ou seguro.

### 5.5 Evoluções futuras

As melhorias futuras incluem segregação por organização/fazenda, autorização mais restrita para parâmetros, trilha de auditoria com autoria e histórico, limites de requisição e monitoramento de abuso, revalidação de cache da IA e avaliação sistemática de respostas. A integração IoT ao AgriShield também exige autenticação criptográfica de dispositivos e integridade de mensagens.

O detalhamento de ameaças, controles e limites está em `anexos/SEGURANCA_E_RASTREABILIDADE.md`. Referências oficiais para interpretar o desenho: [Row Level Security](https://supabase.com/docs/guides/database/postgres/row-level-security) e [API keys](https://supabase.com/docs/guides/api/api-keys).

### 5.6 Controles e limites da Sprint 3

O servidor [server_iot.py](evidencias/sprint3/sprint3/server_iot.py), nos métodos `do_POST` e `validar_payload_basico`, verifica rota `/dados`, chave compartilhada, tamanho declarado, decodificação UTF-8 e JSON, objeto, nome textual de equipamento com até 80 caracteres, timestamp aceito por `datetime.fromisoformat` e temperatura/umidade numéricas ou nulas, excluindo booleanos. O limite configurado é **16.384 bytes**. Campos nulos são aceitos para análise posterior. A validação não estabelece frescor, unicidade, autoria nem veracidade da observação.

O [risk_engine.py](evidencias/sprint3/sprint3/risk_engine.py) atribui pontos a temperatura alta, umidade baixa, dados incompletos, repetição dos valores em relação à leitura anterior do mesmo equipamento e valores fora da faixa plausível. São regras de suspeita e qualidade. A comparação usa as duas últimas entradas na ordem do arquivo, sem ordenar por timestamp. Repetição de valores pode ser legítima e não equivale a detecção ou bloqueio criptográfico de replay. O servidor utiliza HTTP local, sem implementação própria de TLS ou certificados por dispositivo.

O código e os resultados simulados registram a implementação dessas regras. As saídas de score, isoladamente, não comprovam testes de rejeição HTTP, resistência a ataques ou identidade física dos equipamentos. Identidade individual, transporte protegido, validação de frescor e mensagens, gestão de chaves e auditoria são melhorias futuras.

## 6 Evidências de monitoramento e logs

### 6.1 Mecanismos existentes

| Registro | Campos e utilidade | Retenção efetiva identificada |
|---|---|---|
| Jobs climáticos | job_id, status, progresso, mensagem e datas | Um último estado por fazenda por upsert |
| Clima | Fazenda, data, origem e indicadores derivados | Um registro por fazenda/dia |
| Geoespacial | Fontes, qualidade, erros, algoritmo e data de cálculo | Último contexto por fazenda |
| Login da aplicação | Papel, aprovação, responsável e último acesso | Estado atual, sem histórico de todas as decisões |
| Insights | Modelo, contexto_hash e gerado_em | Último briefing persistido por fazenda |
| Logs da API | Mensagens pontuais de execução e falha | Dependem da execução/plataforma; não há trilha geral consolidada anexada |

O catálogo confirma um gatilho `BEFORE UPDATE` por tabela para atualizar `updated_at`. A função `agrishield_private.set_updated_at` usa SECURITY INVOKER e `search_path` vazio. O timestamp revela a última atualização, sem preservar autoria ou conteúdo anterior.

### 6.2 Exemplo de acompanhamento já persistido

O último job armazenado da fazenda 18 tem identificador `612b5e26-5c02-422d-aa6d-17831e081702`, status `concluido` e progresso 100. Seus timestamps são **24/10/2026 18:49:21,676564 UTC** e **18:49:24,104978 UTC**. Esses campos permitem localizar e acompanhar aquele estado de processamento. Não se infere duração total de todas as execuções, disponibilidade do serviço ou número histórico de jobs a partir desse registro.

Há quatro registros de último job e os quatro estão concluídos. A aplicação também calcula alertas operacionais, mas o esquema consultado não possui tabela específica de histórico de alertas. Não foi apurada uma quantidade histórica de alertas gerados ou incidentes cibernéticos detectados.

### 6.3 Limite de auditoria

É possível relacionar propriedade, data, origem, parâmetro e versão de cálculo para inspecionar resultados. Não é possível reconstruir todas as alterações e decisões apenas com os estados atuais. Uma trilha completa exigiria registrar ator, ação, alvo, instante, resultado e identificação da requisição em histórico preservado. Essa ampliação permanece futura.

### 6.4 Registro da Sprint 3 e limite de histórico

O [storage.py](evidencias/sprint3/sprint3/storage.py) acrescenta os payloads recebidos ao JSONL. Isso preserva dados de entrada dentro do arquivo disponível, mas não registra todas as tentativas rejeitadas, o endereço do remetente ou a autoria autenticada de um dispositivo. O método `IoTRequestHandler.log_message` retorna sem emitir o log padrão do servidor HTTP; não foi preservado histórico de acessos. Mensagens de console da aplicação também não constituem, por si, log anexado.

Os relatórios são sobrescritos a cada processamento, e o pipeline pode limpar as entradas por padrão. Portanto, o conjunto preservado é um estado histórico de dados e resultados, sem garantia de retenção de todas as execuções. Essa distinção acompanha o AgriShield: dados por dia, últimos estados de job e cache de briefing são diferentes de uma auditoria completa.

## 7 Resultados obtidos

### 7.1 Resultados persistidos no Supabase

Os indicadores foram consultados em **25/11/2026 às 05:48:00,722, horário de São Paulo**. As consultas detalhadas ocorreram na mesma sessão, sem uma transação única abrangendo todos os arquivos. Cada registro conserva sua própria data de referência.

| Indicador | Resultado e interpretação |
|---|---|
| Propriedades | 17 fazendas, todas ativas, em 9 UFs |
| Inventário | 10 máquinas ativas vinculadas a 3 fazendas; não equivale a 10 análises individuais de risco |
| Tipos de equipamento | 4 tratores, 2 colheitadeiras, 2 plantadeiras e 2 pulverizadores autopropelidos |
| Seguro cadastrado | 6 máquinas com seguro e 4 sem seguro declarado; não valida cobertura contratual |
| Histórico climático | 504 registros de 14 fazendas, entre 31/07 e 21/10/2026, todos com origem registrada nasa_power |
| Contexto territorial | 17 registros com status sucesso; cálculos entre 14/08 e 26/10/2026 |
| Dashboard | 14 resumos por fazenda, com referências entre 30/08 e 21/10/2026 |
| Scores operacionais persistidos | Mínimo 34, máximo 95 e média 60,64 nos 14 resumos; datas distintas |
| Jobs | 4 últimos estados, todos concluídos; não é o total histórico de execuções |
| IA | 12 últimos briefings, modelo registrado gpt-4o-mini, entre 15/09 e 28/10/2026 |
| Parâmetros | 22 registros; pesos e fatores disponíveis para inspeção |
| Acesso | 7 perfis: 1 administrador aprovado, 5 usuários aprovados e 1 usuário rejeitado |
| INMET e MapBiomas | Zero registros nas tabelas; integração não comprovada por dados persistidos neste recorte |

### 7.2 Distribuição das condições operacionais

Nos 14 dashboards persistidos, há **1 Ideal (7,14%)**, **7 em Atenção (50,00%)** e **6 em Restrição (42,86%)**. São últimas referências de fazendas em datas diferentes; a distribuição não representa uma leitura simultânea do portfólio em 25/11. Também não corresponde às classes do modelo de exposição v1.

![Condições operacionais dos dashboards persistidos](evidencias/diagramas/distribuicao_dashboard.png)

Figura 6. Distribuição das condições operacionais nos 14 dashboards. Fonte: `indicadores_agregados.json`.

Entre as 504 observações diárias, 17 foram classificadas como Ideais, 52 como Atenção e 435 como Restrição. Aqui a unidade é **registro diário**, não fazenda ou máquina. Não se comparam essas porcentagens diretamente às dos 14 dashboards.

### 7.3 Dados locais históricos e problemas identificados

Os arquivos preexistentes contêm 16 cadastros locais em 9 UFs, 18 registros geoespaciais — 16 sucesso e 2 erro —, 22 parâmetros e um exemplo sintético de importação com 10 máquinas. Os registros geoespaciais locais são de agosto e incluem IDs que não coincidem integralmente com o cadastro local vigente. Eles não devem ser somados nem tratados como cópia do banco remoto.

Um dos erros territoriais históricos registra ausência de configuração de `EARTH_ENGINE_PROJECT`, evidenciando dependência de credenciais e ambiente adequados. Outros limites observados são referências temporais diferentes entre fazendas, ausência de trilha histórica completa e integrações sem registros no recorte. Esses achados explicam restrições de operação e interpretação; não medem incidentes ou eficácia de detecção cibernética.

Os resultados demonstram cadastro, persistência de processamento e apresentação explicável. Não há base de sinistros ou benchmark anexado que permita afirmar acurácia atuarial, redução percentual de perdas ou eficácia de defesa contra ataques.

### 7.4 Resultados simulados preservados da Sprint 3

| Equipamento | Score salvo | Classificação salva | Regras registradas |
|---|---:|---|---|
| bomba_04 | 6 | ALTO | Temperatura alta, umidade baixa e repetição |
| sensor_02 | 0 | BAIXO | Nenhuma regra acionada |
| sensor_03 | 3 | MÉDIO | Dados incompletos por umidade nula |
| trator_01 | 2 | BAIXO | Temperatura alta |

Fontes históricas: [JSON](evidencias/sprint3/sprint3/resultados/resultado_risco.json), [CSV](evidencias/sprint3/sprint3/resultados/resultado_risco.csv) e [TXT](evidencias/sprint3/sprint3/resultados/resumo.txt). São quatro equipamentos analisados a partir das 30 leituras simuladas: dois em BAIXO, um em MÉDIO e um em ALTO. O motor usa BAIXO até 2, MÉDIO de 3 a 5 e ALTO a partir de 6. Não se comparam esses pontos diretamente aos scores de 0 a 100 ou às classes do AgriShield; domínios, denominadores e regras diferem. Os timestamps do conjunto são de 29/08/2026 e não identificam data de entrega acadêmica.

## 8 Lições aprendidas e reflexão crítica

### 8.1 Dificuldades e decisões técnicas

**Qualidade e origem dos dados.** As fontes têm escalas, períodos e limitações diferentes. O ETL operacional permite fallback simulado identificado; a exposição histórica não deve substituir ausência por risco zero. A decisão de expor origem, cobertura e indisponibilidade é parte da confiabilidade do produto, pois evita interpretar um dado incompleto como situação segura.

**Localização e território.** CEP não identifica o perímetro de uma fazenda. A confirmação em mapa e o registro de método, raio e fontes tornam a análise territorial mais verificável. Erros de configuração do Earth Engine mostram que acesso ao provedor faz parte das condições de funcionamento.

**Flexibilidade e reprodução.** CSV e JSON simplificam desenvolvimento local, enquanto o Supabase centraliza estados da aplicação. Essa coexistência exige identificar qual repositório está ativo. Os pesos persistidos diferentes dos defaults reforçam a necessidade de registrar parâmetros e versão junto da interpretação dos resultados.

### 8.2 Aprendizados de cibersegurança cognitiva

**Autenticar e autorizar são decisões distintas.** Validar o token no backend comprova uma identidade de usuário; aprovação e permissões de negócio definem o que essa identidade pode fazer. O modelo compartilhado atual torna visível a necessidade futura de restringir dados e alterações conforme a responsabilidade de cada usuário.

**Explicabilidade precisa preservar os limites do cálculo.** Separar regras determinísticas de texto gerado permite conferir o score sem depender da LLM. O briefing deve apoiar a conversa com o responsável local, sem converter heurísticas ambientais em afirmações de sinistro ou falha de equipamento.

**Persistência não equivale a auditoria completa.** O último job, o último acesso e a última resposta de IA ajudam a acompanhar a aplicação, mas perdem eventos anteriores. O aprendizado é projetar histórico e autoria como requisitos próprios, em vez de presumir que timestamps bastam.

**Validação estrutural não garante verdade.** JSON Schema e Pydantic limitam o formato de saída, enquanto instruções orientam a interpretação. A qualidade factual depende também dos dados, da revisão humana e de avaliações específicas.

### 8.3 Oportunidades de melhoria

As prioridades futuras são fortalecer a autorização por organização, registrar o histórico de parâmetros e ações e avaliar a IA com cenários de erro e conteúdo adversarial. A Sprint 3 permitiu explicitar regras sobre dados simulados; o AgriShield ampliou o domínio, as fontes e a interface, mas não incorporou o pipeline IoT. A continuidade entre as etapas é conceitual, com implementações em repositórios independentes. A integração IoT exigiria identidade dos dispositivos, proteção das mensagens e monitoramento. Calibração com dados de sinistro e validação regional seriam necessárias antes de atribuir significado atuarial aos scores.

## 9 Entregáveis e aderência aos critérios

| Requisito e peso | Situação | Seção correspondente | Evidência |
|---|---|---|---|
| Qualidade da documentação final — 2,0 | Visão geral, arquitetura, funcionamento e resultados | Seções 1 a 10 | PDF, Word, HTML, Markdown e diagramas |
| Evidências da solução apresentada à SOMPO — 2,0 | Materiais disponíveis catalogados; vínculo versão e apresentação não comprovado | Seção 4 e anexo histórico da apresentação | Capturas demonstrativas, PDF exemplo, logs e registro da busca; falta registro datado que os associe à apresentação |
| Evolução desde a Sprint 3 — 2,0 | Comparação técnica das duas implementações | Seções 1.3, 3, 4.4 e 7.4 | Revisão 23744adc, árvore e saídas originais com hashes; tabela comparativa com a88d792 |
| Análise dos mecanismos de segurança — 2,0 | Controles, evidências, limites e propostas separados | Seções 5 e 6 | Código das duas etapas, catálogo RLS preservado e anexo de segurança |
| Organização do projeto e README — 1,0 | Código congelado, árvores navegáveis e índices | Seção 10 e README | Dois snapshots identificados, procedências, checklist e manifesto |
| Reflexão crítica e lições aprendidas — 1,0 | Reflexão vinculada às escolhas e lacunas observadas | Seção 8 | Limites de dados simulados, autorização, explicabilidade, auditoria e continuidade técnica |

O código-fonte em `codigo_fonte/agrishield_a88d792.zip` corresponde à revisão final de referência. Sua relação com a apresentação à SOMPO permanece sem registro datado que associe a ocasião, os materiais e a versão do código.

As fontes da comparação são os repositórios da Sprint 3 e do AgriShield, com revisões e hashes identificados. O [histórico da apresentação](anexos/HISTORICO_APRESENTACAO.md) reúne os materiais disponíveis e a limitação de associação à demonstração.

## 10 Referências e rastreabilidade da entrega

As principais fontes do AgriShield estão acessíveis no [código extraído](codigo_fonte/agrishield/README.md), incluindo `sobre_o_projeto/BACKEND.md`, `FRONTEND.md`, `INSIGHTS_E_LLM.md`, aplicação, persistência e `supabase/schema.sql`. O [repositório final fixado pelo SHA](https://github.com/ThatsTom/agrishield/tree/a88d79239f43a9f7acad8a089f18ae2b3066ec0d) identifica a mesma revisão do ZIP. A Sprint 3 está em [índice histórico](evidencias/sprint3/README.md), com links GitHub imutáveis, cópia e hashes. A procedência das imagens foi mantida no original, acompanhada de índice de localização navegável.

O anexo `MAPEAMENTO_SUPABASE.md` associa as 12 tabelas aos consumidores e requisitos e contém o dicionário de dados. `SEGURANCA_E_RASTREABILIDADE.md` detalha a análise de segurança; `EVOLUCAO_E_EVIDENCIAS.md` detalha a comparação e o catálogo. Os JSONs e o SQL em `evidencias/supabase` registram os metadados e agregados utilizados.

O manifesto SHA-256 e o registro de verificação do pacote permitem conferir a integridade dos arquivos entregues. Esses hashes verificam as cópias documentais; não transformam os dados originais em registros assinados ou imutáveis.
