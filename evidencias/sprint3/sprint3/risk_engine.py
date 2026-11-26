from collections import defaultdict
from typing import Optional

from config import (
    LIMITE_TEMPERATURA_ALTA,
    LIMITE_UMIDADE_BAIXA,
    TEMPERATURA_MAX_PLAUSIVEL,
    TEMPERATURA_MIN_PLAUSIVEL,
)

PONTOS_TEMPERATURA_ALTA = 2
PONTOS_UMIDADE_BAIXA = 2
PONTOS_DADOS_INCOMPLETOS = 3
PONTOS_REPETICAO = 2
PONTOS_VALOR_SUSPEITO = 3


def classificar_nivel(score: int) -> str:
    if score <= 2:
        return "BAIXO"
    if score <= 5:
        return "MÉDIO"
    return "ALTO"


def leitura_repetida(atual: dict, anterior: Optional[dict]) -> bool:
    if anterior is None:
        return False
    return (
        atual.get("temperatura") == anterior.get("temperatura")
        and atual.get("umidade") == anterior.get("umidade")
    )


def analisar_leitura(atual: dict, anterior: Optional[dict] = None) -> dict:
    score = 0
    regras_acionadas = []

    temperatura = atual.get("temperatura")
    umidade = atual.get("umidade")

    campos_ausentes = [
        campo for campo in ("temperatura", "umidade") if atual.get(campo) is None
    ]
    if campos_ausentes:
        score += PONTOS_DADOS_INCOMPLETOS
        regras_acionadas.append(
            {
                "regra": "dados_incompletos",
                "pontos": PONTOS_DADOS_INCOMPLETOS,
                "detalhe": f"Campos sem valor: {', '.join(campos_ausentes)}",
            }
        )

    if isinstance(temperatura, (int, float)):
        if temperatura > LIMITE_TEMPERATURA_ALTA:
            score += PONTOS_TEMPERATURA_ALTA
            regras_acionadas.append(
                {
                    "regra": "temperatura_alta",
                    "pontos": PONTOS_TEMPERATURA_ALTA,
                    "detalhe": f"Temperatura {temperatura} °C acima de {LIMITE_TEMPERATURA_ALTA} °C",
                }
            )

        if temperatura < TEMPERATURA_MIN_PLAUSIVEL or temperatura > TEMPERATURA_MAX_PLAUSIVEL:
            score += PONTOS_VALOR_SUSPEITO
            regras_acionadas.append(
                {
                    "regra": "valor_suspeito_temperatura",
                    "pontos": PONTOS_VALOR_SUSPEITO,
                    "detalhe": f"Temperatura fora da faixa plausível ({TEMPERATURA_MIN_PLAUSIVEL} a {TEMPERATURA_MAX_PLAUSIVEL} °C)",
                }
            )

    if isinstance(umidade, (int, float)):
        if umidade < LIMITE_UMIDADE_BAIXA:
            score += PONTOS_UMIDADE_BAIXA
            regras_acionadas.append(
                {
                    "regra": "umidade_baixa",
                    "pontos": PONTOS_UMIDADE_BAIXA,
                    "detalhe": f"Umidade {umidade}% abaixo de {LIMITE_UMIDADE_BAIXA}%",
                }
            )

        if umidade < 0 or umidade > 100:
            score += PONTOS_VALOR_SUSPEITO
            regras_acionadas.append(
                {
                    "regra": "valor_suspeito_umidade",
                    "pontos": PONTOS_VALOR_SUSPEITO,
                    "detalhe": "Umidade fora da faixa física de 0% a 100%",
                }
            )

    if leitura_repetida(atual, anterior):
        score += PONTOS_REPETICAO
        regras_acionadas.append(
            {
                "regra": "repeticao",
                "pontos": PONTOS_REPETICAO,
                "detalhe": "Temperatura e umidade repetiram exatamente a leitura anterior",
            }
        )

    return {
        "equipamento": atual.get("equipamento", "desconhecido"),
        "timestamp": atual.get("timestamp"),
        "temperatura": temperatura,
        "umidade": umidade,
        "score": score,
        "nivel": classificar_nivel(score),
        "regras_acionadas": regras_acionadas,
    }


def analisar_por_equipamento(registros: list[dict]) -> list[dict]:
    grupos: dict[str, list[dict]] = defaultdict(list)

    for registro in registros:
        equipamento = str(registro.get("equipamento", "desconhecido"))
        grupos[equipamento].append(registro)

    resultados = []
    for equipamento in sorted(grupos):
        leituras = grupos[equipamento]
        atual = leituras[-1]
        anterior = leituras[-2] if len(leituras) >= 2 else None
        resultados.append(analisar_leitura(atual, anterior))

    return resultados
