"""Confere a integridade documental e estrutural do pacote.

Uso final: python ferramentas/verificar_pacote.py
Prévia: python ferramentas/verificar_pacote.py --preliminar
A prévia grava somente ../_qa_sprint4/verificacao_preliminar.json, além do índice
histórico. A execução final gera MANIFESTO_SHA256.csv e VERIFICACAO_PACOTE.json.
"""
import sys
sys.dont_write_bytecode = True
from auditoria_documental import main

if __name__ == '__main__':
    sys.exit(main())
