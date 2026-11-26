import json
from pathlib import Path
from typing import Iterable


def garantir_arquivo(caminho: Path) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.touch(exist_ok=True)


def limpar_arquivo(caminho: Path) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text("", encoding="utf-8")


def salvar_registro_jsonl(caminho: Path, registro: dict) -> None:
    garantir_arquivo(caminho)
    with caminho.open("a", encoding="utf-8") as arquivo:
        arquivo.write(json.dumps(registro, ensure_ascii=False) + "\n")


def ler_registros_jsonl(caminho: Path) -> list[dict]:
    garantir_arquivo(caminho)
    registros = []
    with caminho.open("r", encoding="utf-8") as arquivo:
        for numero_linha, linha in enumerate(arquivo, start=1):
            linha = linha.strip()
            if not linha:
                continue
            try:
                registros.append(json.loads(linha))
            except json.JSONDecodeError as exc:
                raise ValueError(f"JSON inválido na linha {numero_linha}: {exc}") from exc
    return registros


def sobrescrever_json(caminho: Path, dados: Iterable[dict]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(
        json.dumps(list(dados), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
