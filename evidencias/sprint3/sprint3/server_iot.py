import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import Optional

from config import API_KEY, DADOS_FILE, HOST, MAX_BODY_BYTES, PORT
from storage import salvar_registro_jsonl


def _timestamp_iso_valido(valor: object) -> bool:
    if not isinstance(valor, str) or not valor.strip():
        return False
    try:
        datetime.fromisoformat(valor.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def validar_payload_basico(payload: object) -> tuple[bool, str]:
    if not isinstance(payload, dict):
        return False, "O corpo deve ser um objeto JSON."

    equipamento = payload.get("equipamento")
    if not isinstance(equipamento, str) or not equipamento.strip():
        return False, "Campo 'equipamento' é obrigatório e deve ser texto."

    if len(equipamento) > 80:
        return False, "Campo 'equipamento' excede 80 caracteres."

    if not _timestamp_iso_valido(payload.get("timestamp")):
        return False, "Campo 'timestamp' é obrigatório e deve estar no formato ISO 8601."

    for campo in ("temperatura", "umidade"):
        valor = payload.get(campo)
        if valor is not None and (isinstance(valor, bool) or not isinstance(valor, (int, float))):
            return False, f"Campo '{campo}' deve ser numérico ou nulo."

    return True, "OK"


class IoTRequestHandler(BaseHTTPRequestHandler):
    server_version = "Sprint3IoT/1.0"

    def _responder(self, status: int, payload: dict) -> None:
        corpo = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_POST(self) -> None:
        if self.path != "/dados":
            self._responder(404, {"erro": "Rota não encontrada."})
            return

        if self.headers.get("X-API-Key") != API_KEY:
            self._responder(401, {"erro": "API key inválida ou ausente."})
            return

        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._responder(400, {"erro": "Content-Length inválido."})
            return

        if tamanho <= 0 or tamanho > MAX_BODY_BYTES:
            self._responder(413, {"erro": "Tamanho do corpo inválido."})
            return

        try:
            payload = json.loads(self.rfile.read(tamanho).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._responder(400, {"erro": "JSON inválido."})
            return

        valido, mensagem = validar_payload_basico(payload)
        if not valido:
            self._responder(422, {"erro": mensagem})
            return

        salvar_registro_jsonl(DADOS_FILE, payload)
        self._responder(201, {"status": "recebido", "equipamento": payload["equipamento"]})

    def log_message(self, format: str, *args) -> None:
        return


def iniciar_servidor_em_thread(host: str = HOST, port: int = PORT) -> tuple[ThreadingHTTPServer, Thread]:
    servidor = ThreadingHTTPServer((host, port), IoTRequestHandler)
    thread = Thread(target=servidor.serve_forever, daemon=True)
    thread.start()
    return servidor, thread


def executar_servidor(host: str = HOST, port: int = PORT) -> None:
    servidor = ThreadingHTTPServer((host, port), IoTRequestHandler)
    print(f"Servidor IoT em http://{host}:{port}/dados")
    print("Pressione Ctrl+C para encerrar.")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()


if __name__ == "__main__":
    executar_servidor()
