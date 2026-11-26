import unittest

from risk_engine import analisar_leitura, classificar_nivel


class TestRiskEngine(unittest.TestCase):
    def setUp(self):
        self.base = {
            "equipamento": "sensor_teste",
            "temperatura": 25.0,
            "umidade": 50.0,
            "timestamp": "2026-08-29T12:00:00+00:00",
        }

    def test_classificacao(self):
        self.assertEqual(classificar_nivel(0), "BAIXO")
        self.assertEqual(classificar_nivel(2), "BAIXO")
        self.assertEqual(classificar_nivel(3), "MÉDIO")
        self.assertEqual(classificar_nivel(5), "MÉDIO")
        self.assertEqual(classificar_nivel(6), "ALTO")

    def test_sem_risco(self):
        resultado = analisar_leitura(self.base)
        self.assertEqual(resultado["score"], 0)
        self.assertEqual(resultado["nivel"], "BAIXO")

    def test_temperatura_alta(self):
        leitura = {**self.base, "temperatura": 45.0}
        resultado = analisar_leitura(leitura)
        self.assertEqual(resultado["score"], 2)
        self.assertEqual(resultado["nivel"], "BAIXO")

    def test_dados_incompletos(self):
        leitura = {**self.base, "temperatura": None}
        resultado = analisar_leitura(leitura)
        self.assertEqual(resultado["score"], 3)
        self.assertEqual(resultado["nivel"], "MÉDIO")

    def test_repeticao(self):
        anterior = self.base.copy()
        atual = {**self.base, "timestamp": "2026-08-29T12:01:00+00:00"}
        resultado = analisar_leitura(atual, anterior)
        self.assertEqual(resultado["score"], 2)
        self.assertIn("repeticao", [r["regra"] for r in resultado["regras_acionadas"]])

    def test_alto_combinado(self):
        anterior = {**self.base, "temperatura": 45.0, "umidade": 25.0}
        atual = {**anterior, "timestamp": "2026-08-29T12:01:00+00:00"}
        resultado = analisar_leitura(atual, anterior)
        self.assertEqual(resultado["score"], 6)
        self.assertEqual(resultado["nivel"], "ALTO")

    def test_valor_suspeito(self):
        leitura = {**self.base, "temperatura": 95.0}
        resultado = analisar_leitura(leitura)
        self.assertEqual(resultado["score"], 5)
        regras = [r["regra"] for r in resultado["regras_acionadas"]]
        self.assertIn("valor_suspeito_temperatura", regras)


if __name__ == "__main__":
    unittest.main()
