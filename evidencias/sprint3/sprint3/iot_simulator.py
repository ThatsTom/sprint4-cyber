import json
import random
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from config import API_KEY, HOST, PORT


def agora_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def cenarios_demo() -> list[dict]:
    timestamp = agora_iso()
    return [
        {"equipamento": "trator_01", "temperatura": 45.0, "umidade": 25.0, "timestamp": timestamp},
        {"equipamento": "trator_01", "temperatura": 45.0, "umidade": 25.0, "timestamp": timestamp},
        {"equipamento": "sensor_02", "temperatura": 42.0, "umidade": 55.0, "timestamp": timestamp},
        {"equipamento": "sensor_02", "temperatura": 42.0, "umidade": 55.0, "timestamp": timestamp},
        {"equipamento": "sensor_03", "temperatura": 25.0, "umidade": 55.0, "timestamp": timestamp},
        {"equipamento": "sensor_04", "temperatura": None, "umidade": 25.0, "timestamp": timestamp},
        {"equipamento": "sensor_05", "temperatura": 95.0, "umidade": 20.0, "timestamp": timestamp},
    ]


def gerar_dados_aleatorios(quantidade: int = 20, seed: int = 42) -> list[dict]:
    random.seed(seed)
    equipamentos = ["trator_01", "sensor_02", "sensor_03", "bomba_04"]
    dados = []

    for _ in range(quantidade):
        equipamento = random.choice(equipamentos)
        temperatura = round(random.uniform(18, 55), 1)
        umidade = round(random.uniform(15, 80), 1)

        if random.random() < 0.08:
            temperatura = None
        if random.random() < 0.08:
            umidade = None

        dados.append(
            {
                "equipamento": equipamento,
                "temperatura": temperatura,
                "umidade": umidade,
                "timestamp": agora_iso(),
            }
        )

    if len(dados) >= 2:
        dados[-1] = dados[-2].copy()
        dados[-1]["timestamp"] = agora_iso()

    return dados


def enviar_dado(dado: dict, host: str = HOST, port: int = PORT) -> tuple[bool, str]:
    url = f"http://{host}:{port}/dados"
    corpo = json.dumps(dado, ensure_ascii=False).encode("utf-8")
    requisicao = Request(
        url,
        data=corpo,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "X-API-Key": API_KEY,
        },
    )

    try:
        with urlopen(requisicao, timeout=5) as resposta:
            return resposta.status == 201, resposta.read().decode("utf-8")
    except HTTPError as exc:
        return False, exc.read().decode("utf-8")
    except URLError as exc:
        return False, str(exc)


def enviar_lote(dados: list[dict]) -> tuple[int, int]:
    enviados = 0
    falhas = 0

    for dado in dados:
        sucesso, mensagem = enviar_dado(dado)
        if sucesso:
            enviados += 1
        else:
            falhas += 1
            print(f"Falha ao enviar {dado.get('equipamento')}: {mensagem}")

    return enviados, falhas
