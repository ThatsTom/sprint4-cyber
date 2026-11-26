# Referência histórica da Sprint 3

A Sprint 3 implementa um sistema em Python para simulação IoT, recepção HTTP, armazenamento JSONL e análise por regras. As fontes, os relatórios, os testes e os resultados históricos estão identificados abaixo.

| Campo | Procedência |
|---|---|
| Repositório | [ThatsTom/sprint3-cyber](https://github.com/ThatsTom/sprint3-cyber) |
| Revisão completa | `23744adc5487a1314ab9cc36d4915affb6a54db2` |
| Link permanente | [Árvore da revisão preservada](https://github.com/ThatsTom/sprint3-cyber/tree/23744adc5487a1314ab9cc36d4915affb6a54db2) |
| Árvore Git | `96a3db332cf140fd59863d19256cf3d65cb01c38` |
| Data de autoria e de commit | 01/09/2026 às 09:18:12, fuso -03:00; equivalente a `2026-09-01T12:18:12Z` |
| Mensagem do commit | `att readme` |
| Data da consulta documental | 26/11/2026, America/Sao_Paulo |
| Data da entrega acadêmica | Não documentada nos materiais examinados; não se deduz da data do commit |
| Método de preservação | `git -c core.autocrlf=false -c core.eol=lf archive` da revisão exata, prefixo interno `sprint3/`; extração sem conversão de fim de linha |
| Arquivo da revisão | [sprint3_23744adc.zip](sprint3_23744adc.zip) |
| Árvore extraída | [sprint3/](sprint3/) |
| Índice por arquivo | [MANIFESTO_ORIGINAIS_SHA256.csv](MANIFESTO_ORIGINAIS_SHA256.csv), com caminho, tamanho, SHA-256, blob Git e URL permanente |
| Conferência estruturada | [PROCEDENCIA.json](PROCEDENCIA.json) |

O ZIP e a pasta extraída contêm os mesmos 23 arquivos versionados, incluindo `.gitignore`, relatórios, fontes, dados, resultados e testes. Os bytes de todos os arquivos foram conferidos contra os objetos Git por SHA-1 do cabeçalho `blob`, tamanho, byte nulo e conteúdo, sem filtros ou normalização de fim de linha. Isso preserva os finais de linha canônicos da revisão, inclusive em Windows. O arquivo `config.py` preserva a chave local demonstrativa do projeto; ela é um valor de exemplo público do código histórico, sem credencial de produção. Não foram incluídos `.git`, ambientes virtuais, caches ou dependências instaladas. O manifesto de originais cobre somente os 23 arquivos da revisão; não inclui a si próprio nem os índices de procedência. O manifesto geral da entrega cobre esses índices e o ZIP.

## Localização dos materiais históricos

| Material | Cópia preservada | Referência na origem |
|---|---|---|
| Visão geral e comandos | [README.md](sprint3/README.md) | [README fixado](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/README.md) |
| Relatório textual | [RELATORIO.md](sprint3/RELATORIO.md) | [Relatório fixado](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/RELATORIO.md) |
| Relatório Word original | [RELATORIO_SPRINT3.docx](sprint3/RELATORIO_SPRINT3.docx) | [DOCX fixado](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/RELATORIO_SPRINT3.docx) |
| Roteiro e resultados esperados | [VALIDACAO.md](sprint3/VALIDACAO.md) | [Validação fixada](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/VALIDACAO.md) |
| Geração e envio simulados | [iot_simulator.py](sprint3/iot_simulator.py) | [Simulador fixado](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/iot_simulator.py) |
| Recepção e controles | [server_iot.py](sprint3/server_iot.py) | [Servidor fixado](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/server_iot.py) |
| Armazenamento | [storage.py](sprint3/storage.py) | [Storage fixado](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/storage.py) |
| Regras e score | [risk_engine.py](sprint3/risk_engine.py) | [Motor fixado](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/risk_engine.py) |
| Saídas JSON CSV TXT | [reporting.py](sprint3/reporting.py) | [Reporting fixado](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/reporting.py) |
| Orquestração | [main.py](sprint3/main.py) | [Main fixado](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/main.py) |
| Leituras salvas | [data/dados_iot.jsonl](sprint3/data/dados_iot.jsonl) | [Dados fixados](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/data/dados_iot.jsonl) |
| Resultado detalhado | [resultado_risco.json](sprint3/resultados/resultado_risco.json) | [JSON fixado](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/resultados/resultado_risco.json) |
| Resultado tabular | [resultado_risco.csv](sprint3/resultados/resultado_risco.csv) | [CSV fixado](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/resultados/resultado_risco.csv) |
| Resumo salvo | [resumo.txt](sprint3/resultados/resumo.txt) | [TXT fixado](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/resultados/resumo.txt) |
| Testes do motor | [test_risk_engine.py](sprint3/tests/test_risk_engine.py) | [Testes do motor fixados](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/tests/test_risk_engine.py) |
| Testes de validação | [test_server_validation.py](sprint3/tests/test_server_validation.py) | [Testes de validação fixados](https://github.com/ThatsTom/sprint3-cyber/blob/23744adc5487a1314ab9cc36d4915affb6a54db2/tests/test_server_validation.py) |

Os links relativos dos documentos históricos são interpretados a partir da pasta `sprint3/`. Eles não foram reescritos. Nomes de arquivos apenas mencionados como código nos relatórios podem ser localizados pela tabela acima ou pelo manifesto completo.

## Cenário esperado e resultados efetivamente preservados

O modo demo descrito em `README.md` e `VALIDACAO.md`, e implementado em `iot_simulator.py::cenarios_demo`, contém **7 leituras de 5 equipamentos**. O cenário espera `sensor_02` MÉDIO/4, `sensor_03` BAIXO/0, `sensor_04` MÉDIO/5, `sensor_05` ALTO/7 e `trator_01` ALTO/6. Esses valores descrevem o cenário esperado; diferem dos resultados históricos salvos.

O arquivo histórico `data/dados_iot.jsonl` contém **30 leituras de 4 equipamentos**, distribuídas em `bomba_04` 9, `sensor_02` 5, `sensor_03` 7 e `trator_01` 9. Seus timestamps vão de `2026-08-29T18:49:44.802380+00:00` a `2026-08-29T18:49:44.802568+00:00`; são campos da simulação, sem prova de medição física ou de data de entrega. O conjunto é compatível em quantidade e identificadores com o modo aleatório do código, mas não há log preservado para atribuir um comando histórico exato.

| Equipamento no conjunto salvo | Leituras JSONL | Score salvo | Nível salvo | Regras registradas no JSON |
|---|---:|---:|---|---|
| bomba_04 | 9 | 6 | ALTO | temperatura_alta; umidade_baixa; repeticao |
| sensor_02 | 5 | 0 | BAIXO | Nenhuma |
| sensor_03 | 7 | 3 | MÉDIO | dados_incompletos |
| trator_01 | 9 | 2 | BAIXO | temperatura_alta |

JSON, CSV e TXT preservados concordam nesses quatro equipamentos, scores e níveis. A soma dos pontos das regras registradas concorda com o score de cada resultado. Os campos dos resultados correspondem à última entrada por equipamento, e a regra de repetição considera a penúltima, pela ordem de arquivo usada pelo motor. A distribuição salva é 2 BAIXO, 1 MÉDIO e 1 ALTO, com denominador de 4 equipamentos analisados; ela não se mistura aos 10 maquinários cadastrados nem aos 14 dashboards do AgriShield.

## Testes e limites da comprovação

Existem 12 métodos de teste implementados: 7 em `tests/test_risk_engine.py` e 5 em `tests/test_server_validation.py`. Também há scripts e instruções para executá-los. A presença desses arquivos comprova implementação de testes; não foi localizado log bruto ou registro de execução histórica bem-sucedida. A frase de sucesso em `VALIDACAO.md` é a saída esperada do roteiro.

O JSONL registra dados recebidos e os resultados registram o último estado analisado. `server_iot.py::log_message` suprime o log padrão de acesso. O conjunto histórico não contém registro completo de acesso ou trilha imutável de auditoria. API key compartilhada, timestamp ISO e regra de repetição não comprovam identidade individual, prevenção de replay ou integridade criptográfica.

## Relação com a versão final

A comparação de conteúdo está no [anexo de evolução](../../anexos/EVOLUCAO_E_EVIDENCIAS.md). Os históricos Git completos consultados não têm ancestral comum entre as revisões selecionadas: `git merge-base` retornou código 1, sem SHA de ancestral. As raízes são `a13275d3b7a933932e6f9ade72e4cedea834b702` na Sprint 3 e `b73487b46f8b700a71017e916e7b9eee65c8e3cb` no AgriShield. A ausência de integração IoT identificada no AgriShield limita a continuidade técnica ao conceito de dados, regras explicáveis, score, classificação e relatórios. Não há evidência de migração automática de código, dados ou dispositivos.
