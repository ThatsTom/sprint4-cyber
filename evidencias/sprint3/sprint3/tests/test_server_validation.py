import unittest

from server_iot import validar_payload_basico


class TestServerValidation(unittest.TestCase):
    def setUp(self):
        self.valido = {
            "equipamento": "sensor_01",
            "temperatura": 25.0,
            "umidade": 50.0,
            "timestamp": "2026-08-29T12:00:00+00:00",
        }

    def test_payload_valido(self):
        valido, _ = validar_payload_basico(self.valido)
        self.assertTrue(valido)

    def test_equipamento_vazio(self):
        valido, _ = validar_payload_basico({**self.valido, "equipamento": ""})
        self.assertFalse(valido)

    def test_timestamp_invalido(self):
        valido, _ = validar_payload_basico({**self.valido, "timestamp": "ontem"})
        self.assertFalse(valido)

    def test_temperatura_texto(self):
        valido, _ = validar_payload_basico({**self.valido, "temperatura": "quente"})
        self.assertFalse(valido)

    def test_dado_incompleto_e_aceito_para_analise(self):
        valido, _ = validar_payload_basico({**self.valido, "temperatura": None})
        self.assertTrue(valido)


if __name__ == "__main__":
    unittest.main()
