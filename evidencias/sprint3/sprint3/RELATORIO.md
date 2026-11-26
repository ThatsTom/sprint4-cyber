# Cognitive Cybersecurity - Challenge Sprint 3
## Cibersegurança Cognitiva - Sistema de Risco IoT

**Curso:** Tecnologia em Inteligência Artificial  
**Disciplina:** Cibersegurança Cognitiva

## 1. Introdução

O objetivo desta Sprint foi evoluir o trabalho das Sprints 1 e 2 para um minissistema de decisão de risco aplicado a dispositivos IoT. O sistema implementado gera ou simula dados de sensores, envia essas informações para um servidor HTTP local, armazena os dados recebidos, aplica regras de análise, calcula um score de risco, classifica o nível de risco e gera saídas organizadas em JSON, CSV e texto.

O fluxo implementado é:

**IoT -> Servidor -> Dados -> Análise -> Resultado**

A solução foi desenvolvida em Python e utiliza listas, estruturas de repetição, funções, dicionários e arquivos JSON/CSV. Não foi necessário criar um novo banco de dados, utilizar machine learning ou construir interface gráfica.

## 2. Integração do sistema

O projeto foi dividido em módulos para facilitar a organização:

- `iot_simulator.py`: simula os dispositivos IoT e envia as leituras.
- `server_iot.py`: recebe os dados via HTTP POST e faz validações básicas.
- `storage.py`: grava e lê os dados em formato JSON Lines (`.jsonl`).
- `risk_engine.py`: executa as regras e calcula o score.
- `reporting.py`: gera JSON, CSV e resumo em texto.
- `main.py`: integra todo o fluxo automaticamente.

Ao executar `python main.py --modo demo`, o programa inicia o servidor local, envia os dados de teste, encerra o recebimento, lê os registros armazenados, analisa a leitura mais recente de cada equipamento e gera os arquivos de resultado.

## 3. Regras usadas no score

Foram definidas regras simples e explicáveis, adequadas à proposta da atividade.

| Regra | Pontuação | Motivo |
|---|---:|---|
| Temperatura acima de 40 °C | +2 | Pode indicar superaquecimento ou condição operacional anormal. |
| Umidade abaixo de 30% | +2 | Pode representar ambiente inadequado ou anomalia do sensor. |
| Temperatura ou umidade ausente | +3 | Dado incompleto reduz a confiabilidade da análise. |
| Repetição exata da leitura anterior | +2 | Pode representar sensor travado, repetição indevida ou falha de transmissão. |
| Valor fora de faixa física plausível | +3 | Pode indicar sensor defeituoso, dado adulterado ou erro de leitura. |

A classificação final é:

- **0 a 2 pontos:** risco BAIXO;
- **3 a 5 pontos:** risco MÉDIO;
- **6 ou mais pontos:** risco ALTO.

A pontuação é acumulativa. Isso significa que uma única leitura pode acionar mais de uma regra.

## 4. Exemplo de cálculo

Para o equipamento `trator_01`, a demonstração envia duas leituras consecutivas iguais com temperatura de 45 °C e umidade de 25%.

As regras acionadas são:

- temperatura alta: +2;
- umidade baixa: +2;
- repetição: +2.

Score final: **6 pontos**.

Classificação: **ALTO**.

## 5. Saída organizada

O sistema não depende apenas de mensagens no terminal. São gerados três arquivos:

1. `resultado_risco.json`: contém todos os detalhes da análise, incluindo regras acionadas;
2. `resultado_risco.csv`: contém uma tabela que pode ser aberta no Excel;
3. `resumo.txt`: contém uma visualização simples dos equipamentos, níveis e scores.

Exemplo simplificado de JSON:

```json
{
  "equipamento": "trator_01",
  "score": 6,
  "nivel": "ALTO"
}
```

Exemplo de resumo:

```text
=== RESULTADO ===
trator_01 -> ALTO (6)
sensor_02 -> MÉDIO (4)
```

## 6. Identificação de dados inválidos e suspeitos

Há uma diferença entre dado inválido e dado suspeito.

Um dado inválido é aquele que não atende ao formato mínimo esperado. Exemplos: nome do equipamento vazio, timestamp inválido, JSON corrompido ou temperatura enviada como texto. Esses dados são rejeitados pelo servidor antes do armazenamento.

Um dado suspeito pode estar tecnicamente bem formatado, mas ter um valor improvável. Exemplo: temperatura de 95 °C em um sensor cuja faixa plausível definida é de -40 °C a 85 °C. Nesse caso, o dado é aceito para investigação, mas recebe pontuação de risco.

Dados incompletos, como temperatura nula, também são mantidos para que o sistema consiga detectar e classificar essa falha.

## 7. Segurança básica

Para evitar dados inválidos, o servidor implementa:

- validação de JSON;
- validação de tipo dos campos;
- verificação do identificador do equipamento;
- verificação de timestamp ISO 8601;
- limite máximo de tamanho para cada requisição.

Para identificar dados suspeitos, o sistema verifica:

- temperatura fora de faixa plausível;
- umidade fora de 0% a 100%;
- repetição exata de leituras;
- campos ausentes;
- condições ambientais acima ou abaixo dos limites definidos.

Como melhoria de segurança para um sistema real, seriam recomendados:

- HTTPS/TLS para criptografar os dados em trânsito;
- chaves individuais para cada dispositivo;
- rotação periódica de credenciais;
- assinatura digital ou HMAC para verificar integridade;
- rate limiting para reduzir abuso e ataques de negação de serviço;
- logs de auditoria;
- sincronização segura de horário;
- armazenamento das credenciais em variáveis de ambiente ou serviço de segredos;
- monitoramento de padrões incomuns de comunicação;
- isolamento dos dispositivos IoT em rede separada.

## 8. Tecnologias e estruturas exigidas

O projeto utiliza Python e atende aos requisitos de programação solicitados:

- listas: usadas para armazenar leituras e resultados;
- estruturas de repetição: usadas para enviar, agrupar e analisar registros;
- funções: utilizadas em todos os módulos;
- JSON: usado no envio HTTP e nos arquivos de dados e resultados;
- CSV: usado como saída tabular.

Não são utilizados machine learning, interface gráfica ou banco de dados novo.

## 9. Testes e validação

Foram criados testes automatizados com o módulo `unittest`, que já faz parte do Python.

Os testes verificam:

- limites da classificação de risco;
- cenário sem risco;
- temperatura alta;
- dados incompletos;
- repetição;
- valor suspeito;
- combinação de regras que gera risco alto.

O comando para executar os testes é:

```text
python -m unittest discover -s tests -v
```

Também existe um modo de demonstração previsível para conferir manualmente os resultados:

```text
python main.py --modo demo
```

## 10. Conclusão

A Sprint 3 transformou a coleta e a análise das Sprints anteriores em um sistema integrado de decisão. A solução recebe dados IoT, armazena registros, aplica regras, calcula um score, classifica o risco e produz resultados estruturados.

A abordagem de score torna o resultado mais claro e permite priorizar equipamentos que apresentam múltiplos sinais de problema. Além disso, as validações e verificações de segurança demonstram como diferenciar dados inválidos de comportamentos suspeitos, criando uma base simples para um sistema de cibersegurança cognitiva mais completo.
