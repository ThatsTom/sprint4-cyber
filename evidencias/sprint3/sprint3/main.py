import argparse
import time

from config import DADOS_FILE, RESULTADO_CSV, RESULTADO_JSON, RESUMO_TXT
from iot_simulator import cenarios_demo, enviar_lote, gerar_dados_aleatorios
from reporting import montar_resumo, salvar_resultado_csv, salvar_resultado_json, salvar_resumo
from risk_engine import analisar_por_equipamento
from server_iot import iniciar_servidor_em_thread
from storage import ler_registros_jsonl, limpar_arquivo


def executar_pipeline(modo: str = "demo", quantidade: int = 20, limpar: bool = True) -> list[dict]:
    if limpar:
        limpar_arquivo(DADOS_FILE)

    servidor, thread = iniciar_servidor_em_thread()
    time.sleep(0.1)

    try:
        dados = cenarios_demo() if modo == "demo" else gerar_dados_aleatorios(quantidade)
        enviados, falhas = enviar_lote(dados)
        print(f"Dados enviados: {enviados} | Falhas: {falhas}")
    finally:
        servidor.shutdown()
        servidor.server_close()
        thread.join(timeout=2)

    registros = ler_registros_jsonl(DADOS_FILE)
    resultados = analisar_por_equipamento(registros)

    salvar_resultado_json(RESULTADO_JSON, resultados)
    salvar_resultado_csv(RESULTADO_CSV, resultados)

    resumo = montar_resumo(resultados)
    salvar_resumo(RESUMO_TXT, resumo)
    print()
    print(resumo)
    print()
    print(f"JSON: {RESULTADO_JSON}")
    print(f"CSV:  {RESULTADO_CSV}")
    print(f"TXT:  {RESUMO_TXT}")

    return resultados


def main() -> None:
    parser = argparse.ArgumentParser(description="Sprint 3 - Sistema de Risco IoT")
    parser.add_argument(
        "--modo",
        choices=["demo", "aleatorio"],
        default="demo",
        help="demo gera cenários previsíveis; aleatorio gera leituras simuladas",
    )
    parser.add_argument(
        "--quantidade",
        type=int,
        default=20,
        help="Quantidade de leituras no modo aleatorio",
    )
    parser.add_argument(
        "--manter-dados",
        action="store_true",
        help="Não apaga dados anteriores antes de executar",
    )
    args = parser.parse_args()

    executar_pipeline(
        modo=args.modo,
        quantidade=max(1, args.quantidade),
        limpar=not args.manter_dados,
    )


if __name__ == "__main__":
    main()
