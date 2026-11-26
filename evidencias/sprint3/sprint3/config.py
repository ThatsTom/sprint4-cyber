from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "resultados"
DADOS_FILE = DATA_DIR / "dados_iot.jsonl"
RESULTADO_JSON = RESULTS_DIR / "resultado_risco.json"
RESULTADO_CSV = RESULTS_DIR / "resultado_risco.csv"
RESUMO_TXT = RESULTS_DIR / "resumo.txt"

HOST = "127.0.0.1"
PORT = 8765
API_KEY = os.getenv("IOT_API_KEY", "sprint3-local-key")
MAX_BODY_BYTES = 16_384

LIMITE_TEMPERATURA_ALTA = 40.0
LIMITE_UMIDADE_BAIXA = 30.0
TEMPERATURA_MIN_PLAUSIVEL = -40.0
TEMPERATURA_MAX_PLAUSIVEL = 85.0
