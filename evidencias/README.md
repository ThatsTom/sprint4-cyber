# Evidências da solução AgriShield

O conjunto reúne código, dados e resultados históricos da Sprint 3 e do AgriShield. Consulta às fontes em 26/11/2026; o recorte Supabase corresponde ao estado consultado em 25/11/2026.

## Sprint 3 histórica

O [índice da Sprint 3](sprint3/README.md) identifica o repositório, SHA `23744adc5487a1314ab9cc36d4915affb6a54db2`, commit de 01/09/2026 às 09:18:12 -03:00, consulta em 26/11/2026 e hashes. A árvore original e o ZIP preservam relatórios, código, testes e dados simulados. O README e o guia descrevem demo de 7 leituras/5 equipamentos; os arquivos salvos têm 30 leituras/4 equipamentos e saídas ALTO 6 (bomba_04), BAIXO 0 (sensor_02), MÉDIO 3 (sensor_03) e BAIXO 2 (trator_01). Não há comprovação de sensores físicos nem log bruto de testes históricos bem-sucedidos.

## Capturas preexistentes

As 11 imagens em `imagens/` foram produzidas anteriormente com componentes reais e **dados demonstrativos**, APIs substituídas por fixtures e briefing editorial. A captura de login não autentica uma conta. A procedência original está em [procedencia_screenshots.md](arquivos_originais/procedencia_screenshots.md), sem edição; o [índice atual de localização](PROCEDENCIA_CAPTURAS.md) fornece links que abrem na estrutura entregue. As imagens não devem fornecer os números da análise remota nem comprovar vínculo com a apresentação.

| Arquivo | Conteúdo |
|---|---|
| 01-visao-geral.png | Dashboard operacional |
| 02-clientes-apolices.png | Propriedades e apólices |
| 03-maquinarios.png | Inventário e seguros |
| 04-cadastro-fazenda.png | Cadastro e localização |
| 05-riscos-score.png | Parâmetros e composição |
| 06-insights.png | Radar e início do briefing |
| 07-insights-briefing.png | Briefing editorial demonstrativo |
| 08-insights-mobile.png | Interface responsiva |
| 09-operacoes-territorio.png | Contexto e mapa territorial |
| 10-exposicao-maquinario.png | Exposição e explicação |
| 11-login.png | Tela de acesso |

## Saídas e dados originais

`arquivos_originais/` preserva PDF de exemplo, stdout/stderr do Vite, cadastros e registros geoespaciais locais, parâmetros e CSV de importação sintético. Os logs mostram inicialização local; não são relatório de aprovação de testes. Os CSVs locais são uma população histórica distinta do banco remoto. Os registros Git descrevem a versão e a comparação setembro/outubro do AgriShield.

## Leitura do Supabase

`supabase/` contém contagens exatas, indicadores agregados, metadados de colunas e restrições, RLS e grants, gatilhos, função privada e amostras reduzidas. [procedencia.json](supabase/procedencia.json) identifica o projeto e o recorte. [consultas_somente_leitura.sql](supabase/consultas_somente_leitura.sql) preserva os SELECTs usados. Não há dump de usuários ou exportação de credenciais.

Os números descrevem registros persistidos consultados em 25/11/2026; não constituem resultados de testes funcionais. A leitura de indicadores foi em 25/11/2026 às 08:48 UTC, equivalente a 05:48 em São Paulo. As consultas da sessão não foram envolvidas em uma transação única.

## Diagramas documentais

`diagramas/` contém arquitetura, relacionamentos e gráfico das condições de 14 dashboards, produzidos para explicar o código e os agregados existentes. Esses artefatos são diagramas desta documentação, sem valor de captura de execução. Os arquivos Mermaid fornecem uma representação editável das relações.

O catálogo detalhado está em [EVOLUCAO_E_EVIDENCIAS.md](../anexos/EVOLUCAO_E_EVIDENCIAS.md). A integridade das cópias é registrada no manifesto SHA-256 da raiz.

## Integridade e referências

O [registro visual](REVISAO_VISUAL.json) identifica os formatos por hash e os métodos de renderização. A verificação dos documentos, links e cópias históricas está no [relatório do pacote](../VERIFICACAO_PACOTE.json). Essa verificação é documental e estrutural, sem constituir teste funcional da solução.

O [índice de referências históricas](REFERENCIAS_HISTORICAS.md) distingue os 13 caminhos antigos da cópia de procedência das referências dinâmicas do Vite e dos templates Supabase. Os [arquivos locais recebidos](PROCEDENCIA_ARQUIVOS_RECEBIDOS.json) possuem procedência própria: logs ausentes da exportação Git e CSV com bytes de terminadores de linha distintos, preservados como recebidos.
