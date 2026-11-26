# AgriShield

**Challenge Sprint 4 · Cibersegurança Cognitiva**  
Tecnologia em Inteligência Artificial

Sistema de análise agroclimática e apoio à avaliação de exposição de maquinário agrícola. O AgriShield reúne propriedades, inventário de máquinas, fontes climáticas e territoriais, scores explicáveis, alertas, relatórios e briefings assistidos por IA.

[**Documento final · PDF**](DOCUMENTO_FINAL.pdf) · [Word](DOCUMENTO_FINAL.docx) · [Evidências](evidencias/README.md) · [Código-fonte](codigo_fonte/README.md)

## Navegação

[Documentação](#documentação) · [Arquitetura](#arquitetura) · [Estrutura](#estrutura) · [Versões e evidências](#versões-e-evidências) · [Execução](#execução-no-windows) · [Dependências](#dependências) · [Integridade e documentos](#integridade-e-documentos)

## Documentação

O trabalho apresenta a arquitetura final, a evolução desde a Sprint 3, os mecanismos de segurança, os resultados e as lições aprendidas. A matriz dos seis critérios de avaliação está na seção 9 do documento final.

| Material | Conteúdo |
|---|---|
| [Documento final em PDF](DOCUMENTO_FINAL.pdf) | Leitura e submissão |
| [Documento final em Word](DOCUMENTO_FINAL.docx) | Versão editável, com integrantes e RMs |
| [Documento final em Markdown](DOCUMENTO_FINAL.md) | Fonte do relatório |
| [Evolução e evidências](anexos/EVOLUCAO_E_EVIDENCIAS.md) | Comparação com a Sprint 3 e catálogo dos materiais |
| [Segurança e rastreabilidade](anexos/SEGURANCA_E_RASTREABILIDADE.md) | Controles implementados, limitações e melhorias futuras |
| [Mapeamento do Supabase](anexos/MAPEAMENTO_SUPABASE.md) | 12 tabelas, relacionamentos, consumidores, dicionário e permissões |
| [Índice das evidências](evidencias/README.md) | Capturas, dados, logs, relatórios e procedência |
| [Código-fonte](codigo_fonte/README.md) | Revisão final e arquivos de referência |
| [Histórico da apresentação](anexos/HISTORICO_APRESENTACAO.md) | Fontes disponíveis e alcance da comprovação do vínculo com a SOMPO |
| [Checklist](CHECKLIST_ENTREGA.md) · [Enunciado](anexos/ENUNCIADO_SPRINT4.md) | Requisitos, entregáveis e critérios de avaliação |

## Arquitetura

**React/Vite → FastAPI e ETL → Supabase → scores, alertas, relatórios e briefing IA**

![Arquitetura do AgriShield](evidencias/diagramas/arquitetura.png)

| Camada | Responsabilidade |
|---|---|
| Interface | Cadastros, inventário, mapas, painéis e navegação |
| API e processamento | Validação, integração das fontes, regras e cálculo dos indicadores |
| Persistência e acesso | Dados no Supabase, autenticação e aprovação dos usuários |
| Relatórios e IA | PDF e interpretação dos indicadores; os scores são determinísticos |

## Estrutura

```text
sprint_4_CYBER/
├── README.md
├── DOCUMENTO_FINAL.md / .pdf / .docx
├── CHECKLIST_ENTREGA.md
├── MANIFESTO_SHA256.csv
├── VERIFICACAO_PACOTE.json
├── anexos/                  Segurança, evolução e mapeamento do banco
├── codigo_fonte/            ZIP a88d792 e árvore agrishield/
├── evidencias/
│   ├── imagens/             11 capturas demonstrativas
│   ├── arquivos_originais/  PDF, logs, CSVs e registros Git
│   ├── supabase/            Metadados, agregados, amostras e consultas SQL
│   ├── sprint3/             Revisão 23744adc, fontes, resultados e hashes
│   └── diagramas/           Arquitetura, relações e distribuição de condições
└── ferramentas/             Geração, verificação e empacotamento
```

<details>
<summary><strong>Responsabilidades dos módulos do código-fonte</strong></summary>

Os caminhos abaixo são relativos a `codigo_fonte/agrishield/`.

| Pasta ou arquivo | Responsabilidade |
|---|---|
| `frontend/src` | Interface, autenticação, páginas, mapas e consumo da API |
| `backend/app` | API, serviços de negócio e IA |
| `backend/etl` | Cadastro, clima, variáveis e contexto territorial |
| `backend/exposicao` e `backend/risco` | Regras de exposição e risco |
| `backend/persistencia` | Repositórios e cliente REST Supabase |
| `backend/inmet` e `backend/mapbiomas` | Integrações específicas |
| `backend/tests` e `backend/validacao` | Testes e cenários disponíveis |
| `supabase` | Schema, migrações e templates de email |
| `docs` e `sobre_o_projeto` | Documentação técnica e capturas |
| `output` | Saídas existentes utilizadas como evidência |
| `api/index.py` | Entrada ASGI para publicação |

</details>

## Versões e evidências

| Etapa | Revisão | Arquivos locais |
|---|---|---|
| AgriShield | [a88d792 · 28/10/2026](https://github.com/ThatsTom/agrishield/tree/a88d79239f43a9f7acad8a089f18ae2b3066ec0d) | [ZIP](codigo_fonte/agrishield_a88d792.zip) · [Árvore extraída](codigo_fonte/agrishield/README.md) |
| Sprint 3 | [23744adc · 01/09/2026](https://github.com/ThatsTom/sprint3-cyber/tree/23744adc5487a1314ab9cc36d4915affb6a54db2) | [Índice, fontes e procedência](evidencias/sprint3/README.md) |

<details>
<summary><strong>Identificadores completos e datas</strong></summary>

- **AgriShield:** `a88d79239f43a9f7acad8a089f18ae2b3066ec0d`, de 28/10/2026. O ZIP não inclui `.git`, dependências instaladas ou arquivos locais de ambiente.
- **Sprint 3:** `23744adc5487a1314ab9cc36d4915affb6a54db2`, de 01/09/2026 às 09:18:12 −03:00. Consulta em 26/11/2026. A data de entrega acadêmica não consta nos materiais.
- **Histórico complementar:** `2624934` pertence ao histórico interno do AgriShield.

</details>

A Sprint 3 utiliza **IoT simulado → HTTP → JSONL → regras → score → classificação → JSON, CSV e TXT**. Os históricos são independentes, e a ingestão IoT da Sprint 3 não integra o AgriShield. A comparação considera arquitetura, conteúdo e funcionalidades.

| Conjunto da Sprint 3 | Leituras | Equipamentos |
|---|---:|---:|
| Modo demo documentado | 7 | 5 |
| Dados históricos salvos | 30 | 4 |

Os resultados do AgriShield utilizam os arquivos de desenvolvimento e o estado do Supabase consultado em **25/11/2026**. A validação está na seção 4 do documento final. As capturas de interface contêm **dados demonstrativos**; a correspondência da revisão final com a apresentação à SOMPO não foi comprovada nos registros disponíveis.

## Execução no Windows

**Pré-requisitos:** Python 3.12 ou 3.13, Node.js, npm, acesso ao Supabase e credenciais das integrações utilizadas. O projeto também contém instaladores `.bat`.

### 1. Preparar o backend

A partir da pasta deste README, abra um PowerShell e execute:

```powershell
Set-Location codigo_fonte/agrishield
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
py -3.12 -m venv backend/.venv
& backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
```

Preserve um `.env` já configurado. Para Python 3.13, substitua `py -3.12` por `py -3.13` na criação do ambiente.

### 2. Configurar o ambiente

Preencha o arquivo `.env` na raiz do AgriShield:

| Variável | Finalidade ou configuração |
|---|---|
| `SUPABASE_URL` | URL do projeto associado: `https://xqlbzrqoqmgjdwpehecd.supabase.co` |
| `SUPABASE_SECRET_KEY` | Chave secreta exclusiva do backend; `SUPABASE_SERVICE_ROLE_KEY` também é aceito |
| `AGRISHIELD_AUTH_REQUIRED` | Definir `true` para proteger as rotas de negócio |
| `ALLOWED_ORIGINS` | Origens autorizadas, como `http://127.0.0.1:5173` |
| `EARTH_ENGINE_PROJECT` | Projeto Google Cloud autorizado para o cálculo territorial |
| `OPENAI_API_KEY` | Chave exclusiva do backend para novas gerações de briefing IA |
| `AGRISHIELD_GEOCODING_URL` | Provedor de geocodificação compatível com o exemplo do projeto |

NASA POWER não exige chave. Earth Engine requer autenticação; as opções locais e WIF estão em [EARTH_ENGINE_VERCEL.md](codigo_fonte/agrishield/docs/EARTH_ENGINE_VERCEL.md) e [autenticacao_earth_engine.py](codigo_fonte/agrishield/backend/autenticacao_earth_engine.py). Algumas funções dependem dessas integrações, além da inicialização da API.

O banco associado possui as 12 tabelas do mapeamento. O arquivo [supabase/schema.sql](codigo_fonte/agrishield/supabase/schema.sql) contém estruturas e seeds para configuração de um ambiente novo.

### 3. Iniciar a API

Na raiz `codigo_fonte/agrishield/`:

```powershell
& backend/.venv/Scripts/python.exe -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

| Serviço | Endereço |
|---|---|
| API | `http://127.0.0.1:8000` |
| Contrato da API | `http://127.0.0.1:8000/docs` |

Mantenha esse terminal aberto. As rotas de negócio protegidas exigem uma sessão autorizada.

### 4. Preparar e iniciar o frontend

Em outro PowerShell, a partir da raiz `codigo_fonte/agrishield/`:

```powershell
Set-Location frontend
if (-not (Test-Path -LiteralPath .env.local)) { Copy-Item .env.example .env.local }
npm ci
npm run dev
```

Preserve um `.env.local` já configurado e preencha:

| Variável | Valor ou finalidade |
|---|---|
| `VITE_API_URL` | `http://127.0.0.1:8000` |
| `VITE_SUPABASE_URL` | URL do projeto Supabase |
| `VITE_SUPABASE_PUBLISHABLE_KEY` | Chave pública de autenticação |

**Frontend:** `http://127.0.0.1:5173`. Variáveis `VITE_*` são públicas; chaves secretas e `service_role` pertencem ao backend.

O acesso utiliza email/OTP ou magic link, com confirmação e aprovação do perfil. Os redirecionamentos devem estar autorizados no ambiente de autenticação. Não há credenciais ou conta pré-autorizada incluídas no projeto.

<details>
<summary><strong>Comandos de build, testes e processamento</strong></summary>

Na pasta `frontend/`:

```powershell
npm run build
npm test
```

Na raiz `codigo_fonte/agrishield/`, em outro terminal:

```powershell
& backend/.venv/Scripts/python.exe -m unittest discover -s backend/tests
```

Testes de integração dependem de rede, credenciais e variáveis próprias. O arquivo `03_executar_etl_completo.bat` executa o processamento completo e produz novos resultados. Os arquivos históricos da Sprint 3 permanecem separados dessas execuções.

</details>

## Dependências

<details>
<summary><strong>Backend</strong></summary>

| Dependência | Versão |
|---|---|
| FastAPI | 0.115.0 |
| Uvicorn | 0.30.6 |
| Pydantic | 2.9.2 |
| requests | 2.32.3 |
| pandas | 2.2.3 |
| NumPy | 2.1.3 |
| earthengine-api | 1.7.38 |
| google-auth | 2.57.1 |
| httpx | 0.28.1 |
| python-dotenv | 1.2.2 |
| ReportLab | 4.4.3 |

Fonte: [backend/requirements.txt](codigo_fonte/agrishield/backend/requirements.txt).

</details>

<details>
<summary><strong>Frontend, testes e publicação</strong></summary>

| Dependência | Versão ou uso |
|---|---|
| React e React DOM | 18.3.1 |
| Vite | 5.4.10 |
| `@supabase/supabase-js` | 2.117.1 |
| Leaflet | Faixa declarada `^1.9.4` |
| Vitest, Testing Library e jsdom | Testes do frontend |
| Vercel CLI | 65.4.0, no `package.json` da raiz |

Os lockfiles registram as resoluções exatas. Consulte [frontend/package.json](codigo_fonte/agrishield/frontend/package.json) e [package.json](codigo_fonte/agrishield/package.json).

</details>

## Integridade e documentos

### Fontes das evidências

- **Capturas e arquivos versionados:** correspondem às fontes dos repositórios. Os caminhos estão no [índice de procedência das capturas](evidencias/PROCEDENCIA_CAPTURAS.md).
- **Arquivos locais:** os logs do Vite não constam da exportação Git. O CSV de importação possui terminadores de linha distintos do exemplo versionado, com conteúdo tabular equivalente. Os hashes estão na [procedência dos arquivos locais](evidencias/PROCEDENCIA_ARQUIVOS_RECEBIDOS.json).
- **Dados do Supabase:** metadados, agregados e amostras reduzidas, sem dados pessoais de perfis ou textos de IA.

| Registro | Finalidade |
|---|---|
| [Manifesto SHA-256](MANIFESTO_SHA256.csv) | Hashes e tamanhos dos arquivos |
| [Verificação do pacote](VERIFICACAO_PACOTE.json) | Conferências documentais e estruturais |
| [Manifesto da Sprint 3](evidencias/sprint3/MANIFESTO_ORIGINAIS_SHA256.csv) | Integridade dos arquivos históricos |
| [Registro de layout](evidencias/REVISAO_VISUAL.json) | Arquivos renderizados e respectivos hashes |

### Geração dos documentos

PDF, Word e HTML podem ser gerados a partir de `DOCUMENTO_FINAL.md`. Execute os comandos abaixo na pasta deste README:

```powershell
py -3.12 -m venv ../.venv_sprint4_documentos
& ../.venv_sprint4_documentos/Scripts/python.exe -m pip install -r ferramentas/requirements-documentos.txt
& ../.venv_sprint4_documentos/Scripts/python.exe ferramentas/gerar_documentos.py
& ../.venv_sprint4_documentos/Scripts/python.exe ferramentas/verificar_pacote.py
& ../.venv_sprint4_documentos/Scripts/python.exe ferramentas/empacotar_entrega.py
```

A verificação produz `VERIFICACAO_PACOTE.json` e `MANIFESTO_SHA256.csv`, sem autorreferência do manifesto. O empacotador grava o ZIP e seu relatório ao lado desta pasta, conferindo CRCs, inventário, tamanhos e hashes. Ambientes virtuais, caches e temporários ficam fora do pacote.

Alterações nos documentos exigem nova conferência do layout e atualização do registro antes do empacotamento.
