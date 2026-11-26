# Guia de validação do projeto

Este arquivo serve para conferir, passo a passo, se o trabalho está funcionando antes da entrega.

## Validação automática completa

Na pasta do projeto, execute:

```powershell
python validar_projeto.py
```

Se o Windows usar o launcher `py`:

```powershell
py validar_projeto.py
```

Ao final deve aparecer:

```text
=== RESULTADO DA VALIDAÇÃO ===
PROJETO VALIDADO COM SUCESSO.
```

O validador executa o pipeline, compara os scores com valores esperados, verifica se os arquivos foram gerados e executa os testes unitários.

## Valores que devem aparecer no modo demo

| Equipamento | Score | Nível | Explicação principal |
|---|---:|---|---|
| sensor_02 | 4 | MÉDIO | Temperatura alta (+2) e repetição (+2). |
| sensor_03 | 0 | BAIXO | Nenhuma regra de risco acionada. |
| sensor_04 | 5 | MÉDIO | Dado incompleto (+3) e umidade baixa (+2). |
| sensor_05 | 7 | ALTO | Temperatura alta (+2), umidade baixa (+2) e temperatura suspeita (+3). |
| trator_01 | 6 | ALTO | Temperatura alta (+2), umidade baixa (+2) e repetição (+2). |

## Como validar manualmente cada regra

### 1. Temperatura alta

No arquivo `iot_simulator.py`, o `sensor_02` usa temperatura 42 °C. O limite é 40 °C. Portanto recebe +2.

### 2. Umidade baixa

O `trator_01` usa umidade 25%. O limite é 30%. Portanto recebe +2.

### 3. Dados incompletos

O `sensor_04` possui temperatura `None`. Portanto recebe +3.

### 4. Repetição

`trator_01` e `sensor_02` são enviados duas vezes com os mesmos valores de temperatura e umidade. A leitura mais recente recebe +2 por repetição.

### 5. Valor suspeito

O `sensor_05` usa temperatura 95 °C. A faixa plausível configurada termina em 85 °C. Portanto recebe +3 por valor suspeito, além das outras regras aplicáveis.

## Como verificar os arquivos gerados

Após executar `python main.py --modo demo`, confira:

### `data/dados_iot.jsonl`

Deve conter 7 linhas, uma para cada leitura enviada ao servidor.

### `resultados/resultado_risco.json`

Deve conter 5 objetos, um para cada equipamento. Cada objeto apresenta score, nível e lista de regras acionadas.

### `resultados/resultado_risco.csv`

Pode ser aberto no Excel. Deve conter as colunas equipamento, timestamp, temperatura, umidade, score, nível e regras.

### `resultados/resumo.txt`

Deve mostrar:

```text
=== RESULTADO ===
sensor_02 -> MÉDIO (4)
sensor_03 -> BAIXO (0)
sensor_04 -> MÉDIO (5)
sensor_05 -> ALTO (7)
trator_01 -> ALTO (6)
```

## Teste das validações de segurança

As validações básicas do servidor estão em `server_iot.py`.

Exemplos que seriam rejeitados:

- equipamento vazio;
- timestamp fora do formato ISO 8601;
- temperatura enviada como texto, por exemplo `"quente"`;
- JSON inválido;
- requisição sem a API key correta;
- corpo da requisição maior que o limite configurado.

Valores numéricos suspeitos, como 95 °C, não são descartados. Eles são armazenados e sinalizados pelo motor de risco para permitir investigação.
