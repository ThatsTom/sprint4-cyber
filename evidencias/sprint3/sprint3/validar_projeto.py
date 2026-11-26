import json
import subprocess
import sys
from pathlib import Path

from config import DADOS_FILE, RESULTADO_CSV, RESULTADO_JSON, RESUMO_TXT
from main import executar_pipeline

ESPERADO = {
    "sensor_02": (4, "MÉDIO"),
    "sensor_03": (0, "BAIXO"),
    "sensor_04": (5, "MÉDIO"),
    "sensor_05": (7, "ALTO"),
    "trator_01": (6, "ALTO"),
}


def ok(texto: str) -> None:
    print(f"[OK] {texto}")


def falha(texto: str) -> None:
    print(f"[FALHA] {texto}")


def validar_demo() -> bool:
    print("\n1) Executando pipeline de demonstração...")
    resultados = executar_pipeline(modo="demo", limpar=True)
    por_equipamento = {
        item["equipamento"]: (item["score"], item["nivel"])
        for item in resultados
    }

    if por_equipamento != ESPERADO:
        falha(f"Resultado diferente do esperado: {por_equipamento}")
        return False
    ok("Scores e níveis da demonstração estão corretos.")
    return True


def validar_arquivos() -> bool:
    print("\n2) Conferindo arquivos de saída...")
    arquivos = [DADOS_FILE, RESULTADO_JSON, RESULTADO_CSV, RESUMO_TXT]
    sucesso = True
    for caminho in arquivos:
        if caminho.exists() and caminho.stat().st_size > 0:
            ok(f"{caminho.relative_to(Path(__file__).resolve().parent)} existe e não está vazio.")
        else:
            falha(f"Arquivo ausente ou vazio: {caminho}")
            sucesso = False

    if sucesso:
        dados = json.loads(RESULTADO_JSON.read_text(encoding="utf-8"))
        if len(dados) == 5:
            ok("JSON contém os 5 equipamentos esperados.")
        else:
            falha(f"JSON deveria conter 5 equipamentos e contém {len(dados)}.")
            sucesso = False

    return sucesso


def validar_testes_unitarios() -> bool:
    print("\n3) Executando testes unitários...")
    projeto = Path(__file__).resolve().parent
    processo = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=projeto,
        text=True,
        capture_output=True,
    )
    print(processo.stdout)
    if processo.stderr:
        print(processo.stderr)

    if processo.returncode == 0:
        ok("Todos os testes unitários passaram.")
        return True

    falha("Existem testes unitários com erro.")
    return False


def main() -> None:
    print("=== VALIDAÇÃO COMPLETA - SPRINT 3 ===")
    etapas = [
        validar_demo(),
        validar_arquivos(),
        validar_testes_unitarios(),
    ]

    print("\n=== RESULTADO DA VALIDAÇÃO ===")
    if all(etapas):
        print("PROJETO VALIDADO COM SUCESSO.")
        raise SystemExit(0)

    print("A VALIDAÇÃO ENCONTROU FALHAS.")
    raise SystemExit(1)


if __name__ == "__main__":
    main()
