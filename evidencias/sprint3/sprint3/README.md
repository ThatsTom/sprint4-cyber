# 🛡️ Cognitive Cybersecurity — Challenge Sprint 3

Projeto acadêmico em **Python** para simulação, coleta, análise e classificação de risco em dispositivos IoT.

## 🎯 Objetivo

Implementar um fluxo completo de monitoramento IoT, desde a geração das leituras até a classificação do nível de risco:

```text
IoT → Servidor HTTP → Armazenamento → Análise → Score de Risco → JSON/CSV → Resumo
```

O projeto utiliza **somente a biblioteca padrão do Python**, sem necessidade de Flask, Pandas ou banco de dados externo.

---

## ✅ Principais funcionalidades

| Funcionalidade | Implementação |
|---|---|
| Simulação IoT | Geração de leituras controladas ou aleatórias |
| Comunicação | Envio de dados via HTTP POST |
| Validação | API Key, JSON, timestamp e tipos de dados |
| Armazenamento | Arquivo `JSONL` |
| Análise de risco | Regras baseadas em temperatura, umidade e comportamento |
| Score de risco | Classificação BAIXO, MÉDIO ou ALTO |
| Exportação | JSON, CSV e resumo em TXT |
| Testes | `unittest` |
| Dependências externas | Nenhuma |

---

## 📁 Estrutura do projeto

```text
cognitive_cybersecurity_sprint3/
├── main.py
├── config.py
├── iot_simulator.py
├── server_iot.py
├── storage.py
├── risk_engine.py
├── reporting.py
├── README.md
├── RELATORIO.md
├── RELATORIO_SPRINT3.docx
├── VALIDACAO.md
├── validar_projeto.py
├── run_demo.bat
├── run_tests.bat
├── data/
│   └── dados_iot.jsonl
├── resultados/
│   ├── resultado_risco.json
│   ├── resultado_risco.csv
│   └── resumo.txt
└── tests/
    └── test_risk_engine.py
```

---

## ⚙️ Requisitos

- Python **3.10 ou superior** recomendado
- Windows, Linux ou macOS
- Nenhuma dependência externa

Para verificar a versão instalada:

```powershell
python --version
```

Caso o comando `python` não funcione no Windows:

```powershell
py --version
```

---

## 🚀 Executando a demonstração

Na pasta do projeto, execute:

```powershell
python main.py --modo demo
```

No Windows, também é possível executar:

```text
run_demo.bat
```

A demonstração utiliza casos controlados para validar os três níveis de risco.

### Resultado esperado

```text
=== RESULTADO ===
sensor_02 -> MÉDIO (4)
sensor_03 -> BAIXO (0)
sensor_04 -> MÉDIO (5)
sensor_05 -> ALTO (7)
trator_01 -> ALTO (6)
```

Os equipamentos são exibidos em ordem alfabética.

---

## 📊 Arquivos gerados

Após a execução, os resultados podem ser encontrados em:

| Arquivo | Conteúdo |
|---|---|
| `resultados/resultado_risco.json` | Resultado detalhado e regras acionadas |
| `resultados/resultado_risco.csv` | Resultado em formato tabular |
| `resultados/resumo.txt` | Resumo simplificado |
| `data/dados_iot.jsonl` | Leituras recebidas pelo servidor |

---

## 🧪 Testes automáticos

Execute:

```powershell
python -m unittest discover -s tests -v
```

No Windows:

```text
run_tests.bat
```

Os testes verificam:

- classificação de risco BAIXO, MÉDIO e ALTO;
- temperatura elevada;
- dados incompletos;
- repetição de leitura;
- valores fisicamente suspeitos;
- combinações que resultam em score elevado.

---

## 🔄 Gerar dados aleatórios

Para simular **30 leituras**:

```powershell
python main.py --modo aleatorio --quantidade 30
```

Por padrão, os dados anteriores são limpos a cada nova execução.

Para manter e acumular as leituras:

```powershell
python main.py --modo aleatorio --quantidade 30 --manter-dados
```

---

## 🧠 Regras do score de risco

| Regra | Pontos |
|---|---:|
| Temperatura acima de 40 °C | +2 |
| Umidade abaixo de 30% | +2 |
| Temperatura ou umidade ausente | +3 |
| Leitura igual à anterior do mesmo equipamento | +2 |
| Valor fisicamente suspeito | +3 |

### Classificação

| Score | Nível |
|---|---|
| 0 a 2 | 🟢 BAIXO |
| 3 a 5 | 🟡 MÉDIO |
| 6 ou mais | 🔴 ALTO |

---

## 🔍 Como o sistema funciona

1. `iot_simulator.py` gera as leituras dos equipamentos.
2. Os dados são enviados via HTTP POST para `server_iot.py`.
3. O servidor valida formato, API Key e tipos básicos.
4. Leituras válidas são armazenadas em `data/dados_iot.jsonl`.
5. `risk_engine.py` aplica as regras de risco.
6. O score é calculado para a leitura mais recente de cada equipamento.
7. A leitura anterior é utilizada para detectar repetições.
8. `reporting.py` gera os arquivos JSON, CSV e TXT.

---

## 🔐 Segurança implementada

O servidor possui controles básicos de segurança:

- aceita somente a rota `POST /dados`;
- exige o cabeçalho `X-API-Key`;
- limita o tamanho das requisições;
- exige JSON válido;
- valida o campo `equipamento`;
- valida timestamp no padrão ISO 8601;
- valida os tipos de temperatura e umidade;
- identifica valores fora das faixas físicas esperadas como suspeitos.

### Configuração da API Key

Em ambiente de produção, a chave deve ser definida por variável de ambiente:

```powershell
$env:IOT_API_KEY="uma-chave-forte"
python main.py --modo demo
```

---

## 🧩 Relação entre as Sprints

| Sprint | Entrega |
|---|---|
| **Sprint 1** | Geração, envio e armazenamento dos dados IoT |
| **Sprint 2** | Regras de análise e alertas |
| **Sprint 3** | Integração completa, score de risco, classificação e relatórios |

---

## 📚 Documentação complementar

O projeto também contém:

- `RELATORIO_SPRINT3.docx` — relatório acadêmico formatado;
- `RELATORIO.md` — versão textual do relatório;
- `VALIDACAO.md` — roteiro de conferência antes da entrega;
- `validar_projeto.py` — script para validação automática do projeto.

---

## 🛠️ Tecnologias

- Python
- HTTP
- JSON / JSONL
- CSV
- `unittest`
- Programação modular
- Simulação de dispositivos IoT

---

## 📌 Contexto acadêmico

Projeto desenvolvido para o **Challenge Sprint 3 — Cognitive Cybersecurity**, integrando geração de dados IoT, comunicação HTTP, validação, armazenamento, análise e classificação automatizada de risco.
