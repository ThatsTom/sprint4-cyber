# Sprint 4 Cibersegurança Cognitiva do AgriShield

O AgriShield reúne cadastros de propriedades e máquinas, fontes agroclimáticas e territoriais, scores explicáveis, alertas operacionais, relatórios e briefing assistido por IA. O projeto integra o Challenge Sprint 4 da disciplina de Cibersegurança Cognitiva, do curso de Tecnologia em Inteligência Artificial.

A documentação apresenta a arquitetura final, a comparação com a Sprint 3, os mecanismos de segurança, os resultados e as lições aprendidas. A Sprint 3 utiliza um pipeline Python de IoT simulado e análise por regras.

## Arquivos para leitura e entrega

- [Documento final em PDF](DOCUMENTO_FINAL.pdf) — versão para leitura e submissão.
- [Documento final em Word](DOCUMENTO_FINAL.docx) — versão editável, com equipe e RMs.
- [Fonte do documento](DOCUMENTO_FINAL.md) e [versão HTML](DOCUMENTO_FINAL.html).
- [Mapeamento do Supabase](anexos/MAPEAMENTO_SUPABASE.md) — 12 tabelas, relacionamentos, consumidores, dicionário e permissões.
- [Análise de segurança e rastreabilidade](anexos/SEGURANCA_E_RASTREABILIDADE.md).
- [Evolução e catálogo de evidências](anexos/EVOLUCAO_E_EVIDENCIAS.md).
- [Índice das evidências](evidencias/README.md) e [código-fonte](codigo_fonte/README.md).
- [Checklist da entrega](CHECKLIST_ENTREGA.md), [verificação do pacote](VERIFICACAO_PACOTE.json) e [manifesto de integridade](MANIFESTO_SHA256.csv).
- [Enunciado da Sprint 4](anexos/ENUNCIADO_SPRINT4.md) — requisitos e critérios de avaliação.

A matriz dos critérios de avaliação está na seção 9 do documento final. O [histórico da apresentação](anexos/HISTORICO_APRESENTACAO.md) reúne as fontes disponíveis e a limitação de associação entre a revisão do código e a demonstração à SOMPO. As capturas de interface utilizam dados demonstrativos.

## Estrutura

```text
sprint_4_CYBER/
  DOCUMENTO_FINAL.pdf / .docx / .md / .html
  README.md
  CHECKLIST_ENTREGA.md
  MANIFESTO_SHA256.csv
  VERIFICACAO_PACOTE.json
  anexos/                 segurança, evolução, associação de tabelas
  codigo_fonte/           ZIP a88d792 e árvore agrishield/ navegável
  evidencias/
    imagens/              11 capturas preexistentes demonstrativas
    arquivos_originais/   PDF, logs, CSVs, procedência e registros Git
    supabase/             metadados, agregados, amostras e SQL SELECT
    sprint3/              ZIP 23744adc, árvore original, procedência e hashes
    diagramas/            arquitetura, relacionamentos e distribuição de condições
  ferramentas/            gerador e verificador dos documentos
```

## Código de referência

