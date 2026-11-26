# Mapeamento do Supabase para o AgriShield

**Data:** 26/11/2026. **Consulta ao banco:** 25/11/2026. Os caminhos de código da tabela são relativos à [árvore AgriShield](../codigo_fonte/agrishield/README.md), revisão [a88d79239f43a9f7acad8a089f18ae2b3066ec0d](https://github.com/ThatsTom/agrishield/tree/a88d79239f43a9f7acad8a089f18ae2b3066ec0d). A Sprint 3 Python/JSONL tem [índice separado](../evidencias/sprint3/README.md) e não utiliza estas tabelas.

Consulta documental de 25/11/2026, somente leitura, ao projeto compartilhado **Projeto Comercial**, referência `xqlbzrqoqmgjdwpehecd`. O host configurado no backend coincide com esse projeto. No ambiente original, o diretório usava a grafia `agrieshield-sompo`; a cópia distribuída está em `codigo_fonte/agrishield/` e os objetos do banco usam `agrishield`. A pesquisa considerou ambas as grafias em nomes de objetos e schemas. Foram encontradas 12 tabelas públicas e a função privada `agrishield_private.set_updated_at`.

Os totais são `COUNT(*)` exatos. As estimativas de catálogo não foram usadas como resultado. A extração do banco inclui apenas metadados, agregados e amostras reduzidas; não contém credenciais, nomes de usuários, emails, telefones, endereços completos ou textos de briefings. [Procedência](../evidencias/supabase/procedencia.json).

## Associação entre tabelas, código e requisitos

| Tabela em public | Linhas | Papel e seção do trabalho | Código consumidor |
|---|---:|---|---|
| `agrishield_clima_observacoes` | 504 | Observações e variáveis derivadas por fazenda/dia. Dados processados; resultados; origem. | `backend/persistencia/clima.py` |
| `agrishield_coordenadas_cep` | 5 | Base auxiliar por CEP; não prova coordenada exata de imóvel. Qualidade dos dados; localização. | `backend/etl/etapa1_cadastro_fazendas.py` |
| `agrishield_dashboard` | 14 | Último resumo operacional por fazenda e data de referência. Distribuição de condições; resultados. | `backend/persistencia/clima.py` |
| `agrishield_fazendas` | 17 | Cadastro central de propriedades, apólices, geometria e arquivamento. Visão geral; arquitetura; resultados. | `backend/etl/etapa1_cadastro_fazendas.py` |
| `agrishield_geoespacial` | 17 | Último contexto SRTM/MERIT por fazenda, versões, fontes, qualidade e erros. Arquitetura; proveniência; logs. | `backend/etl/repositorio_fazendas_geoespaciais.py` |
| `agrishield_inmet` | 0 | Resultado da integração INMET por fazenda. Fontes disponíveis; sem registros no recorte. | `backend/inmet/repositorio.py` |
| `agrishield_insights_ia` | 12 | Último briefing persistido por fazenda, modelo, hash e uso. Segurança cognitiva; rastreabilidade. | `backend/persistencia/insights_ia.py` |
| `agrishield_jobs_climaticos` | 4 | Último job climático por fazenda, status, progresso e datas. Monitoramento e rastreabilidade. | `backend/persistencia/clima.py` |
| `agrishield_login` | 7 | Perfil de acesso, papel, aprovação e último acesso; não é tabela de senha. Controle de acesso; auditoria administrativa. | `backend/persistencia/login.py; backend/app/autenticacao.py` |
| `agrishield_mapbiomas` | 0 | Resultado da integração MapBiomas por fazenda. Contexto territorial; sem registros no recorte. | `backend/mapbiomas/repositorio.py` |
| `agrishield_maquinarios` | 10 | Inventário manual/CSV, identificadores, uso declarado e seguros. Resultados; integridade; classificação contextual da frota. | `backend/persistencia/maquinarios.py; backend/app/maquinarios.py` |
| `agrishield_parametros_score` | 22 | Pesos e fatores vigentes do modelo; chave composta. Explicabilidade; evolução; integridade. | `backend/etl/repositorio_parametros_score.py` |

## Relacionamentos confirmados

`agrishield_fazendas.id_fazenda` é o centro do modelo. Há oito tabelas dependentes por chave de fazenda: maquinarios, geoespacial, clima_observacoes, dashboard, jobs_climaticos, inmet, mapbiomas e insights_ia. Todas possuem FK com `ON DELETE CASCADE` para fazendas. A aplicação também oferece arquivamento lógico, distinto da exclusão física. O catálogo não vincula coordenadas_cep nem parametros_score por FK a fazendas.

`agrishield_login.usuario_id` referencia `auth.users.id` com `ON DELETE CASCADE`; `aprovado_por` referencia `auth.users.id` com `ON DELETE SET NULL`. Isso vincula aprovação à identidade de usuário, sem atribuir propriedade das fazendas. Não há FK de dono/organização nas fazendas. CEP é uma associação de negócio por consulta, não uma relação referencial imposta no banco.

| Tabela | Chave primária | Unicidade adicional |
|---|---|---|
| `agrishield_clima_observacoes` | PRIMARY KEY (id_fazenda, data) | — |
| `agrishield_coordenadas_cep` | PRIMARY KEY (cep) | — |
| `agrishield_dashboard` | PRIMARY KEY (id_fazenda) | — |
| `agrishield_fazendas` | PRIMARY KEY (id_fazenda) | — |
| `agrishield_geoespacial` | PRIMARY KEY (id_fazenda) | — |
| `agrishield_inmet` | PRIMARY KEY (id_fazenda) | — |
| `agrishield_insights_ia` | PRIMARY KEY (id_fazenda) | — |
| `agrishield_jobs_climaticos` | PRIMARY KEY (id_fazenda) | — |
| `agrishield_login` | PRIMARY KEY (usuario_id) | UNIQUE (email) |
| `agrishield_mapbiomas` | PRIMARY KEY (id_fazenda) | — |
| `agrishield_maquinarios` | PRIMARY KEY (id_maquinario) | UNIQUE (id_fazenda, chassi) |
| `agrishield_parametros_score` | PRIMARY KEY (grupo, indicador, parametro) | — |

As cardinalidades decorrem das chaves: fazenda 1:N máquinas e observações diárias; fazenda 1:0..1 para os demais registros de último estado. A tabela de jobs mantém um job por fazenda, não um histórico de todos os jobs. Dashboard e insights igualmente representam o último estado persistido.

## Proteção confirmada no catálogo

As 12 tabelas estão com RLS habilitado e FORCE RLS desabilitado. Não foram encontradas policies. Para os papéis consultados, não há grants nas tabelas a `anon`, `authenticated` ou `PUBLIC`; `service_role` possui SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES e TRIGGER. Portanto, o desenho é acesso de dados pelo backend privilegiado. RLS sem policies não equivale a autorização por proprietário. A aplicação deve autenticar e autorizar cada operação; o papel privilegiado pode contornar RLS. A consulta registra grants diretos no catálogo, sem constituir teste de todos os caminhos possíveis de acesso.

Há 12 gatilhos BEFORE UPDATE de `updated_at`, um por tabela, e função privada SECURITY INVOKER com `search_path` vazio. Esses campos ajudam a identificar atualização, mas não preservam valores anteriores nem autoria de cada alteração.

Fontes: [RLS e grants](../evidencias/supabase/seguranca_rls_permissoes.json), [restrições](../evidencias/supabase/restricoes.json), [gatilhos](../evidencias/supabase/gatilhos.json), [função](../evidencias/supabase/funcoes_privadas.json). Referência oficial: [Row Level Security](https://supabase.com/docs/guides/database/postgres/row-level-security).

## Dicionário de dados completo

O catálogo remoto abaixo descreve tipos, nulabilidade e defaults. `NULL` em default significa ausência de default declarado. As regras CHECK e FKs completas estão em `restricoes.json`, mantendo os nomes e definições reais.

### agrishield_clima_observacoes

Observações e variáveis derivadas por fazenda/dia. Total persistido: **504**.

| Campo | Tipo | Aceita nulo | Default |
|---|---|---|---|
| `id_fazenda` | bigint | Não | NULL |
| `data` | date | Não | NULL |
| `origem_dados` | text | Não | NULL |
| `ano` | smallint | Não | NULL |
| `mes` | smallint | Não | NULL |
| `dia` | smallint | Não | NULL |
| `temp_media_c` | double precision | Sim | NULL |
| `temp_maxima_c` | double precision | Sim | NULL |
| `temp_minima_c` | double precision | Sim | NULL |
| `precipitacao_mm` | double precision | Sim | NULL |
| `umidade_relativa_pct` | double precision | Sim | NULL |
| `radiacao_solar_mj` | double precision | Sim | NULL |
| `vento_ms` | double precision | Sim | NULL |
| `dias_sem_chuva_consecutivos` | integer | Sim | NULL |
| `faixa_dias_sem_chuva` | text | Sim | NULL |
| `nivel_risco_agroclimatico` | text | Sim | NULL |
| `chuva_acumulada_7d` | double precision | Sim | NULL |
| `chuva_acumulada_3d` | double precision | Sim | NULL |
| `umidade_media_3d` | double precision | Sim | NULL |
| `solo_encharcado` | boolean | Sim | NULL |
| `condicao_operacional` | text | Sim | NULL |
| `created_at` | timestamp with time zone | Não | now() |
| `updated_at` | timestamp with time zone | Não | now() |

### agrishield_coordenadas_cep

Base auxiliar por CEP; não prova coordenada exata de imóvel. Total persistido: **5**.

| Campo | Tipo | Aceita nulo | Default |
|---|---|---|---|
| `cep` | text | Não | NULL |
| `logradouro` | text | Não | ''::text |
| `bairro` | text | Não | ''::text |
| `cidade` | text | Não | ''::text |
| `uf` | text | Não | NULL |
| `latitude` | double precision | Não | NULL |
| `longitude` | double precision | Não | NULL |
| `fonte` | text | Não | 'base_estatica_demo'::text |
| `created_at` | timestamp with time zone | Não | now() |
| `updated_at` | timestamp with time zone | Não | now() |

### agrishield_dashboard

Último resumo operacional por fazenda e data de referência. Total persistido: **14**.

| Campo | Tipo | Aceita nulo | Default |
|---|---|---|---|
| `id_fazenda` | bigint | Não | NULL |
| `data_referencia` | date | Não | NULL |
| `score` | smallint | Não | NULL |
| `condicao_atual` | text | Não | NULL |
| `origem_dados` | text | Não | NULL |
| `distribuicao_30d` | jsonb | Não | '{}'::jsonb |
| `metricas_dia` | jsonb | Não | '{}'::jsonb |
| `fatores_risco` | jsonb | Não | '[]'::jsonb |
| `resumo` | jsonb | Não | '{}'::jsonb |
| `created_at` | timestamp with time zone | Não | now() |
| `updated_at` | timestamp with time zone | Não | now() |

### agrishield_fazendas

Cadastro central de propriedades, apólices, geometria e arquivamento. Total persistido: **17**.

| Campo | Tipo | Aceita nulo | Default |
|---|---|---|---|
| `id_fazenda` | bigint | Não | NULL |
| `nome_fazenda` | text | Não | NULL |
| `numero_apolice` | text | Não | NULL |
| `apolices` | jsonb | Não | '[]'::jsonb |
| `arquivada` | boolean | Não | false |
| `cep` | text | Não | NULL |
| `logradouro` | text | Não | ''::text |
| `numero_km` | text | Não | ''::text |
| `complemento` | text | Não | ''::text |
| `bairro` | text | Não | ''::text |
| `cidade` | text | Não | ''::text |
| `uf` | text | Não | ''::text |
| `referencia_acesso` | text | Não | ''::text |
| `tipo_operacao` | text | Não | 'campo'::text |
| `proximidade_agua` | boolean | Não | false |
| `latitude` | double precision | Sim | NULL |
| `longitude` | double precision | Sim | NULL |
| `area_ha` | double precision | Sim | NULL |
| `poligono` | jsonb | Sim | NULL |
| `created_at` | timestamp with time zone | Não | now() |
| `updated_at` | timestamp with time zone | Não | now() |

### agrishield_geoespacial

Último contexto SRTM/MERIT por fazenda, versões, fontes, qualidade e erros. Total persistido: **17**.

| Campo | Tipo | Aceita nulo | Default |
|---|---|---|---|
| `id_fazenda` | bigint | Não | NULL |
| `status` | text | Não | NULL |
| `latitude_referencia` | double precision | Não | NULL |
| `longitude_referencia` | double precision | Não | NULL |
| `area_ha_referencia` | double precision | Sim | NULL |
| `raio_equivalente_m` | double precision | Sim | NULL |
| `metodo_geometria` | text | Sim | NULL |
| `raio_analise_m` | double precision | Não | NULL |
| `limiar_drenagem_km2` | double precision | Não | NULL |
| `raio_busca_drenagem_m` | double precision | Não | NULL |
| `declividade_media_graus` | double precision | Sim | NULL |
| `posicao_topografica_relativa_m` | double precision | Sim | NULL |
| `distancia_drenagem_m` | double precision | Sim | NULL |
| `area_drenagem_montante_km2` | double precision | Sim | NULL |
| `schema_version` | text | Não | NULL |
| `algorithm_version` | text | Não | NULL |
| `fontes_json` | jsonb | Não | '[]'::jsonb |
| `qualidade_json` | jsonb | Não | '{}'::jsonb |
| `erros_json` | jsonb | Não | '[]'::jsonb |
| `cache_chave` | text | Sim | NULL |
| `input_fingerprint` | text | Não | NULL |
| `calculado_em_utc` | timestamp with time zone | Não | NULL |
| `created_at` | timestamp with time zone | Não | now() |
| `updated_at` | timestamp with time zone | Não | now() |

### agrishield_inmet

Resultado da integração INMET por fazenda. Total persistido: **0**.

| Campo | Tipo | Aceita nulo | Default |
|---|---|---|---|
| `id_fazenda` | bigint | Não | NULL |
| `resultado` | jsonb | Não | NULL |
| `created_at` | timestamp with time zone | Não | now() |
| `updated_at` | timestamp with time zone | Não | now() |

### agrishield_insights_ia

Último briefing persistido por fazenda, modelo, hash e uso. Total persistido: **12**.

| Campo | Tipo | Aceita nulo | Default |
|---|---|---|---|
| `id_fazenda` | bigint | Não | NULL |
| `contexto_hash` | text | Não | NULL |
| `modelo` | text | Não | NULL |
| `insight` | jsonb | Não | NULL |
| `uso` | jsonb | Não | '{}'::jsonb |
| `gerado_em` | timestamp with time zone | Não | now() |
| `created_at` | timestamp with time zone | Não | now() |
| `updated_at` | timestamp with time zone | Não | now() |

### agrishield_jobs_climaticos

Último job climático por fazenda, status, progresso e datas. Total persistido: **4**.

| Campo | Tipo | Aceita nulo | Default |
|---|---|---|---|
| `id_fazenda` | bigint | Não | NULL |
| `job_id` | uuid | Não | NULL |
| `status` | text | Não | NULL |
| `progresso` | smallint | Não | 0 |
| `mensagem` | text | Não | ''::text |
| `score_preview` | jsonb | Sim | NULL |
| `dados` | jsonb | Não | '{}'::jsonb |
| `created_at` | timestamp with time zone | Não | now() |
| `updated_at` | timestamp with time zone | Não | now() |

### agrishield_login

Perfil de acesso, papel, aprovação e último acesso; não é tabela de senha. Total persistido: **7**.

| Campo | Tipo | Aceita nulo | Default |
|---|---|---|---|
| `usuario_id` | uuid | Não | NULL |
| `email` | text | Não | NULL |
| `nome_completo` | text | Não | NULL |
| `funcao` | text | Não | 'Consultor'::text |
| `telefone` | text | Não | ''::text |
| `papel` | text | Não | 'usuario'::text |
| `status_acesso` | text | Não | 'pendente'::text |
| `email_confirmado_em` | timestamp with time zone | Sim | NULL |
| `ultimo_acesso_em` | timestamp with time zone | Sim | NULL |
| `aprovado_por` | uuid | Sim | NULL |
| `aprovado_em` | timestamp with time zone | Sim | NULL |
| `motivo_rejeicao` | text | Não | ''::text |
| `created_at` | timestamp with time zone | Não | now() |
| `updated_at` | timestamp with time zone | Não | now() |

### agrishield_mapbiomas

Resultado da integração MapBiomas por fazenda. Total persistido: **0**.

| Campo | Tipo | Aceita nulo | Default |
|---|---|---|---|
| `id_fazenda` | bigint | Não | NULL |
| `resultado` | jsonb | Não | NULL |
| `created_at` | timestamp with time zone | Não | now() |
| `updated_at` | timestamp with time zone | Não | now() |

### agrishield_maquinarios

Inventário manual/CSV, identificadores, uso declarado e seguros. Total persistido: **10**.

| Campo | Tipo | Aceita nulo | Default |
|---|---|---|---|
| `id_maquinario` | bigint | Não | NULL |
| `id_fazenda` | bigint | Não | NULL |
| `tipo_equipamento` | text | Não | NULL |
| `marca` | text | Não | NULL |
| `marca_outro` | text | Sim | NULL |
| `modelo` | text | Não | NULL |
| `ano_fabricacao` | smallint | Não | NULL |
| `chassi` | text | Sim | NULL |
| `apelido` | text | Sim | NULL |
| `horimetro_atual` | numeric | Sim | NULL |
| `hodometro_atual` | numeric | Sim | NULL |
| `media_horas_dia` | numeric | Sim | NULL |
| `possui_seguro` | boolean | Não | false |
| `seguradora` | text | Sim | NULL |
| `seguradora_outro` | text | Sim | NULL |
| `vencimento_apolice` | date | Sim | NULL |
| `origem_cadastro` | text | Não | 'manual'::text |
| `ativo` | boolean | Não | true |
| `created_at` | timestamp with time zone | Não | now() |
| `updated_at` | timestamp with time zone | Não | now() |

### agrishield_parametros_score

Pesos e fatores vigentes do modelo; chave composta. Total persistido: **22**.

| Campo | Tipo | Aceita nulo | Default |
|---|---|---|---|
| `grupo` | text | Não | NULL |
| `indicador` | text | Não | NULL |
| `parametro` | text | Não | NULL |
| `valor_atual` | double precision | Não | NULL |
| `valor_padrao` | double precision | Não | NULL |
| `tipo` | text | Não | NULL |
| `atualizado_em` | timestamp with time zone | Não | now() |
| `created_at` | timestamp with time zone | Não | now() |
| `updated_at` | timestamp with time zone | Não | now() |

## Uso dos resultados no trabalho

As contagens devem ser interpretadas separadamente: 504 observações são registros diários, 14 dashboards são resumos por fazenda e 10 máquinas são itens de inventário. Não somar essas unidades como total de equipamentos ou execuções. INMET e MapBiomas possuem tabela e código consumidor, porém zero registros no recorte; a existência da integração não demonstra execução bem sucedida. Os 12 briefings e 4 jobs representam estados persistidos, não totais históricos de gerações e processamentos.

Os pesos SCORE observados são hídrico 40%, trafegabilidade 15%, instabilidade 20%, incêndio 15% e tempestades 10%. Os defaults de código para os dois primeiros são 30% e 25%. A diferença está registrada nos campos `valor_atual` e `valor_padrao`, sem pressupor equivalência entre configurações e scores operacionais de dashboard.

[Consultas SELECT utilizadas](../evidencias/supabase/consultas_somente_leitura.sql) e [indicadores](../evidencias/supabase/indicadores_agregados.json) permitem inspecionar a origem dos números. Consultas futuras produzirão outro recorte temporal, distinto do conjunto de 25/11/2026.

