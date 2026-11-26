-- columns
select table_schema,table_name,ordinal_position,column_name,data_type,udt_name,is_nullable,column_default from information_schema.columns where (table_name ilike '%agrishield%' or table_name ilike '%agrieshield%') order by table_schema,table_name,ordinal_position;

-- constraints
select n.nspname as schema_name,c.relname as table_name,co.conname as constraint_name,co.contype as type,pg_get_constraintdef(co.oid) as definition from pg_constraint co join pg_class c on c.oid=co.conrelid join pg_namespace n on n.oid=c.relnamespace where c.relname ilike '%agrishield%' or c.relname ilike '%agrieshield%' order by 1,2,3;

-- security
select c.relname as table_name,c.relrowsecurity as rls_enabled,c.relforcerowsecurity as force_rls,coalesce((select json_agg(json_build_object('name',p.policyname,'roles',p.roles,'command',p.cmd,'using',p.qual,'with_check',p.with_check)) from pg_policies p where p.schemaname=n.nspname and p.tablename=c.relname),'[]'::json) as policies,coalesce((select json_agg(json_build_object('role',g.grantee,'privilege',g.privilege_type)) from information_schema.role_table_grants g where g.table_schema=n.nspname and g.table_name=c.relname and g.grantee in ('anon','authenticated','service_role','PUBLIC')),'[]'::json) as grants from pg_class c join pg_namespace n on n.oid=c.relnamespace where c.relkind='r' and (c.relname ilike '%agrishield%' or c.relname ilike '%agrieshield%') order by 1;

-- triggers
select event_object_schema,event_object_table,trigger_name,event_manipulation,action_timing,action_statement from information_schema.triggers where event_object_table ilike '%agrishield%' or event_object_table ilike '%agrieshield%' order by 2,3,4;

-- functions
select n.nspname as schema_name,p.proname as function_name,p.prosecdef as security_definer,p.proconfig as settings,pg_get_functiondef(p.oid) as definition from pg_proc p join pg_namespace n on n.oid=p.pronamespace where p.prokind='f' and (n.nspname ilike '%agrishield%' or p.proname ilike '%agrishield%' or n.nspname ilike '%agrieshield%' or p.proname ilike '%agrieshield%') order by 1,2;

-- counts
select 'public.agrishield_fazendas' as table_name,count(*) as exact_rows from public.agrishield_fazendas union all select 'public.agrishield_coordenadas_cep' as table_name,count(*) as exact_rows from public.agrishield_coordenadas_cep union all select 'public.agrishield_geoespacial' as table_name,count(*) as exact_rows from public.agrishield_geoespacial union all select 'public.agrishield_parametros_score' as table_name,count(*) as exact_rows from public.agrishield_parametros_score union all select 'public.agrishield_clima_observacoes' as table_name,count(*) as exact_rows from public.agrishield_clima_observacoes union all select 'public.agrishield_dashboard' as table_name,count(*) as exact_rows from public.agrishield_dashboard union all select 'public.agrishield_jobs_climaticos' as table_name,count(*) as exact_rows from public.agrishield_jobs_climaticos union all select 'public.agrishield_inmet' as table_name,count(*) as exact_rows from public.agrishield_inmet union all select 'public.agrishield_mapbiomas' as table_name,count(*) as exact_rows from public.agrishield_mapbiomas union all select 'public.agrishield_insights_ia' as table_name,count(*) as exact_rows from public.agrishield_insights_ia union all select 'public.agrishield_login' as table_name,count(*) as exact_rows from public.agrishield_login union all select 'public.agrishield_maquinarios' as table_name,count(*) as exact_rows from public.agrishield_maquinarios order by 1;

-- indicadores
select jsonb_build_object(
'capturado_em_utc',now(),
'fazendas',(select jsonb_build_object('total',count(*),'ativas',count(*) filter (where not arquivada),'arquivadas',count(*) filter(where arquivada),'ufs',count(distinct uf)) from public.agrishield_fazendas),
'dashboard',(select jsonb_build_object('registros',count(*),'fazendas_distintas',count(distinct id_fazenda),'data_min',min(data_referencia),'data_max',max(data_referencia),'score_min',min(score),'score_max',max(score),'score_medio',round(avg(score),2)) from public.agrishield_dashboard),
'dashboard_classes',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select condicao_atual,count(*) as quantidade from public.agrishield_dashboard group by 1 order by 1)t),
'dashboard_origens',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select origem_dados,count(*) as quantidade from public.agrishield_dashboard group by 1 order by 1)t),
'clima',(select jsonb_build_object('registros',count(*),'fazendas_distintas',count(distinct id_fazenda),'data_min',min(data),'data_max',max(data)) from public.agrishield_clima_observacoes),
'clima_origens',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select origem_dados,count(*) as quantidade from public.agrishield_clima_observacoes group by 1 order by 1)t),
'clima_classes',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select condicao_operacional,count(*) as quantidade from public.agrishield_clima_observacoes group by 1 order by 1)t),
'geoespacial',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select status,count(*) as quantidade,min(calculado_em_utc) as calculo_min,max(calculado_em_utc) as calculo_max from public.agrishield_geoespacial group by 1 order by 1)t),
'jobs',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select status,count(*) as quantidade,min(updated_at) as atualizado_min,max(updated_at) as atualizado_max from public.agrishield_jobs_climaticos group by 1 order by 1)t),
'maquinarios',(select jsonb_build_object('total',count(*),'ativos',count(*) filter(where ativo),'fazendas_com_maquina',count(distinct id_fazenda),'com_seguro',count(*) filter(where possui_seguro),'sem_seguro',count(*) filter(where not possui_seguro)) from public.agrishield_maquinarios),
'maquinarios_tipos',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select tipo_equipamento,count(*) as quantidade from public.agrishield_maquinarios group by 1 order by 1)t),
'login',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select papel,status_acesso,count(*) as quantidade from public.agrishield_login group by 1,2 order by 1,2)t),
'insights',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select modelo,count(*) as quantidade,min(gerado_em) as gerado_min,max(gerado_em) as gerado_max from public.agrishield_insights_ia group by 1)t),
'parametros',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select grupo,indicador,parametro,valor_atual,valor_padrao,tipo from public.agrishield_parametros_score order by grupo,indicador,parametro)t)
) as indicadores;

-- amostras reduzidas
select jsonb_build_object(
'clima',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select id_fazenda,data,origem_dados,temp_media_c,precipitacao_mm,umidade_relativa_pct,dias_sem_chuva_consecutivos,condicao_operacional from public.agrishield_clima_observacoes order by data desc,id_fazenda limit 3)t),
'jobs',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select id_fazenda,job_id,status,progresso,created_at,updated_at from public.agrishield_jobs_climaticos order by updated_at desc limit 4)t),
'geoespacial',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select id_fazenda,status,schema_version,algorithm_version,calculado_em_utc,jsonb_array_length(erros_json) as quantidade_erros from public.agrishield_geoespacial order by id_fazenda limit 3)t),
'insights',(select coalesce(jsonb_agg(to_jsonb(t)),'[]') from (select id_fazenda,modelo,contexto_hash,gerado_em from public.agrishield_insights_ia order by gerado_em desc limit 3)t)
) as amostras;
