import csv
import json
from pathlib import Path


def salvar_resultado_json(caminho: Path, resultados: list[dict]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(
        json.dumps(resultados, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def salvar_resultado_csv(caminho: Path, resultados: list[dict]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=[
                "equipamento",
                "timestamp",
                "temperatura",
                "umidade",
                "score",
                "nivel",
                "regras",
            ],
        )
        escritor.writeheader()
        for resultado in resultados:
            escritor.writerow(
                {
                    "equipamento": resultado["equipamento"],
                    "timestamp": resultado["timestamp"],
                    "temperatura": resultado["temperatura"],
                    "umidade": resultado["umidade"],
                    "score": resultado["score"],
                    "nivel": resultado["nivel"],
                    "regras": "; ".join(
                        item["regra"] for item in resultado["regras_acionadas"]
                    ),
                }
            )


def montar_resumo(resultados: list[dict]) -> str:
    linhas = ["=== RESULTADO ==="]
    for resultado in resultados:
        linhas.append(
            f"{resultado['equipamento']} -> {resultado['nivel']} ({resultado['score']})"
        )
    return "\n".join(linhas)


def salvar_resumo(caminho: Path, resumo: str) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(resumo + "\n", encoding="utf-8")