O [AgriShield a88d792](https://github.com/ThatsTom/agrishield/tree/a88d79239f43a9f7acad8a089f18ae2b3066ec0d), de 28/10/2026, está preservado em [ZIP](codigo_fonte/agrishield_a88d792.zip) e em [árvore extraída](codigo_fonte/agrishield/README.md). O SHA completo é `a88d79239f43a9f7acad8a089f18ae2b3066ec0d`. O ZIP não inclui `.git`, dependências instaladas ou arquivos locais de ambiente. Sua correspondência com a apresentação não foi comprovada.

A [Sprint 3](https://github.com/ThatsTom/sprint3-cyber/tree/23744adc5487a1314ab9cc36d4915affb6a54db2), SHA `23744adc5487a1314ab9cc36d4915affb6a54db2`, está disponível com [índice e procedência](evidencias/sprint3/README.md). O commit é de 01/09/2026 às 09:18:12 -03:00; consulta em 26/11/2026. A data de entrega acadêmica não consta nos materiais. O modo demo contém 7 leituras/5 equipamentos; o conjunto salvo contém 30 leituras/4 equipamentos. A comparação é por conteúdo entre históricos independentes. A ingestão IoT da Sprint 3 não integra o AgriShield. O commit 2624934 pertence somente ao histórico interno complementar do AgriShield.

Os resultados utilizam os arquivos de desenvolvimento e os dados do Supabase consultados em 25/11/2026. A validação está descrita na seção 4 do documento final.

## Execução da solução no Windows

Pré-requisitos: Python 3.12 ou 3.13, Node.js e npm, acesso ao projeto Supabase e credenciais das integrações utilizadas. O projeto contém instaladores `.bat`; as etapas de configuração também podem ser executadas pelos comandos abaixo.

### 1 Preparar o backend

Abra um PowerShell na raiz [codigo_fonte/agrishield](codigo_fonte/agrishield/README.md), já incluída nesta entrega:

```powershell
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
py -3.12 -m venv backend/.venv
& backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
```

Se já existir `.env` ou ambiente configurado, preserve-o em vez de substituir. Edite `.env` com os valores autorizados:

Se utilizar Python 3.13, substitua `py -3.12` por `py -3.13` na criação do ambiente.

| Variável | Finalidade |
|---|---|
| SUPABASE_URL | URL do projeto; no ambiente associado é https://xqlbzrqoqmgjdwpehecd.supabase.co |
| SUPABASE_SECRET_KEY | Chave secreta moderna, apenas backend; legado SUPABASE_SERVICE_ROLE_KEY também é aceito |
| AGRISHIELD_AUTH_REQUIRED | Definir true explicitamente para proteger as rotas de negócio |
| ALLOWED_ORIGINS | Origens autorizadas, por exemplo http://127.0.0.1:5173 |
| EARTH_ENGINE_PROJECT | Projeto Google Cloud autorizado para cálculo territorial |
| OPENAI_API_KEY | Necessária para novas gerações de briefing IA; somente backend |
| AGRISHIELD_GEOCODING_URL | Provedor de geocodificação compatível, conforme exemplo do projeto |

NASA POWER não exige chave. Earth Engine requer autenticação autorizada; as opções locais e WIF estão em `docs/EARTH_ENGINE_VERCEL.md` e `backend/autenticacao_earth_engine.py`. Algumas funções dependem dessas integrações e não ficam disponíveis apenas por iniciar a API.

O banco associado possui as 12 tabelas descritas no mapeamento. O arquivo `supabase/schema.sql` contém estruturas e seeds para configuração de um ambiente novo.

### 2 Iniciar a API

```powershell
& backend/.venv/Scripts/python.exe -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

A API escuta em `http://127.0.0.1:8000`. O comando mantém o terminal ocupado; use outro terminal para o frontend. A aplicação lê a configuração conforme o código existente. Acesse `/docs` para consultar o contrato da API; as rotas de negócio protegidas exigem a sessão autorizada.

### 3 Preparar e iniciar o frontend

Em outro PowerShell, a partir da raiz do projeto:

```powershell
Set-Location frontend
if (-not (Test-Path -LiteralPath .env.local)) { Copy-Item .env.example .env.local }
npm ci
npm run dev
```

Preserve um `.env.local` já configurado. Preencha `VITE_API_URL=http://127.0.0.1:8000`, `VITE_SUPABASE_URL` e `VITE_SUPABASE_PUBLISHABLE_KEY`. Essa última é a chave pública de autenticação; nunca use a chave secreta ou service_role em variável `VITE_`. O frontend abre em `http://127.0.0.1:5173`.

O acesso utiliza email/OTP ou magic link; depende da confirmação e aprovação do perfil. Configure os redirecionamentos autorizados no ambiente de autenticação conforme o projeto. A documentação não fornece credenciais nem conta pré-autorizada.

### 4 Comandos já existentes de manutenção

```powershell
# Na pasta frontend
npm run build
npm test

# A partir da raiz do projeto, em outro terminal
& backend/.venv/Scripts/python.exe -m unittest discover -s backend/tests
```

Os testes de integração dependem de rede, credenciais e variáveis próprias. O arquivo `03_executar_etl_completo.bat` executa o processamento completo e produz novos resultados. Os arquivos históricos da Sprint 3 são mantidos separadamente das novas execuções.

## Dependências utilizadas

Backend: FastAPI 0.115.0; Uvicorn 0.30.6; Pydantic 2.9.2; requests 2.32.3; pandas 2.2.3; NumPy 2.1.3; earthengine-api 1.7.38; google-auth 2.57.1; httpx 0.28.1; python-dotenv 1.2.2; ReportLab 4.4.3. Fonte: `backend/requirements.txt`.

Frontend: React e React DOM 18.3.1; Vite 5.4.10; @supabase/supabase-js 2.117.1; Leaflet na faixa declarada ^1.9.4. Testes: Vitest, Testing Library e jsdom. Os lockfiles acompanham o código e registram as resoluções exatas. Ferramenta de publicação: Vercel CLI 65.4.0 no package.json da raiz.

## Estrutura do projeto de origem

| Pasta | Responsabilidade |
|---|---|
| frontend/src | Interface, autenticação, páginas, mapas e consumo da API |
| backend/app | API e serviços de negócio e IA |
| backend/etl | Cadastro, clima, variáveis e contexto territorial |
| backend/exposicao e backend/risco | Regras de exposição e risco |
| backend/persistencia | Repositórios e cliente REST Supabase |
| backend/inmet e backend/mapbiomas | Integrações específicas |
| backend/tests e backend/validacao | Testes e cenários disponíveis |
| supabase | Schema, migrações e templates de email |
| docs e sobre_o_projeto | Documentação técnica e capturas |
| output | Saídas existentes utilizadas como evidência |
| api/index.py | Entrada ASGI para publicação |

## Fontes e integridade

As capturas e os documentos/CSVs versionados correspondem às fontes do repositório. Os logs do Vite são arquivos locais, ausentes da exportação Git. O CSV de importação apresenta terminadores de linha distintos do exemplo versionado, com conteúdo tabular equivalente. Os hashes estão na [procedência dos arquivos locais](evidencias/PROCEDENCIA_ARQUIVOS_RECEBIDOS.json), no manifesto da Sprint 3 e no manifesto geral. Os dados do banco incluem metadados e agregados, sem dados pessoais de perfis ou textos de IA. Os caminhos das capturas estão no [índice de procedência](evidencias/PROCEDENCIA_CAPTURAS.md).

## Geração dos documentos

Os arquivos PDF, Word e HTML são gerados a partir de `DOCUMENTO_FINAL.md`. As ferramentas utilizam um ambiente Python próprio:

```powershell
py -3.12 -m venv ../.venv_sprint4_documentos
& ../.venv_sprint4_documentos/Scripts/python.exe -m pip install -r ferramentas/requirements-documentos.txt
& ../.venv_sprint4_documentos/Scripts/python.exe ferramentas/gerar_documentos.py
& ../.venv_sprint4_documentos/Scripts/python.exe ferramentas/verificar_pacote.py
& ../.venv_sprint4_documentos/Scripts/python.exe ferramentas/empacotar_entrega.py
```

A verificação produz `VERIFICACAO_PACOTE.json` e `MANIFESTO_SHA256.csv`. O manifesto exclui a si mesmo e o relatório para evitar autorreferência. O empacotador grava o ZIP e `sprint_4_CYBER_FINAL_VERIFICACAO.json` ao lado desta pasta, conferindo CRCs, inventário, tamanhos e hashes. Ambientes virtuais, caches e temporários ficam fora do pacote.

O [registro de layout](evidencias/REVISAO_VISUAL.json) identifica os arquivos renderizados e seus hashes. Alterações nos documentos exigem nova conferência do layout e atualização do registro antes do empacotamento.
#   s p r i n t 4 - c y b e r  
 